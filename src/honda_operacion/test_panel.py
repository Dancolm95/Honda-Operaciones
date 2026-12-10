from datetime import date, datetime
from io import StringIO
import re
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management import call_command
from django.db import DatabaseError, connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils.html import escape

from .acceso import OPERADOR, ROL
from .ingesta import archivar_libro, registrar_hojas
from .models import ArchivoMovimientos, CierreProductividad, HojaVigente


class PanelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("crear_operador", stdout=StringIO())
        cls.operador = get_user_model().objects.get(username=OPERADOR)
        cls.lector = get_user_model().objects.create_user("lector-panel")

    def setUp(self):
        self.inicio = reverse("inicio")

    def titulos(self, respuesta):
        return re.findall(r"<h2>([^<]+)</h2>", respuesta.content.decode())

    def cargar_libro(self, dia):
        corte = date(2026, 12, dia)
        archivo = settings.BASE_DIR / "data" / f"Seguimiento {dia:02d}-12-2026.xlsx"
        registrar_hojas(archivar_libro(archivo, corte))
        return corte

    def test_sesion_y_acceso_restringido(self):
        self.assertRedirects(self.client.get(self.inicio), reverse("ingresar") + "?next=/")
        self.client.force_login(self.lector)
        respuesta = self.client.get(self.inicio)
        self.assertContains(respuesta, "Acceso restringido", status_code=403)
        self.assertEqual(self.titulos(respuesta), [])

    def test_administrador_ve_las_siete_tarjetas_vacias_en_orden(self):
        self.client.force_login(self.operador)
        respuesta = self.client.get(self.inicio)
        self.assertEqual(self.titulos(respuesta), [
            "Productividad", "Libro de seguimiento", "Movimientos", "Pendientes",
            "Packing", "Exportación", "Áreas",
        ])
        self.assertContains(respuesta, "Sin cargar", count=10)
        self.assertContains(respuesta, "por_confirmar", count=4)
        self.assertNotContains(respuesta, "<strong>0</strong>")
        for ruta in ("cargar", "cargar_ingesta", "consultar", "consultar_ingesta", "consultar_movimientos"):
            self.assertContains(respuesta, f'href="{reverse(ruta)}"')

    def test_lectura_de_ingesta_y_movimientos_son_independientes(self):
        self.client.force_login(self.lector)
        for permiso, titulos, destino in (
            ("ver_ingesta", ["Libro de seguimiento", "Pendientes", "Packing", "Exportación", "Áreas"],
             "consultar_ingesta"),
            ("ver_movimientos", ["Movimientos"], "consultar_movimientos"),
            ("archivar_libro", [], "cargar_ingesta"),
        ):
            with self.subTest(permiso=permiso):
                self.lector.user_permissions.set([Permission.objects.get(
                    content_type__app_label="honda_operacion", codename=permiso,
                )])
                respuesta = self.client.get(self.inicio)
                self.assertEqual(self.titulos(respuesta), titulos)
                for ruta in ("consultar_ingesta", "consultar_movimientos", "cargar_ingesta", "consultar", "cargar"):
                    enlace = f'href="{reverse(ruta)}"'
                    if ruta == destino:
                        self.assertContains(respuesta, enlace)
                    else:
                        self.assertNotContains(respuesta, enlace)
                self.assertEqual(self.client.get(reverse(destino)).status_code, 200)

    def test_ambos_permisos_de_productividad_habilitan_la_consulta(self):
        self.client.force_login(self.operador)
        grupo = Group.objects.get(name=ROL)
        for codigo in ("activar_reporte", "importar_cierre"):
            with self.subTest(permiso=codigo):
                grupo.permissions.set([Permission.objects.get(
                    content_type__app_label="honda_operacion", codename=codigo,
                )])
                respuesta = self.client.get(self.inicio)
                self.assertEqual(self.titulos(respuesta), ["Productividad"])
                self.assertContains(respuesta, f'href="{reverse("consultar")}"')
                carga = f'href="{reverse("cargar")}"'
                if codigo == "importar_cierre":
                    self.assertContains(respuesta, carga)
                else:
                    self.assertNotContains(respuesta, carga)

    def test_resumenes_del_ultimo_corte_y_enlaces_a_hojas_vigentes(self):
        ultimo = CierreProductividad.objects.create(
            fecha_operativa=date(2026, 12, 4), origen_fecha_operativa="cierre.xlsx", resumen={},
        )
        anterior = CierreProductividad.objects.create(
            fecha_operativa=date(2026, 12, 2), origen_fecha_operativa="cierre.xlsx", resumen={},
        )
        ultimo.reportes.create(centro="3001", archivo="activo.xlsx", filas=[])
        ultimo.reportes.create(centro="3001", archivo="anterior.xlsx", filas=[], activo=False)
        anterior.reportes.create(centro="3005", archivo="activo.xlsx", filas=[])
        corte = self.cargar_libro(3)
        self.cargar_libro(2)
        self.cargar_libro(3)
        for nombre in ("MOVIMIENTOS.XLSX", "MOVIMIENTOS-2.XLSX", "MOVIMIENTOS.XLSX"):
            call_command("guardar_movimientos", settings.BASE_DIR / "data" / nombre, stdout=StringIO())
        importacion = datetime(2026, 12, 5, 10, 30, tzinfo=ZoneInfo("America/Lima"))
        ArchivoMovimientos.objects.update(registrado_en=importacion)
        ArchivoMovimientos.objects.filter(nombre="MOVIMIENTOS.XLSX").update(
            registrado_en=importacion.replace(day=4),
        )

        self.client.force_login(self.operador)
        with CaptureQueriesContext(connection) as consultas:
            respuesta = self.client.get(self.inicio)
        for consulta in consultas:
            sql = consulta["sql"].upper()
            self.assertTrue(sql.startswith("SELECT"), sql)
            self.assertNotRegex(sql, r'"(?:CONTENIDO|FILAS|RESUMEN)"')
        for texto in (
            "Último cierre <strong>04/12/2026</strong>", "Reportes activos <strong>1</strong>",
            "Último corte <strong>03/12/2026</strong>", "Hojas vigentes <strong>10</strong>",
            "Archivos archivados <strong>2</strong>", "Última importación <strong>05/12/2026 10:30</strong>",
        ):
            self.assertContains(respuesta, f"<p>{texto}</p>", html=True)
        self.assertNotContains(respuesta, "Sin cargar")
        self.assertContains(respuesta, "por_confirmar", count=4)

        for hoja in ("LRF1", "ZLP_99", "ZLP_75", "ZLP_55", "Local", "Hub", "Recepcion"):
            with self.subTest(hoja=hoja):
                url = reverse("consultar_ingesta", query={"corte": corte, "hoja": hoja})
                self.assertContains(respuesta, f'<a href="{escape(url)}">{hoja}</a>', html=True)
                destino = self.client.get(url)
                self.assertEqual(destino.status_code, 200)
                self.assertEqual(destino.context["hoja"].nombre, hoja)

    def test_hoja_presente_en_otro_corte_figura_sin_cargar_en_el_actual(self):
        self.cargar_libro(2)
        corte = self.cargar_libro(3)
        HojaVigente.objects.filter(corte=corte, nombre="Hub").delete()
        self.client.force_login(self.operador)
        respuesta = self.client.get(self.inicio)
        url = escape(reverse("consultar_ingesta", query={"corte": corte, "hoja": "Hub"}))
        self.assertContains(respuesta, f'<li><a href="{url}">Hub</a> <small>Sin cargar</small></li>', html=True)
        self.assertContains(respuesta, "Hojas vigentes <strong>9</strong>")

    def test_error_en_una_consulta_deja_visibles_las_demas_tarjetas(self):
        self.client.force_login(self.operador)
        for consulta, aviso, vacias in (
            ("ArchivoMovimientos", "No se pudo consultar el estado de Movimientos.", 9),
            ("CargaOrigen", "No se pudo consultar el estado del libro.", 2),
        ):
            with self.subTest(consulta=consulta):
                with patch(f"honda_operacion.panel.{consulta}.objects.aggregate", side_effect=DatabaseError):
                    with self.assertLogs("honda_operacion.panel", level="ERROR"):
                        respuesta = self.client.get(self.inicio)
                self.assertEqual(len(self.titulos(respuesta)), 7)
                self.assertContains(respuesta, aviso)
                self.assertContains(respuesta, "Sin cargar", count=vacias)
                self.assertContains(respuesta, "por_confirmar", count=4)
