from datetime import date
from io import StringIO

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .acceso import OPERADOR
from .models import CierreProductividad
from .productividad import resumir_productividad


class ConsultaWebTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("crear_operador", stdout=StringIO())
        cls.usuario = get_user_model().objects.get(username=OPERADOR)
        call_command("guardar_cierre", "--data-dir", str(settings.BASE_DIR / "data"), stdout=StringIO())
        cls.piloto = CierreProductividad.objects.get()
        cls.url = reverse("consultar")

    def test_acceso_restringido_y_solo_lectura(self):
        self.assertRedirects(self.client.get(self.url), reverse("ingresar") + "?next=" + self.url)
        otro = get_user_model().objects.create_user("otro")
        self.client.force_login(otro)
        self.assertEqual(self.client.get(self.url, {"centro": "3001"}).status_code, 403)
        self.client.force_login(self.usuario)
        self.assertContains(self.client.get(reverse("inicio")), self.url)
        self.assertEqual(self.client.post(self.url).status_code, 405)
        self.usuario.groups.clear()
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_resumen_y_detalle_del_piloto(self):
        self.client.force_login(self.usuario)
        originales = list(self.piloto.reportes.order_by("pk").values())
        respuesta = self.client.get(self.url)
        for valor in ("02/12/2026", "1388", "1054", "27 MP", "19 MP"):
            self.assertContains(respuesta, valor)
        local = self.client.get(self.url, {"centro": "3001"})
        self.assertContains(local, "3001-2.xlsx")
        self.assertContains(local, "Excluido · Kits", count=1)
        self.assertContains(local, "Excluido · personal Honda", count=5)
        self.assertContains(local, "SPT09567")
        self.assertContains(local, '<th scope="row">10</th>')
        self.assertContains(local, "<details>", count=33)
        exportacion = self.client.get(self.url, {"centro": "3005"})
        self.assertContains(exportacion, "3005-2.XLSX")
        self.assertContains(exportacion, "Total publicado por SAP <strong>0</strong>")
        self.assertContains(exportacion, "1061")
        self.assertContains(exportacion, "<details>", count=22)
        self.assertContains(exportacion, ">Difiere</small>", count=21)
        self.assertNotContains(exportacion, "<strong>3001-2.xlsx</strong> · Sheet1")
        self.assertContains(exportacion, "21 de 22")
        self.assertContains(local, 'class="texto kits"', count=1)
        self.assertIn("no-store", exportacion.headers["Cache-Control"])
        self.assertEqual(list(self.piloto.reportes.order_by("pk").values()), originales)
        self.assertEqual(CierreProductividad.objects.get().resumen, self.piloto.resumen)

    def test_fechas_e_incidencias_separadas(self):
        self.client.force_login(self.usuario)
        origen = self.piloto.reportes.get(centro="3001")
        filas = [f for f in origen.filas if f["categoria"] == "MP"][:2]
        filas[0].update(codigo_sap="SPT00001", codigo_sap_original=" SPT00001 ",
                        estado_asignacion_base="conflicto", persona_base=None,
                        personas_base_originales=["Persona A", "Persona B"])
        filas[1].update(estado_asignacion_base="sin_asignacion", persona_base=None,
                        personas_base_originales=[])
        prueba = CierreProductividad.objects.create(
            fecha_operativa=date(2000, 1, 1), origen_fecha_operativa="prueba.xlsx",
            resumen={"3001": resumir_productividad(filas)},
        )
        prueba.reportes.create(centro="3001", archivo=origen.archivo, filas=filas)
        self.assertEqual(self.client.get(self.url).context["cierre"], self.piloto)
        respuesta = self.client.get(self.url, {"cierre": prueba.pk, "centro": "3001"})
        for valor in ("1 sin asignación", "1 en conflicto", "> SPT00001 </code>", "Persona A / Persona B"):
            self.assertContains(respuesta, valor)
        self.assertNotContains(respuesta, "Persona asignada")
        self.assertNotContains(respuesta, "Seguimiento 02-12-2026.xlsx")

    def test_consulta_sigue_la_version_activa(self):
        self.client.force_login(self.usuario)
        origen = self.piloto.reportes.get(centro="3005")
        nueva = self.piloto.reportes.create(
            centro="3005", archivo="prueba.xlsx", activo=False,
            filas=[dict(f, archivo="prueba.xlsx") for f in origen.filas],
        )
        filtro = {"cierre": self.piloto.pk, "centro": "3005"}
        self.assertNotContains(self.client.get(self.url, filtro), nueva.archivo)
        call_command("activar_reporte", nueva.pk, stdout=StringIO())
        respuesta = self.client.get(self.url, filtro)
        self.assertContains(respuesta, nueva.archivo)
        self.assertNotContains(respuesta, f"<strong>{origen.archivo}</strong> · Sheet1")

    def test_sin_cierres_o_seleccion_inexistente(self):
        self.client.force_login(self.usuario)
        for filtro in [{"centro": "9999"}, {"cierre": "inexistente"}]:
            self.assertEqual(self.client.get(self.url, filtro).status_code, 404)
        self.piloto.delete()
        self.assertContains(self.client.get(self.url), "Aún no hay cierres guardados")
