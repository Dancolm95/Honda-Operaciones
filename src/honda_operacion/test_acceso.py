from io import StringIO
from secrets import token_urlsafe

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser, Group
from django.core.exceptions import PermissionDenied
from django.core.management import CommandError, call_command
from django.test import Client, TestCase
from django.urls import reverse

from .acceso import OPERADOR, ROL, ejecutar_operacion, permisos_productividad
from .models import CierreProductividad


class AccesoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("crear_operador", stdout=StringIO())
        cls.operador = get_user_model().objects.get(username=OPERADOR)
        cls.otro = get_user_model().objects.create_user("otro")

    def test_alta_unica_sin_clave_ni_privilegios_globales(self):
        self.assertFalse(self.operador.has_usable_password())
        self.assertFalse(self.operador.is_superuser)
        self.assertFalse(self.operador.is_staff)
        with self.assertRaisesMessage(CommandError, "El rol ya existe"):
            call_command("crear_operador", stdout=StringIO())
        self.assertEqual(Group.objects.get(name=ROL).user_set.count(), 1)

    def test_ingreso_y_salida(self):
        clave = token_urlsafe(32)
        self.operador.set_password(clave)
        self.operador.save()
        cliente = Client(enforce_csrf_checks=True)
        inicio, ingresar, salir = (reverse(n) for n in ("inicio", "ingresar", "salir"))
        self.assertRedirects(cliente.get(inicio), ingresar + "?next=/")
        datos = {"username": self.operador.username, "password": clave}
        self.assertEqual(cliente.post(ingresar, datos).status_code, 403)
        datos["csrfmiddlewaretoken"] = cliente.cookies[settings.CSRF_COOKIE_NAME].value
        error = cliente.post(ingresar, {**datos, "password": "incorrecta"})
        self.assertContains(error, "No se pudo iniciar sesión")
        self.assertRedirects(cliente.post(ingresar, datos), inicio)
        inicio_autorizado = cliente.get(inicio)
        self.assertContains(inicio_autorizado, '>Administrador</span>')
        self.assertContains(inicio_autorizado, "Cargar archivos Excel de SAP")
        self.assertContains(inicio_autorizado, "Importar cierres")
        self.assertContains(inicio_autorizado, "Activar versiones")
        self.assertEqual(cliente.get(salir).status_code, 405)
        self.assertRedirects(cliente.post(salir, {
            "csrfmiddlewaretoken": cliente.cookies[settings.CSRF_COOKIE_NAME].value,
        }), ingresar)
        self.assertRedirects(cliente.get(inicio), ingresar + "?next=/")

    def test_sin_rol_no_accede_a_productividad_aunque_sea_superusuario(self):
        self.otro.is_superuser = True
        self.otro.save()
        self.client.force_login(self.otro)
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, reverse("cargar_ingesta"))
        self.assertNotContains(respuesta, reverse("consultar"))
        self.assertNotContains(respuesta, "Cargar un cierre")
        self.assertEqual(self.client.get(reverse("consultar")).status_code, 403)
        for usuario in [self.otro, AnonymousUser()]:
            for permiso in ["importar_cierre", "activar_reporte"]:
                with self.assertRaises(PermissionDenied):
                    ejecutar_operacion(usuario, permiso)
        self.assertFalse(CierreProductividad.objects.exists())

    def test_carga_y_activacion_con_permisos_independientes(self):
        datos = settings.BASE_DIR / "data"
        ejecutar_operacion(self.operador, "importar_cierre", "--data-dir", str(datos))
        cierre = CierreProductividad.objects.get()
        reporte = cierre.reportes.get(centro="3005")
        version = cierre.reportes.create(
            centro="3005", archivo="correccion.xlsx", filas=reporte.filas, activo=False,
        )
        grupo = Group.objects.get(name=ROL)
        activar = grupo.permissions.get(codename="activar_reporte")
        grupo.permissions.remove(activar)
        with self.assertRaises(PermissionDenied):
            ejecutar_operacion(self.operador, "activar_reporte", version.pk)
        self.assertEqual(cierre.reportes.get(centro="3005", activo=True), reporte)
        grupo.permissions.set([activar])
        with self.assertRaises(PermissionDenied):
            ejecutar_operacion(self.operador, "importar_cierre", "--data-dir", str(datos))
        ejecutar_operacion(self.operador, "activar_reporte", version.pk)
        self.assertEqual(cierre.reportes.get(centro="3005", activo=True), version)

    def test_revocacion_y_rol_ambiguo(self):
        grupo = Group.objects.get(name=ROL)
        grupo.permissions.remove(grupo.permissions.get(codename="activar_reporte"))
        self.assertEqual(permisos_productividad(self.operador), {"importar_cierre"})
        self.otro.groups.add(grupo)
        self.assertFalse(permisos_productividad(self.otro))
        self.assertFalse(permisos_productividad(self.operador))
        self.operador.groups.remove(grupo)
        self.assertFalse(permisos_productividad(self.otro))
        self.operador.groups.add(grupo)
        self.otro.groups.remove(grupo)
        get_user_model().objects.filter(pk=self.operador.pk).update(is_active=False)
        self.assertFalse(permisos_productividad(self.operador))
