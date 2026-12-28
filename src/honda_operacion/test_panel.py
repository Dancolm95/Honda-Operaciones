from datetime import date, datetime
from copy import deepcopy
from io import StringIO
import re
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management import call_command
from django.db import DatabaseError, connection, transaction
from django.db.models import Model
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils.html import escape, strip_tags

from . import panel, tablero
from .acceso import OPERADOR, ROL
from .ingesta import archivar_libro, registrar_hojas
from .models import ArchivoMovimientos, CargaTablero, CierreProductividad, ConjuntoHorario, HojaVigente, PerfilLocal
from .tablero import BASE, CAMPOS_CRUDOS, CRUDOS, EXPORTACION, archivo_vigente, obtener_corte
from .test_tablero import DIA21, DIA22, datos_diarios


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
        self.assertContains(respuesta, "<h1>Resumen por área</h1>", html=True)
        self.assertEqual(re.findall(r"<h2[^>]*>([^<]+)</h2>", respuesta.content.decode()), [
            "Local", "Recepción", "Resumen de datos cargados", "Fuentes del último corte", "Accesos a módulos",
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


class AreasPanelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = get_user_model().objects.create_user("staff-panel", is_staff=True)
        cls.lector = get_user_model().objects.create_user("lector-areas")
        cls.lector.user_permissions.add(Permission.objects.get(codename="ver_tablero"))
        cls.carga = reverse("cargar_tablero")
        cls.actualizar = reverse("cargar_tablero", query={"modo": "recepcion"})

    def setUp(self):
        self.client.force_login(self.staff)

    def solo_lectura(self, url="/"):
        with CaptureQueriesContext(connection) as consultas:
            respuesta = self.client.get(url)
        self.assertEqual(respuesta.status_code, 200)
        for consulta in consultas:
            self.assertTrue(consulta["sql"].startswith("SELECT"), consulta["sql"])
        return respuesta

    def guardar(self, datos, *, completa=False):
        respuesta = self.client.post(self.actualizar if completa else self.carga, datos, follow=True)
        self.assertEqual(respuesta.redirect_chain, [(self.carga, 302)], respuesta.content.decode())
        return respuesta.context["recibo"]

    def guardar_hora(self, dia, hora, *, con_base=False):
        datos = datos_diarios(dia, omitir=() if con_base else (BASE,))
        del datos["diario"]
        self.guardar({**datos, "hora": hora})

    def test_vacio_enlaces_y_formulario_exclusivo_de_personal(self):
        inicio = self.solo_lectura()
        for texto in ("<h2>Local</h2>", "Sin carga horaria ni cierre diario completo.",
                      "<h2>Recepción</h2>", "Sin corte diario completo.", "<h2>HUB</h2>",
                      "Sin datos disponibles.", f'href="{self.actualizar}">Actualizar Recepción'):
            self.assertContains(inicio, texto)
        for texto in ("<dd>", "Actualizar HUB", "carga incompleta", 'type="file"'):
            self.assertNotContains(inicio, texto)
        for ruta in ("local", "recepcion", "cargar_tablero"):
            self.assertContains(inicio, f'href="{reverse(ruta)}"')
            self.assertEqual(self.client.get(reverse(ruta)).status_code, 200)
        formulario = self.solo_lectura(self.actualizar)
        self.assertContains(formulario, "corte diario sin hora")
        self.assertNotContains(formulario, 'name="hora"')
        self.assertNotContains(formulario, "Guardar hora de Local")
        campos = formulario.context["form"].fields
        self.assertEqual({nombre for nombre, campo in campos.items() if campo.required},
                         {"corte", *CAMPOS_CRUDOS})
        self.assertFalse(campos["base"].required)
        for tipo in CRUDOS:
            self.assertContains(formulario, tipo)
        self.assertEqual(self.client.post("/", {}).status_code, 405)

    def test_accesos_lector_sin_permiso_y_sin_sesion(self):
        self.guardar(datos_diarios(22, omitir=(BASE,)))
        self.client.force_login(self.lector)
        inicio = self.solo_lectura()
        for texto in ("<h2>Local</h2>", "<h2>Recepción</h2>", "<dd>950</dd>", "<dd>12882</dd>",
                      'href="/local/"', 'href="/recepcion/"', "sin corte anterior", "Base pendiente"):
            self.assertContains(inicio, texto)
        for texto in ("HUB", self.carga, "Actualizar Recepción"):
            self.assertNotContains(inicio, texto)
        for usuario in (self.lector, get_user_model().objects.create_user("sin-tablero")):
            self.client.force_login(usuario)
            self.assertEqual(self.client.get(self.actualizar).status_code, 403)
            self.assertEqual(self.client.post(self.actualizar, datos_diarios(21)).status_code, 403)
        with patch("honda_operacion.panel.resumen_diario") as consulta:
            restringido = self.client.get("/")
            consulta.assert_not_called()
        self.assertContains(restringido, "Acceso restringido", status_code=403)
        self.assertNotContains(restringido, "12882", status_code=403)
        self.client.logout()
        for url in ("/", self.actualizar):
            respuesta = self.client.get(url)
            self.assertEqual(respuesta.status_code, 302)
            self.assertTrue(respuesta.url.startswith(reverse("ingresar") + "?next="))

    def test_diario_21_22_y_parcial_posterior_no_reemplaza_cifras(self):
        self.guardar(datos_diarios(21))
        datos = datos_diarios(22, omitir=(BASE,))
        del datos["diario"]
        self.assertEqual(self.guardar(datos, completa=True)["estado"], "carga completa")
        self.assertFalse(ConjuntoHorario.objects.exists())
        self.assertNotContains(self.solo_lectura(), "carga incompleta")
        parcial = datos_diarios(3, omitir=(BASE, "3001", "3005"), corte=date(2026, 12, 23))
        self.assertEqual(self.guardar(parcial)["estado"], "carga incompleta")
        inicio = self.solo_lectura()
        self.assertContains(inicio, "Corte <strong>22/12/2026</strong>", count=2)
        self.assertContains(inicio, "Cierre diario · sin carga horaria")
        self.assertContains(inicio, "El corte del 23/12/2026 tiene una carga incompleta.")
        for nombre, valor in (("Picking real diario", 950), ("Packing real diario", 770),
                              ("Plan del mes", 12882), ("Avanzado", 8075), ("Pendiente", 4807),
                              ("Creación", 489), ("Reposición", 529), ("Pendiente de reposición", 602)):
            self.assertContains(inicio, f"<dt>{nombre}</dt><dd>{valor}</dd>")
        for texto in ("Extracción", "Meta diaria", "Proyección", "11531", "2464", "9067"):
            self.assertNotContains(inicio, texto)
        self.assertContains(inicio, "Base pendiente", count=2)
        self.guardar(datos_diarios(22, omitir=CRUDOS))
        self.assertNotContains(self.solo_lectura(), "Base pendiente")

    def test_importacion_local_diaria_sigue_al_3001_vigente(self):
        self.guardar(datos_diarios(22))
        cierre = CierreProductividad.objects.get(fecha_operativa=DIA22)
        inicial = datetime(2026, 12, 22, 12, tzinfo=ZoneInfo("America/Lima"))
        cierre.cargas.update(registrada_en=inicial)
        CierreProductividad.objects.update(importado_en=inicial)
        CargaTablero.objects.update(registrada_en=inicial)
        self.assertContains(self.solo_lectura(), "Última importación 22/12/2026", count=2)

        self.guardar(datos_diarios(22, omitir={*CRUDOS, BASE} - {EXPORTACION}))
        carga = CargaTablero.objects.latest("pk")
        CargaTablero.objects.filter(pk=carga.pk).update(registrada_en=inicial.replace(day=24))
        inicio = self.solo_lectura()
        self.assertEqual(inicio.context["local"]["importacion"], inicial)
        self.assertEqual(inicio.context["recepcion"]["importacion"], inicial.replace(day=24))
        self.assertContains(inicio, "Última importación 22/12/2026", count=1)
        self.assertContains(inicio, "Última importación 24/12/2026", count=1)
        cierre.cargas.all().delete()
        self.assertContains(self.solo_lectura(), "Fecha de importación sin confirmar")

    def test_fallo_importacion_recepcion_conserva_local_diario(self):
        self.guardar(datos_diarios(22))
        importacion = self.solo_lectura().context["local"]["importacion"]
        with patch("honda_operacion.panel.ultima_importacion_diaria", side_effect=DatabaseError):
            with self.assertLogs("honda_operacion.panel", level="ERROR"):
                inicio = self.solo_lectura()
        self.assertContains(inicio, "No se pudo consultar Recepción.")
        self.assertNotContains(inicio, "No se pudo consultar Local.")
        self.assertContains(inicio, "Cierre diario · sin carga horaria")
        self.assertContains(inicio, "<dd>950</dd>")
        self.assertContains(inicio, "<dd>770</dd>")
        self.assertNotContains(inicio, "Extracción")
        self.assertEqual(inicio.context["local"]["corte"], DIA22)
        self.assertEqual(inicio.context["local"]["importacion"], importacion)

    def test_correccion_intercalada_conserva_version_de_local_diario(self):
        self.guardar(datos_diarios(22))
        cierre = CierreProductividad.objects.get(fecha_operativa=DIA22)
        reporte = cierre.reportes.get(centro="3001", activo=True)
        inicial = datetime(2026, 12, 24, 12, tzinfo=ZoneInfo("America/Lima"))
        posterior = inicial.replace(day=28)
        cierre.cargas.update(registrada_en=inicial)
        repartir = tablero.reparto_local
        leer_local = panel.resultado_local_diario

        def corregir_tras_calcular(filas, base):
            reales = repartir(filas, base)
            corregidas = deepcopy(reporte.filas)
            next(fila for fila in corregidas if fila["categoria"] == "MP")["picking"] += 1
            with transaction.atomic():
                cierre.reportes.filter(pk=reporte.pk).update(activo=False)
                nuevo = cierre.reportes.create(centro="3001", archivo="corregido.xlsx", filas=corregidas)
                evento = cierre.cargas.create(reportes={"3001": {"version": nuevo.pk}})
                cierre.cargas.filter(pk=evento.pk).update(registrada_en=posterior)
            return reales

        def leer_intercalado(corte):
            with patch("honda_operacion.tablero.reparto_local", side_effect=corregir_tras_calcular):
                return leer_local(corte)

        with patch("honda_operacion.panel.resultado_local_diario", side_effect=leer_intercalado):
            inicio = self.client.get("/")
        self.assertContains(inicio, "<dd>950</dd>")
        self.assertEqual(inicio.context["local"]["importacion"], inicial)
        self.assertContains(inicio, "Última importación 24/12/2026")
        siguiente = self.solo_lectura()
        self.assertContains(siguiente, "<dd>951</dd>")
        self.assertEqual(siguiente.context["local"]["importacion"], posterior)
        self.assertContains(siguiente, "Última importación 28/12/2026")

    def test_recepcion_plan_cero_se_publica_desde_corte_completo(self):
        self.guardar(datos_diarios(22))
        exportacion = archivo_vigente(DIA22, EXPORTACION)
        for fila in exportacion.filas:
            fila["celdas"]["H"] = "0"
        exportacion.save(update_fields=["filas"])
        inicio = self.solo_lectura()
        self.assertEqual(inicio.context["recepcion"]["resultado"]["estado"], "carga completa")
        self.assertEqual(inicio.context["recepcion"]["resultado"]["plan_mes"], 0)
        self.assertContains(inicio, "<dt>Plan del mes</dt><dd>0</dd>")
        self.assertNotContains(inicio, "sin plan")
        self.assertContains(inicio, "<dt>Avanzado</dt><dd>8075</dd>")

    def test_fallo_cifras_recepcion_conserva_local_diario(self):
        self.guardar(datos_diarios(21))
        self.guardar(datos_diarios(22))
        local = self.solo_lectura().context["local"]
        for consulta in ("conteo", "packing_vigente"):
            with self.subTest(consulta=consulta):
                with patch(f"honda_operacion.tablero.{consulta}", side_effect=ValueError) as calculo:
                    with self.assertLogs("honda_operacion.panel", level="ERROR"):
                        inicio = self.solo_lectura()
                    calculo.assert_called()
                self.assertContains(inicio, "No se pudo consultar Recepción.")
                self.assertNotContains(inicio, "No se pudo consultar Local.")
                self.assertEqual(inicio.context["local"], local)
                self.assertContains(inicio, "Corte <strong>22/12/2026</strong>")
                self.assertContains(inicio, "Cierre diario · sin carga horaria")
                self.assertContains(inicio, "<dd>950</dd>")
                self.assertContains(inicio, "<dd>770</dd>")
                self.assertNotContains(inicio, "Extracción")
                self.assertNotContains(inicio, "<dd>12882</dd>")

    def test_ultima_hora_completa_aunque_haya_diario_mas_reciente(self):
        self.guardar_hora(21, "10:30")
        self.guardar_hora(21, "08:00")
        sin_intento = ConjuntoHorario.objects.get(hora="08:00")
        sin_intento.pk = None
        sin_intento.hora = "20:00"
        sin_intento.save()
        self.guardar(datos_diarios(22, omitir=(BASE,)))
        PerfilLocal.objects.create(
            periodo="2026-12", fecha=DIA21, picking_2w=1000, picking_4w=120, picking_olva=80,
            proyecciones={"08:00": {"picking": 321}, "10:30": {"picking": 0}},
        )
        inicio = self.solo_lectura()
        self.assertEqual(inicio.context["local"]["corte"], DIA21)
        self.assertEqual(inicio.context["recepcion"]["corte"], DIA22)
        for texto in ("21/12/2026", "Extracción 10:30", "22/12/2026", "<dd>12882</dd>",
                      "<dd>1187</dd>", "<dd>1123</dd>", "<dd>1200</dd>", "<dd>0</dd>",
                      "sin meta", "sin proyección"):
            self.assertContains(inicio, texto)
        for texto in ("08:00", "20:00", "<dd>321</dd>", "sin carga horaria", "carga incompleta"):
            self.assertNotContains(inicio, texto)

    def test_hora_con_base_no_abre_diario_y_fallos_se_aislan(self):
        self.guardar_hora(22, "09:00", con_base=True)
        inicio = self.solo_lectura()
        self.assertContains(inicio, "Sin corte diario completo.")
        self.assertNotContains(inicio, "carga incompleta")
        self.guardar(datos_diarios(21))
        inicio = self.solo_lectura()
        self.assertContains(inicio, "Extracción 09:00")
        self.assertContains(inicio, "Corte <strong>21/12/2026</strong>")
        self.assertNotContains(inicio, "carga incompleta")
        for consulta, error, area, otra in (
            ("leer_corte_diario", DatabaseError, "Recepción", "Extracción 09:00"),
            ("resultado_local", ValueError, "Local", "Corte diario completo"),
        ):
            with self.subTest(area=area), patch(f"honda_operacion.panel.{consulta}", side_effect=error):
                with self.assertLogs("honda_operacion.panel", level="ERROR"):
                    inicio = self.solo_lectura()
                self.assertContains(inicio, f"No se pudo consultar {area}.")
                self.assertContains(inicio, otra)
                self.assertContains(inicio, "Actualizar Recepción")

    def test_modo_completo_rechaza_cada_faltante_fecha_y_hora_sin_escribir(self):
        for campo in (*CAMPOS_CRUDOS, "corte", "hora"):
            with self.subTest(campo=campo):
                datos = datos_diarios(22)
                if campo == "hora":
                    datos["hora"] = "10:30"
                else:
                    del datos[campo]
                with CaptureQueriesContext(connection) as consultas:
                    respuesta = self.client.post(self.actualizar, datos)
                self.assertContains(respuesta, "No se guardó la carga.")
                self.assertIn("__all__" if campo == "hora" else campo, respuesta.context["form"].errors)
                for consulta in consultas:
                    self.assertTrue(consulta["sql"].startswith("SELECT"), consulta["sql"])
        self.assertFalse(CargaTablero.objects.exists())
        self.assertFalse(CierreProductividad.objects.exists())
        self.assertFalse(ConjuntoHorario.objects.exists())
        self.assertNotContains(self.solo_lectura(), "<dd>")

    def test_parcial_diario_sigue_disponible_y_no_suple_adjunto_obligatorio(self):
        self.guardar(datos_diarios(22, omitir=(EXPORTACION, BASE)))
        inicio = self.solo_lectura()
        self.assertContains(inicio, "El corte del 22/12/2026 tiene una carga incompleta.")
        self.assertNotContains(inicio, "<dd>")
        datos = datos_diarios(22, omitir=("3005", BASE))
        self.assertContains(self.client.post(self.actualizar, datos), "No se guardó")
        self.assertEqual(obtener_corte(DIA22)["faltantes"], [EXPORTACION])
        complemento = datos_diarios(22, omitir={*CRUDOS, BASE} - {EXPORTACION})
        self.assertEqual(self.guardar(complemento)["estado"], "carga completa")
        self.assertContains(self.solo_lectura(), "<dd>12882</dd>")
