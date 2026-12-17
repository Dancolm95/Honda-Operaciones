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
from django.db.models import Model
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils.html import escape, strip_tags

from . import panel
from .acceso import OPERADOR, ROL
from .ingesta import archivar_libro, registrar_hojas
from .models import ArchivoMovimientos, CierreProductividad, HojaVigente


FUENTES_ESPERADAS = (
    ("Productividad", ("Base", "ZLP_70"), "En uso", "activa", "la usa Productividad"),
    ("Movimientos", ("LT22",), "Control", "categoria", "control de conteos de Movimientos, sin clasificar"),
    ("Pendientes", ("LRF1",), "por_confirmar", "inactiva", "cargada, sin regla aprobada todavía"),
    ("Packing", ("ZLP_99",), "por_confirmar", "inactiva", "cargada, sin regla aprobada todavía"),
    ("Exportación", ("ZLP_75", "ZLP_55"), "por_confirmar", "inactiva", "cargada, sin regla aprobada todavía"),
    ("Áreas", ("Local", "Hub", "Recepcion"), "por_confirmar", "inactiva", "cargada, sin regla aprobada todavía"),
)


class PanelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("crear_operador", stdout=StringIO())
        cls.operador = get_user_model().objects.get(username=OPERADOR)
        cls.lector = get_user_model().objects.create_user("lector-panel")

    def setUp(self):
        self.inicio = reverse("inicio")

    def cargar_libro(self, dia):
        corte = date(2026, 12, dia)
        archivo = settings.BASE_DIR / "data" / f"Seguimiento {dia:02d}-12-2026.xlsx"
        registrar_hojas(archivar_libro("seguimiento.xlsx", corte, contenido=archivo.read_bytes()))
        return corte

    def test_sesion_y_acceso_restringido(self):
        self.assertRedirects(self.client.get(self.inicio), reverse("ingresar") + "?next=/")
        self.client.force_login(self.lector)
        respuesta = self.client.get(self.inicio)
        self.assertContains(respuesta, "Acceso restringido", status_code=403)
        self.assertNotContains(respuesta, "<h2", status_code=403)
        self.assertContains(respuesta, "Cerrar sesión", status_code=403)

    def test_administrador_ve_el_resumen_vacio_y_las_diez_hojas_sin_enlace(self):
        self.client.force_login(self.operador)
        respuesta = self.client.get(self.inicio)
        self.assertContains(respuesta, "<h1>Estado de fuentes</h1>", html=True)
        self.assertEqual(re.findall(r"<h2[^>]*>([^<]+)</h2>", respuesta.content.decode()), [
            "Resumen de datos cargados", "Fuentes del último corte", "Accesos a módulos",
        ])
        self.assertContains(respuesta, "<p>Sin cargar</p>", count=3, html=True)
        self.assertContains(respuesta, '<span class="etiqueta excluida">Sin cargar</span>', count=10, html=True)
        self.assertNotContains(respuesta, "?hoja=")
        self.assertNotContains(respuesta, "por_confirmar")
        self.assertNotContains(respuesta, "<strong>0</strong>")
        for ruta in ("cargar", "cargar_ingesta", "consultar", "consultar_ingesta", "consultar_movimientos"):
            self.assertContains(respuesta, f'href="{reverse(ruta)}"')

    def test_lectura_de_ingesta_y_movimientos_son_independientes(self):
        self.client.force_login(self.lector)
        for permiso, modulo, destino in (
            ("ver_ingesta", "Libro de seguimiento", "consultar_ingesta"),
            ("ver_movimientos", "Movimientos", "consultar_movimientos"),
            ("archivar_libro", "Libro de seguimiento", "cargar_ingesta"),
        ):
            with self.subTest(permiso=permiso):
                self.lector.user_permissions.set([Permission.objects.get(
                    content_type__app_label="honda_operacion", codename=permiso,
                )])
                respuesta = self.client.get(self.inicio)
                self.assertEqual(set(re.findall(r"<h3>([^<]+)</h3>", respuesta.content.decode())), {modulo})
                if permiso == "ver_ingesta":
                    self.assertContains(respuesta, "Fuentes del último corte")
                else:
                    self.assertNotContains(respuesta, "Fuentes del último corte")
                for ruta in ("consultar_ingesta", "consultar_movimientos", "cargar_ingesta", "consultar", "cargar"):
                    enlace = f'href="{reverse(ruta)}"'
                    if ruta == destino:
                        self.assertContains(respuesta, enlace)
                    else:
                        self.assertNotContains(respuesta, enlace)
                    self.assertEqual(self.client.get(reverse(ruta)).status_code, 200 if ruta == destino else 403)

    def test_ambos_permisos_de_productividad_habilitan_la_consulta(self):
        self.client.force_login(self.operador)
        grupo = Group.objects.get(name=ROL)
        for codigo in ("activar_reporte", "importar_cierre"):
            with self.subTest(permiso=codigo):
                grupo.permissions.set([Permission.objects.get(
                    content_type__app_label="honda_operacion", codename=codigo,
                )])
                respuesta = self.client.get(self.inicio)
                self.assertEqual(re.findall(r"<h3>([^<]+)</h3>", respuesta.content.decode()), [
                    "Productividad", "Productividad",
                ])
                self.assertNotContains(respuesta, "Fuentes del último corte")
                self.assertContains(respuesta, f'href="{reverse("consultar")}"')
                carga = f'href="{reverse("cargar")}"'
                if codigo == "importar_cierre":
                    self.assertContains(respuesta, carga)
                else:
                    self.assertNotContains(respuesta, carga)

    def test_resumen_consulta_fechas_y_conteos_reales_solo_con_select(self):
        ultimo = CierreProductividad.objects.create(
            fecha_operativa=date(2026, 12, 4), origen_fecha_operativa="cierre.xlsx",
            resumen={"total_produccion": 24681357},
        )
        anterior = CierreProductividad.objects.create(
            fecha_operativa=date(2026, 12, 2), origen_fecha_operativa="cierre.xlsx", resumen={},
        )
        ultimo.reportes.create(centro="3001", archivo="activo.xlsx", filas=[])
        ultimo.reportes.create(centro="3001", archivo="anterior.xlsx", filas=[], activo=False)
        anterior.reportes.create(centro="3005", archivo="activo.xlsx", filas=[])
        self.cargar_libro(3)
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
        self.assertGreater(len(consultas), 0)
        for consulta in consultas:
            sql = consulta["sql"].upper()
            self.assertTrue(sql.startswith("SELECT"), sql)
            self.assertNotRegex(sql, r'"(?:CONTENIDO|FILAS|RESUMEN)"')
        for texto in (
            "Último cierre <strong>04/12/2026</strong>", "Reportes activos <strong>1</strong>",
            "Último corte <strong>03/12/2026</strong>", "Hojas vigentes <strong>10</strong>",
            "Archivos archivados <strong>2</strong>", "Última importación <strong>05/12/2026 10:30</strong>",
        ):
            self.assertContains(respuesta, f"<p>{texto}</p>", count=1, html=True)
        self.assertContains(respuesta, '<p id="cortes-titulo">Cortes cargados <strong>2</strong></p>', html=True)
        self.assertContains(respuesta, """
            <ul class="fechas-panel" aria-labelledby="cortes-titulo">
              <li><time datetime="2026-12-03">03/12/2026</time></li>
              <li><time datetime="2026-12-02">02/12/2026</time></li>
            </ul>
        """, html=True)
        self.assertNotContains(respuesta, "Sin cargar")
        contenido = strip_tags(respuesta.content.decode()).casefold()
        for texto in ("total de producción", "indicador", "meta", "SLA", "variación", "avance horario", "24681357"):
            self.assertNotIn(texto.casefold(), contenido)

    def test_fuentes_ordenadas_con_estado_explicacion_y_enlaces_200_403(self):
        corte = self.cargar_libro(3)
        self.lector.user_permissions.add(Permission.objects.get(
            content_type__app_label="honda_operacion", codename="ver_ingesta",
        ))
        self.client.force_login(self.lector)
        respuesta = self.client.get(self.inicio)
        grupos = re.findall(r"<tbody>(.*?)</tbody>", respuesta.content.decode(), re.S)
        self.assertEqual(len(grupos), len(FUENTES_ESPERADAS))
        destinos = []
        for grupo, (modulo, hojas, estado, clase, explicacion) in zip(grupos, FUENTES_ESPERADAS):
            filas = []
            for indice, hoja in enumerate(hojas):
                url = reverse("consultar_ingesta", query={"corte": corte, "hoja": hoja})
                encabezado = f'<th scope="rowgroup" rowspan="{len(hojas)}">{modulo}</th>' if indice == 0 else ""
                filas.append(f"""
                    <tr>
                      {encabezado}
                      <th scope="row"><a href="{escape(url)}">{hoja}</a></th>
                      <td><span class="etiqueta {clase}">{estado}</span></td>
                      <td>{explicacion}</td>
                    </tr>
                """)
                with self.subTest(hoja=hoja, autorizado=True):
                    destino = self.client.get(url)
                    self.assertEqual(destino.status_code, 200)
                    self.assertEqual(destino.context["hoja"].nombre, hoja)
                    self.assertEqual(destino.context["corte"], corte)
                    destinos.append(url)
            self.assertHTMLEqual(f"<tbody>{grupo}</tbody>", "<tbody>" + "".join(filas) + "</tbody>")

        self.lector.user_permissions.clear()
        for url in destinos:
            with self.subTest(url=url, autorizado=False):
                self.assertEqual(self.client.get(url).status_code, 403)

    def test_panel_no_define_modelos_ni_requiere_migraciones(self):
        self.assertFalse(any(
            isinstance(objeto, type) and issubclass(objeto, Model) and objeto.__module__ == panel.__name__
            for objeto in vars(panel).values()
        ))
        call_command("makemigrations", "honda_operacion", check=True, dry_run=True, stdout=StringIO())

    def test_hoja_presente_en_otro_corte_figura_sin_cargar_en_el_actual(self):
        self.cargar_libro(2)
        corte = self.cargar_libro(3)
        HojaVigente.objects.filter(corte=corte, nombre="Hub").delete()
        self.client.force_login(self.operador)
        respuesta = self.client.get(self.inicio)
        self.assertContains(respuesta, """
            <tr>
              <th scope="row">Hub</th>
              <td><span class="etiqueta excluida">Sin cargar</span></td>
              <td>ausente en el último corte</td>
            </tr>
        """, html=True)
        self.assertNotContains(respuesta, "hoja=Hub")
        self.assertContains(respuesta, "Hojas vigentes <strong>9</strong>")
        self.assertContains(respuesta, "por_confirmar", count=6)

    def test_error_en_una_consulta_deja_visible_el_resto_del_panel(self):
        corte = self.cargar_libro(3)
        self.client.force_login(self.operador)
        for consulta, aviso, falla_libro in (
            ("ArchivoMovimientos.objects.aggregate", "No se pudo consultar el estado de Movimientos.", False),
            ("CierreProductividad.objects.order_by", "No se pudo consultar el estado de Productividad.", False),
            ("CargaOrigen.objects.order_by", "No se pudo consultar el estado del libro.", True),
            ("HojaVigente.objects.filter", "No se pudo consultar el estado del libro.", True),
        ):
            with self.subTest(consulta=consulta):
                with patch(f"honda_operacion.panel.{consulta}", side_effect=DatabaseError):
                    with self.assertLogs("honda_operacion.panel", level="ERROR"):
                        respuesta = self.client.get(self.inicio)
                self.assertContains(respuesta, aviso)
                for ruta in ("consultar", "consultar_ingesta", "consultar_movimientos"):
                    self.assertContains(respuesta, f'href="{reverse(ruta)}"')
                url = escape(reverse("consultar_ingesta", query={"corte": corte, "hoja": "Base"}))
                if falla_libro:
                    self.assertContains(respuesta, "No se pudo consultar el estado de las hojas.")
                    self.assertNotContains(respuesta, "<table")
                    self.assertContains(respuesta, "<p>Sin cargar</p>", count=2, html=True)
                else:
                    self.assertContains(respuesta, f'href="{url}"')
                    self.assertContains(respuesta, "Hojas vigentes <strong>10</strong>")
                    self.assertContains(respuesta, "<p>Sin cargar</p>", count=1, html=True)
