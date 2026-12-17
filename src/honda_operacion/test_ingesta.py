"""Archivo del libro, catálogo y contratos de hojas sin indicadores."""

from datetime import date, datetime
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile
import xml.etree.ElementTree as ET

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management import call_command, CommandError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connection, IntegrityError, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import Client, TestCase, TransactionTestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from .acceso import OPERADOR, ROL, permisos_productividad
from .ingesta import archivar_libro, registrar_hojas, MAX_ARCHIVO, MAX_DESCOMPRIMIDO
from .models import ArchivoOrigen, CargaOrigen, ContratoHoja, HojaOrigen, HojaVigente
from .movimientos import indice_columna, nombre_columna
from .productividad import leer_combinadas, leer_hoja


DATA = settings.BASE_DIR / "data"
LIBRO_02 = DATA / "Seguimiento 02-12-2026.xlsx"
LIBRO_03 = DATA / "Seguimiento 03-12-2026.xlsx"
CORTE = date(2026, 12, 2)


def modificar_libro(**cambios):
    salida = BytesIO()
    with ZipFile(LIBRO_02) as origen, ZipFile(salida, "w", ZIP_DEFLATED) as destino:
        for parte in origen.infolist():
            contenido = cambios.get(parte.filename, origen.read(parte))
            if contenido is not None:
                destino.writestr(parte, contenido)
    return salida.getvalue()


NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
RELACION = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def editar_hojas(cambios=None, renombrar=None, quitar=(), *, estilos=None):
    salida = BytesIO()
    with ZipFile(LIBRO_03) as origen, ZipFile(salida, "w", ZIP_DEFLATED) as destino:
        libro = ET.fromstring(origen.read("xl/workbook.xml"))
        relaciones = ET.fromstring(origen.read("xl/_rels/workbook.xml.rels"))
        rutas = {relacion.get("Id"): relacion.get("Target") for relacion in relaciones}
        partes = {}
        if estilos is not None:
            ruta_estilos = "xl/styles.xml"
            xml = ET.fromstring(origen.read(ruta_estilos))
            estilos(xml)
            partes[ruta_estilos] = ET.tostring(xml, encoding="utf-8")
        hojas = libro.find("m:sheets", NS)
        for hoja in list(hojas):
            nombre = hoja.get("name")
            if nombre in quitar:
                hojas.remove(hoja)
            if renombrar and nombre in renombrar:
                hoja.set("name", renombrar[nombre])
            if cambios and nombre in cambios:
                ruta = rutas[hoja.get(RELACION)]
                ruta = ruta.lstrip("/") if ruta.startswith("/") else "xl/" + ruta
                xml = ET.fromstring(origen.read(ruta))
                cambios[nombre](xml)
                partes[ruta] = ET.tostring(xml, encoding="utf-8")
        partes["xl/workbook.xml"] = ET.tostring(libro, encoding="utf-8")
        for parte in origen.infolist():
            destino.writestr(parte, partes.get(parte.filename, origen.read(parte)))
    return salida.getvalue()


def poner_celda(raiz, referencia, valor, tipo="inlineStr"):
    numero = "".join(letra for letra in referencia if letra.isdigit())
    datos = raiz.find("m:sheetData", NS)
    fila = datos.find(f"m:row[@r='{numero}']", NS)
    if fila is None:
        fila = ET.SubElement(datos, f"{{{NS['m']}}}row", r=numero)
    celda = fila.find(f"m:c[@r='{referencia}']", NS)
    if celda is None:
        celda = ET.SubElement(fila, f"{{{NS['m']}}}c")
    celda.clear()
    celda.attrib.update(r=referencia, t=tipo)
    if tipo == "inlineStr":
        texto = ET.SubElement(celda, f"{{{NS['m']}}}is")
        ET.SubElement(texto, f"{{{NS['m']}}}t").text = valor
    else:
        ET.SubElement(celda, f"{{{NS['m']}}}v").text = valor


class ArchivoLibroTests(TestCase):
    def guardar(self, ruta, fecha=CORTE):
        salida = StringIO()
        call_command("archivar_libro", str(ruta), "--fecha", fecha.isoformat(), stdout=salida)
        return salida.getvalue()

    def test_libros_reales_bytes_hashes_cortes_y_repeticion(self):
        self.assertIn("Nuevo", self.guardar(LIBRO_02))
        self.assertIn("Repetición", self.guardar(LIBRO_02))
        self.assertEqual(ArchivoOrigen.objects.count(), 1)
        self.assertEqual(CargaOrigen.objects.count(), 2)
        self.assertIn("Nuevo", self.guardar(LIBRO_03, date(2026, 12, 3)))
        self.assertEqual(ArchivoOrigen.objects.count(), 2)
        self.assertEqual(list(CargaOrigen.objects.order_by("pk").values_list(
            "repetida", "corte"
        )), [(False, CORTE), (True, CORTE), (False, date(2026, 12, 3))])
        for ruta, longitud, huella in (
            (LIBRO_02, 902398, "892b042d4051592391593705b48b3791f8b5224879152c7b2ec79ebfccd73bfd"),
            (LIBRO_03, 787905, "aeb255044e7b50507804ca96c500bd62c05ad39bd76fd1b163a9a617208d91e8"),
        ):
            with self.subTest(libro=ruta.name):
                archivo = ArchivoOrigen.objects.get(sha256=huella)
                self.assertEqual(archivo.nombre, ruta.name)
                self.assertEqual(bytes(archivo.contenido), ruta.read_bytes())
                self.assertEqual(len(archivo.contenido), longitud)
                self.assertEqual(sha256(bytes(archivo.contenido)).hexdigest(), huella)
                self.assertTrue(timezone.is_aware(archivo.recibido_en))
                for carga in archivo.cargas.all():
                    self.assertEqual(carga.nombre_recibido, ruta.name)
                    self.assertTrue(timezone.is_aware(carga.registrada_en))

    def test_mismos_bytes_otro_nombre_y_corte_no_duplican_origen(self):
        self.guardar(LIBRO_02)
        with TemporaryDirectory() as tmp:
            renombrado = Path(tmp) / "  copia sin fecha.XLSX"
            renombrado.write_bytes(LIBRO_02.read_bytes())
            self.guardar(renombrado, date(2026, 11, 30))
        self.assertEqual(ArchivoOrigen.objects.count(), 1)
        archivo = ArchivoOrigen.objects.get()
        carga = CargaOrigen.objects.first()
        self.assertEqual(archivo.nombre, LIBRO_02.name)
        self.assertEqual(carga.nombre_recibido, renombrado.name)
        self.assertEqual(carga.corte, date(2026, 11, 30))
        self.assertTrue(carga.repetida)

    def test_fecha_obligatoria_y_valida(self):
        with self.assertRaisesMessage(CommandError, "--fecha"):
            call_command("archivar_libro", str(LIBRO_02))
        with self.assertRaises(CommandError):
            call_command("archivar_libro", str(LIBRO_02), "--fecha", "2026-02-30")
        for fecha in (None, "2026-12-02", datetime(2026, 12, 2)):
            with self.subTest(fecha=fecha), self.assertRaisesMessage(ValueError, "explícita"):
                archivar_libro(LIBRO_02, fecha)
        self.assertFalse(ArchivoOrigen.objects.exists())
        self.assertFalse(CargaOrigen.objects.exists())

    def test_archivo_inexistente(self):
        with self.assertRaisesMessage(CommandError, "No se pudo archivar"):
            self.guardar(DATA / "no_existe.xlsx")
        self.assertFalse(ArchivoOrigen.objects.exists())
        self.assertFalse(CargaOrigen.objects.exists())

    def test_entrada_invalida_no_guarda_origen_ni_evento(self):
        zip_vacio = BytesIO()
        with ZipFile(zip_vacio, "w"):
            pass
        casos = [
            ("archivo.csv", b"SAP;Nombre"),
            ("vacio.xlsx", b""),
            ("roto.xlsx", b"no es un zip"),
            ("zip.xlsx", zip_vacio.getvalue()),
            ("sin_libro.xlsx", modificar_libro(**{"xl/workbook.xml": None})),
            ("xml_roto.xlsx", modificar_libro(**{"xl/workbook.xml": b"<workbook"})),
            ("otro_xml.xlsx", modificar_libro(**{"xl/workbook.xml": b"<otro/>"})),
            ("sin_tipos.xlsx", modificar_libro(**{"[Content_Types].xml": None})),
            ("sin_relaciones.xlsx", modificar_libro(**{"xl/_rels/workbook.xml.rels": None})),
            ("sin_raiz.xlsx", modificar_libro(**{"_rels/.rels": None})),
            ("sin_hoja.xlsx", modificar_libro(**{"xl/worksheets/sheet1.xml": None})),
        ]
        with TemporaryDirectory() as tmp:
            for nombre, contenido in casos:
                with self.subTest(nombre=nombre):
                    ruta = Path(tmp) / nombre
                    ruta.write_bytes(contenido)
                    with self.assertRaisesMessage(CommandError, "No se pudo archivar"):
                        self.guardar(ruta)
                    self.assertFalse(ArchivoOrigen.objects.exists())
                    self.assertFalse(CargaOrigen.objects.exists())

    def test_limite_comprimido(self):
        with TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "grande.xlsx"
            with ruta.open("wb") as archivo:
                archivo.truncate(MAX_ARCHIVO + 1)
            with self.assertRaisesMessage(CommandError, "20 MiB"):
                self.guardar(ruta)
        self.assertFalse(ArchivoOrigen.objects.exists())
        self.assertFalse(CargaOrigen.objects.exists())

    def test_zip_danado_no_agrega_un_evento_al_archivo_previo(self):
        self.guardar(LIBRO_02)
        contenido = bytearray(LIBRO_02.read_bytes())
        with ZipFile(BytesIO(contenido)) as libro:
            parte = libro.getinfo("xl/worksheets/sheet1.xml")
            inicio = parte.header_offset
            largo_nombre = int.from_bytes(contenido[inicio + 26:inicio + 28], "little")
            largo_extra = int.from_bytes(contenido[inicio + 28:inicio + 30], "little")
            contenido[inicio + 30 + largo_nombre + largo_extra] ^= 0xFF
        with TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "danado.xlsx"
            ruta.write_bytes(contenido)
            with self.assertRaisesMessage(CommandError, "No se pudo archivar"):
                self.guardar(ruta)
        self.assertEqual(ArchivoOrigen.objects.count(), 1)
        self.assertEqual(CargaOrigen.objects.count(), 1)
        self.assertEqual(bytes(ArchivoOrigen.objects.get().contenido), LIBRO_02.read_bytes())

    def test_limite_descomprimido(self):
        with TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "comprimido.xlsx"
            with ZipFile(ruta, "w", ZIP_DEFLATED) as libro:
                with libro.open("grande.xml", "w") as parte:
                    for _ in range(MAX_DESCOMPRIMIDO // 1024**2 + 1):
                        parte.write(b"0" * 1024**2)
            self.assertLess(ruta.stat().st_size, MAX_ARCHIVO)
            with self.assertRaisesMessage(CommandError, "100 MiB"):
                self.guardar(ruta)
        self.assertFalse(ArchivoOrigen.objects.exists())
        self.assertFalse(CargaOrigen.objects.exists())

    def test_fallo_al_registrar_evento_revierte_origen(self):
        with patch.object(CargaOrigen.objects, "create", side_effect=IntegrityError("fallo")):
            with self.assertRaises(IntegrityError):
                self.guardar(LIBRO_02)
        self.assertFalse(ArchivoOrigen.objects.exists())
        self.assertFalse(CargaOrigen.objects.exists())

    def test_hash_unico_en_la_base(self):
        self.guardar(LIBRO_02)
        archivo = ArchivoOrigen.objects.get()
        with self.assertRaises(IntegrityError), transaction.atomic():
            ArchivoOrigen.objects.create(
                nombre="copia.xlsx", sha256=archivo.sha256, contenido=archivo.contenido,
            )
        self.assertEqual(ArchivoOrigen.objects.count(), 1)


class CatalogoHojasTests(TestCase):
    def guardar(self, ruta=LIBRO_03, fecha=date(2026, 12, 3)):
        salida = StringIO()
        call_command("archivar_libro", str(ruta), "--fecha", fecha.isoformat(), stdout=salida)
        return salida.getvalue()

    def guardar_bytes(self, contenido, fecha=date(2026, 12, 3)):
        with TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "copia.xlsx"
            ruta.write_bytes(contenido)
            return self.guardar(ruta, fecha)

    def test_catalogo_real_del_03_12_y_contratos_minimos(self):
        self.guardar()
        self.assertEqual(ContratoHoja.objects.count(), 10)
        self.assertEqual(HojaOrigen.objects.count(), 10)
        self.assertEqual(HojaVigente.objects.count(), 10)
        esperados = {
            "Base": (49, 9, "A1:I49"),
            "ZLP_70": (43, 11, "A1:K43"),
            "LT22": (1774, 69, "A1:BQ1774"),
            "ZLP_99": (2, 20, "A1:T2"),
            "LRF1": (336, 10, "A1:J337"),
            "ZLP_75": (101, 30, "A1:AD101"),
            "ZLP_55": (263, 19, "A1:S263"),
            "Local": (64, 14, "A1:N69"),
            "Hub": (38, 20, "A1:T38"),
            "Recepcion": (164, 27, "A1:AA164"),
        }
        for hoja in HojaOrigen.objects.all():
            with self.subTest(hoja=hoja.nombre):
                self.assertEqual((hoja.filas, hoja.columnas, hoja.rango), esperados[hoja.nombre])
                self.assertEqual(hoja.fila_encabezado, 2 if hoja.nombre in {"ZLP_75", "ZLP_55"} else 1)
                self.assertEqual(hoja.estado, "habilitada" if hoja.nombre in {"Base", "ZLP_70", "LT22"} else "por_confirmar")
                self.assertIsNone(hoja.periodo)
                self.assertRegex(hoja.sha256, r"^[0-9a-f]{64}$")
                vigente = HojaVigente.objects.get(corte=date(2026, 12, 3), nombre=hoja.nombre)
                self.assertEqual(vigente.hoja_id, hoja.pk)
        self.assertEqual(sum(HojaOrigen.objects.values_list("filas", flat=True)), 2834)
        base = HojaOrigen.objects.get(nombre="Base")
        self.assertEqual({base.encabezados[columna] for columna in ("C", "H", "I")}, {"Personal"})
        self.assertEqual(ContratoHoja.objects.get(nombre="LT22").modulo, "MOVIMIENTOS")
        self.assertEqual(ContratoHoja.objects.get(nombre="LT22").tipo, "control")

    def test_desconocida_se_conserva_por_confirmar_sin_inventar_encabezado(self):
        salida = self.guardar_bytes(editar_hojas(renombrar={"ZLP_99": "Nueva"}))
        self.assertIn("Nueva: hoja desconocida", salida)
        self.assertIn("ZLP_99: hoja faltante", salida)
        self.assertEqual(HojaOrigen.objects.count(), 10)
        hoja = HojaOrigen.objects.get(nombre="Nueva")
        self.assertEqual(hoja.estado, "por_confirmar")
        self.assertIsNone(hoja.fila_encabezado)
        self.assertEqual(hoja.encabezados, {})
        self.assertEqual(hoja.rango, "A1:T2")
        self.assertIsNone(hoja.periodo)
        self.assertFalse(ContratoHoja.objects.filter(nombre="Nueva").exists())

    def test_encabezado_distinto_no_guarda_la_hoja_y_no_bloquea_otras(self):
        salida = self.guardar_bytes(editar_hojas({"Base": lambda xml: poner_celda(xml, "A1", "OTRO")}))
        self.assertIn("Base!A1: encabezado distinto", salida)
        self.assertIn("se esperaba 'Usuario'", salida)
        self.assertEqual(HojaOrigen.objects.count(), 9)
        self.assertFalse(HojaOrigen.objects.filter(nombre="Base").exists())
        self.assertFalse(HojaVigente.objects.filter(nombre="Base").exists())
        self.assertTrue(HojaOrigen.objects.filter(nombre="LT22", estado="habilitada").exists())
        self.assertEqual(ArchivoOrigen.objects.count(), 1)
        self.assertEqual(CargaOrigen.objects.count(), 1)

    def test_hoja_faltante_se_reporta_sin_bloquear_otras(self):
        salida = self.guardar_bytes(editar_hojas(quitar=("LT22",)))
        self.assertIn("LT22: hoja faltante", salida)
        self.assertEqual(HojaOrigen.objects.count(), 9)
        self.assertFalse(HojaOrigen.objects.filter(nombre="LT22").exists())
        self.assertTrue(HojaOrigen.objects.filter(nombre="Base").exists())

    def test_fila_dos_obligatoria_en_ambos_resumenes(self):
        def desplazar(xml):
            for fila in xml.findall("m:sheetData/m:row", NS):
                fila.set("r", str(int(fila.get("r")) + 1))
                for celda in fila.findall("m:c", NS):
                    referencia = celda.get("r")
                    columna = "".join(letra for letra in referencia if letra.isalpha())
                    numero = int("".join(letra for letra in referencia if letra.isdigit()))
                    celda.set("r", f"{columna}{numero + 1}")

        salida = self.guardar_bytes(editar_hojas({"ZLP_75": desplazar, "ZLP_55": desplazar}))
        self.assertIn("ZLP_75!A2: encabezado distinto", salida)
        self.assertIn("ZLP_55!A2: encabezado distinto", salida)
        self.assertEqual(HojaOrigen.objects.count(), 8)
        self.assertFalse(HojaOrigen.objects.filter(nombre__in=["ZLP_75", "ZLP_55"]).exists())

    def test_columnas_extra_y_encabezados_no_requeridos_se_conservan(self):
        def agregar(xml):
            poner_celda(xml, "ZZ1", "Detalle adicional")
            poner_celda(xml, "H1", "Encabezado no contratado")

        self.guardar_bytes(editar_hojas({"Base": agregar}))
        self.assertEqual(HojaOrigen.objects.count(), 10)
        hoja = HojaOrigen.objects.get(nombre="Base")
        self.assertEqual(hoja.columnas, 702)
        self.assertEqual(hoja.rango, "A1:ZZ49")
        self.assertEqual(hoja.encabezados["ZZ"], "Detalle adicional")
        self.assertEqual(hoja.encabezados["H"], "Encabezado no contratado")

    def test_columna_clave_sin_encabezado_se_reporta(self):
        contrato = ContratoHoja.objects.get(nombre="Base")
        contrato.columnas_clave = ["D"]
        contrato.save()
        salida = self.guardar()
        self.assertIn("Base!D1: falta el encabezado de la columna clave", salida)
        self.assertFalse(HojaOrigen.objects.filter(nombre="Base").exists())
        self.assertEqual(HojaOrigen.objects.count(), 9)

    def test_xml_de_una_hoja_ilegible_no_bloquea_otras(self):
        salida = self.guardar_bytes(modificar_libro(**{"xl/worksheets/sheet1.xml": b"<worksheet"}))
        self.assertIn("Base:", salida)
        self.assertIn("no se pudo leer la hoja Base", salida)
        self.assertFalse(HojaOrigen.objects.filter(nombre="Base").exists())
        self.assertEqual(HojaOrigen.objects.count(), 9)

    def test_error_de_celda_identifica_hoja_y_coordenada(self):
        salida = self.guardar_bytes(editar_hojas({"Base": lambda xml: poner_celda(xml, "A2", "999999999", "s")}))
        self.assertIn("Base!A2: texto inválido", salida)
        self.assertFalse(HojaOrigen.objects.filter(nombre="Base").exists())
        self.assertEqual(HojaOrigen.objects.count(), 9)

    def test_textos_seriales_errores_y_personal_se_conservan_en_la_huella(self):
        def cruda(xml):
            xml.find("m:sheetData", NS).clear()
            for celda, valor in (("A1", "Usuario"), ("B1", "AREA"), ("C1", "Personal"),
                                 ("A2", " 000123 "), ("E2", "SP"), ("F2", "SPT")):
                poner_celda(xml, celda, valor)
            poner_celda(xml, "B2", "45200", "n")
            poner_celda(xml, "C2", "#REF!", "e")
            poner_celda(xml, "D2", "", "n")
            formula = xml.find("m:sheetData/m:row/m:c[@r='D2']", NS)
            ET.SubElement(formula, f"{{{NS['m']}}}f").text = "SUM(A3:A4)"

        contenido = editar_hojas({"Base": cruda})
        self.guardar_bytes(contenido)
        hoja = HojaOrigen.objects.get(nombre="Base")
        self.assertEqual((hoja.filas, hoja.columnas, hoja.rango), (2, 6, "A1:F2"))
        self.assertEqual(hoja.sha256, "3a24d04a8ab2cf11070519ffefc5d628c08258cb9450a9dfb95b1284d1c2dc95")
        self.assertEqual(bytes(hoja.archivo.contenido), contenido)
        filas = leer_hoja("copia.xlsx", "Base", contenido=bytes(hoja.archivo.contenido))
        self.assertEqual(filas[2], {"A": " 000123 ", "B": "45200", "C": "#REF!", "D": "", "E": "SP", "F": "SPT"})

    def test_huella_canonica_independiente_del_orden_xml(self):
        def reordenar(xml):
            datos = xml.find("m:sheetData", NS)
            datos[:] = list(reversed(datos))
            for fila in datos:
                fila[:] = list(reversed(fila))

        self.guardar(fecha=date(2026, 12, 2))
        self.guardar_bytes(editar_hojas({"Base": reordenar}))
        hojas = list(HojaOrigen.objects.filter(nombre="Base").order_by("pk"))
        self.assertNotEqual(hojas[0].archivo.sha256, hojas[1].archivo.sha256)
        self.assertEqual(hojas[0].sha256, hojas[1].sha256)

    def test_repeticion_y_dos_cortes_no_duplican_las_hojas_de_origen(self):
        self.guardar()
        self.guardar()
        self.assertEqual(ArchivoOrigen.objects.count(), 1)
        self.assertEqual(CargaOrigen.objects.count(), 2)
        self.assertEqual(list(CargaOrigen.objects.values_list("repetida", flat=True)), [True, False])
        self.assertEqual(HojaOrigen.objects.count(), 10)
        self.assertEqual(HojaVigente.objects.count(), 10)
        self.guardar(fecha=date(2026, 12, 2))
        self.assertEqual(HojaOrigen.objects.count(), 10)
        self.assertEqual(HojaVigente.objects.count(), 20)

    def test_correccion_solo_versiona_la_hoja_cambiada_y_repetir_no_revierte(self):
        self.guardar()
        originales = dict(HojaVigente.objects.values_list("nombre", "hoja_id"))
        anterior = HojaOrigen.objects.get(pk=originales["Base"])
        contenido = editar_hojas({"Base": lambda xml: poner_celda(xml, "A2", "Persona corregida")})
        salida = self.guardar_bytes(contenido)
        otra = HojaOrigen.objects.exclude(pk__in=originales.values()).get()
        self.assertEqual(otra.nombre, "Base")
        self.assertNotEqual(otra.sha256, anterior.sha256)
        self.assertIn(f"Base: hoja corregida, SHA-256 anterior {anterior.sha256}, SHA-256 nueva {otra.sha256}", salida)
        self.assertEqual(salida.count("hoja corregida"), 1)
        vigentes = {**originales, "Base": otra.pk}
        self.assertEqual(dict(HojaVigente.objects.values_list("nombre", "hoja_id")), vigentes)
        self.assertCountEqual(CargaOrigen.objects.first().hojas.values_list("pk", flat=True), vigentes.values())

        self.assertNotIn("hoja corregida", self.guardar())
        self.assertCountEqual(CargaOrigen.objects.first().hojas.values_list("pk", flat=True), originales.values())
        self.assertNotIn("hoja corregida", self.guardar_bytes(contenido))
        self.assertEqual(dict(HojaVigente.objects.values_list("nombre", "hoja_id")), vigentes)
        self.assertEqual(ArchivoOrigen.objects.count(), 2)
        self.assertEqual(CargaOrigen.objects.count(), 4)
        self.assertEqual(HojaOrigen.objects.count(), 11)
        self.assertEqual(bytes(anterior.archivo.contenido), LIBRO_03.read_bytes())
        self.assertEqual(bytes(otra.archivo.contenido), contenido)
        with self.assertRaises(IntegrityError), transaction.atomic():
            HojaVigente.objects.create(corte=date(2026, 12, 3), nombre="alias", hoja=otra)
        with self.assertRaises(IntegrityError), transaction.atomic():
            HojaOrigen.objects.create(
                archivo=otra.archivo, nombre="Base", sha256=otra.sha256,
                filas=otra.filas, columnas=otra.columnas, estado=otra.estado,
            )

    def test_cli_corrige_hoja_valida_y_conserva_la_vigente_si_es_invalida(self):
        self.guardar()
        base = HojaVigente.objects.get(nombre="Base")
        lt22 = HojaVigente.objects.get(nombre="LT22")
        salida = self.guardar_bytes(editar_hojas({
            "Base": lambda xml: poner_celda(xml, "A1", "Otro encabezado"),
            "LT22": lambda xml: poner_celda(xml, "A2", "Corrección"),
        }))
        self.assertIn("Base!A1: encabezado distinto", salida)
        self.assertIn("LT22: hoja corregida", salida)
        self.assertEqual(HojaVigente.objects.get(nombre="Base").hoja_id, base.hoja_id)
        self.assertNotEqual(HojaVigente.objects.get(nombre="LT22").hoja_id, lt22.hoja_id)
        self.assertEqual(HojaOrigen.objects.filter(nombre="Base").count(), 1)

    def test_servicio_lee_bytes_archivados_y_no_la_ruta_original(self):
        with TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "efimero.xlsx"
            ruta.write_bytes(LIBRO_03.read_bytes())
            carga = archivar_libro(ruta, date(2026, 12, 3))
        resultado = registrar_hojas(carga)
        self.assertEqual(len(resultado["hojas"]), 10)
        self.assertEqual(resultado["incidencias"], [])
        self.assertEqual(HojaVigente.objects.count(), 10)

    def test_fallo_de_base_revierte_archivo_evento_y_hojas(self):
        with patch.object(HojaVigente.objects, "create", side_effect=IntegrityError("fallo")):
            with self.assertRaises(IntegrityError):
                self.guardar()
        self.assertFalse(ArchivoOrigen.objects.exists())
        self.assertFalse(CargaOrigen.objects.exists())
        self.assertFalse(HojaOrigen.objects.exists())
        self.assertFalse(HojaVigente.objects.exists())


class CargaWebLibroTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        usuarios = get_user_model().objects
        cls.operador = usuarios.create_user("operador-ingesta")
        cls.archivador = usuarios.create_user("solo-archivo")
        cls.lector = usuarios.create_user("solo-consulta")
        cls.otro = usuarios.create_user("sin-permisos")
        permisos = Permission.objects.filter(content_type__app_label="honda_operacion")
        archivar = permisos.get(codename="archivar_libro")
        ver = permisos.get(codename="ver_ingesta")
        cls.operador.user_permissions.add(archivar, ver)
        cls.archivador.user_permissions.add(archivar)
        cls.lector.user_permissions.add(ver)

    def setUp(self):
        self.url = reverse("cargar_ingesta")
        self.client.force_login(self.operador)

    def subir(self, contenido, fecha="2026-12-03", nombre="copia.xlsx"):
        return self.client.post(self.url, {
            "fecha": fecha, "archivo": SimpleUploadedFile(nombre, contenido),
        }, follow=True)

    def verificar_registros(self, archivos=0, cargas=0, hojas=0, vigencias=0):
        self.assertEqual(ArchivoOrigen.objects.count(), archivos)
        self.assertEqual(CargaOrigen.objects.count(), cargas)
        self.assertEqual(HojaOrigen.objects.count(), hojas)
        self.assertEqual(HojaVigente.objects.count(), vigencias)

    def test_enlace_formulario_y_403_sin_permiso_de_archivo(self):
        inicio = self.client.get(reverse("inicio"))
        self.assertContains(inicio, f'href="{self.url}"')
        self.assertNotContains(inicio, "Consultar cierres")
        formulario = self.client.get(self.url)
        self.assertContains(formulario, 'enctype="multipart/form-data"')
        self.assertContains(formulario, 'type="date"')
        self.assertContains(formulario, 'type="file"')
        for usuario in (self.otro, self.lector):
            with self.subTest(usuario=usuario.username):
                self.client.force_login(usuario)
                estado_inicio = 200 if usuario == self.lector else 403
                self.assertNotContains(self.client.get(reverse("inicio")), self.url, status_code=estado_inicio)
                self.assertEqual(self.client.get(self.url).status_code, 403)
                self.assertEqual(self.subir(LIBRO_03.read_bytes()).status_code, 403)
        self.client.logout()
        self.assertRedirects(self.client.get(self.url), f'{reverse("ingresar")}?next={self.url}')
        self.verificar_registros()

    def test_post_requiere_csrf(self):
        self.client = Client(enforce_csrf_checks=True)
        self.client.force_login(self.operador)
        self.assertEqual(self.subir(LIBRO_03.read_bytes()).status_code, 403)
        self.verificar_registros()

    @override_settings(FILE_UPLOAD_MAX_MEMORY_SIZE=1)
    def test_libro_real_del_03_12_muestra_diez_hojas_y_repeticion(self):
        contenido = LIBRO_03.read_bytes()
        primera = self.subir(contenido, nombre=LIBRO_03.name)
        self.assertRedirects(primera, self.url)
        self.assertContains(primera, "Vista previa del libro")
        self.assertContains(primera, "03/12/2026")
        self.assertContains(primera, "Sin incidencias.")
        self.assertContains(primera, '<th scope="row">', count=10)
        self.assertContains(primera, "<td>Habilitada</td>", count=3)
        self.assertContains(primera, "<td>Por confirmar</td>", count=7)
        for nombre in ("Base", "ZLP_70", "LT22", "ZLP_99", "LRF1", "ZLP_75", "ZLP_55", "Local", "Hub", "Recepcion"):
            self.assertContains(primera, f'<th scope="row">{nombre}</th>')
        self.assertContains(
            primera, '<tr><th scope="row">LT22</th><td>Habilitada</td><td>1774</td><td>69</td></tr>',
            html=True,
        )
        self.verificar_registros(archivos=1, cargas=1, hojas=10, vigencias=10)
        self.assertEqual(bytes(ArchivoOrigen.objects.get().contenido), contenido)

        self.client.get(self.url)
        self.verificar_registros(archivos=1, cargas=1, hojas=10, vigencias=10)
        repeticion = self.subir(contenido, nombre="renombrado.xlsx")
        self.assertContains(repeticion, "Repetición registrada.")
        self.assertContains(repeticion, "renombrado.xlsx")
        self.assertContains(repeticion, '<th scope="row">', count=10)
        self.verificar_registros(archivos=1, cargas=2, hojas=10, vigencias=10)
        self.assertTrue(CargaOrigen.objects.first().repetida)

    def test_recibo_de_correccion_muestra_las_diez_hojas_y_ambas_huellas(self):
        self.subir(LIBRO_03.read_bytes())
        anterior = HojaVigente.objects.get(nombre="Base").hoja
        respuesta = self.subir(editar_hojas({"Base": lambda xml: poner_celda(xml, "A2", "Corrección")}),
                               nombre="corregido.xlsx")
        nueva = HojaVigente.objects.get(nombre="Base").hoja
        self.assertContains(respuesta, "Hojas corregidas")
        self.assertContains(respuesta, f"SHA-256 anterior <code>{anterior.sha256}</code>")
        self.assertContains(respuesta, f"SHA-256 nueva <code>{nueva.sha256}</code>")
        self.assertContains(respuesta, f'href="{reverse("consultar_ingesta")}?corte=2026-12-03&amp;hoja=Base"')
        self.assertContains(respuesta, '<th scope="row">', count=10)
        self.verificar_registros(archivos=2, cargas=2, hojas=11, vigencias=10)

    def test_repeticion_de_archivo_sin_catalogar_conserva_la_correccion_vigente(self):
        original = archivar_libro(LIBRO_03, date(2026, 12, 3))
        self.subir(editar_hojas({"Base": lambda xml: poner_celda(xml, "A2", "Corrección")}))
        vigentes = dict(HojaVigente.objects.values_list("nombre", "hoja_id"))

        respuesta = self.subir(LIBRO_03.read_bytes(), nombre=LIBRO_03.name)
        self.assertContains(respuesta, "Repetición registrada.")
        self.assertContains(respuesta, '<th scope="row">', count=10)
        self.assertNotContains(respuesta, "Hojas corregidas")
        self.verificar_registros(archivos=2, cargas=3, hojas=11, vigencias=10)
        repeticion = CargaOrigen.objects.first()
        self.assertEqual(repeticion.archivo_id, original.archivo_id)
        anterior = repeticion.hojas.get(nombre="Base")
        self.assertEqual(anterior.archivo_id, original.archivo_id)
        self.assertNotEqual(anterior.pk, vigentes["Base"])
        self.assertEqual(dict(HojaVigente.objects.values_list("nombre", "hoja_id")), vigentes)

    def test_correccion_web_invalida_revierte_cambios_de_vigencia(self):
        self.subir(LIBRO_03.read_bytes())
        originales = dict(HojaVigente.objects.values_list("nombre", "hoja_id"))
        respuesta = self.subir(editar_hojas({
            "Base": lambda xml: poner_celda(xml, "A2", "Corrección"),
            "ZLP_55": lambda xml: poner_celda(xml, "A2", "Otro encabezado"),
        }))
        self.assertContains(respuesta, "ZLP_55!A2: encabezado distinto")
        self.assertEqual(dict(HojaVigente.objects.values_list("nombre", "hoja_id")), originales)
        self.verificar_registros(archivos=1, cargas=1, hojas=10, vigencias=10)

    def test_permiso_de_archivo_permite_cargar_y_ver_su_recibo(self):
        self.client.force_login(self.archivador)
        self.assertContains(self.client.get(reverse("inicio")), self.url)
        respuesta = self.subir(LIBRO_03.read_bytes(), fecha="2026-11-30", nombre=LIBRO_03.name)
        self.assertContains(respuesta, "Libro archivado.")
        self.assertContains(respuesta, "30/11/2026")
        self.assertNotContains(respuesta, "Hojas del libro")
        self.assertNotContains(respuesta, "Incidencias")
        self.assertEqual(CargaOrigen.objects.get().corte, date(2026, 11, 30))
        self.verificar_registros(archivos=1, cargas=1, hojas=10, vigencias=10)

    def test_fecha_obligatoria_y_valida(self):
        for fecha in ("", "2026-02-30"):
            with self.subTest(fecha=fecha):
                respuesta = self.subir(LIBRO_03.read_bytes(), fecha=fecha, nombre=LIBRO_03.name)
                self.assertContains(respuesta, "No se guardó la carga.")
                self.assertTrue(respuesta.context["form"]["fecha"].errors)
        self.verificar_registros()

    def test_rechaza_archivo_invalido_o_fuera_de_limites(self):
        for nombre, error in (("copia.xlsx", "XLSX legible"), ("copia.csv", "extensión .xlsx")):
            with self.subTest(nombre=nombre):
                respuesta = self.subir(b"no es XLSX", nombre=nombre)
                self.assertContains(respuesta, "No se guardó la carga.")
                self.assertContains(respuesta, error)
        with patch("honda_operacion.ingesta.MAX_ARCHIVO", 32):
            self.assertContains(self.subir(b"x" * 33), "supera 20 MiB")
        with patch("honda_operacion.ingesta.MAX_DESCOMPRIMIDO", 1):
            self.assertContains(self.subir(LIBRO_03.read_bytes()), "supera 100 MiB descomprimido")
        self.verificar_registros()

    def test_encabezado_distinto_revierte_toda_la_carga(self):
        contenido = editar_hojas({"ZLP_55": lambda xml: poner_celda(xml, "A2", "Otro")})
        respuesta = self.subir(contenido)
        self.assertContains(respuesta, "No se guardó la carga.")
        self.assertContains(respuesta, "ZLP_55!A2: encabezado distinto")
        self.verificar_registros()

    def test_celda_ilegible_revierte_toda_la_carga(self):
        contenido = editar_hojas({"Base": lambda xml: poner_celda(xml, "A2", "999999999", "s")})
        respuesta = self.subir(contenido)
        self.assertContains(respuesta, "No se guardó la carga.")
        self.assertContains(respuesta, "Base!A2: texto inválido")
        self.verificar_registros()

    def test_hoja_faltante_y_desconocida_aparecen_como_incidencias(self):
        respuesta = self.subir(editar_hojas(renombrar={"ZLP_99": "Nueva"}))
        self.assertContains(respuesta, "ZLP_99: hoja faltante.")
        self.assertContains(respuesta, "Nueva: hoja desconocida")
        self.assertContains(respuesta, '<th scope="row">Nueva</th>')
        self.verificar_registros(archivos=1, cargas=1, hojas=10, vigencias=10)


class ConsultaWebLibroTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        usuarios = get_user_model().objects
        cls.lector = usuarios.create_user("lector-del-libro")
        cls.archivador = usuarios.create_user("archivador-del-libro")
        cls.otro = usuarios.create_user("sin-acceso-al-libro")
        permisos = Permission.objects.filter(content_type__app_label="honda_operacion")
        cls.lector.user_permissions.add(permisos.get(codename="ver_ingesta"))
        cls.archivador.user_permissions.add(permisos.get(codename="archivar_libro"))

    def setUp(self):
        self.url = reverse("consultar_ingesta")
        self.client.force_login(self.lector)

    def guardar(self, libro=LIBRO_03, corte=date(2026, 12, 3), contenido=None):
        carga = archivar_libro(libro, corte, contenido=contenido)
        registrar_hojas(carga)
        return carga

    def comprobar_celdas_visibles(self, respuesta, fila, esperadas):
        self.assertNotContains(respuesta, "Valor original")
        self.assertContains(respuesta, "<details", count=1)
        self.assertContains(respuesta, '<details class="huellas">')
        self.assertContains(respuesta, "<summary>Huellas del archivo y la hoja</summary>")

        html = respuesta.content.decode(respuesta.charset)
        _, marca_fila, resto = html.partition(f'<th scope="row">{fila}</th>')
        self.assertTrue(marca_fila, f"La fila {fila} no aparece en la tabla")
        celdas_html = resto.partition("</tr>")[0]
        celdas = ET.fromstring(f"<tr>{celdas_html}</tr>").findall("td")
        for columna, (valor, formato) in esperadas.items():
            celda = celdas[indice_columna(columna) - 1]
            self.assertEqual(list(celda), [], columna)
            self.assertEqual(celda.attrib, {} if formato else {"class": "original"}, columna)
            self.assertEqual(celda.text or "", formato or valor, columna)

    def test_permiso_independiente_en_inicio_catalogo_y_filas(self):
        inicio = reverse("inicio")
        acceso = self.client.get(inicio)
        self.assertContains(acceso, f'href="{self.url}"')
        self.assertNotContains(acceso, f'href="{reverse("cargar_ingesta")}"')
        self.assertNotContains(acceso, f'href="{reverse("consultar")}"')
        self.guardar()
        detalle = {"corte": "2026-12-03", "hoja": "Base"}
        self.assertContains(self.client.get(self.url), "Hojas vigentes")
        self.assertContains(self.client.get(self.url, detalle), "Filas en crudo")
        self.assertEqual(self.client.head(self.url, detalle).status_code, 200)
        self.assertEqual(self.client.post(self.url, detalle).status_code, 405)

        for usuario in (self.otro, self.archivador):
            with self.subTest(usuario=usuario.username):
                self.client.force_login(usuario)
                self.assertNotContains(self.client.get(inicio), f'href="{self.url}"',
                                       status_code=200 if usuario == self.archivador else 403)
                self.assertEqual(self.client.get(self.url).status_code, 403)
                self.assertEqual(self.client.get(self.url, detalle).status_code, 403)
        self.client.logout()
        self.assertRedirects(self.client.get(self.url), f'{reverse("ingresar")}?next={self.url}')

    def test_catalogo_de_los_dos_cortes_reales_con_archivos_y_estados(self):
        carga_02 = self.guardar(LIBRO_02, CORTE)
        carga_03 = self.guardar()
        self.guardar()
        por_confirmar = {"LRF1", "ZLP_99", "ZLP_75", "ZLP_55", "Local", "Hub", "Recepcion"}
        for carga in (carga_02, carga_03):
            with self.subTest(corte=carga.corte):
                respuesta = self.client.get(self.url, {"corte": carga.corte.isoformat()})
                self.assertContains(respuesta, "02/12/2026")
                self.assertContains(respuesta, "03/12/2026")
                self.assertContains(respuesta, carga.archivo.nombre, count=1)
                self.assertContains(respuesta, carga.archivo.sha256)
                hojas = respuesta.context["hojas"]
                self.assertEqual(len(hojas), 10)
                self.assertEqual({v.nombre for v in hojas if v.hoja.estado == "por_confirmar"},
                                 por_confirmar)
                self.assertContains(respuesta, ">Por confirmar</span>", count=7)
                self.assertContains(respuesta, ">Habilitada</span>", count=3)
                for vigente in hojas:
                    self.assertContains(respuesta, vigente.hoja.sha256)
                self.assertNotContains(respuesta, "Total publicado")
        detalle = self.client.get(self.url, {"corte": "2026-12-03", "hoja": "ZLP_75"})
        self.assertContains(detalle, "Encabezado en fila 2")
        self.assertContains(detalle, "101 filas · 30 columnas")
        self.assertContains(detalle, carga_03.archivo.sha256)
        self.assertIn((detalle.context["hoja"].encabezados["A"], None), detalle.context["encabezados"])
        self.assertEqual([numero for numero, _ in detalle.context["filas"][:2]], [3, 4])

    def test_lrf1_muestra_encabezados_una_vez_y_busca_solo_en_datos(self):
        self.guardar()
        filtro = {"corte": "2026-12-03", "hoja": "LRF1"}
        respuesta = self.client.get(self.url, filtro)
        self.assertContains(respuesta, "Número de orden de transporte", count=1)
        self.assertContains(respuesta, ">Cola</span>", count=1)
        self.assertNotContains(respuesta, "Columna A")
        self.assertNotContains(respuesta, "Columna B")
        self.assertNotContains(respuesta, '<th scope="row">1</th>', html=True)
        self.assertNotContains(respuesta, '<select class="rango-bloque"')
        self.assertEqual(respuesta.context["filas"][0][0], 2)
        buscada = self.client.get(self.url, {**filtro, "q": "Número de orden de transporte"})
        self.assertContains(buscada, "No se encontraron filas con esa búsqueda.")

    def test_combinadas_se_leen_del_archivo_o_de_sus_bytes(self):
        self.assertEqual(leer_combinadas(LIBRO_03, "ZLP_55"), ("A1:S1", "A124:S124"))
        self.assertEqual(leer_combinadas("archivado.xlsx", "ZLP_75", contenido=LIBRO_03.read_bytes()),
                         ("A1:AD1", "A47:AD47"))
        self.assertEqual(leer_combinadas(LIBRO_03, "LRF1"), ())

    def test_resumenes_del_03_12_separan_titulos_encabezados_y_datos(self):
        self.guardar()
        casos = {
            "ZLP_55": (("filas 1–78", "FINAL DIA ANTERIOR", 3, 78),
                       ("filas 124–201 · se omiten 79–123", "ACTUALIZADO", 126, 201)),
            "ZLP_75": (("filas 1–46", "FINAL DIA ANTERIOR", 3, 46),
                       ("filas 47–101", "ACTUAL", 49, 101)),
        }
        for hoja, bloques in casos.items():
            filtro = {"hoja": hoja}
            for indice, (rotulo, titulo, desde, hasta) in enumerate(bloques, 1):
                with self.subTest(hoja=hoja, bloque=indice):
                    parametros = filtro if indice == 1 else {**filtro, "bloque": indice}
                    respuesta = self.client.get(self.url, parametros)
                    self.assertContains(respuesta,
                                        f'<option value="{indice}" selected>Bloque {indice} · {rotulo}</option>',
                                        html=True)
                    self.assertContains(respuesta, f"<caption>{titulo}</caption>", html=True)
                    self.assertEqual(respuesta.context["pagina"].paginator.object_list,
                                     list(range(desde, hasta + 1)))
                    self.assertEqual([nombre for nombre, _ in respuesta.context["encabezados"]],
                                     list(respuesta.context["hoja"].encabezados.values()))

        filtro = {"hoja": "ZLP_55", "bloque": 2}
        segunda = self.client.get(self.url, {**filtro, "pagina": 2})
        self.assertEqual([numero for numero, _ in segunda.context["filas"]], list(range(176, 202)))
        self.assertContains(segunda, 'href="?corte=2026-12-03&amp;hoja=ZLP_55&amp;bloque=2&amp;pagina=1"')
        self.assertNotContains(segunda, 'name="pagina"')
        for bloque, fila in ((1, 32), (2, 126)):
            buscada = self.client.get(self.url, {**filtro, "bloque": bloque, "q": "447-a-433"})
            self.assertEqual([numero for numero, _ in buscada.context["filas"]], [fila])
        titulo = self.client.get(self.url, {**filtro, "q": "ACTUALIZADO"})
        self.assertContains(titulo, "No se encontraron filas con esa búsqueda.")

    def test_bloques_de_los_tableros_por_corte_y_letras_de_columnas(self):
        self.guardar(LIBRO_02, CORTE)
        self.guardar()
        casos = (
            ("2026-12-03", "Local", ((1, 12), (14, 27), (48, 61), (69, 69))),
            ("2026-12-03", "Hub", ((1, 11), (13, 25))),
            ("2026-12-03", "Recepcion", ((1, 81), (83, 89))),
            ("2026-12-02", "Hub", ((1, 11), (13, 24))),
            ("2026-12-02", "Recepcion", ((1, 79),)),
        )
        columnas_local = {2: ["E", "F", "H", "I", "J", "K", "L", "M"], 3: ["E", "F"], 4: ["E", "F"]}
        for corte, hoja, bloques in casos:
            for indice, (desde, hasta) in enumerate(bloques, 1):
                with self.subTest(corte=corte, hoja=hoja, bloque=indice):
                    respuesta = self.client.get(self.url, {"corte": corte, "hoja": hoja, "bloque": indice})
                    self.assertEqual(respuesta.status_code, 200)
                    opciones = respuesta.context["opciones_bloques"]
                    if len(bloques) > 1:
                        self.assertEqual(len(opciones), len(bloques))
                        rotulo = f"filas {desde}–{hasta}" if desde != hasta else f"fila {desde}"
                        self.assertIn(rotulo, opciones[indice - 1][1])
                    else:
                        self.assertNotContains(respuesta, '<select class="rango-bloque"')
                    self.assertEqual(respuesta.context["pagina"].paginator.object_list,
                                     list(range(desde + (indice == 1), hasta + 1)))
                    encabezados = [nombre for nombre, _ in respuesta.context["encabezados"]]
                    if hoja == "Local":
                        if indice == 1:
                            self.assertEqual(encabezados[0], "PLAN")
                            self.assertContains(respuesta, "<td>20:00:00</td>", html=True)
                        else:
                            self.assertEqual(encabezados, columnas_local[indice])
                    if hoja == "Hub" and indice == 1:
                        self.assertEqual(dict(respuesta.context["filas"])[2][-1], ("#REF!", None))
                        self.assertContains(respuesta, '<td class="original">#REF!</td>', html=True)

    def test_formatos_declarados_de_los_dos_libros_reales(self):
        self.guardar(LIBRO_02, CORTE)
        self.guardar()
        casos = {
            "2026-12-02": {
                "ZLP_55": (3, {"M": None, "N": None, "K": "0.00%", "R": "0.00%"}),
                "ZLP_75": (3, {"G": "51.18", "AA": "1555"}),
                "Local": (2, {"F": "20:00:00", "I": "99%"}),
            },
            "2026-12-03": {
                "ZLP_55": (3, {"M": "02/12/2026", "N": "02/12/2026", "K": "100.00%", "R": "100.00%"}),
                "ZLP_75": (3, {"G": "71.20", "AA": "2163"}),
                "Local": (2, {"F": "20:00:00", "I": "80%"}),
            },
        }
        for corte, hojas in casos.items():
            libro = LIBRO_02 if corte == "2026-12-02" else LIBRO_03
            detalle = {**hojas, "LRF1": (2, {"E": "26/11/2026", "F": "09:13:45"})}
            for nombre, (fila, esperados) in detalle.items():
                with self.subTest(corte=corte, hoja=nombre):
                    originales = leer_hoja(libro, nombre)[fila]
                    respuesta = self.client.get(self.url, {"hoja": nombre, "corte": corte})
                    self.assertEqual(respuesta.status_code, 200)
                    celdas = dict(respuesta.context["filas"])[fila]
                    for columna, representacion in esperados.items():
                        self.assertEqual(celdas[indice_columna(columna) - 1],
                                         (originales[columna], representacion), columna)
                    visibles = {columna: (originales[columna], formato) for columna, formato in esperados.items()}
                    if nombre == "ZLP_75":
                        visibles["H"] = ("@09@", None)
                    self.comprobar_celdas_visibles(respuesta, fila, visibles)

    def test_lectura_opcional_expone_num_fmt_id_y_codigo_personalizado(self):
        crudas = leer_hoja(LIBRO_03, "LRF1")
        con_formatos = leer_hoja(LIBRO_03, "LRF1", con_formatos=True)
        self.assertEqual(crudas, {
            numero: {columna: celda.valor for columna, celda in fila.items()}
            for numero, fila in con_formatos.items()
        })
        self.assertEqual(con_formatos[2]["E"].num_fmt_id, 14)
        self.assertEqual(con_formatos[2]["F"].num_fmt_id, 164)
        self.assertEqual(con_formatos[2]["F"].codigo_formato, r"[$-F400]h:mm:ss\ AM/PM")

    def test_busca_por_el_valor_formateado_o_el_original(self):
        self.guardar()
        fecha, original = "26/11/2026", "46352"
        for consulta in (fecha, original):
            with self.subTest(consulta=consulta):
                respuesta = self.client.get(self.url, {"hoja": "LRF1", "q": consulta})
                self.assertEqual(respuesta.context["filas"][0][0], 2)
                self.comprobar_celdas_visibles(respuesta, 2, {"E": (original, fecha)})
        self.client.force_login(self.otro)
        self.assertEqual(self.client.get(self.url, {"hoja": "LRF1", "q": fecha}).status_code, 403)

    def test_conserva_valores_no_convertibles_aunque_tengan_estilo(self):
        indices = {}

        def estilos(xml):
            personalizados = xml.find("m:numFmts", NS)
            personalizados.set("count", str(len(personalizados) + 1))
            ET.SubElement(personalizados, f"{{{NS['m']}}}numFmt", numFmtId="165", formatCode="0.000")
            formatos = xml.find("m:cellXfs", NS)
            formatos.set("count", str(len(formatos) + 1))
            ET.SubElement(formatos, f"{{{NS['m']}}}xf", numFmtId="165")
            indices.update((int(xf.get("numFmtId")), str(i)) for i, xf in enumerate(formatos))

        casos = (
            ("46352", "n", None, None), ("0.5", "n", 0, None), ("00123", "n", 49, None),
            ("12.3456", "n", 165, None), ("46352", "inlineStr", 14, None),
            ("26/11/2026", "inlineStr", 14, None), ("09:13", "inlineStr", 164, None),
            ("#REF!", "e", 1, None), ("@09@", "inlineStr", 9, None),
            ("@0A@", "inlineStr", 20, None), ("", "n", 14, None),
            ("60", "n", 14, None), ("61", "n", 14, "01/03/1900"),
            ("0.125", "n", 9, "13%"), ("2.345", "n", 2, "2.35"),
        )

        def cruda(xml):
            fila = xml.find("m:sheetData/m:row[@r='2']", NS)
            fila.clear()
            fila.set("r", "2")
            for indice, (valor, tipo, formato, _) in enumerate(casos, 1):
                referencia = f"{nombre_columna(indice)}2"
                poner_celda(xml, referencia, valor, tipo)
                if formato is not None:
                    celda = xml.find(f"m:sheetData/m:row/m:c[@r='{referencia}']", NS)
                    celda.set("s", indices[formato])

        self.guardar(contenido=editar_hojas({"Base": cruda}, estilos=estilos))
        respuesta = self.client.get(self.url, {"hoja": "Base"})
        self.assertEqual(respuesta.status_code, 200)
        celdas = dict(respuesta.context["filas"])[2]
        self.assertEqual(celdas[:len(casos)], [(valor, mostrado) for valor, _, _, mostrado in casos])
        self.comprobar_celdas_visibles(respuesta, 2, {
            nombre_columna(indice): (valor, mostrado)
            for indice, (valor, _, _, mostrado) in enumerate(casos, 1)
        })

    def test_lt22_prioriza_c09_y_aplica_el_estilo_declarado_en_otras_columnas(self):
        indices = {}

        def estilos(xml):
            indices.update((xf.get("numFmtId"), str(i))
                           for i, xf in enumerate(xml.findall("m:cellXfs/m:xf", NS)))

        def cambiar_estilos(xml):
            fila = xml.find("m:sheetData/m:row[@r='2']", NS)
            fila.find("m:c[@r='U2']", NS).set("s", indices["10"])
            fila.find("m:c[@r='H2']", NS).set("s", indices["2"])

        self.guardar(contenido=editar_hojas({"LT22": cambiar_estilos}, estilos=estilos))
        respuesta = self.client.get(self.url, {"hoja": "LT22"})
        self.assertTrue(respuesta.context["encabezados_movimientos"])
        celdas = dict(respuesta.context["filas"])[2]
        self.assertEqual(celdas[indice_columna("U") - 1], ("46359", "03/12/2026"))
        self.assertEqual(celdas[indice_columna("H") - 1], ("35", "35.00"))

    def test_pagina_las_filas_reales_sin_renumerar_posiciones(self):
        self.guardar()
        filtro = {"corte": "2026-12-03", "hoja": "LT22"}
        primera = self.client.get(self.url, {"hoja": "LT22"})
        self.assertContains(primera, "Página 1 de 36")
        self.assertContains(primera, "Rango A1:BQ1774")
        self.assertContains(primera, 'href="/static/ingesta.css"')
        self.assertContains(primera, "Desplaza la tabla horizontalmente si hay más columnas.")
        self.assertContains(primera, "<summary>Huellas del archivo y la hoja</summary>", html=True)
        self.assertContains(
            primera,
            '<th scope="col"><span class="original">Número de orden de transporte</span></th>',
            html=True,
        )
        self.assertNotContains(primera, "Columna A")
        self.assertContains(primera, 'href="?corte=2026-12-03&amp;hoja=LT22&amp;pagina=2"')
        self.assertEqual(len(primera.context["filas"]), 50)
        self.assertEqual(primera.context["filas"][0][0], 2)
        segunda = self.client.get(self.url, {**filtro, "pagina": 2})
        self.assertContains(segunda, "Página 2 de 36")
        self.assertEqual(segunda.context["filas"][0][0], 52)
        ultima = self.client.get(self.url, {**filtro, "pagina": 36})
        self.assertContains(ultima, "Página 36 de 36")
        self.assertNotContains(ultima, ">Siguiente</a>")
        self.assertEqual(ultima.context["filas"][-1][0], 1774)

    def test_lt22_de_ambos_cortes_usa_encabezados_movimientos_en_las_mismas_coordenadas(self):
        casos = (
            (LIBRO_02, CORTE, "MOVIMIENTOS-2.XLSX", "08:47:17"),
            (LIBRO_03, date(2026, 12, 3), "MOVIMIENTOS-3.XLSX", "10:18:13"),
        )
        columnas = [nombre_columna(indice) for indice in range(1, 70)]
        for libro, corte, movimientos, hora in casos:
            with self.subTest(corte=corte):
                carga = self.guardar(libro, corte)
                respuesta = self.client.get(self.url, {"hoja": "LT22", "corte": corte.isoformat()})
                originales = leer_hoja(libro, "LT22")
                encabezados_sap = leer_hoja(DATA / movimientos, "Sheet1")[1]

                self.assertContains(respuesta, "<small>Encabezados del extracto MOVIMIENTOS de 69 columnas.</small>",
                                    html=True)
                self.assertNotContains(respuesta, '<select class="rango-bloque"')
                self.assertEqual([nombre for nombre, _ in respuesta.context["encabezados"]],
                                 [encabezados_sap[columna] for columna in columnas])
                for numero, celdas in respuesta.context["filas"]:
                    self.assertEqual([valor for valor, _ in celdas],
                                     [originales[numero].get(columna, "") for columna in columnas])
                celdas = dict(zip(columnas, respuesta.context["filas"][0][1]))
                self.assertEqual(celdas["R"], ("", None))
                self.assertEqual(celdas["S"], ("0", None))
                self.assertEqual(celdas["U"], (originales[2]["U"], corte.strftime("%d/%m/%Y")))
                self.assertEqual(celdas["V"], (originales[2]["V"], hora))
                self.assertEqual(celdas["P"], ("UN", None))
                self.assertEqual(celdas["AS"], (originales[2].get("AS", ""), None))
                self.assertEqual(celdas["AT"], (originales[2]["AT"], corte.strftime("%d/%m/%Y")))
                self.assertEqual(celdas["BG"], (originales[2]["BG"], None))
                self.assertEqual(celdas["BI"], (originales[2]["BI"], None))
                self.comprobar_celdas_visibles(respuesta, 2, {"Q": ("", None), "W": (originales[2]["W"], None)})
                self.assertEqual(respuesta.context["hoja"].encabezados, originales[1])
                carga.archivo.refresh_from_db()
                self.assertEqual(bytes(carga.archivo.contenido), libro.read_bytes())

    def test_lt22_distingue_los_campos_de_confirmacion_y_muestra_la_fecha_legible(self):
        self.guardar()
        fecha, original = "03/12/2026", "46359"
        resultados = []
        for consulta in (fecha, original):
            with self.subTest(consulta=consulta):
                respuesta = self.client.get(self.url, {"hoja": "LT22", "q": consulta})
                self.assertContains(respuesta, "Primer campo · 0 en el archivo")
                self.assertContains(respuesta, "Segundo campo · hora registrada")
                self.comprobar_celdas_visibles(respuesta, 2, {"U": (original, fecha), "AT": (original, fecha)})
                self.assertEqual(respuesta.context["filas"][0][0], 2)
                resultados.append(respuesta.context["pagina"].paginator.object_list)
        self.assertEqual(resultados[0], resultados[1])

    def test_lt22_muestra_hora_legible_y_busca_por_hora_o_valor_original(self):
        self.guardar()
        hora = "16:00:59"
        original = "0.66734953703704003"
        for consulta in (hora, original):
            with self.subTest(consulta=consulta):
                respuesta = self.client.get(self.url, {"hoja": "LT22", "q": consulta})
                self.assertEqual(respuesta.context["pagina"].paginator.object_list, [44])
                self.comprobar_celdas_visibles(respuesta, 44, {"V": (original, hora)})

    def test_lt22_muestra_fechas_de_inicio_y_fin_sin_completar_vacios(self):
        casos = (
            (LIBRO_02, CORTE, 82, "46358", "02/12/2026", 2),
            (LIBRO_03, date(2026, 12, 3), 7, "46359", "03/12/2026", 612),
        )
        columnas = [nombre_columna(indice) for indice in range(1, 70)]
        for libro, corte, fila, serial_fin, fecha_fin, fila_vacia in casos:
            self.guardar(libro, corte)
            filtro = {"hoja": "LT22", "corte": corte.isoformat()}
            for consulta in ("46357", "01/12/2026"):
                with self.subTest(corte=corte, consulta=consulta):
                    respuesta = self.client.get(self.url, {**filtro, "q": consulta})
                    celdas = dict(zip(columnas, dict(respuesta.context["filas"])[fila]))
                    self.assertEqual(celdas["AV"], ("46357", "01/12/2026"))
                    self.assertEqual(celdas["AW"], (serial_fin, fecha_fin))
                    self.comprobar_celdas_visibles(respuesta, fila, {"AV": celdas["AV"], "AW": celdas["AW"]})
            pagina = (fila_vacia - 2) // 50 + 1
            respuesta = self.client.get(self.url, {**filtro, "pagina": pagina})
            celdas_vacias = dict(zip(columnas, dict(respuesta.context["filas"])[fila_vacia]))
            self.assertEqual(celdas_vacias["AV"], ("", None))
            self.assertEqual(celdas_vacias["AW"], ("", None))
            self.comprobar_celdas_visibles(respuesta, fila_vacia, {"AV": ("", None), "AW": ("", None)})

    def test_lt22_conserva_la_presentacion_original_fuera_de_las_hojas_aprobadas(self):
        otro_corte = date(2026, 12, 4)
        self.guardar(corte=otro_corte)
        modificado = editar_hojas({"LT22": lambda xml: poner_celda(xml, "V2", "0.5", "n")})
        self.guardar(contenido=modificado)
        for corte, valor in ((otro_corte, "0.42931712962962998"), (date(2026, 12, 3), "0.5")):
            with self.subTest(corte=corte):
                respuesta = self.client.get(self.url, {"hoja": "LT22", "corte": corte.isoformat()})
                self.assertFalse(respuesta.context["encabezados_movimientos"])
                self.assertContains(respuesta, "Filas en crudo")
                self.assertEqual(respuesta.context["encabezados"][21], ("Lote", None))
                self.assertEqual(respuesta.context["filas"][0][1][21], (valor, None))

    def test_enlaza_bloque_con_resultados_y_preserva_textos_escapados_y_crudos(self):
        def cruda(xml):
            xml.find("m:sheetData", NS).clear()
            for celda, valor in (("A1", "Usuario"), ("B1", "AREA"), ("C1", "Personal"),
                                 ("A2", " 000123 "), ("E2", "SP"), ("F2", "SPT"),
                                 ("AA2", "<b>Prueba</b>")):
                poner_celda(xml, celda, valor)
            poner_celda(xml, "B2", "45200", "n")
            poner_celda(xml, "C2", "#REF!", "e")
            poner_celda(xml, "D2", "", "n")
            formula = xml.find("m:sheetData/m:row/m:c[@r='D2']", NS)
            ET.SubElement(formula, f"{{{NS['m']}}}f").text = "SUM(A3:A4)"
            poner_celda(xml, "A9", " ")
            for fila in range(10, 62):
                poner_celda(xml, f"A{fila}", "Clave &")

        self.guardar(contenido=editar_hojas({"Base": cruda}))
        filtro = {"corte": "2026-12-03", "hoja": "Base"}
        respuesta = self.client.get(self.url, {**filtro, "q": " 000123 "})
        numero, celdas = respuesta.context["filas"][0]
        self.assertEqual(numero, 2)
        self.assertEqual([valor for valor, _ in celdas],
                         [" 000123 ", "45200", "#REF!", "", "SP", "SPT", "<b>Prueba</b>"])
        self.assertContains(respuesta, '<td class="original"> 000123 </td>')
        self.assertContains(respuesta, "&lt;b&gt;Prueba&lt;/b&gt;")
        self.assertNotContains(respuesta, "<b>Prueba</b>")
        self.assertNotContains(respuesta, "SUM(A3:A4)")
        consulta = {**filtro, "q": "CLAVE &"}
        sin_resultados = self.client.get(self.url, {**consulta, "pagina": 2})
        self.assertEqual(sin_resultados.context["bloque_elegido"], 1)
        self.assertEqual(sin_resultados.context["filas"], [])
        self.assertContains(sin_resultados, 'href="?corte=2026-12-03&amp;hoja=Base&amp;q=CLAVE+%26&amp;bloque=2"')
        self.assertContains(sin_resultados, '<input type="hidden" name="q" value="CLAVE &amp;">', html=True)
        self.assertContains(sin_resultados, "Bloque 2 · filas 9–61 · se omiten 3–8")
        primera = self.client.get(self.url, {**consulta, "bloque": 2})
        self.assertContains(primera, "Página 1 de 2")
        self.assertContains(primera, 'q=CLAVE+%26&amp;bloque=2&amp;pagina=2')
        segunda = self.client.get(self.url, {**consulta, "bloque": 2, "pagina": 2})
        self.assertEqual([numero for numero, _ in segunda.context["filas"]], [60, 61])
        vacia = self.client.get(self.url, {**filtro, "q": "sin coincidencias"})
        self.assertContains(vacia, "No se encontraron filas con esa búsqueda.")

    def test_lee_vigencia_del_corte_sin_escrituras_ni_cargar_bytes_en_catalogo(self):
        primera = self.guardar(LIBRO_02, CORTE)
        segunda = self.guardar(LIBRO_03, CORTE)
        with CaptureQueriesContext(connection) as catalogo:
            respuesta = self.client.get(self.url)
            self.assertContains(respuesta, primera.archivo.nombre)
            self.assertContains(respuesta, segunda.archivo.nombre)
        self.assertTrue(all('"contenido"' not in consulta["sql"] for consulta in catalogo))
        with CaptureQueriesContext(connection) as detalle:
            respuesta = self.client.get(self.url, {"hoja": "LT22"})
        self.assertEqual(respuesta.context["hoja"].archivo_id, segunda.archivo_id)
        self.assertTrue(all(consulta["sql"].startswith("SELECT") for consulta in [*catalogo, *detalle]))

    def test_consulta_version_anterior_con_busqueda_bloques_y_permiso(self):
        carga = self.guardar()
        anterior = carga.hojas.get(nombre="ZLP_55")
        otra_fecha = self.guardar(corte=CORTE)
        self.guardar(contenido=editar_hojas({"ZLP_55": lambda xml: poner_celda(xml, "A126", "Corrección nueva")}))
        vigente = HojaVigente.objects.get(corte=carga.corte, nombre="ZLP_55").hoja
        filtro = {"hoja": "ZLP_55", "corte": carga.corte.isoformat()}
        respuesta = self.client.get(self.url, {**filtro, "bloque": 2})
        self.assertContains(respuesta, "Corrección nueva")
        self.assertContains(respuesta, f'href="?corte=2026-12-03&amp;hoja=ZLP_55&amp;version={anterior.pk}"')
        self.assertContains(respuesta, anterior.sha256)
        self.assertContains(respuesta, vigente.sha256)
        anterior_filtro = {**filtro, "version": anterior.pk, "bloque": 2, "q": "447-a-433"}
        with CaptureQueriesContext(connection) as consultas:
            respuesta = self.client.get(self.url, anterior_filtro)
        self.assertContains(respuesta, f'<input type="hidden" name="version" value="{anterior.pk}">', count=2)
        self.assertEqual(respuesta.context["hoja"], anterior)
        self.assertEqual([numero for numero, _ in respuesta.context["filas"]], [126])
        self.assertTrue(all(consulta["sql"].startswith("SELECT") for consulta in consultas))
        for texto in ("Valor original", "Indicadores", "Clasificación", "Total publicado", "Corrección nueva"):
            self.assertNotContains(respuesta, texto)
        self.assertEqual(otra_fecha.hojas.get(nombre="ZLP_55"), anterior)
        self.assertEqual(self.client.get(self.url, {**filtro, "corte": CORTE.isoformat(), "version": vigente.pk}).status_code, 404)
        self.client.force_login(self.archivador)
        self.assertEqual(self.client.get(self.url, anterior_filtro).status_code, 403)

    def test_consulta_de_bloque_preserva_catalogo_bytes_y_huellas(self):
        carga = self.guardar()
        hoja = HojaOrigen.objects.get(archivo=carga.archivo, nombre="ZLP_55")
        huella_hoja, huella_archivo = hoja.sha256, carga.archivo.sha256
        filtro = {"hoja": "ZLP_55", "bloque": 2}
        with CaptureQueriesContext(connection) as consultas:
            respuesta = self.client.get(self.url, filtro)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.context["bloque_elegido"], 2)
        self.assertTrue(all(consulta["sql"].startswith("SELECT") for consulta in consultas))
        hoja.refresh_from_db()
        carga.archivo.refresh_from_db()
        self.assertEqual((hoja.filas, hoja.rango), (263, "A1:S263"))
        self.assertEqual(hoja.sha256, huella_hoja)
        self.assertEqual(carga.archivo.sha256, huella_archivo)
        self.assertEqual(bytes(carga.archivo.contenido), LIBRO_03.read_bytes())
        self.client.force_login(self.otro)
        self.assertEqual(self.client.get(self.url, filtro).status_code, 403)

    def test_cortes_vacios_o_filtros_no_disponibles(self):
        self.assertContains(self.client.get(self.url), "Aún no hay cortes archivados.")
        self.guardar(corte=CORTE, contenido=editar_hojas(renombrar={"ZLP_99": "Nueva & Local"}))
        self.guardar()
        catalogo = self.client.get(self.url, {"corte": CORTE.isoformat()})
        self.assertContains(catalogo, "hoja=Nueva+%26+Local")
        self.assertContains(catalogo, "Nueva &amp; Local")
        detalle = self.client.get(self.url, {"corte": CORTE.isoformat(), "hoja": "Nueva & Local"})
        self.assertContains(detalle, "Sin fila de encabezado registrada")
        self.assertContains(detalle, "Por confirmar")
        self.assertNotContains(detalle, "Columna A")
        self.assertEqual(detalle.context["encabezados"][0], ("A", None))
        self.assertEqual(detalle.context["filas"][0][0], 1)
        respuesta = self.client.get(self.url, {"hoja": "Nueva & Local", "corte": "2026-12-03"})
        self.assertContains(respuesta, "La hoja seleccionada no está disponible para este corte.")
        self.assertContains(respuesta, "Hojas vigentes")
        invalido = self.client.get(self.url, {"corte": "2026-02-30"})
        self.assertContains(invalido, "El corte seleccionado no está archivado.", status_code=404)


class PermisosIngestaTests(TestCase):
    def test_operador_nuevo_y_permisos_independientes(self):
        call_command("crear_operador", stdout=StringIO())
        usuario = get_user_model().objects.get(username=OPERADOR)
        self.assertTrue(usuario.has_perm("honda_operacion.archivar_libro"))
        self.assertTrue(usuario.has_perm("honda_operacion.ver_ingesta"))
        otro = get_user_model().objects.create_user("lector")
        self.assertFalse(otro.has_perm("honda_operacion.ver_ingesta"))
        permiso = Permission.objects.get(
            content_type__app_label="honda_operacion", codename="ver_ingesta",
        )
        otro.user_permissions.add(permiso)
        otro = get_user_model().objects.get(pk=otro.pk)
        self.assertTrue(otro.has_perm("honda_operacion.ver_ingesta"))
        self.assertFalse(otro.has_perm("honda_operacion.archivar_libro"))
        self.assertFalse(permisos_productividad(otro))
        grupo = Group.objects.get(name=ROL)
        grupo.permissions.remove(grupo.permissions.get(codename="archivar_libro"))
        usuario = get_user_model().objects.get(pk=usuario.pk)
        self.assertFalse(usuario.has_perm("honda_operacion.archivar_libro"))
        self.assertTrue(usuario.has_perm("honda_operacion.ver_ingesta"))
        self.assertEqual(permisos_productividad(usuario), {"importar_cierre", "activar_reporte"})


class MigracionIngestaTests(TransactionTestCase):
    def test_repetir_libro_archivado_en_i01_completa_el_catalogo_del_corte(self):
        corte = date(2026, 12, 3)
        contenido = LIBRO_03.read_bytes()
        i01 = [("honda_operacion", "0006_archivoorigen_cargaorigen")]
        ejecutor = MigrationExecutor(connection)
        restaurar = ejecutor.loader.graph.leaf_nodes()
        try:
            ejecutor.migrate(i01)
            apps = ejecutor.loader.project_state(i01).apps
            archivo = apps.get_model("honda_operacion", "ArchivoOrigen").objects.create(
                nombre=LIBRO_03.name, sha256=sha256(contenido).hexdigest(), contenido=contenido,
            )
            apps.get_model("honda_operacion", "CargaOrigen").objects.create(
                archivo=archivo, corte=corte, nombre_recibido=LIBRO_03.name, repetida=False,
            )
        finally:
            MigrationExecutor(connection).migrate(restaurar)

        for intentos in (2, 3):
            with self.subTest(intentos=intentos):
                salida = StringIO()
                call_command("archivar_libro", str(LIBRO_03), "--fecha", corte.isoformat(), stdout=salida)
                self.assertIn("Repetición", salida.getvalue())
                self.assertEqual(ArchivoOrigen.objects.get().pk, archivo.pk)
                self.assertEqual(CargaOrigen.objects.count(), intentos)
                repeticion = CargaOrigen.objects.first()
                self.assertTrue(repeticion.repetida)
                self.assertEqual(repeticion.hojas.count(), 10)
                self.assertEqual(HojaOrigen.objects.count(), 10)
                self.assertCountEqual(
                    HojaVigente.objects.filter(corte=corte).values_list("hoja_id", flat=True),
                    repeticion.hojas.values_list("pk", flat=True),
                )

    def test_migrar_otorga_permisos_al_grupo_existente(self):
        anterior = [
            ("honda_operacion", "0005_archivomovimientos_cargamovimientos"),
            ("auth", "0012_alter_user_first_name_max_length"),
        ]
        actual = [("honda_operacion", "0006_archivoorigen_cargaorigen")]
        ejecutor = MigrationExecutor(connection)
        restaurar = ejecutor.loader.graph.leaf_nodes()
        try:
            ejecutor.migrate(anterior)
            apps = ejecutor.loader.project_state(anterior).apps
            grupo = apps.get_model("auth", "Group").objects.create(name=ROL)
            tipo = apps.get_model("contenttypes", "ContentType").objects.get(
                app_label="honda_operacion", model="reporteproductividad",
            )
            previo = apps.get_model("auth", "Permission").objects.get(
                content_type=tipo, codename="importar_cierre",
            )
            grupo.permissions.add(previo)
            ejecutor = MigrationExecutor(connection)
            ejecutor.migrate(actual)
            self.assertEqual(set(Group.objects.get(pk=grupo.pk).permissions.values_list(
                "codename", flat=True
            )), {"importar_cierre", "archivar_libro", "ver_ingesta"})
        finally:
            MigrationExecutor(connection).migrate(restaurar)
