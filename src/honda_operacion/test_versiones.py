from io import StringIO

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse

from .acceso import OPERADOR, ROL
from .models import CierreProductividad
from .productividad import FECHA_PILOTO, REPORTES_PILOTO, SEGUIMIENTO_PILOTO
from .test_carga import DATA, adjuntar, correccion_3005


class VersionesWebTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("crear_operador", stdout=StringIO())
        cls.usuario = get_user_model().objects.get(username=OPERADOR)
        call_command("guardar_cierre", "--data-dir", str(DATA), stdout=StringIO())
        cls.piloto = CierreProductividad.objects.get()
        cls.original = cls.piloto.reportes.get(centro="3005")
        call_command("guardar_cierre", "--data-dir", str(DATA), "--fecha", "2026-12-03",
                     "--seguimiento", "Seguimiento 03-12-2026.xlsx",
                     "--reporte-3001", "3001-3.xlsx", "--reporte-3005", "3005-3.XLSX",
                     stdout=StringIO())
        cls.segundo = CierreProductividad.objects.get(fecha_operativa="2026-12-03")
        cliente = Client()
        cliente.force_login(cls.usuario)
        cliente.post(reverse("cargar"), {
            "fecha": FECHA_PILOTO.isoformat(), "seguimiento": adjuntar(SEGUIMIENTO_PILOTO),
            "reporte_3001": adjuntar(REPORTES_PILOTO["3001"]), "reporte_3005": correccion_3005(),
        })
        cls.nueva = cls.piloto.reportes.get(centro="3005", activo=False)
        cls.historial = reverse("versiones", args=[cls.piloto.pk, "3005"])
        cls.revision = f"{cls.historial}?version={cls.nueva.pk}"
        cls.confirmacion = {"confirmar": cls.nueva.pk, "vigente": cls.original.pk}

    def setUp(self):
        self.client.force_login(self.usuario)

    def comprobar_activa(self, version, total):
        consulta = self.client.get(reverse("consultar"), {"cierre": self.piloto.pk, "centro": "3005"})
        self.assertEqual(consulta.context["reporte"], version)
        self.assertEqual(consulta.context["resumen"]["suma_componentes_mp"], total)
        self.assertEqual(consulta.context["cierre"].resumen["3001"]["suma_componentes_mp"], 1388)

    def test_historial_revision_y_cancelacion(self):
        self.assertContains(self.client.get(reverse("consultar"), {"cierre": self.piloto.pk}),
                            self.historial)
        vista = self.client.get(self.historial)
        self.assertEqual([v["pk"] for v in vista.context["historial"]], [self.nueva.pk, self.original.pk])
        self.assertNotContains(vista, "Confirmar y activar")
        vista = self.client.get(self.revision)
        for valor in ["02/12/2026", "3005-2.XLSX", "1054", "1061", "Inactiva", "Confirmar y activar"]:
            self.assertContains(vista, valor)
        self.assertContains(vista, "<details>", count=22)
        self.assertEqual(next(f["recepcion"] for f in vista.context["reporte"].filas if f["fila"] == 5), 14)
        self.assertIn("no-store", vista.headers["Cache-Control"])
        self.client.get(self.historial)
        self.comprobar_activa(self.original, 1054)

    def test_confirmar_y_volver_al_original(self):
        segundo = list(self.segundo.reportes.order_by("pk").values())
        self.assertRedirects(self.client.post(self.revision, self.confirmacion), self.historial)
        self.comprobar_activa(self.nueva, 1061)
        self.assertEqual(self.piloto.reportes.get(pk=self.original.pk).filas, self.original.filas)
        volver = f"{self.historial}?version={self.original.pk}"
        self.assertRedirects(self.client.post(volver, {
            "confirmar": self.original.pk, "vigente": self.nueva.pk,
        }), self.historial)
        self.comprobar_activa(self.original, 1054)
        self.assertEqual(list(self.segundo.reportes.order_by("pk").values()), segundo)
        self.assertEqual(CierreProductividad.objects.get(pk=self.segundo.pk).resumen, self.segundo.resumen)

    def test_permiso_revocado_y_acceso_restringido(self):
        self.assertRedirects(Client().get(self.historial), reverse("ingresar") + "?next=" + self.historial)
        grupo = Group.objects.get(name=ROL)
        grupo.permissions.remove(grupo.permissions.get(codename="activar_reporte"))
        self.assertNotContains(self.client.get(self.revision), "Confirmar y activar")
        self.assertEqual(self.client.post(self.revision, self.confirmacion).status_code, 403)
        self.comprobar_activa(self.original, 1054)
        self.usuario.groups.clear()
        self.assertEqual(self.client.get(self.revision).status_code, 403)

    def test_sin_confirmacion_o_sin_csrf(self):
        self.assertEqual(self.client.post(self.revision, {"vigente": self.original.pk}).status_code, 400)
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.usuario)
        self.assertEqual(cliente.post(self.revision, self.confirmacion).status_code, 403)
        self.comprobar_activa(self.original, 1054)
        cliente.get(self.revision)
        self.assertRedirects(cliente.post(self.revision, {
            **self.confirmacion, "csrfmiddlewaretoken": cliente.cookies[settings.CSRF_COOKIE_NAME].value,
        }), self.historial)
        self.comprobar_activa(self.nueva, 1061)

    def test_otra_fecha_otro_centro_y_confirmacion_obsoleta(self):
        for cierre, centro in [(self.segundo, "3005"), (self.piloto, "3001")]:
            url = reverse("versiones", args=[cierre.pk, centro])
            self.assertContains(self.client.get(url), "Solo hay una versión")
            url += f"?version={self.nueva.pk}"
            self.assertEqual(self.client.get(url).status_code, 404)
            self.assertEqual(self.client.post(url, self.confirmacion).status_code, 404)
        self.comprobar_activa(self.original, 1054)
        self.client.post(self.revision, self.confirmacion)
        self.assertContains(self.client.post(self.revision, self.confirmacion),
                            "Cambió la versión vigente", status_code=409)
        self.comprobar_activa(self.nueva, 1061)
