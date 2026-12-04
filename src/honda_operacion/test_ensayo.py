"""P13.1 · Ensayo del operador en una sola sesión y una base temporal."""

from io import StringIO
from secrets import token_urlsafe

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse

from .acceso import OPERADOR
from .models import CierreProductividad
from .test_carga import adjuntar, correccion_3005


class EnsayoWebTests(TestCase):
    def test_dos_cierres_y_correccion(self):
        call_command("crear_operador", stdout=StringIO())
        usuario = get_user_model().objects.get(username=OPERADOR)
        clave = token_urlsafe(32)
        usuario.set_password(clave)
        usuario.save()
        cliente = Client(enforce_csrf_checks=True)

        def enviar(url, **datos):
            datos["csrfmiddlewaretoken"] = cliente.cookies[settings.CSRF_COOKIE_NAME].value
            respuesta = cliente.post(url, datos, follow=True)
            self.assertTrue(respuesta.redirect_chain)
            self.assertEqual(respuesta.status_code, 200)
            return respuesta

        def cargar(dia, corregido=False):
            return enviar(
                reverse("cargar"), fecha=f"2026-12-0{dia}",
                seguimiento=adjuntar(f"Seguimiento 0{dia}-12-2026.xlsx"),
                reporte_3001=adjuntar(f"3001-{dia}.xlsx"),
                reporte_3005=correccion_3005() if corregido else adjuntar(f"3005-{dia}.XLSX"),
            )

        def comprobar(total):
            for cierre, esperados in [(primero, [1388, total]), (segundo, [1324, 901])]:
                pantalla = cliente.get(reverse("consultar"), {"cierre": cierre.pk})
                for centro, valor in zip(("3001", "3005"), esperados):
                    self.assertContains(pantalla, str(valor))
                    self.assertEqual(pantalla.context["cierre"].resumen[centro]["suma_componentes_mp"], valor)

        cliente.get(reverse("ingresar"))
        enviar(reverse("ingresar"), username=OPERADOR, password=clave)
        cargar(2)
        cargar(3)
        primero, segundo = CierreProductividad.objects.order_by("fecha_operativa")
        comprobar(1054)
        self.assertContains(cargar(2, corregido=True), "registrada como inactiva")
        historial = reverse("versiones", args=[primero.pk, "3005"])
        original = primero.reportes.get(centro="3005", activo=True)
        nueva = primero.reportes.get(centro="3005", activo=False)
        for anterior, elegida, antes, despues in [
            (original, nueva, 1054, 1061), (nueva, original, 1061, 1054),
        ]:
            url = f"{historial}?version={elegida.pk}"
            self.assertContains(cliente.get(url), "Confirmar y activar")
            comprobar(antes)
            enviar(url, confirmar=elegida.pk, vigente=anterior.pk)
            comprobar(despues)
        enviar(reverse("salir"))
        self.assertRedirects(cliente.get(historial), reverse("ingresar") + "?next=" + historial)
