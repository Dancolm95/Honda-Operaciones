"""Controles del tablero sobre XLSX reales y persistencia SQLite de pruebas."""

from datetime import date, datetime, timezone as dt_timezone
from decimal import Decimal
from hashlib import sha256
from io import BytesIO, StringIO
from zipfile import ZipFile, ZipInfo
import xml.etree.ElementTree as ET

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import CommandError, call_command
from django.db import IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import Client, TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .acceso import OPERADOR, ROL
from .carga_tablero import CAMPOS
from .management.commands.control_tablero import CONTROL_03, archivos_control
from .metas_local import parametros_del_dia
from .models import (
    ArchivoTablero, CambioLocal, CargaProductividad, CargaTablero, CierreProductividad, ParametroFactura,
    ConjuntoHorario, CrudoHorario, IntentoHorario, ParametroLocal, PerfilLocal, ReporteProductividad,
)
from .productividad import leer_hoja
from .tablero import (
    BASE, CAMPOS_CRUDOS, CRUDOS, ENCABEZADOS, EXPORTACION, PACKING, PENDIENTES,
    archivo_vigente, contexto_recepcion, filas_horarias, obtener_corte, packing_vigente,
    reales_por_hora, resultado_horario,
)
from .test_ingesta import editar_hojas, poner_celda


DATA = settings.BASE_DIR / "data"
DIA02 = date(2026, 12, 2)
DIA03 = date(2026, 12, 3)
DIA21 = date(2026, 12, 21)
DIA22 = date(2026, 12, 22)


def archivo_editado(ruta, cambios):
    salida = BytesIO()
    with ZipFile(ruta) as origen, ZipFile(salida, "w") as destino:
        for parte in origen.infolist():
            datos = origen.read(parte)
            if parte.filename == "xl/worksheets/sheet1.xml":
                hoja = ET.fromstring(datos)
                for celda, valor in cambios.items():
                    poner_celda(hoja, celda, valor)
                datos = ET.tostring(hoja)
            destino.writestr(parte, datos)
    return SimpleUploadedFile(ruta.name, salida.getvalue())


def datos_diarios(dia, *, omitir=(), corte=None):
    rutas = archivos_control(DATA, dia)
    if dia == 21:
        rutas.update({
            "3001": DATA / "3001-4.xlsx", "3005": DATA / "3005-4.XLSX",
            PACKING: DATA / "PACKING NUEVO4.XLSX", PENDIENTES: DATA / "PENDIENTES4.XLSX",
            EXPORTACION: DATA / "RESUMEN EXPORTACION4.XLSX",
        })
    return {"diario": "1", "corte": (corte or date(2026, 12, dia)).isoformat(), **{
        campo: SimpleUploadedFile(rutas[tipo].name, rutas[tipo].read_bytes())
        for campo, tipo in CAMPOS.items() if tipo not in omitir
    }}


class TableroTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = get_user_model().objects.create_user("staff-tablero", is_staff=True)
        cls.lector = get_user_model().objects.create_user("lector-tablero")
        cls.lector.user_permissions.add(Permission.objects.get(codename="ver_tablero"))

    def setUp(self):
        self.url = reverse("cargar_tablero")
        self.client.force_login(self.staff)

    def cargar(self, dia, *, omitir=(), corte=None, cambios=None):
        datos = datos_diarios(dia, omitir=omitir, corte=corte)
        datos.update(cambios or {})
        respuesta = self.client.post(self.url, datos, follow=True)
        self.assertEqual(respuesta.redirect_chain, [(self.url, 302)], respuesta.content.decode())
        return respuesta

    def test_controles_reales_y_creacion(self):
        respuesta = self.cargar(2)
        self.assertContains(respuesta, "sin corte anterior")
        resultado02 = obtener_corte(DIA02)
        self.assertEqual(resultado02["packing"], 572)
        self.assertEqual(sum(fila["lineas_avanzadas"] for fila in resultado02["detalle_packing"]), 9)
        self.assertEqual(len(resultado02["detalle_packing"]), 57)
        self.cargar(3, omitir=(BASE,))
        resultado = obtener_corte(DIA03)
        self.assertEqual({campo: resultado[campo] for campo in CONTROL_03}, CONTROL_03)
        self.assertEqual(resultado["estado"], "carga completa")
        self.assertTrue(resultado["base_pendiente"])
        self.assertEqual(len(resultado["detalle_packing"]), 47)
        self.assertEqual(sum(resultado["picking_por_persona"].values()), 429)
        self.assertEqual(sum(resultado["packing_por_persona"].values()), 570)
        self.assertEqual(ReporteProductividad.objects.count(), 4)
        self.assertEqual(ArchivoTablero.objects.count(), 7)
        packing = archivo_vigente(DIA03, PACKING)
        primera = packing.filas[0]
        self.assertEqual((primera["hoja"], primera["fila"], primera["celdas"]["C"]), ("Sheet1", 2, "46359"))
        self.assertEqual(packing.sha256, sha256((DATA / packing.nombre).read_bytes()).hexdigest())

    def test_repetir_y_corregir_conserva_versiones(self):
        self.cargar(3)
        original = obtener_corte(DIA03)
        self.cargar(3)
        self.assertEqual(obtener_corte(DIA03), original)
        self.assertEqual(ArchivoTablero.objects.count(), 4)
        self.assertEqual(CargaTablero.objects.count(), 8)
        self.assertEqual(CargaTablero.objects.filter(repetida=True).count(), 4)
        self.assertEqual(ReporteProductividad.objects.count(), 2)
        self.assertEqual(CierreProductividad.objects.get().cargas.count(), 2)
        rutas = archivos_control(DATA, 3)
        correccion = archivo_editado(rutas[EXPORTACION], {"I2": "15"})
        self.cargar(3, cambios={"exportacion": correccion})
        vigente = archivo_vigente(DIA03, EXPORTACION)
        self.assertEqual(obtener_corte(DIA03)["avanzado"], 2465)
        self.assertEqual(ArchivoTablero.objects.filter(tipo=EXPORTACION).count(), 2)
        self.cargar(3)
        self.assertEqual(archivo_vigente(DIA03, EXPORTACION), vigente)
        self.assertEqual(obtener_corte(DIA03)["avanzado"], 2465)
        # Una versión SAP corregida activa sus valores sin duplicar el cierre.
        fila = next(f for f in ReporteProductividad.objects.get(centro="3001").filas if f["categoria"] == "MP")
        corregido = archivo_editado(rutas["3001"], {f"D{fila['fila']}": str(fila["picking"] + 1)})
        self.cargar(3, cambios={"reporte_3001": corregido})
        self.assertEqual(obtener_corte(DIA03)["picking"], 430)
        self.assertEqual(ReporteProductividad.objects.filter(centro="3001").count(), 2)
        self.cargar(3)
        self.assertEqual(obtener_corte(DIA03)["picking"], 430)
        self.assertEqual(CierreProductividad.objects.count(), 1)

    def test_reutiliza_cierre_productividad_anterior_a_t01(self):
        call_command("guardar_cierre", stdout=StringIO())
        cierre = CierreProductividad.objects.get()
        versiones = list(cierre.reportes.values_list("pk", flat=True))
        self.cargar(2)
        self.assertEqual(CierreProductividad.objects.get().pk, cierre.pk)
        self.assertCountEqual(cierre.reportes.values_list("pk", flat=True), versiones)
        self.assertTrue(all(reporte.sha256 for reporte in cierre.reportes.all()))
        self.assertEqual(obtener_corte(DIA02)["packing"], 572)

    def test_faltantes_base_pendiente_y_completar_corte(self):
        respuesta = self.cargar(3, omitir=("3005", PENDIENTES, BASE))
        self.assertContains(respuesta, "carga incompleta")
        self.assertContains(respuesta, "3005, PENDIENTES")
        self.assertContains(respuesta, "Base pendiente")
        self.assertNotContains(respuesta, "Picking real 3001")
        self.assertEqual(obtener_corte(DIA03), {
            "estado": "carga incompleta", "faltantes": ["3005", PENDIENTES], "base_pendiente": True,
        })
        respuesta = self.cargar(3, omitir=("3001", PACKING, EXPORTACION, BASE))
        self.assertContains(respuesta, "carga completa")
        self.assertContains(respuesta, "Base pendiente")
        self.assertContains(respuesta, "429")
        resultado = obtener_corte(DIA03)
        self.assertEqual(resultado["picking_por_persona"], {"Sin asignar": 429})
        self.assertEqual(resultado["packing"], 570)
        self.cargar(2, omitir=CRUDOS)
        self.assertEqual(obtener_corte(DIA03), resultado)
        self.cargar(3, omitir=CRUDOS)
        self.assertFalse(obtener_corte(DIA03)["base_pendiente"])

    def test_carga_sin_sap_conserva_crudos_sin_crear_productividad(self):
        respuesta = self.cargar(3, omitir=("3001", "3005"))
        self.assertContains(respuesta, "carga incompleta")
        self.assertContains(respuesta, "3001, 3005")
        self.assertEqual(obtener_corte(DIA03), {
            "estado": "carga incompleta", "faltantes": ["3001", "3005"], "base_pendiente": False,
        })
        self.assertCountEqual(ArchivoTablero.objects.values_list("tipo", flat=True),
                              [PACKING, PENDIENTES, EXPORTACION, BASE])
        self.assertEqual(CargaTablero.objects.filter(corte=DIA03).count(), 4)
        self.assertEqual(CierreProductividad.objects.count(), 0)
        self.assertEqual(ReporteProductividad.objects.count(), 0)
        self.assertEqual(CargaProductividad.objects.count(), 0)

        self.cargar(3, omitir=(PACKING, PENDIENTES, EXPORTACION, BASE))
        self.assertEqual(obtener_corte(DIA03)["estado"], "carga completa")
        self.assertEqual(CierreProductividad.objects.count(), 1)
        self.assertEqual(ReporteProductividad.objects.count(), 2)
        self.assertEqual(CargaProductividad.objects.count(), 1)

    def test_post_solo_fecha_no_crea_productividad_ni_archivos(self):
        respuesta = self.cargar(3, omitir=tuple(CAMPOS.values()))
        self.assertContains(respuesta, "carga incompleta")
        self.assertEqual(obtener_corte(DIA03), {
            "estado": "carga incompleta",
            "faltantes": ["3001", "3005", PACKING, PENDIENTES, EXPORTACION], "base_pendiente": True,
        })
        self.assertEqual(ArchivoTablero.objects.count(), 0)
        self.assertEqual(CargaTablero.objects.count(), 0)
        self.assertEqual(CierreProductividad.objects.count(), 0)
        self.assertEqual(ReporteProductividad.objects.count(), 0)
        self.assertEqual(CargaProductividad.objects.count(), 0)

    def test_creacion_usa_exportacion_previa_mas_cercana_aunque_incompleta(self):
        self.cargar(2, omitir=("3001", "3005", PENDIENTES, PACKING, BASE))
        self.cargar(3)
        self.assertEqual(obtener_corte(DIA03)["creacion"], 383)

    def test_r10_filtros_y_truncamiento_por_fila(self):
        rutas = archivos_control(DATA, 2)
        # Cada una de estas tres filas tiene avance pero se excluye por una condición distinta.
        packing = archivo_editado(rutas[PACKING], {
            "C2": "", "I3": "100", "N3": "", "I4": "50", "N4": "SP01234",
            "I5": "50", "K5": "3", "N5": "SPT12345",
        })
        self.cargar(2, cambios={"packing": packing})
        filas = obtener_corte(DIA02)["detalle_packing"]
        self.assertEqual(len(filas), 54)
        fila5 = next(fila for fila in filas if fila["fila"] == 5)
        self.assertEqual(fila5["LINEASPENDIENTES"], 1)
        self.assertEqual(fila5["lineas_avanzadas"], 2)
        self.assertEqual(len(archivo_vigente(DIA02, PACKING).filas), 57)

    def test_clasificacion_mp_en_fecha_nueva(self):
        corte = date(2026, 12, 4)
        self.cargar(3, corte=corte, omitir=(BASE,))
        reporte = ReporteProductividad.objects.get(centro="3001")
        self.assertEqual(next(f["categoria"] for f in reporte.filas if f["codigo_sap"] == "SPT09567"), "Kits")
        self.assertEqual(obtener_corte(corte)["picking"], 429)

    def test_alias_de_packing_nuevo_no_aporta_al_reparto_y_conserva_procedencia(self):
        rutas = archivos_control(DATA, 2)
        alias = "AROCHA SANCHEZ, ALBERTO EMILIO"

        def asignar_alias(hoja):
            poner_celda(hoja, "H2", alias)
            poner_celda(hoja, "I2", "AROCHA SANCHEZ ALBERTO EMILIO")
            poner_celda(hoja, "H3", "ROSALES ESTRELLA, JHOSVET RAFAEL")
            poner_celda(hoja, "I3", "Persona A")
            poner_celda(hoja, "H4", "ROSALES ESTRELLA, JHOSVET RAFAEL")
            poner_celda(hoja, "I4", "Persona B")

        base = SimpleUploadedFile("base.xlsx", editar_hojas({"Base": asignar_alias}))
        packing = archivo_editado(rutas[PACKING], {"A2": " 000390868 ", "C2": "46358.0"})
        self.cargar(2, cambios={"base": base, "packing": packing})
        resultado = obtener_corte(DIA02)
        self.assertEqual(resultado["packing_por_persona"]["AROCHA SANCHEZ ALBERTO EMILIO"], 112)
        self.assertNotIn("Sin asignar", resultado["packing_por_persona"])
        self.assertEqual(resultado["detalle_packing"][0]["celdas"]["A"], " 000390868 ")
        self.assertEqual(resultado["detalle_packing"][0]["celdas"]["C"], "46358.0")
        self.assertEqual(resultado["detalle_packing"][0]["fecha_creacion"], "02/12/2026")

    def test_rechaza_archivo_invalido_sin_guardar_ninguno(self):
        rutas = archivos_control(DATA, 3)
        for cambios, espera in (({"G1": "No es el encabezado"}, "Sheet1!G1"), ({"G2": "error"}, "Sheet1!G2")):
            with self.subTest(cambios=cambios):
                respuesta = self.client.post(self.url, {**datos_diarios(3), "pendientes": archivo_editado(rutas[PENDIENTES], cambios)})
                self.assertContains(respuesta, "No se guardó la carga")
                self.assertContains(respuesta, rutas[PENDIENTES].name)
                self.assertContains(respuesta, espera)
                self.assertFalse(ArchivoTablero.objects.exists())
                self.assertFalse(CierreProductividad.objects.exists())
        respuesta = self.client.post(self.url, {**datos_diarios(3), "packing": SimpleUploadedFile("ilegible.xlsx", b"no XLSX")})
        self.assertContains(respuesta, "ilegible.xlsx")
        self.assertFalse(CargaTablero.objects.exists())

    def test_permisos_y_csrf(self):
        self.client.logout()
        self.assertRedirects(self.client.get(self.url), reverse("ingresar") + "?next=" + self.url)
        self.client.force_login(self.lector)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.post(self.url, datos_diarios(3)).status_code, 403)
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.staff)
        self.assertEqual(cliente.post(self.url, datos_diarios(3)).status_code, 403)
        self.assertFalse(ArchivoTablero.objects.exists())
        self.client.force_login(self.staff)
        self.assertContains(self.client.get(self.url), 'type="file"', count=6)

    def test_comando_control(self):
        salida = StringIO()
        call_command("control_tablero", "--data-dir", str(DATA), stdout=salida)
        self.assertIn("packing: 572", salida.getvalue())
        self.assertIn("creacion: 383", salida.getvalue())
        self.assertFalse(CierreProductividad.objects.exists())

    def comprobar_local_sin_totales(self, respuesta):
        self.assertNotContains(respuesta, "Real observado")
        self.assertNotContains(respuesta, "Evolución horaria")
        self.assertNotContains(respuesta, "por colaborador")
        self.assertNotContains(respuesta, "Plan mensual")
        self.assertNotContains(respuesta, "Detalle de PACKING NUEVO")
        self.assertNotIn("picking", respuesta.context["resultado"])
        self.assertNotIn("packing", respuesta.context["resultado"])

    def estado_crudos(self):
        return {
            modelo: list(modelo.objects.order_by("pk").values())
            for modelo in (ArchivoTablero, CargaTablero, CierreProductividad,
                           ReporteProductividad, CargaProductividad)
        }

    def test_local_solo_mp_3001_conserva_packing_nuevo(self):
        for dia, picking, packing, filas, avanzadas in (
            (2, 565, 572, 57, 9), (3, 429, 570, 47, 0),
            (21, 1187, 1123, 72, 40), (22, 950, 770, 45, 46),
        ):
            with self.subTest(dia=dia):
                corte = date(2026, 12, dia)
                libro = leer_hoja(archivos_control(DATA, dia)[BASE], "Local")
                self.assertEqual((int(libro[7]["B"]), int(libro[8]["B"])), (picking, packing))
                self.cargar(dia)
                archivo = archivo_vigente(corte, PACKING)
                self.assertEqual(len(archivo.filas), filas)
                self.assertEqual(archivo.sha256, sha256((DATA / archivo.nombre).read_bytes()).hexdigest())
                crudos = self.estado_crudos()
                respuesta = self.client.get(reverse("local"))
                self.assertEqual(respuesta.context["corte"], corte)
                detalle = respuesta.context["resultado"]["detalle_packing"]
                self.assertEqual(sum(f["lineas_avanzadas"] for f in detalle), avanzadas)
                for indicador, total in zip(respuesta.context["indicadores"], (picking, packing), strict=True):
                    self.assertEqual(indicador["real"], total)
                    self.assertEqual(sum(indicador["personas"].values()), total)
                    self.assertContains(respuesta, f'<strong class="total">{total}</strong>', html=True)
                self.assertEqual(self.estado_crudos(), crudos)

    def test_local_base_diaria_pendiente_y_posterior_sin_reescribir_sap(self):
        self.cargar(21)
        anterior = obtener_corte(DIA21)
        recibo = self.cargar(22, omitir=(BASE,))
        self.assertContains(recibo, "Base pendiente")
        respuesta = self.client.get(reverse("local"))
        self.assertContains(respuesta, "Base pendiente")
        resultado = respuesta.context["resultado"]
        self.assertEqual(resultado["picking_por_persona"], {"Sin asignar": 950})
        self.assertEqual(resultado["packing_por_persona"], {"Sin asignar": 770})
        reporte = ReporteProductividad.objects.get(cierre__fecha_operativa=DIA22, centro="3001")
        filas = reporte.filas
        self.assertTrue(all(f["persona_base"] is None for f in filas if f["categoria"] == "MP"))

        self.cargar(22, omitir=CRUDOS)
        actualizado = obtener_corte(DIA22)
        self.assertFalse(actualizado["base_pendiente"])
        self.assertEqual(actualizado["picking_por_persona"]["VILLATE VILLALOBOS JULLIET MARICELL"], 33)
        self.assertNotIn("BAZAN URRUTIA ANDRES", actualizado["picking_por_persona"])
        self.assertEqual(obtener_corte(DIA21), anterior)
        reporte.refresh_from_db()
        self.assertEqual(reporte.filas, filas)

    def test_base_del_mismo_libro_no_se_reutiliza_en_otro_corte(self):
        self.cargar(21, omitir=CRUDOS)
        anterior = self.estado_crudos()
        datos = datos_diarios(22)
        datos["base"] = SimpleUploadedFile("copia.xlsx", archivos_control(DATA, 21)[BASE].read_bytes())
        respuesta = self.client.post(self.url, datos)
        self.assertContains(respuesta, "Base ya registrada para otro corte")
        self.assertEqual(self.estado_crudos(), anterior)

    def test_local_reparto_contra_seguimiento_de_cada_dia(self):
        diferencias_22 = {
            "CABRERA JAVIER ROBERT SMITH": 49,
            "CASTAÑEDA LLERENA JUMALAY SHANTAL": 39,
            "INAGA GUTIERREZ MICHEL ANDREINA": 38,
            "NEGRETTE ACOSTA ANTONY DEIVI": 17,
            "PAEZ JAUREGUI ANGEL ARTURO": 84,
            "ROSALES ESTRELLA JHOSVET RAFAEL": 3,
            "VILLATE VILLALOBOS JULLIET MARICELL": 27,
        }
        for corte, persona, picking, packing in (
            (DIA21, "BAZAN URRUTIA ANDRES", 1187, 1123),
            (DIA22, "VILLATE VILLALOBOS JULLIET MARICELL", 950, 770),
        ):
            self.cargar(corte.day)
            libro = leer_hoja(archivos_control(DATA, corte.day)[BASE], "Local")
            base = archivo_vigente(corte, BASE)
            self.assertEqual([f["celdas"]["C"] for f in base.filas
                              if f["celdas"].get("A") == "SPT09701"], [persona])
            respuesta = self.client.get(reverse("local"))
            resultado = respuesta.context["resultado"]
            self.assertContains(respuesta, "Picking por colaborador")
            self.assertContains(respuesta, "Packing por colaborador")
            self.assertContains(respuesta, "Líneas pendientes de packing")
            for actividad, inicio, fin, total in (("picking", 18, 28, picking), ("packing", 49, 69, packing)):
                with self.subTest(corte=corte, actividad=actividad):
                    tabla = {libro[i]["E"].strip(): int(libro[i]["F"]) for i in range(inicio, fin)
                             if libro.get(i, {}).get("E", "").strip()}
                    reparto = resultado[f"{actividad}_por_persona"]
                    self.assertEqual(sum(tabla.values()), int(libro[fin]["F"]))
                    self.assertEqual(sum(reparto.values()), total)
                    self.assertEqual(resultado[actividad], total)
                    filas = "".join(
                        f'<tr><th scope="row" class="texto">{nombre}</th><td>{lineas}</td></tr>'
                        for nombre, lineas in reparto.items()
                    )
                    self.assertContains(respuesta, f"<tbody>{filas}</tbody>", html=True)
                    self.assertContains(respuesta, f'<tfoot><tr><th scope="row" class="texto">Total</th>'
                                        f'<td>{total}</td></tr></tfoot>', html=True)
                    # El libro incluye algunos ceros y omite otros. Comparamos toda línea aportada.
                    diferencias = {nombre: reparto.get(nombre, 0) - tabla.get(nombre, 0)
                                   for nombre in reparto.keys() | tabla.keys()
                                   if reparto.get(nombre, 0) != tabla.get(nombre, 0)}
                    if corte == DIA22 and actividad == "picking":
                        self.assertEqual(sum(tabla.values()), 693)
                        self.assertEqual(diferencias, diferencias_22)
                        self.assertEqual(sum(diferencias.values()), 257)
                    else:
                        self.assertEqual(diferencias, {})

    def test_local_cierre_diario_no_asigna_hora_ni_publica_la_meta_como_real(self):
        self.guardar_parametros({
            "periodo": "2026-12", "fecha": DIA22,
            "picking_2w": 559, "picking_4w": 137, "picking_olva": 168,
            "packing_2w": 559, "packing_4w": 137, "packing_olva": 168,
        })
        for dia, picking, packing, meta in ((21, 1187, 1123, "sin meta"), (22, 950, 770, "864")):
            with self.subTest(dia=dia):
                self.cargar(dia)
                respuesta = self.client.get(reverse("local"))
                self.assertContains(respuesta, f"Corte {dia}/12/2026")
                self.assertContains(respuesta, "Cierre diario sin hora confirmada")
                self.assertNotContains(respuesta, "Última extracción")
                for real in (picking, packing):
                    self.assertContains(respuesta, f'<strong class="total">{real}</strong>', html=True)
                self.assertContains(respuesta, '<td>sin carga</td>', count=20, html=True)
                self.assertContains(respuesta, f"""
                    <tr><th scope="row">20:00</th>
                      <td>sin carga</td><td>—</td><td>sin proyección</td><td>{meta}</td>
                      <td>sin carga</td><td>—</td><td>sin proyección</td><td>{meta}</td>
                    </tr>
                """, html=True)
        self.assertFalse(ConjuntoHorario.objects.exists())

    def test_local_agrupa_ambiguos_y_ausentes_y_ordena_por_lineas_y_nombre(self):
        def editar_base(hoja):
            poner_celda(hoja, "A2", "SPT09528")  # Segunda persona para el código de la fila 24.
            poner_celda(hoja, "A13", "")  # Sin entrada para SPT09576.
            poner_celda(hoja, "A15", " SPT00001 ")
            poner_celda(hoja, "C15", "Zeta")
            poner_celda(hoja, "C29", "Alfa")

        base = SimpleUploadedFile("base.xlsx", editar_hojas({BASE: editar_base}))
        sap = archivo_editado(archivos_control(DATA, 3)["3001"], {
            "A8": " SPT00001 ", "D8": "11", "E8": "137",
        })
        self.cargar(3, cambios={"reporte_3001": sap})
        self.cargar(3, omitir=CRUDOS, cambios={"base": base})
        self.cargar(3, omitir=CRUDOS)  # Repetir la versión inicial no desplaza la corregida.
        reporte = ReporteProductividad.objects.get(centro="3001")
        fila = next(f for f in reporte.filas if f["fila"] == 8)
        self.assertEqual(fila["codigo_sap_original"], " SPT00001 ")
        maestra = archivo_vigente(DIA03, BASE)
        self.assertEqual(next(f for f in maestra.filas if f["fila"] == 15)["celdas"]["A"], " SPT00001 ")
        respuesta = self.client.get(reverse("local"))
        for indicador, sin_asignar, empate in zip(
            respuesta.context["indicadores"], (16, 381), (11, 137), strict=True,
        ):
            personas = indicador["personas"]
            self.assertEqual(personas["Sin asignar"], sin_asignar)
            self.assertEqual(list(personas.values()), sorted(personas.values(), reverse=True))
            self.assertEqual([nombre for nombre, valor in personas.items() if valor == empate], ["Alfa", "Zeta"])
            self.assertContains(respuesta, f'<tr><th scope="row" class="texto">Sin asignar</th>'
                                f'<td>{sin_asignar}</td></tr>', html=True)

    def test_local_exige_packing_nuevo_y_repetirlo_no_suma_lineas(self):
        self.cargar(2, omitir=(PACKING, BASE))
        respuesta = self.client.get(reverse("local"))
        self.assertEqual(respuesta.context["resultado"]["faltantes"], [PACKING])
        self.comprobar_local_sin_totales(respuesta)
        for intentos in ([False], [False, True]):
            self.cargar(2, omitir=("3001", "3005", PENDIENTES, EXPORTACION, BASE))
            resultado = obtener_corte(DIA02)
            self.assertEqual(resultado["packing_por_persona"], {"Sin asignar": 572})
            self.assertEqual(resultado["picking_por_persona"], {"Sin asignar": 565})
            archivo = ArchivoTablero.objects.get(tipo=PACKING)
            self.assertEqual(len(archivo.filas), 57)
            cargas = CargaTablero.objects.filter(archivo=archivo).order_by("pk")
            self.assertEqual(list(cargas.values_list("repetida", flat=True)), intentos)

    def guardar_parametros(self, datos, perfil=None):
        nombre = "admin:honda_operacion_perfillocal_"
        url = reverse(nombre + "change", args=[perfil.pk]) if perfil else reverse(nombre + "add")
        respuesta = self.client.post(url, datos)
        self.assertRedirects(respuesta, reverse(nombre + "changelist"))
        if perfil:
            perfil.refresh_from_db()
            return perfil
        return PerfilLocal.objects.get(periodo=datos["periodo"], fecha=datos.get("fecha"))

    def test_metas_independientes_sin_inferir_del_plan_sap_o_libro(self):
        self.cargar(21)
        crudos = self.estado_crudos()
        recepcion = self.client.get(reverse("recepcion")).content
        ParametroLocal.objects.create(periodo="2026-12", plan_picking=9000, plan_packing=10000)
        url = reverse("local")
        respuesta = self.client.get(url)
        self.assertContains(respuesta, "Plan mensual v0.4")
        self.assertContains(respuesta, "<dd>sin meta</dd>", count=4, html=True)
        self.assertContains(respuesta, "<td>sin meta</td>", count=20, html=True)
        self.assertNotContains(respuesta, "1243")
        self.assertContains(respuesta, "sin proyección", count=20)
        self.assertTrue(all(i["avance"] is None for i in respuesta.context["indicadores"]))
        self.assertFalse(PerfilLocal.objects.exists())

        mes = self.guardar_parametros({
            "periodo": "2026-12", "picking_2w": 800, "picking_4w": 400, "picking_olva": 43,
            "packing_2w": 700, "packing_4w": 300, "packing_olva": 243,
        })
        self.assertEqual((mes.meta_picking, mes.meta_packing), (1243, 1243))
        respuesta = self.client.get(url)
        self.assertContains(respuesta, "Meta diaria (mensual)", count=2)
        self.assertContains(respuesta, "<dd>1243</dd>", count=2, html=True)
        self.assertRegex(respuesta.content.decode(), r"95[.,]49%")
        self.assertRegex(respuesta.content.decode(), r"90[.,]35%")
        for indicador, real in zip(respuesta.context["indicadores"], (1187, 1123), strict=True):
            self.assertEqual(indicador["real"], real)
            self.assertEqual(indicador["avance"], Decimal(real * 100) / 1243)
        self.guardar_parametros({"picking_olva": 0}, mes)
        respuesta = self.client.get(url)
        self.assertEqual([i["meta"] for i in respuesta.context["indicadores"]], [1200, 1243])
        self.assertContains(respuesta, "sin proyección", count=20)
        self.assertEqual(self.client.get(reverse("recepcion")).content, recepcion)
        self.assertEqual(self.estado_crudos(), crudos)
        cambio = CambioLocal.objects.first()
        self.assertEqual(cambio.antes["componentes"], {"2W": 800, "4W": 400, "OLVA": 43})
        self.assertEqual((cambio.antes["valor"], cambio.despues["valor"]), (1243, 1200))
        self.assertEqual(cambio.despues["componentes"]["OLVA"], 0)

    def test_proyecciones_r13_y_excepcion_solo_de_fecha_hora_e_indicador_editados(self):
        horas = ("08:00", "09:00", "10:30", "11:30", "12:30", "13:30", "15:30", "17:30", "18:00", "20:00")
        alta = self.client.get(reverse("admin:honda_operacion_perfillocal_add"))
        datos = {"periodo": "2026-12", "picking_2w": 800, "picking_4w": 400, "picking_olva": 43,
                 "packing_2w": 200, "packing_4w": 0, "packing_olva": 1}
        for n, hora in enumerate(horas):
            for indicador, valor in (("picking", n), ("packing", n + 100)):
                campo = f"{indicador}_{hora.replace(':', '')}"
                self.assertContains(alta, f'name="{campo}"')
                datos[campo] = valor
        mes = self.guardar_parametros(datos)
        dia = self.guardar_parametros({
            "periodo": "2026-12", "fecha": DIA22, "picking_1030": 55,
            "picking_2w": 559, "picking_4w": 137, "picking_olva": 168,
            "packing_2w": 559, "packing_4w": 137, "packing_olva": 168,
        })
        self.assertEqual(dia.proyecciones, {"10:30": {"picking": 55}})
        self.assertEqual((dia.meta_picking, dia.meta_packing), (864, 864))
        self.assertEqual(CambioLocal.objects.filter(perfil=dia).count(), 3)
        metas, proyecciones = parametros_del_dia(DIA22)
        self.assertEqual(metas["picking"]["origen"], "excepción")
        self.assertEqual(tuple(proyecciones), horas)
        for n, hora in enumerate(horas):
            self.assertEqual(proyecciones[hora]["packing"], {"valor": n + 100, "origen": "mensual"})
            esperado = (55, "excepción") if hora == "10:30" else (n, "mensual")
            self.assertEqual(proyecciones[hora]["picking"], {"valor": esperado[0], "origen": esperado[1]})
        self.guardar_parametros({"picking_1030": 31, "packing_1030": 32, "picking_2000": 33}, mes)
        metas21, horas21 = parametros_del_dia(DIA21)
        self.assertEqual([m["valor"] for m in metas21.values()], [1243, 201])
        self.assertEqual(horas21["10:30"]["picking"]["valor"], 31)
        self.assertIsNone(parametros_del_dia(date(2027, 1, 1))[1]["08:00"]["picking"]["valor"])
        self.cargar(22)
        respuesta = self.client.get(reverse("local"))
        self.assertContains(respuesta, "Meta diaria (excepción)", count=2)
        self.assertContains(respuesta, "55 (excepción)")
        self.assertContains(respuesta, "32 (mensual)")
        self.assertContains(respuesta, "33 (mensual)")
        self.assertContains(respuesta, ">0 (mensual)<")
        self.assertNotContains(respuesta, "sin proyección")

    def test_historial_de_correcciones_sucesivas_y_retorno_al_mes(self):
        mes = self.guardar_parametros({"periodo": "2026-12", "packing_0900": 45})
        dia = self.guardar_parametros({"periodo": "2026-12", "fecha": DIA22, "packing_0900": 50})
        editar = reverse("admin:honda_operacion_perfillocal_change", args=[dia.pk])
        formulario = self.client.get(editar).context["adminform"].form
        self.assertEqual(formulario["packing_0900"].value(), 50)
        self.assertIsNone(formulario["picking_0900"].value())
        otro = get_user_model().objects.create_user("otro-editor", is_staff=True)
        self.client.force_login(otro)
        self.guardar_parametros({"packing_0900": 61, "fecha": DIA21, "periodo": "2025-12"}, dia)
        self.guardar_parametros({"packing_0900": 61}, dia)
        self.guardar_parametros({"picking_1800": 88}, dia)
        self.assertEqual(dia.fecha, DIA22)
        self.assertEqual(dia.periodo, "2026-12")
        self.assertEqual(dia.proyecciones["09:00"], {"packing": 61})
        self.guardar_parametros({"packing_0900": 70}, mes)
        self.guardar_parametros({"packing_0900": ""}, dia)
        self.assertEqual(dia.proyecciones, {"18:00": {"picking": 88}})
        cambios = CambioLocal.objects.filter(perfil=dia, hora="09:00").order_by("pk")
        self.assertEqual([(c.antes["valor"], c.despues["valor"], c.autor) for c in cambios],
                         [(45, 50, self.staff), (50, 61, otro), (61, 70, otro)])
        self.assertTrue(all(c.momento and c.indicador == "packing" for c in cambios))
        self.assertEqual(cambios[0].antes["origen"], "mensual")
        self.assertEqual(cambios[2].despues["origen"], "mensual")
        self.assertEqual(parametros_del_dia(DIA22)[1]["09:00"]["packing"], cambios[2].despues)
        lista = self.client.get(reverse("admin:honda_operacion_cambiolocal_changelist"))
        for texto in ("45 (mensual)", "50 (excepción)", "61 (excepción)", "70 (mensual)",
                      "09:00", "Excepción 2026-12-22", "Perfil mensual 2026-12", "otro-editor", self.staff.username):
            self.assertContains(lista, texto)
        detalle = reverse("admin:honda_operacion_cambiolocal_change", args=[cambios[1].pk])
        self.assertContains(self.client.get(detalle), "50 (excepción)")
        self.assertEqual(self.client.post(detalle, {"antes": "{}"}).status_code, 403)
        self.assertEqual(self.client.get(reverse("admin:honda_operacion_cambiolocal_add")).status_code, 403)
        for modelo, registro in (("cambiolocal", cambios[0]), ("perfillocal", dia)):
            borrar = reverse(f"admin:honda_operacion_{modelo}_delete", args=[registro.pk])
            self.assertEqual(self.client.post(borrar, {"post": "yes"}).status_code, 403)

    def test_validacion_de_perfiles_y_acceso_solo_staff(self):
        alta = reverse("admin:honda_operacion_perfillocal_add")
        historial = reverse("admin:honda_operacion_cambiolocal_changelist")
        self.assertContains(self.client.get(reverse("admin:index")), historial)
        for datos in ({"picking_2w": 5}, {"packing_0900": -1}, {"picking_0900": "3.4"},
                      {"fecha": "2026-11-30", "packing_0800": 10}, {"picking_0700": 5}):
            respuesta = self.client.post(alta, {"periodo": "2026-12", **datos})
            self.assertTrue(respuesta.context["adminform"].form.errors)
        self.assertFalse(PerfilLocal.objects.exists())
        self.assertFalse(CambioLocal.objects.exists())
        for fecha in ({}, {"fecha": DIA21}):
            datos = {"periodo": "2026-12", "picking_0800": 0, **fecha}
            perfil = self.guardar_parametros(datos)
            self.assertTrue(self.client.post(alta, datos).context["adminform"].form.errors)
        self.client.force_login(self.lector)
        for url in (alta, historial, reverse("admin:honda_operacion_perfillocal_change", args=[perfil.pk])):
            for respuesta in (self.client.get(url), self.client.post(url, {"picking_0800": 99})):
                self.assertRedirects(respuesta, reverse("admin:login") + "?next=" + url)
        self.assertEqual(CambioLocal.objects.count(), 2)

    def test_sin_avance_para_meta_cero_y_excepcion_sin_perfil_mensual(self):
        self.cargar(3)
        self.guardar_parametros({"periodo": "2026-12", "fecha": DIA03, "packing_0800": 0,
                                 "picking_2w": 0, "picking_4w": 0, "picking_olva": 0})
        respuesta = self.client.get(reverse("local"))
        self.assertContains(respuesta, "0 (excepción)")
        self.assertContains(respuesta, "sin proyección", count=19)
        self.assertContains(respuesta, "sin meta")
        self.assertTrue(all(i["avance"] is None for i in respuesta.context["indicadores"]))
        self.assertIsNone(parametros_del_dia(DIA02)[0]["picking"]["valor"])

    def test_local_corte_real_y_cambio_de_plan_en_admin(self):
        self.cargar(3)
        crudos = self.estado_crudos()
        url = reverse("local")
        alta = reverse("admin:honda_operacion_parametrolocal_add")
        ParametroLocal.objects.create(periodo="2026-11", plan_picking=1, plan_packing=1)
        self.assertRedirects(self.client.post(alta, {
            "periodo": "2026-12", "plan_picking": 858, "plan_packing": 760,
        }), reverse("admin:honda_operacion_parametrolocal_changelist"))
        parametro = ParametroLocal.objects.get(periodo="2026-12")
        respuesta = self.client.get(url)
        self.assertEqual(respuesta.context["corte"], DIA03)
        self.assertEqual(respuesta.context["periodo"], "2026-12")
        indicadores = respuesta.context["indicadores"]
        self.assertEqual([(i["real"], i["plan"], i["avance_plan"]) for i in indicadores],
                         [(429, 858, Decimal("50")), (570, 760, Decimal("75"))])
        for cifra in (429, 570):
            self.assertContains(respuesta, f'<strong class="total">{cifra}</strong>', html=True)
        for cifra in (858, 760):
            self.assertContains(respuesta, f"<dd>{cifra}</dd>", html=True)
        self.assertRegex(respuesta.content.decode(), r"50[.,]00%")
        self.assertRegex(respuesta.content.decode(), r"75[.,]00%")
        self.assertEqual(indicadores[0]["personas"]["SONCCO RODRIGUEZ ROSA ISABEL"], 135)
        self.assertEqual(indicadores[1]["personas"]["NEGRETTE ACOSTA ANTONY DEIVI"], 242)
        self.assertNotIn("Sin asignar", indicadores[1]["personas"])
        self.assertContains(respuesta, '<tr><th scope="row" class="texto">SONCCO RODRIGUEZ ROSA ISABEL</th><td>135</td></tr>', html=True)
        self.assertContains(respuesta, '<tr><th scope="row" class="texto">NEGRETTE ACOSTA ANTONY DEIVI</th><td>242</td></tr>', html=True)
        self.assertNotContains(respuesta, '<th scope="row" class="texto">Sin asignar</th>', html=True)
        for texto in ("OT (Transporte)", "Transportista"):
            self.assertNotContains(respuesta, texto)
        self.assertContains(respuesta, "Líneas pendientes de packing")
        self.assertContains(respuesta, "PACKING NUEVO-3.XLSX")
        self.assertContains(respuesta, "PANA AUTOS SURQUILLO")
        self.assertEqual(len(archivo_vigente(DIA03, PACKING).filas), 47)
        self.assertEqual(self.estado_crudos(), crudos)

        cambio = reverse("admin:honda_operacion_parametrolocal_change", args=[parametro.pk])
        self.assertRedirects(self.client.post(cambio, {
            "periodo": "2026-12", "plan_picking": 429, "plan_packing": 1140,
        }), reverse("admin:honda_operacion_parametrolocal_changelist"))
        actual = self.client.get(url)
        self.assertEqual([(i["real"], i["plan"], i["avance_plan"]) for i in actual.context["indicadores"]],
                         [(429, 429, Decimal("100")), (570, 1140, Decimal("50"))])
        self.assertRegex(actual.content.decode(), r"100[.,]00%")
        self.assertRegex(actual.content.decode(), r"50[.,]00%")
        self.assertEqual(actual.context["resultado"], respuesta.context["resultado"])
        self.assertEqual(self.estado_crudos(), crudos)

    def test_local_sin_plan_y_planes_independientes(self):
        corte = date(2026, 11, 30)
        self.cargar(3, corte=corte)
        ParametroLocal.objects.create(periodo="2026-12", plan_picking=1, plan_packing=1)
        url = reverse("local")
        respuesta = self.client.get(url)
        self.assertEqual(respuesta.context["periodo"], "2026-11")
        self.assertContains(respuesta, "sin plan", count=4)
        parametro = ParametroLocal.objects.create(periodo="2026-11", plan_picking=0)
        respuesta = self.client.get(url)
        self.assertContains(respuesta, "sin plan", count=4)
        self.assertContains(respuesta, '<strong class="total">429</strong>', html=True)
        self.assertContains(respuesta, '<strong class="total">570</strong>', html=True)
        parametro.plan_packing = 760
        parametro.save()
        respuesta = self.client.get(url)
        self.assertContains(respuesta, "sin plan", count=2)
        self.assertRegex(respuesta.content.decode(), r"75[.,]00%")

    def test_local_base_pendiente(self):
        self.cargar(3, omitir=(BASE,))
        respuesta = self.client.get(reverse("local"))
        self.assertContains(respuesta, "Base pendiente")
        self.assertContains(respuesta, '<strong class="total">429</strong>', html=True)
        self.assertContains(respuesta, '<strong class="total">570</strong>', html=True)
        self.assertContains(respuesta, '<tr><th scope="row" class="texto">Sin asignar</th><td>429</td></tr>', html=True)
        self.assertContains(respuesta, '<tr><th scope="row" class="texto">Sin asignar</th><td>570</td></tr>', html=True)

    def test_local_sin_corte_y_corte_incompleto(self):
        url = reverse("local")
        respuesta = self.client.get(url)
        self.assertContains(respuesta, "sin corte cargado")
        self.comprobar_local_sin_totales(respuesta)
        self.cargar(3, omitir=("3005", PENDIENTES, BASE))
        respuesta = self.client.get(url)
        self.assertContains(respuesta, "carga incompleta")
        self.assertContains(respuesta, "3005, PENDIENTES")
        self.assertContains(respuesta, "Base pendiente")
        self.comprobar_local_sin_totales(respuesta)

    def test_local_ultimo_corte_solo_crudos_no_sap(self):
        self.cargar(2)
        self.cargar(3, omitir=("3001", "3005", BASE))
        self.assertFalse(CierreProductividad.objects.filter(fecha_operativa=DIA03).exists())
        respuesta = self.client.get(reverse("local"), {"corte": DIA02.isoformat()})
        self.assertEqual(respuesta.context["corte"], DIA03)
        self.assertContains(respuesta, "03/12/2026")
        self.assertContains(respuesta, "3001, 3005")
        self.comprobar_local_sin_totales(respuesta)

    def test_local_ultimo_corte_heredado_sin_carga_tablero(self):
        call_command("guardar_cierre", "--data-dir", str(DATA), "--fecha", DIA03.isoformat(),
                     "--seguimiento", "Seguimiento 03-12-2026.xlsx",
                     "--reporte-3001", "3001-3.xlsx", "--reporte-3005", "3005-3.XLSX",
                     stdout=StringIO())
        url = reverse("local")
        self.assertFalse(CargaTablero.objects.exists())
        respuesta = self.client.get(url)
        self.assertEqual(respuesta.context["corte"], DIA03)
        self.assertContains(respuesta, "carga incompleta")
        self.assertContains(respuesta, "PACKING NUEVO, PENDIENTES, RESUMEN EXPORTACION")
        self.comprobar_local_sin_totales(respuesta)
        self.cargar(2)
        respuesta = self.client.get(url)
        self.assertEqual(respuesta.context["corte"], DIA03)
        self.comprobar_local_sin_totales(respuesta)

    def test_local_permisos_y_solo_lectura(self):
        url = reverse("local")
        self.cargar(3)
        self.client.logout()
        self.assertRedirects(self.client.get(url), reverse("ingresar") + "?next=" + url)
        otro = get_user_model().objects.create_user("sin-permiso")
        self.client.force_login(otro)
        self.assertEqual(self.client.get(url).status_code, 403)
        for usuario in (self.lector, self.staff):
            self.client.force_login(usuario)
            respuesta = self.client.get(url)
            self.assertContains(respuesta, "Real observado")
            self.assertContains(respuesta, "Proyección manual", count=2)
            self.assertContains(respuesta, "por colaborador", count=2)
            self.assertIn("no-store", respuesta.headers["Cache-Control"])
            self.assertNotContains(respuesta, "<form")
            self.assertNotContains(respuesta, "<select")
            self.assertNotContains(respuesta, "/admin/")
            self.assertNotContains(respuesta, self.url)
            self.assertEqual(self.client.post(url, {"plan_picking": 1}).status_code, 405)
            self.assertEqual(self.client.head(url).status_code, 200)
        self.assertFalse(ParametroLocal.objects.exists())

    def test_admin_parametro_local_acceso_validacion_y_sin_grupos(self):
        grupos = list(Group.objects.order_by("pk").values())
        lista = reverse("admin:honda_operacion_parametrolocal_changelist")
        alta = reverse("admin:honda_operacion_parametrolocal_add")
        self.assertFalse(self.staff.has_perm("honda_operacion.add_parametrolocal"))
        self.assertContains(self.client.get(reverse("admin:index")), lista)
        self.assertContains(self.client.get(alta), 'name="plan_picking"')
        for datos, campo in (
            ({"periodo": "2026-13", "plan_picking": 0}, "periodo"),
            ({"periodo": "2026-1", "plan_picking": 0}, "periodo"),
            ({"periodo": "2026-12", "plan_picking": -1}, "plan_picking"),
        ):
            respuesta = self.client.post(alta, datos)
            self.assertTrue(respuesta.context["adminform"].form.errors[campo])
        self.assertFalse(ParametroLocal.objects.exists())
        self.assertRedirects(self.client.post(alta, {
            "periodo": "2026-12", "plan_picking": "0", "plan_packing": "",
        }), lista)
        parametro = ParametroLocal.objects.get()
        self.assertEqual((parametro.plan_picking, parametro.plan_packing), (0, None))
        self.assertContains(self.client.get(lista), "2026-12")
        cambio = reverse("admin:honda_operacion_parametrolocal_change", args=[parametro.pk])
        self.assertContains(self.client.get(cambio), 'name="plan_packing"')
        respuesta = self.client.post(alta, {"periodo": "2026-12"})
        self.assertTrue(respuesta.context["adminform"].form.errors["periodo"])
        self.client.force_login(self.lector)
        for url_admin in (lista, alta, cambio):
            destino = reverse("admin:login") + "?next=" + url_admin
            self.assertRedirects(self.client.get(url_admin), destino)
            self.assertRedirects(self.client.post(url_admin, {
                "periodo": "2026-12", "plan_picking": 1, "plan_packing": 1,
            }), destino)
        parametro.refresh_from_db()
        self.assertEqual((parametro.plan_picking, parametro.plan_packing), (0, None))
        self.assertEqual(ParametroLocal.objects.count(), 1)
        self.assertEqual(list(Group.objects.order_by("pk").values()), grupos)

    def comprobar_resumen_recepcion(self, respuesta, *, plan=11531, creacion=383):
        self.assertContains(respuesta, "Corte 03/12/2026")
        for nombre, valor in (
            ("Plan del mes", plan), ("Avanzado", 2464), ("Pendiente", 9067),
            ("Creación", creacion), ("Reposición", 627), ("Pendiente de reposición", 402),
        ):
            self.assertContains(respuesta, f"<span>{nombre}<strong>{valor}</strong></span>", html=True)
        self.assertContains(respuesta, '<th scope="row"', count=76)

    def filas_recepcion(self, respuesta):
        html = respuesta.content.decode()
        inicio = html.index("<table>")
        fin = html.index("</table>", inicio) + len("</table>")
        tabla = ET.fromstring(html[inicio:fin])
        self.assertEqual([celda.text for celda in tabla.findall("thead/tr/th")], [
            "Factura", "OC", "Fecha inicio", "Fecha fin", "LC", "LT", "LP", "Estatus",
            "Proveedor", "Tipo de transporte", "Observaciones", "Cant. Líneas", "Líneas Ingresadas",
            "Ctd.Ln. Pendientes", "Cant. Pedido", "Cant. Entregado", "Cant. por entregar",
        ])
        return [[celda.text or "" for celda in fila] for fila in tabla.findall("tbody/tr")]

    def test_recepcion_controles_y_planificacion_por_factura(self):
        self.cargar(2)
        self.cargar(3)
        ParametroFactura.objects.create(periodo="2026-12", factura="447-A-433", lc=14,
                                        tipo_transporte="Aéreo", observaciones="Verificado")
        ParametroFactura.objects.create(periodo="2026-12", factura="HDP260903-S", lc=211)
        ParametroFactura.objects.create(periodo="2026-12", factura="90301921908", lc=5)
        ParametroFactura.objects.create(periodo="2026-11", factura="20262100393", lc=213)
        respuesta = self.client.get(reverse("recepcion"))
        self.comprobar_resumen_recepcion(respuesta)
        self.assertNotContains(respuesta, "Base pendiente")
        self.assertNotContains(respuesta, "sin corte anterior")
        self.assertContains(respuesta, "Planificación por factura (76 filas)")
        filas = self.filas_recepcion(respuesta)
        origen = archivo_vigente(DIA03, EXPORTACION).filas
        self.assertEqual([fila[0] for fila in filas], [fila["celdas"]["C"] for fila in origen])
        self.assertEqual(filas[0], [
            "447-A-433", "4500587162", "03/12/2026", "03/12/2026", "14", "14", "0", "3",
            "HONDA MOTOR CO. LTD.", "Aéreo", "Verificado", "14", "14", "0", "16", "16", "0",
        ])
        self.assertEqual(filas[1][:8], [
            "HDP260903-S", "4500581690", "03/12/2026", "03/12/2026", "211", "210", "1", "2",
        ])
        self.assertEqual(filas[18], [
            "90301921908", "4500586532", "", "", "5", "0", "5", "1",
            "AMERICAN HONDA MOTOR CO INC.", "", "", "138", "0", "138", "10154", "0", "10154",
        ])
        self.assertEqual(filas[2], [
            "20262100393", "4500574480", "02/12/2026", "02/12/2026", "sin LC", "213", "—", "—",
            "Honda Cars India Limited", "", "", "213", "213", "0", "32707", "32707", "0",
        ])

    def test_recepcion_admin_actualiza_solo_tabla_y_lc_cero(self):
        self.cargar(2)
        self.cargar(3)
        crudos = self.estado_crudos()
        resultado = obtener_corte(DIA03)
        url = reverse("recepcion")
        lista = reverse("admin:honda_operacion_parametrofactura_changelist")
        alta = reverse("admin:honda_operacion_parametrofactura_add")
        datos = {"periodo": "2026-12", "factura": "90301921908", "lc": "",
                 "tipo_transporte": "Marítimo", "observaciones": "Por confirmar"}
        self.assertRedirects(self.client.post(alta, datos), lista)
        parametro = ParametroFactura.objects.get()
        self.assertIsNone(parametro.lc)
        antes = self.client.get(url)
        filas = self.filas_recepcion(antes)
        self.assertEqual(filas[18][4:8], ["sin LC", "0", "—", "—"])
        self.assertEqual(filas[18][9:11], ["Marítimo", "Por confirmar"])
        self.assertEqual(antes.context["resultado"], resultado)
        self.assertEqual(self.estado_crudos(), crudos)

        cambio = reverse("admin:honda_operacion_parametrofactura_change", args=[parametro.pk])
        self.assertRedirects(self.client.post(cambio, {
            **datos, "lc": 0, "tipo_transporte": "Aéreo", "observaciones": "Confirmado",
        }), lista)
        despues = self.client.get(url)
        self.comprobar_resumen_recepcion(despues)
        filas[18][4:8] = ["0", "0", "0", "3"]
        filas[18][9:11] = ["Aéreo", "Confirmado"]
        self.assertEqual(self.filas_recepcion(despues), filas)
        self.assertEqual(despues.context["resultado"], resultado)
        self.assertEqual(obtener_corte(DIA03), resultado)
        self.assertEqual(self.estado_crudos(), crudos)

    def test_recepcion_factura_exacta_y_filas_repetidas(self):
        factura = " 000447-A-433 "
        exportacion = archivo_editado(archivos_control(DATA, 3)[EXPORTACION], {
            "C2": factura, "D2": " 0004500587162 ", "C3": factura.strip(), "C4": factura,
        })
        self.cargar(3, cambios={"exportacion": exportacion})
        alta = reverse("admin:honda_operacion_parametrofactura_add")
        self.assertRedirects(self.client.post(alta, {
            "periodo": "2026-12", "factura": factura, "lc": 14,
        }), reverse("admin:honda_operacion_parametrofactura_changelist"))
        self.assertEqual(ParametroFactura.objects.get().factura, factura)
        filas = self.filas_recepcion(self.client.get(reverse("recepcion")))
        self.assertEqual(len(filas), 76)
        self.assertEqual(filas[0][:2], [factura, " 0004500587162 "])
        self.assertEqual(filas[0][4:8], ["14", "14", "0", "3"])
        self.assertEqual(filas[1][0], factura.strip())
        self.assertEqual(filas[1][4:8], ["sin LC", "210", "—", "—"])
        self.assertEqual(filas[2][0], factura)
        self.assertEqual(filas[2][4:8], ["14", "213", "-199", "2"])

    def test_recepcion_sin_corte_anterior_y_base_pendiente(self):
        self.cargar(3, omitir=(BASE,))
        respuesta = self.client.get(reverse("recepcion"))
        self.assertContains(respuesta, "Base pendiente")
        self.comprobar_resumen_recepcion(respuesta, creacion="sin corte anterior")
        self.cargar(2, omitir=(BASE,))
        respuesta = self.client.get(reverse("recepcion"))
        self.assertContains(respuesta, "Base pendiente")
        self.comprobar_resumen_recepcion(respuesta)

    def test_recepcion_sin_plan(self):
        self.cargar(2)
        exportacion = archivo_editado(archivos_control(DATA, 3)[EXPORTACION],
                                      {f"H{fila}": "0" for fila in range(2, 78)})
        self.cargar(3, cambios={"exportacion": exportacion})
        respuesta = self.client.get(reverse("recepcion"))
        self.comprobar_resumen_recepcion(respuesta, plan="sin plan")
        self.assertEqual(respuesta.context["resultado"]["plan_mes"], 0)

    def test_recepcion_sin_corte_y_ultimo_incompleto(self):
        url = reverse("recepcion")
        sin_corte = self.client.get(url)
        self.assertContains(sin_corte, "sin corte cargado")
        self.cargar(2)
        self.cargar(3, omitir=("3001", "3005", PENDIENTES))
        incompleto = self.client.get(url, {"corte": DIA02.isoformat()})
        self.assertContains(incompleto, "Corte 03/12/2026")
        self.assertContains(incompleto, "carga incompleta")
        self.assertContains(incompleto, "Faltantes: 3001, 3005, PENDIENTES")
        for respuesta in (sin_corte, incompleto):
            self.assertNotContains(respuesta, "<table")
            self.assertNotContains(respuesta, 'class="cifras"')
            self.assertNotContains(respuesta, "sin plan")
            self.assertNotContains(respuesta, "sin corte anterior")
            self.assertNotIn("plan_mes", respuesta.context["resultado"])

    def test_recepcion_acceso_y_solo_lectura(self):
        self.cargar(3)
        url = reverse("recepcion")
        self.client.logout()
        self.assertRedirects(self.client.get(url), reverse("ingresar") + "?next=" + url)
        self.client.force_login(get_user_model().objects.create_user("sin-permiso"))
        self.assertEqual(self.client.get(url).status_code, 403)
        for usuario in (self.lector, self.staff):
            self.client.force_login(usuario)
            respuesta = self.client.get(url)
            self.assertContains(respuesta, "Planificación por factura")
            self.assertIn("no-store", respuesta.headers["Cache-Control"])
            for contenido in ("<form", "<select", "/admin/", self.url):
                self.assertNotContains(respuesta, contenido)
            self.assertEqual(self.client.head(url).status_code, 200)
            self.assertEqual(self.client.post(url, {"lc": 14}).status_code, 405)
        self.assertFalse(ParametroFactura.objects.exists())
        self.staff.user_permissions.add(Permission.objects.get(codename="ver_ingesta"))
        inicio = self.client.get(reverse("inicio"))
        self.assertContains(inicio, f'href="{url}"')
        self.assertContains(inicio, f'href="{reverse("local")}"')

    def test_admin_parametro_factura_validacion_y_unicidad(self):
        alta = reverse("admin:honda_operacion_parametrofactura_add")
        lista = reverse("admin:honda_operacion_parametrofactura_changelist")
        datos = {"periodo": "2026-12", "factura": "447-A-433", "lc": 14}
        for campo, valor in (("periodo", "2026-13"), ("periodo", "2026-1"),
                             ("periodo", "0000-01"), ("lc", -1)):
            with self.subTest(campo=campo, valor=valor):
                respuesta = self.client.post(alta, {**datos, campo: valor})
                self.assertTrue(respuesta.context["adminform"].form.errors[campo])
        self.assertFalse(ParametroFactura.objects.exists())
        self.assertRedirects(self.client.post(alta, datos), lista)
        duplicada = self.client.post(alta, {**datos, "lc": 15})
        self.assertTrue(duplicada.context["adminform"].form.non_field_errors())
        self.assertEqual(ParametroFactura.objects.get().lc, 14)
        self.assertRedirects(self.client.post(alta, {**datos, "periodo": "2026-11"}), lista)
        self.assertEqual(ParametroFactura.objects.filter(factura="447-A-433").count(), 2)

    def test_admin_parametro_factura_acceso_sin_borrado_ni_cambios_de_grupos(self):
        grupos = list(Group.objects.order_by("pk").values())
        permisos = list(Group.permissions.through.objects.order_by("pk").values())
        alta = reverse("admin:honda_operacion_parametrofactura_add")
        lista = reverse("admin:honda_operacion_parametrofactura_changelist")
        self.assertFalse(self.staff.has_perm("honda_operacion.add_parametrofactura"))
        self.assertContains(self.client.get(reverse("admin:index")), lista)
        self.assertContains(self.client.get(alta), 'name="factura"')
        datos = {"periodo": "2026-12", "factura": "447-A-433", "lc": 14}
        self.assertRedirects(self.client.post(alta, datos), lista)
        self.assertContains(self.client.get(lista), "447-A-433")
        parametro = ParametroFactura.objects.get()
        cambio = reverse("admin:honda_operacion_parametrofactura_change", args=[parametro.pk])
        borrar = reverse("admin:honda_operacion_parametrofactura_delete", args=[parametro.pk])
        self.assertNotContains(self.client.get(cambio), borrar)
        self.assertEqual(self.client.post(borrar, {"post": "yes"}).status_code, 403)
        self.client.force_login(self.lector)
        for url in (lista, alta, cambio, borrar):
            destino = reverse("admin:login") + "?next=" + url
            self.assertRedirects(self.client.get(url), destino)
            self.assertRedirects(self.client.post(url, {**datos, "factura": "HDP260903-S"}), destino)
        self.assertEqual(list(ParametroFactura.objects.values("periodo", "factura", "lc")), [datos])
        self.assertEqual(list(Group.objects.order_by("pk").values()), grupos)
        self.assertEqual(list(Group.permissions.through.objects.order_by("pk").values()), permisos)


def xlsx_horario(tipo, *filas):
    """XLSX mínimo y determinista, sin datos operativos ni marcas de tiempo variables."""
    nombre = "Base" if tipo == BASE else "Sheet1"
    columnas_sap = dict(zip("ABCDEFG", (
        "Usuario", "Nombre", "Recepción", "Picking", "Packing", "Mantenimiento", "Total",
    )))
    hoja = ET.fromstring('<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                         '<sheetData/></worksheet>')
    for numero, fila in enumerate((ENCABEZADOS.get(tipo, columnas_sap), *filas), 1):
        for columna, valor in fila.items():
            poner_celda(hoja, f"{columna}{numero}", str(valor))
    salida = BytesIO()
    with ZipFile(salida, "w") as libro:
        libro.writestr(ZipInfo("xl/workbook.xml"), (
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            f'<sheets><sheet name="{nombre}" sheetId="1" r:id="rId1"/></sheets></workbook>'
        ))
        libro.writestr(ZipInfo("xl/_rels/workbook.xml.rels"), (
            '<Relationships><Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>'
        ))
        libro.writestr(ZipInfo("xl/worksheets/sheet1.xml"), ET.tostring(hoja))
    return SimpleUploadedFile(f"{tipo}.xlsx", salida.getvalue())


class ConjuntosHorariosTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = get_user_model().objects.create_user("operador", is_staff=True)
        cls.url = reverse("cargar_tablero")

    def setUp(self):
        self.client.force_login(self.staff)

    def datos(self, hora="08:00", picking=11, packing=7, corte=DIA21):
        def fila(codigo, p, e):
            return dict(zip("ABCDEFG", (codigo, "Usuario", 1, p, e, 0, 999)))

        return {
            "corte": corte.isoformat(), "hora": hora,
            "reporte_3001": xlsx_horario("3001", fila(" SPT00001 ", picking, packing),
                                         fila("SPT09567", 40, 30), fila("SP01", 20, 10)),
            "reporte_3005": xlsx_horario("3005", fila("SPT00005", 600, 500)),
            "packing": xlsx_horario(PACKING, {"A": " 0003 ", "C": 46359, "I": 50, "K": 90}),
            "pendientes": xlsx_horario(PENDIENTES, {"D": "E", "G": 2, "I": " 3001 "}),
            "exportacion": xlsx_horario(EXPORTACION, {
                "C": " 001 ", "H": 20, "I": 8, "J": 12, "O": 20, "P": 8, "Q": 12,
            }),
        }

    def aceptar(self, datos):
        respuesta = self.client.post(self.url, datos, follow=True)
        self.assertEqual(respuesta.redirect_chain, [(self.url, 302)], respuesta.content.decode())
        return respuesta.context["recibo"]

    def test_selector_fecha_hora_y_permisos(self):
        horas = ("08:00", "09:00", "10:30", "11:30", "12:30", "13:30", "15:30", "17:30", "18:00", "20:00")
        form = self.client.get(self.url).context["form"]
        self.assertEqual(list(form.fields["hora"].choices)[1:], [(h, h) for h in horas])
        for cambios in ({"hora": "10:00"}, {"hora": ""}, {"corte": ""}, {"diario": "1"}):
            with self.subTest(cambios=cambios):
                self.assertContains(self.client.post(self.url, {**self.datos(), **cambios}), "No se guardó")
        sin_hora = self.datos()
        del sin_hora["hora"]
        self.assertContains(self.client.post(self.url, sin_hora), "Selecciona la hora de extracción")
        lector = get_user_model().objects.create_user("lector")
        lector.user_permissions.add(Permission.objects.get(codename="ver_tablero"))
        self.client.force_login(lector)
        self.assertEqual(self.client.post(self.url, self.datos()).status_code, 403)
        self.assertFalse(CrudoHorario.objects.exists())
        self.assertFalse(CierreProductividad.objects.exists())

    def test_diez_horas_mismos_archivos_y_restricciones_de_vigencia(self):
        for hora in reales_por_hora(DIA21):
            self.assertFalse(self.aceptar(self.datos(hora))["repetida"])
        self.assertEqual(CrudoHorario.objects.count(), 5)
        self.assertEqual(ConjuntoHorario.objects.count(), 10)
        sin_intento = ConjuntoHorario.objects.get(hora="09:00")
        sin_intento.pk = None
        sin_intento.corte = DIA22
        sin_intento.save()
        self.assertIsNone(resultado_horario(DIA22, "09:00"))
        self.assertIsNone(reales_por_hora(DIA22)["09:00"])
        self.assertEqual(list(reales_por_hora(DIA21).values()), [{"picking": 11, "packing": 7}] * 10)
        self.aceptar(self.datos(picking=15))
        anterior = ConjuntoHorario.objects.get(activo=False)
        with self.assertRaises(IntegrityError), transaction.atomic():
            ConjuntoHorario.objects.filter(pk=anterior.pk).update(activo=True)
        with self.assertRaises(IntegrityError), transaction.atomic():
            ConjuntoHorario.objects.filter(pk=anterior.pk).update(hora="10:00")
        vigente = ConjuntoHorario.objects.get(hora="08:00", activo=True)
        with self.assertRaises(IntegrityError), transaction.atomic():
            ConjuntoHorario.objects.filter(pk=vigente.pk).update(packing=None)
        # Ni una referencia equivocada ni la versión anterior deben aportar el real.
        ConjuntoHorario.objects.filter(pk=vigente.pk).update(packing=vigente.pendientes)
        self.assertIsNone(reales_por_hora(DIA21)["08:00"])

    def test_dos_horas_y_otro_dia_no_se_acumulan_ni_rellenan(self):
        self.aceptar(self.datos("10:30", 37, 25))
        recibo = self.aceptar(self.datos())
        self.assertEqual((recibo["hora"], recibo["picking"], recibo["packing"]), ("08:00", 11, 7))
        self.assertTrue(recibo["base_pendiente"])
        contexto = self.client.get(reverse("local")).context
        self.assertEqual(contexto["hora"], "10:30")
        self.assertEqual([i["real"] for i in contexto["indicadores"]], [37, 25])
        reales = contexto["reales_por_hora"]
        self.assertEqual(reales["08:00"], {"picking": 11, "packing": 7})
        self.assertEqual(reales["10:30"], {"picking": 37, "packing": 25})
        self.assertEqual(list(reales.values()).count(None), 8)
        self.assertIsNone(reales["09:00"])
        self.assertEqual(CrudoHorario.objects.count(), 6)
        self.aceptar(self.datos("08:00", 0, 0, DIA22))
        self.assertEqual(reales_por_hora(DIA22)["08:00"], {"picking": 0, "packing": 0})
        self.assertIsNone(reales_por_hora(DIA22)["10:30"])
        self.assertEqual(reales_por_hora(DIA21), reales)
        self.assertFalse(CierreProductividad.objects.exists())
        self.assertEqual(contexto_recepcion()["resultado"]["estado"], "sin corte cargado")

    def test_local_horas_aceptadas_excepcion_y_lectura_sin_edicion(self):
        self.aceptar(self.datos("10:30", 37, 25))
        self.aceptar(self.datos())
        self.aceptar(self.datos(picking=14))
        alta = reverse("admin:honda_operacion_perfillocal_add")
        for datos in (
            {"picking_2w": 50, "picking_4w": 40, "picking_olva": 10,
             "picking_0800": 13, "packing_0800": 6, "picking_0900": 23,
             "picking_1030": 36, "packing_1030": 28},
            {"fecha": DIA21, "picking_1030": 38},
        ):
            respuesta = self.client.post(alta, {"periodo": "2026-12", **datos})
            self.assertRedirects(respuesta, reverse("admin:honda_operacion_perfillocal_changelist"))
        lector = get_user_model().objects.create_user("consulta-local")
        lector.user_permissions.add(Permission.objects.get(codename="ver_tablero"))
        url = reverse("local")
        for usuario in (self.staff, lector):
            with self.subTest(usuario=usuario):
                self.client.force_login(usuario)
                respuesta = self.client.get(url)
                self.assertTemplateUsed(respuesta, "local.html")
                self.assertContains(respuesta, "Última extracción 10:30")
                self.assertContains(respuesta, "Base pendiente")
                self.assertContains(respuesta, '<td>sin carga</td>', count=16, html=True)
                self.assertContains(respuesta, """
                    <tr><th scope="row">08:00</th>
                      <td class="real">14</td><td>—</td><td>13 (mensual)</td><td>100</td>
                      <td class="real">7</td><td>—</td><td>6 (mensual)</td><td>sin meta</td>
                    </tr>
                """, html=True)
                self.assertContains(respuesta, """
                    <tr><th scope="row">09:00</th>
                      <td>sin carga</td><td>—</td><td>23 (mensual)</td><td>100</td>
                      <td>sin carga</td><td>—</td><td>sin proyección</td><td>sin meta</td>
                    </tr>
                """, html=True)
                self.assertContains(respuesta, """
                    <tr class="elegida"><th scope="row">10:30</th>
                      <td class="real">37</td><td>+23 desde las 08:00</td><td>38 (excepción)</td><td>100</td>
                      <td class="real">25</td><td>+18 desde las 08:00</td><td>28 (mensual)</td><td>sin meta</td>
                    </tr>
                """, html=True)
                for total in (37, 25):
                    self.assertContains(respuesta, f'<strong class="total">{total}</strong>', html=True)
                    self.assertContains(respuesta, f'<tr><th scope="row" class="texto">Sin asignar</th>'
                                        f'<td>{total}</td></tr>', html=True)
                for texto in ("sin hora confirmada", "<form", "/admin/", self.url):
                    self.assertNotContains(respuesta, texto)
                self.assertContains(respuesta, "Líneas pendientes de packing")
                self.assertContains(respuesta, "Sin datos")
                self.assertEqual(self.client.post(url, {"picking_1030": 1}).status_code, 405)
        self.assertRedirects(self.client.post(alta, {"picking_1030": 1}), reverse("admin:login") + "?next=" + alta)
        self.assertEqual(self.client.post(self.url, self.datos("09:00")).status_code, 403)
        self.assertEqual(PerfilLocal.objects.get(fecha=DIA21).proyecciones, {"10:30": {"picking": 38}})
        self.assertEqual(IntentoHorario.objects.count(), 3)
        self.assertEqual(CrudoHorario.objects.filter(tipo=PACKING).count(), 1)

    def test_local_cero_observado_y_proyectado_con_horas_sin_carga(self):
        self.aceptar(self.datos("08:00", 0, 0))
        PerfilLocal.objects.create(periodo="2026-12", proyecciones={"08:00": {"picking": 0}})
        respuesta = self.client.get(reverse("local"))
        self.assertContains(respuesta, """
            <tr class="elegida"><th scope="row">08:00</th>
              <td class="real">0</td><td>—</td><td>0 (mensual)</td><td>sin meta</td>
              <td class="real">0</td><td>—</td><td>sin proyección</td><td>sin meta</td>
            </tr>
        """, html=True)
        self.assertContains(respuesta, '<td>sin carga</td>', count=18, html=True)
        self.assertContains(respuesta, '<strong class="total">0</strong>', count=2, html=True)

    def test_falta_cualquiera_incluso_al_corregir_no_publica_parciales(self):
        self.aceptar(self.datos())
        for campo, tipo in CAMPOS_CRUDOS.items():
            with self.subTest(tipo=tipo):
                datos = self.datos("09:00", 24, 19)
                del datos[campo]
                respuesta = self.client.post(self.url, datos)
                self.assertContains(respuesta, f"carga incompleta. Faltantes: {tipo}")
                self.assertNotContains(respuesta, "Picking real 3001")
                self.assertIsNone(reales_por_hora(DIA21)["09:00"])
        datos = self.datos(picking=24)
        del datos["packing"], datos["exportacion"]
        self.assertContains(self.client.post(self.url, datos), "Faltantes: PACKING NUEVO, RESUMEN EXPORTACION")
        self.assertEqual(reales_por_hora(DIA21)["08:00"]["picking"], 11)
        self.assertEqual((CrudoHorario.objects.count(), IntentoHorario.objects.count()), (5, 1))

    def test_invalida_revierte_todo_y_no_desactiva_la_vigente(self):
        self.aceptar(self.datos())
        for hora in ("08:00", "09:00"):
            datos = self.datos(hora, 52, 31)
            datos["pendientes"] = xlsx_horario(PENDIENTES, {"G": "incorrecto"})
            self.assertContains(self.client.post(self.url, datos), "PENDIENTES.xlsx, Sheet1!G2")
        datos = self.datos("09:00")
        datos["reporte_3005"] = self.datos()["reporte_3001"]
        self.assertContains(self.client.post(self.url, datos), "reportes SAP son idénticos")
        self.assertEqual(reales_por_hora(DIA21)["08:00"]["picking"], 11)
        self.assertIsNone(reales_por_hora(DIA21)["09:00"])
        self.assertEqual((CrudoHorario.objects.count(), IntentoHorario.objects.count()), (5, 1))

    def test_versiones_repeticion_historica_y_correccion_de_un_solo_crudo(self):
        self.aceptar(self.datos())
        inicial = ConjuntoHorario.objects.get()
        self.aceptar(self.datos("10:30", 37, 25))
        otra = ConjuntoHorario.objects.get(hora="10:30")
        self.assertTrue(self.aceptar(self.datos())["repetida"])
        self.assertEqual(ConjuntoHorario.objects.count(), 2)
        self.assertFalse(self.aceptar(self.datos(picking=14))["repetida"])
        repetida = self.aceptar(self.datos())
        self.assertTrue(repetida["repetida"])
        self.assertEqual(repetida["picking"], 14)
        inicial.refresh_from_db()
        self.assertFalse(inicial.activo)
        self.assertEqual(filas_horarias(inicial.reporte_3001)[0]["picking"], 11)
        self.assertEqual(inicial.intentos.count(), 3)
        datos = self.datos(picking=14)
        datos["pendientes"] = xlsx_horario(PENDIENTES, {"G": 99})
        self.aceptar(datos)
        vigente = ConjuntoHorario.objects.get(hora="08:00", activo=True)
        self.assertEqual(filas_horarias(vigente.pendientes)[0]["celdas"]["G"], "99")
        self.assertEqual(ConjuntoHorario.objects.get(hora="10:30", activo=True), otra)
        self.assertEqual(reales_por_hora(DIA21)["10:30"], {"picking": 37, "packing": 25})
        self.assertEqual(reales_por_hora(DIA21)["08:00"], {"picking": 14, "packing": 7})
        self.assertEqual((ConjuntoHorario.objects.count(), IntentoHorario.objects.count()), (4, 6))
        self.assertEqual(CrudoHorario.objects.count(), 8)

    def test_archivos_huellas_nombres_usuario_momento_y_procedencia(self):
        datos = self.datos()
        originales = {campo: datos[campo].file.getvalue() for campo in CAMPOS_CRUDOS}
        self.aceptar(datos)
        intento = IntentoHorario.objects.get()
        self.assertEqual(intento.usuario, self.staff)
        self.assertIsNotNone(intento.registrada_en)
        for campo, tipo in CAMPOS_CRUDOS.items():
            archivo = getattr(intento.conjunto, campo)
            self.assertEqual((archivo.tipo, archivo.nombre), (tipo, f"{tipo}.xlsx"))
            self.assertEqual(archivo.contenido, originales[campo])
            self.assertEqual(archivo.sha256, sha256(originales[campo]).hexdigest())
            fila = filas_horarias(archivo)[0]
            self.assertEqual((fila["archivo"], fila["hoja"], fila["fila"]), (archivo.nombre, "Sheet1", 2))
            if tipo in ("3001", "3005"):
                self.assertEqual(fila["columnas"]["picking"], "D")
            else:
                self.assertIn("celdas", fila)
        mp = filas_horarias(intento.conjunto.reporte_3001)[0]
        self.assertEqual((mp["codigo_sap_original"], mp["total_sap"], mp["suma_componentes"]), (" SPT00001 ", 999, 19))
        otro = get_user_model().objects.create_user("otro", is_staff=True)
        self.client.force_login(otro)
        copia = self.datos()
        copia["reporte_3001"].name = "renombrado.xlsx"
        self.aceptar(copia)
        evento = intento.conjunto.intentos.get(repetida=True)
        self.assertEqual((evento.usuario, evento.nombres_recibidos["3001"]), (otro, "renombrado.xlsx"))
        self.assertEqual(CrudoHorario.objects.count(), 5)

    def test_cierre_diario_sin_hora_y_recepcion_aislados_incluso_con_base(self):
        for dia in (DIA02, DIA21):
            datos = self.datos(corte=dia)
            del datos["hora"]
            self.aceptar({**datos, "diario": "1"})
        diario = contexto_recepcion()
        self.assertEqual(diario["resultado"]["creacion"], 0)
        self.assertTrue(all(real is None for real in reales_por_hora(DIA21).values()))
        versiones = list(ReporteProductividad.objects.values())
        self.aceptar(self.datos("20:00", 50, 42))
        self.aceptar(self.datos("20:00", 53, 42))
        intermedio = self.datos("10:30", 30, 25, DIA03)
        intermedio["exportacion"] = xlsx_horario(EXPORTACION, {
            "C": " 002 ", "H": 20, "I": 14, "J": 6, "O": 20, "P": 14, "Q": 6,
        })
        self.aceptar(intermedio)
        self.assertEqual(contexto_recepcion(), diario)
        self.assertEqual(list(ReporteProductividad.objects.values()), versiones)
        self.assertEqual(obtener_corte(DIA21)["picking"], 11)
        self.assertEqual(reales_por_hora(DIA21)["20:00"]["picking"], 53)
        self.assertEqual(resultado_horario(DIA21, "20:00")["picking"], 53)
        self.assertIsNone(resultado_horario(DIA21, "18:00"))
        datos = self.datos(corte=DIA22)
        datos["base"] = xlsx_horario(BASE, {"A": "SPT00001", "C": "Persona"})
        self.aceptar(datos)
        self.assertEqual(contexto_recepcion(), diario)
        local = self.client.get(reverse("local")).context["resultado"]
        self.assertEqual(local["picking_por_persona"], {"Persona": 11})
        datos = self.datos(picking=88)
        datos["base"] = xlsx_horario(BASE, {"A": "SPT00001", "C": "Persona"})
        cantidad = CrudoHorario.objects.count()
        self.assertContains(self.client.post(self.url, datos), "Base ya registrada para otro corte")
        self.assertEqual(CrudoHorario.objects.count(), cantidad)
        self.assertIsNone(reales_por_hora(DIA21)["08:00"])


class AccesosT04Tests(TestCase):
    tableros = ("/local/", "/recepcion/")
    carga = "/tablero/cargar/"
    parametros = (
        (ParametroLocal, {"periodo": "2026-12", "plan_picking": 858, "plan_packing": 760},
         {"plan_picking": 429}),
        (ParametroFactura, {"periodo": "2026-12", "factura": "447-A-433", "lc": 14},
         {"lc": 15}),
    )

    @classmethod
    def setUpTestData(cls):
        cls.permiso = Permission.objects.get(
            content_type__app_label="honda_operacion", content_type__model="archivotablero",
            codename="ver_tablero",
        )
        cls.lector = get_user_model().objects.create_user("lector")
        cls.lector.user_permissions.add(cls.permiso)
        cls.staff = get_user_model().objects.create_user("staff", is_staff=True)

    def comprobar_inicio_sin_tablero(self, respuesta, estado):
        for texto in ('aria-label="Tablero"', *self.tableros, self.carga,
                      "Consultar el tablero", "Cargar archivos del tablero"):
            self.assertNotContains(respuesta, texto, status_code=estado)

    def comprobar_consulta(self, *, puede_cargar=False):
        inicio = self.client.get("/")
        self.assertContains(inicio, '<nav aria-label="Tablero">')
        self.assertContains(inicio, "Consultar el tablero")
        self.assertNotContains(inicio, "/admin/")
        for texto in (f'href="{self.carga}"', "Cargar archivos del tablero"):
            if puede_cargar:
                self.assertContains(inicio, texto)
            else:
                self.assertNotContains(inicio, texto)
        for url in self.tableros:
            with self.subTest(url=url):
                self.assertContains(inicio, f'href="{url}"')
                respuesta = self.client.get(url)
                for texto in ("<form", "<select", "/admin/", self.carga):
                    self.assertNotContains(respuesta, texto)
                self.assertEqual(self.client.post(url, {"lc": 1, "plan_picking": 1}).status_code, 405)
        return inicio

    def comprobar_carga_denegada(self):
        self.assertEqual(self.client.get(self.carga).status_code, 403)
        rutas = archivos_control(DATA, 3)
        datos = {"corte": DIA03.isoformat()}
        for campo in ("packing", "reporte_3001"):
            ruta = rutas[CAMPOS[campo]]
            datos[campo] = SimpleUploadedFile(ruta.name, ruta.read_bytes())
        self.assertEqual(self.client.post(self.carga, datos).status_code, 403)
        for modelo in (ArchivoTablero, CargaTablero, CierreProductividad, ReporteProductividad, CargaProductividad):
            self.assertFalse(modelo.objects.exists(), modelo.__name__)

    def comprobar_admin_denegado(self):
        for modelo, datos, cambios in self.parametros:
            nombre = f"admin:honda_operacion_{modelo._meta.model_name}"
            parametro = modelo.objects.create(**datos)
            originales = list(modelo.objects.values())
            for url, envio in (
                (reverse(nombre + "_add"), {**datos, "periodo": "2026-11"}),
                (reverse(nombre + "_change", args=[parametro.pk]), {**datos, **cambios}),
            ):
                with self.subTest(url=url):
                    destino = reverse("admin:login") + "?next=" + url
                    self.assertRedirects(self.client.get(url), destino)
                    self.assertRedirects(self.client.post(url, envio), destino)
                    self.assertEqual(list(modelo.objects.values()), originales)

    def test_sin_sesion_usa_el_login_correspondiente(self):
        for url in ("/", *self.tableros, self.carga):
            self.assertRedirects(self.client.get(url), "/ingresar/?next=" + url)
        self.comprobar_admin_denegado()

    def test_sin_permiso(self):
        self.client.force_login(get_user_model().objects.create_user("sin-permiso"))
        inicio = self.client.get("/")
        self.assertContains(inicio, "Acceso restringido", status_code=403)
        self.comprobar_inicio_sin_tablero(inicio, 403)
        for url in self.tableros:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)
                self.assertEqual(self.client.post(url).status_code, 403)
        self.comprobar_carga_denegada()
        self.comprobar_admin_denegado()

    def test_solo_ver_tablero(self):
        self.client.force_login(self.lector)
        inicio = self.comprobar_consulta()
        self.assertNotContains(inicio, "Resumen de datos cargados")
        self.comprobar_carga_denegada()
        self.comprobar_admin_denegado()

    def test_staff_sin_permisos_adicionales(self):
        self.assertFalse(self.staff.has_perm("honda_operacion.ver_tablero"))
        self.client.force_login(self.staff)
        inicio = self.comprobar_consulta(puede_cargar=True)
        self.assertNotContains(inicio, "Resumen de datos cargados")
        carga = self.client.get(self.carga)
        self.assertContains(carga, 'type="file"', count=6)
        for campo in CAMPOS:
            self.assertContains(carga, f'name="{campo}"')
        for modelo, datos, cambios in self.parametros:
            with self.subTest(modelo=modelo):
                nombre = f"admin:honda_operacion_{modelo._meta.model_name}"
                lista = reverse(nombre + "_changelist")
                alta = reverse(nombre + "_add")
                self.assertEqual(self.client.get(lista).status_code, 200)
                self.assertEqual(self.client.get(alta).status_code, 200)
                self.assertRedirects(self.client.post(alta, datos), lista)
                parametro = modelo.objects.get(**datos)
                cambio = reverse(nombre + "_change", args=[parametro.pk])
                self.assertEqual(self.client.get(cambio).status_code, 200)
                actualizados = {**datos, **cambios}
                self.assertRedirects(self.client.post(cambio, actualizados), lista)
                self.assertEqual(modelo.objects.get(**actualizados).pk, parametro.pk)

    def test_inactivos_no_acceden(self):
        for usuario in (self.lector, self.staff):
            self.client.force_login(usuario)
            usuario.is_active = False
            usuario.save(update_fields=["is_active"])
            for url in ("/", *self.tableros, self.carga):
                with self.subTest(usuario=usuario, url=url):
                    self.assertRedirects(self.client.get(url), "/ingresar/?next=" + url)

    def test_otro_permiso_no_habilita_tablero(self):
        usuario = get_user_model().objects.create_user("ingesta")
        usuario.user_permissions.add(Permission.objects.get(codename="ver_ingesta"))
        self.client.force_login(usuario)
        inicio = self.client.get("/")
        self.assertContains(inicio, f'href="{reverse("consultar_ingesta")}"')
        self.comprobar_inicio_sin_tablero(inicio, 200)

    def test_superusuario_sin_staff_solo_consulta_tablero(self):
        self.client.force_login(get_user_model().objects.create_user("super", is_superuser=True))
        self.comprobar_consulta()
        self.comprobar_carga_denegada()
        self.comprobar_admin_denegado()

    def test_crear_operador_incluye_consulta_del_tablero(self):
        call_command("crear_operador", stdout=StringIO())
        grupo = Group.objects.get(name=ROL)
        self.assertCountEqual(grupo.permissions.values_list("codename", flat=True), [
            "importar_cierre", "activar_reporte", "archivar_libro", "ver_ingesta",
            "ver_movimientos", "ver_tablero",
        ])
        operador = grupo.user_set.get(username=OPERADOR)
        self.assertFalse(operador.is_staff)
        self.client.force_login(operador)
        self.comprobar_consulta()

    def test_crear_operador_sin_permiso_no_crea_grupo_ni_cuenta(self):
        self.permiso.delete()
        with self.assertRaisesMessage(CommandError, "Falta el permiso del tablero. Ejecuta migrate"):
            call_command("crear_operador", stdout=StringIO())
        self.assertFalse(Group.objects.filter(name=ROL).exists())
        self.assertFalse(get_user_model().objects.filter(username=OPERADOR).exists())


class MigracionTableroTests(TransactionTestCase):
    def test_migracion_horaria_no_asigna_hora_ni_modifica_cierre_heredado(self):
        ejecutor = MigrationExecutor(connection)
        actual = ejecutor.loader.graph.leaf_nodes()
        anterior = [("honda_operacion", "0013_metas_local")]
        modelos = (CierreProductividad, ReporteProductividad, CargaProductividad, ArchivoTablero, CargaTablero)
        try:
            ejecutor.migrate(anterior)
            apps = ejecutor.loader.project_state(anterior).apps
            cierres, reportes, eventos, archivos, cargas = [
                apps.get_model("honda_operacion", modelo.__name__).objects for modelo in modelos
            ]
            usuario = apps.get_model("auth", "User").objects.create(username="operador")
            cierre = cierres.create(fecha_operativa=DIA21, origen_fecha_operativa="diario", resumen={})
            for centro in ("3001", "3005"):
                reporte = reportes.create(cierre=cierre, centro=centro, archivo=f"{centro}.xlsx", filas=[])
                eventos.create(cierre=cierre, reportes={centro: {"version": reporte.pk}})
            for tipo in (PACKING, PENDIENTES, EXPORTACION):
                archivo = archivos.create(tipo=tipo, nombre=f"{tipo}.xlsx", filas=[],
                                          sha256=sha256(tipo.encode()).hexdigest())
                cargas.create(archivo=archivo, corte=DIA21, usuario=usuario, repetida=False)
            originales = [list(tabla.order_by("pk").values())
                          for tabla in (cierres, reportes, eventos, archivos, cargas)]
        finally:
            MigrationExecutor(connection).migrate(actual)
        self.assertEqual([list(modelo.objects.order_by("pk").values()) for modelo in modelos], originales)
        self.assertEqual(contexto_recepcion()["corte"], DIA21)
        self.assertTrue(all(real is None for real in reales_por_hora(DIA21).values()))
        for modelo in (CrudoHorario, ConjuntoHorario, IntentoHorario):
            self.assertFalse(modelo.objects.exists())

    def test_metas_no_convierten_planes_anteriores_ni_modifican_recepcion(self):
        ejecutor = MigrationExecutor(connection)
        actual = ejecutor.loader.graph.leaf_nodes()
        anterior = [("honda_operacion", "0012_parametro_factura")]
        try:
            ejecutor.migrate(anterior)
            apps = ejecutor.loader.project_state(anterior).apps
            plan = apps.get_model("honda_operacion", "ParametroLocal")
            factura = apps.get_model("honda_operacion", "ParametroFactura")
            plan.objects.create(periodo="2026-12", plan_picking=1000, plan_packing=2000)
            factura.objects.create(periodo="2026-12", factura=" 001 ", lc=30)
            originales = (list(plan.objects.values()), list(factura.objects.values()))
        finally:
            MigrationExecutor(connection).migrate(actual)
        self.assertEqual(list(ParametroLocal.objects.values()), originales[0])
        self.assertEqual(list(ParametroFactura.objects.values()), originales[1])
        self.assertFalse(PerfilLocal.objects.exists())
        self.assertFalse(CambioLocal.objects.exists())
        self.assertIsNone(parametros_del_dia(DIA21)[0]["picking"]["valor"])

    def test_permiso_grupo_existente(self):
        anterior = [("honda_operacion", "0009_hojas_por_carga")]
        ejecutor = MigrationExecutor(connection)
        actual = ejecutor.loader.graph.leaf_nodes()
        try:
            ejecutor.migrate(anterior)
            grupo = Group.objects.create(name=ROL)
            otro = Group.objects.create(name="Otro grupo")
            grupo.permissions.add(Permission.objects.get(codename="ver_movimientos"))
            MigrationExecutor(connection).migrate(actual)
            self.assertEqual(set(grupo.permissions.values_list("codename", flat=True)), {"ver_movimientos", "ver_tablero"})
            self.assertFalse(otro.permissions.exists())
            MigrationExecutor(connection).migrate(anterior)
            self.assertEqual(list(grupo.permissions.values_list("codename", flat=True)), ["ver_movimientos"])
        finally:
            MigrationExecutor(connection).migrate(actual)


class PendientesPackingT15Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = get_user_model().objects.create_user("staff-t15", is_staff=True)
        cls.lector = get_user_model().objects.create_user("lector-t15")
        cls.lector.user_permissions.add(Permission.objects.get(codename="ver_tablero"))

    def setUp(self):
        self.url_local = reverse("local")
        self.url_carga = reverse("cargar_tablero")
        self.client.force_login(self.staff)

    def cargar(self, dia, *, omitir=(), corte=None, cambios=None):
        datos = datos_diarios(dia, omitir=omitir, corte=corte)
        datos.update(cambios or {})
        respuesta = self.client.post(self.url_carga, datos, follow=True)
        self.assertEqual(respuesta.redirect_chain, [(self.url_carga, 302)], respuesta.content.decode())
        return respuesta

    def snapshot_db(self):
        return {
            "archivos": list(ArchivoTablero.objects.order_by("pk").values()),
            "cargas": list(CargaTablero.objects.order_by("pk").values()),
            "cierres": list(CierreProductividad.objects.order_by("pk").values()),
            "reportes": list(ReporteProductividad.objects.order_by("pk").values()),
            "cargas_prod": list(CargaProductividad.objects.order_by("pk").values()),
            "conjuntos": list(ConjuntoHorario.objects.order_by("pk").values()),
            "intentos": list(IntentoHorario.objects.order_by("pk").values()),
        }

    def test_controles_reales_y_conciliacion_con_detalle(self):
        for dia, nombre, filas_esperadas, total_esperado in (
            (2, "PACKING NUEVO-2.XLSX", 57, 544),
            (3, "PACKING NUEVO-3.XLSX", 47, 867),
            (22, "PACKING NUEVO-22.XLSX", 45, 579),
        ):
            with self.subTest(dia=dia):
                self.cargar(dia)
                corte = date(2026, 12, dia)
                carga = CargaTablero.objects.filter(corte=corte, archivo__tipo=PACKING).order_by("pk").first()
                hora_lima = timezone.localtime(carga.registrada_en).strftime("%d/%m/%Y %H:%M:%S")
                antes = self.snapshot_db()
                respuesta = self.client.get(self.url_local)
                self.assertEqual(self.snapshot_db(), antes)
                self.assertEqual(respuesta.status_code, 200)
                pendientes = respuesta.context["pendientes_packing"]
                self.assertIsNotNone(pendientes)
                self.assertEqual(pendientes["archivo"], nombre)
                self.assertEqual(pendientes["filas"], filas_esperadas)
                self.assertEqual(pendientes["total"], total_esperado)
                self.assertEqual(len(pendientes["detalle"]), filas_esperadas)
                self.assertEqual(sum(f["LINEASPENDIENTES"] for f in pendientes["detalle"]), total_esperado)
                self.assertEqual(pendientes["registrada_en"], carga.registrada_en)
                self.assertContains(respuesta, "Líneas pendientes de packing")
                self.assertContains(
                    respuesta,
                    f'<strong class="total" data-pendientes-packing-total>{total_esperado}</strong>',
                    html=True,
                )
                self.assertContains(
                    respuesta,
                    f'<th scope="row" colspan="4" class="texto">Total</th>'
                    f'<td>{total_esperado}</td>'
                    f'<td colspan="4" class="texto">{filas_esperadas} filas</td>',
                    html=True,
                )
                self.assertContains(respuesta, nombre)
                self.assertContains(respuesta, hora_lima)
                self.assertContains(respuesta, "no a un reenvío ni a la extracción")
                primera = pendientes["detalle"][0]
                self.assertEqual(primera["hoja"], "Sheet1")
                self.assertContains(respuesta, f'<td class="texto">{primera["archivo"]}</td>', html=True)
                self.assertContains(respuesta, f'<td class="texto">{primera["hoja"]}</td>', html=True)
                self.assertContains(respuesta, f"<td>{primera['fila']}</td>", html=True)
                self.assertNotContains(respuesta, "<form")

    def test_nueva_version_actualiza_y_reenvios_no_cambian_total_ni_hora(self):
        self.cargar(3)
        t1 = datetime(2026, 12, 3, 14, 0, 0, tzinfo=dt_timezone.utc)
        carga_v1 = CargaTablero.objects.filter(corte=DIA03, archivo__tipo=PACKING).order_by("pk").first()
        CargaTablero.objects.filter(pk=carga_v1.pk).update(registrada_en=t1)
        hora_v1 = timezone.localtime(t1).strftime("%d/%m/%Y %H:%M:%S")

        respuesta = self.client.get(self.url_local)
        self.assertEqual(respuesta.context["pendientes_packing"]["total"], 867)
        self.assertContains(respuesta, hora_v1)

        # Reenviar la versión vigente no cambia el total ni la hora publicada.
        self.cargar(3)
        reenvio_v1 = CargaTablero.objects.filter(corte=DIA03, archivo__tipo=PACKING).order_by("-pk").first()
        t_reenvio_1 = datetime(2026, 12, 3, 15, 0, 0, tzinfo=dt_timezone.utc)
        CargaTablero.objects.filter(pk=reenvio_v1.pk).update(registrada_en=t_reenvio_1)
        respuesta = self.client.get(self.url_local)
        self.assertEqual(respuesta.context["pendientes_packing"]["total"], 867)
        self.assertEqual(respuesta.context["pendientes_packing"]["registrada_en"], t1)
        self.assertContains(respuesta, hora_v1)
        self.assertNotContains(respuesta, timezone.localtime(t_reenvio_1).strftime("%d/%m/%Y %H:%M:%S"))

        # Una nueva versión vigente actualiza total, origen y hora de carga.
        rutas = archivos_control(DATA, 3)
        v2 = archivo_editado(rutas[PACKING], {"I2": "0", "K2": "10"})
        self.cargar(3, cambios={"packing": v2})
        carga_v2 = CargaTablero.objects.filter(corte=DIA03, archivo__tipo=PACKING).order_by("-pk").first()
        t2 = datetime(2026, 12, 3, 16, 30, 0, tzinfo=dt_timezone.utc)
        CargaTablero.objects.filter(pk=carga_v2.pk).update(registrada_en=t2)
        hora_v2 = timezone.localtime(t2).strftime("%d/%m/%Y %H:%M:%S")
        esperado_v2 = sum(
            fila["LINEASPENDIENTES"] for fila in packing_vigente(archivo_vigente(DIA03, PACKING).filas)
        )
        respuesta_v2 = self.client.get(self.url_local)
        self.assertEqual(respuesta_v2.context["pendientes_packing"]["total"], esperado_v2)
        self.assertNotEqual(esperado_v2, 867)
        self.assertEqual(respuesta_v2.context["pendientes_packing"]["registrada_en"], t2)
        self.assertContains(respuesta_v2, hora_v2)
        self.assertNotContains(respuesta_v2, hora_v1)

        # Reenviar la versión histórica (v1) no reactiva v1 ni cambia la hora publicada.
        self.cargar(3)
        reenvio_hist = CargaTablero.objects.filter(corte=DIA03, archivo__tipo=PACKING).order_by("-pk").first()
        t_reenvio_2 = datetime(2026, 12, 3, 17, 45, 0, tzinfo=dt_timezone.utc)
        CargaTablero.objects.filter(pk=reenvio_hist.pk).update(registrada_en=t_reenvio_2)
        respuesta_final = self.client.get(self.url_local)
        self.assertEqual(respuesta_final.context["pendientes_packing"]["total"], esperado_v2)
        self.assertEqual(respuesta_final.context["pendientes_packing"]["registrada_en"], t2)
        self.assertContains(respuesta_final, hora_v2)
        self.assertNotContains(respuesta_final, hora_v1)
        self.assertNotContains(respuesta_final, timezone.localtime(t_reenvio_2).strftime("%d/%m/%Y %H:%M:%S"))

    def test_sin_datos_vs_cero_calculado_y_sin_mezcla_de_dias(self):
        # Sin corte cargado -> Sin datos.
        respuesta = self.client.get(self.url_local)
        self.assertIsNone(respuesta.context["pendientes_packing"])
        self.assertContains(
            respuesta,
            '<strong class="total" data-pendientes-packing-total>Sin datos</strong>',
            html=True,
        )

        # Corte 02 con PACKING NUEVO, seguido de corte 03 incompleto sin PACKING NUEVO -> Sin datos (no usa día 02).
        self.cargar(2)
        self.cargar(3, omitir=(PACKING,))
        respuesta = self.client.get(self.url_local)
        self.assertEqual(respuesta.context["corte"], DIA03)
        self.assertIsNone(respuesta.context["pendientes_packing"])
        self.assertContains(
            respuesta,
            '<strong class="total" data-pendientes-packing-total>Sin datos</strong>',
            html=True,
        )

        # Archivo válido con todas las filas filtradas (total 0) -> muestra 0, no Sin datos.
        rutas = archivos_control(DATA, 3)
        cero_xlsx = archivo_editado(rutas[PACKING], {f"C{i}": "" for i in range(2, 49)})
        self.cargar(3, cambios={"packing": cero_xlsx})
        respuesta = self.client.get(self.url_local)
        self.assertEqual(respuesta.context["pendientes_packing"]["total"], 0)
        self.assertEqual(respuesta.context["pendientes_packing"]["filas"], 0)
        self.assertContains(
            respuesta,
            '<strong class="total" data-pendientes-packing-total>0</strong>',
            html=True,
        )
        self.assertNotContains(respuesta, "Sin datos")

    def test_permisos_y_recepcion_conservados(self):
        self.cargar(2)
        self.cargar(3)
        self.client.force_login(self.lector)
        respuesta_local = self.client.get(self.url_local)
        self.assertEqual(respuesta_local.status_code, 200)
        self.assertEqual(respuesta_local.context["resultado"]["picking"], 429)
        self.assertEqual(respuesta_local.context["resultado"]["packing"], 570)
        self.assertEqual(respuesta_local.context["pendientes_packing"]["total"], 867)
        self.assertEqual(self.client.post(self.url_local).status_code, 405)

        respuesta_recepcion = self.client.get(reverse("recepcion"))
        self.assertEqual(respuesta_recepcion.status_code, 200)
        rec = respuesta_recepcion.context["resultado"]
        self.assertEqual(rec["plan_mes"], 11531)
        self.assertEqual(rec["avanzado"], 2464)
        self.assertEqual(rec["pendiente"], 9067)
        self.assertEqual(rec["creacion"], 383)
        self.assertEqual(rec["reposicion"], 627)
        self.assertEqual(rec["pendiente_reposicion"], 402)

        sin_permiso = get_user_model().objects.create_user("sin-permiso-t15")
        self.client.force_login(sin_permiso)
        self.assertEqual(self.client.get(self.url_local).status_code, 403)
        self.client.logout()
        self.assertRedirects(self.client.get(self.url_local), f"/ingresar/?next={self.url_local}")
