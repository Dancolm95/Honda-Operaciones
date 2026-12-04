"""Pruebas de integración con los tres archivos locales del cierre piloto."""

from datetime import date
from io import StringIO
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from django.conf import settings
from django.core.management import call_command, CommandError
from django.test import SimpleTestCase, TestCase

from .models import CierreProductividad
from .productividad import (
    FECHA_PILOTO, REGLAS_POR_CORTE, REPORTES_PILOTO, SEGUIMIENTO_PILOTO,
    comparar_seguimiento, conciliar, leer_control, leer_hoja,
)


DATA = settings.BASE_DIR / "data"
LIBRO = DATA / SEGUIMIENTO_PILOTO
FECHA_PRUEBA = date(2000, 1, 1)


class CargaPorFechaTests(TestCase):
    def guardar(self, *args):
        call_command("guardar_cierre", "--data-dir", str(DATA), *args, stdout=StringIO())

    def test_piloto_coincide_con_seguimiento(self):
        self.guardar()
        cierre = CierreProductividad.objects.get(fecha_operativa=FECHA_PILOTO)
        filas = [f for r in cierre.reportes.filter(activo=True) for f in r.filas]
        control = comparar_seguimiento(filas, LIBRO)["centros"]
        for centro, cantidad, mp, total in [("3001", 33, 27, 1388), ("3005", 22, 19, 1054)]:
            self.assertEqual(sum(f["centro"] == centro for f in filas), cantidad)
            self.assertEqual(cierre.resumen[centro]["suma_componentes_mp"], total)
            self.assertEqual(control[centro], {
                "filas_seguimiento": mp, "total_seguimiento": total, "coincidencias": mp,
                "solo_en_sap": [], "solo_en_seguimiento": [], "diferencias": [],
            })

    def test_fecha_sin_confirmaciones_solo_permite_revisar_origen(self):
        resultado = conciliar(DATA, FECHA_PRUEBA, solo_origen=True)
        self.assertEqual(resultado["verificacion_seguimiento"]["estado"], "sin_referencia")
        self.assertEqual(resultado["resumen"]["3005"]["filas_con_diferencia_total"], 21)
        self.assertNotIn("suma_componentes_mp", resultado["resumen"]["3005"])
        for fila in resultado["filas"]:
            self.assertNotIn("persona_base", fila)
            self.assertNotIn("categoria", fila)
        with self.assertRaisesMessage(CommandError, "Falta confirmar"):
            self.guardar("--fecha", str(FECHA_PRUEBA), "--seguimiento", SEGUIMIENTO_PILOTO,
                         "--reporte-3001", REPORTES_PILOTO["3001"],
                         "--reporte-3005", REPORTES_PILOTO["3005"])
        with self.assertRaisesMessage(CommandError, "Indica juntos"):
            self.guardar("--fecha", str(FECHA_PRUEBA))
        with self.assertRaisesMessage(CommandError, "mismo archivo SAP"):
            self.guardar("--fecha", str(FECHA_PILOTO), "--seguimiento", SEGUIMIENTO_PILOTO,
                         "--reporte-3001", REPORTES_PILOTO["3001"],
                         "--reporte-3005", REPORTES_PILOTO["3001"])
        self.assertFalse(CierreProductividad.objects.exists())

    def test_segunda_fecha_y_versiones_aisladas(self):
        self.guardar()
        piloto = CierreProductividad.objects.get()
        originales = list(piloto.reportes.order_by("pk").values())
        reglas_prueba = {(FECHA_PRUEBA, "prueba.xlsx"): {
            **REGLAS_POR_CORTE[FECHA_PILOTO, SEGUIMIENTO_PILOTO],
            "kits": set(), "correcciones": {},
        }}
        with TemporaryDirectory() as tmp, patch.dict(REGLAS_POR_CORTE, reglas_prueba):
            carpeta = Path(tmp)
            copyfile(DATA / SEGUIMIENTO_PILOTO, carpeta / "prueba.xlsx")
            copyfile(DATA / REPORTES_PILOTO["3001"], carpeta / "local.xlsx")
            copia = carpeta / "exportacion.xlsx"
            copyfile(DATA / REPORTES_PILOTO["3005"], copia)
            args = ("--fecha", str(FECHA_PRUEBA), "--seguimiento", str(carpeta / "prueba.xlsx"),
                    "--reporte-3001", str(carpeta / "local.xlsx"), "--reporte-3005")
            self.guardar(*args, str(copia))
            self.guardar(*args, str(copia))
            segundo = CierreProductividad.objects.get(fecha_operativa=FECHA_PRUEBA)
            self.assertEqual(segundo.reportes.count(), 2)
            self.assertEqual(segundo.resumen["3001"]["filas_kits"], 0)
            reporte = segundo.reportes.get(centro="3005")
            self.assertEqual(reporte.archivo, copia.name)
            self.assertEqual(reporte.filas[0]["archivo"], copia.name)
            # P06 incluye el nombre del archivo en la identidad de la versión.
            self.guardar(*args, REPORTES_PILOTO["3005"])
            version = segundo.reportes.get(activo=False)
            call_command("activar_reporte", version.pk, stdout=StringIO())
            self.assertEqual(segundo.reportes.get(centro="3005", activo=True), version)
            self.assertEqual(segundo.reportes.get(activo=False), reporte)
        self.assertEqual(CierreProductividad.objects.get(pk=piloto.pk).resumen, piloto.resumen)
        self.assertEqual(list(piloto.reportes.order_by("pk").values()), originales)

    def test_sustitucion_del_libro_exige_revision_antes_de_guardar(self):
        self.guardar()
        cierre = CierreProductividad.objects.get()
        originales = list(cierre.reportes.order_by("pk").values())
        # En este libro sheet1 es Base y sheet3 es ZLP_70.
        casos = [
            (1, b'<c r="C2" t="inlineStr"><is><t>PRUEBA</t></is></c>',
             "base_distinta", "cambió Base!A:C"),
            (3, b'<c r="C2"><v>7</v></c>',
             "archivo_distinto_base_igual", "Se requiere revisión"),
        ]
        with TemporaryDirectory() as tmp:
            copia = Path(tmp) / LIBRO.name
            for hoja, celda, estado, mensaje in casos:
                with self.subTest(estado=estado):
                    with ZipFile(LIBRO) as entrada, ZipFile(copia, "w") as salida:
                        for parte in entrada.infolist():
                            xml = entrada.read(parte)
                            if parte.filename == f"xl/worksheets/sheet{hoja}.xml":
                                inicio = xml.index(b'<c r="C2"')
                                fin = xml.index(b"</c>", inicio) + len(b"</c>")
                                xml = xml[:inicio] + celda + xml[fin:]
                            salida.writestr(parte, xml)
                    revision = conciliar(DATA, seguimiento=copia, solo_origen=True, comparar=True)
                    self.assertEqual(revision["verificacion_seguimiento"]["estado"], estado)
                    self.assertNotIn("persona_base", revision["filas"][0])
                    if hoja == 3:
                        cambios = revision["comparacion"]["centros"]["3001"]["diferencias"]
                        self.assertEqual(cambios[0]["campos"]["recepcion"]["seguimiento"], 7)
                    with self.assertRaisesMessage(CommandError, mensaje):
                        self.guardar("--fecha", str(FECHA_PILOTO), "--seguimiento", str(copia),
                                     "--reporte-3001", REPORTES_PILOTO["3001"],
                                     "--reporte-3005", REPORTES_PILOTO["3005"])
        self.assertEqual(CierreProductividad.objects.get().resumen, cierre.resumen)
        self.assertEqual(list(cierre.reportes.order_by("pk").values()), originales)

    def test_cambio_solo_de_metadatos_impide_primera_carga(self):
        with TemporaryDirectory() as tmp:
            copia = Path(tmp) / LIBRO.name
            copyfile(LIBRO, copia)
            with ZipFile(copia, "a") as archivo:
                archivo.comment = b"prueba"
            with self.assertRaisesMessage(CommandError, "Base!A:C sigue igual"):
                self.guardar("--fecha", str(FECHA_PILOTO), "--seguimiento", str(copia),
                             "--reporte-3001", REPORTES_PILOTO["3001"],
                             "--reporte-3005", REPORTES_PILOTO["3005"])
        self.assertFalse(CierreProductividad.objects.exists())


class ComparacionTests(SimpleTestCase):
    def test_sin_reglas_compara_todas_las_filas(self):
        filas = conciliar(DATA, FECHA_PRUEBA, solo_origen=True)["filas"]
        control = comparar_seguimiento(filas, LIBRO, solo_origen=True)
        self.assertEqual(control["alcance_sap"], "todas las filas")
        for centro, extras in [("3001", 6), ("3005", 3)]:
            self.assertEqual(len(control["centros"][centro]["solo_en_sap"]), extras)
            self.assertFalse(control["centros"][centro]["diferencias"])

    def test_diferencias_con_total_igual_y_claves_ausentes(self):
        filas = conciliar(DATA)["filas"]
        hoja = leer_hoja(LIBRO, "ZLP_70")
        hoja[2]["C"], hoja[2]["D"] = hoja[2]["D"], hoja[2]["C"]
        anterior = hoja[3]["A"].strip()
        hoja[3]["A"] = " 0001 "
        with patch("honda_operacion.productividad.leer_hoja", return_value=hoja):
            control = comparar_seguimiento(filas, LIBRO)["centros"]["3001"]
        self.assertEqual(control["total_seguimiento"], 1388)
        diferencia, = control["diferencias"]
        self.assertEqual(diferencia["archivo_sap"], REPORTES_PILOTO["3001"])
        self.assertEqual(diferencia["fila_seguimiento"], 2)
        self.assertEqual(set(diferencia["campos"]), {"recepcion", "picking"})
        self.assertEqual(diferencia["campos"]["recepcion"],
                         {"sap": 1, "seguimiento": 0, "celda_seguimiento": "ZLP_70!C2"})
        self.assertEqual(control["solo_en_sap"][0]["codigo_sap"], anterior)
        extra, = control["solo_en_seguimiento"]
        self.assertEqual(extra["codigo_sap"], "0001")
        self.assertEqual(extra["codigo_seguimiento_original"], " 0001 ")

    def test_control_invalido_identifica_celda(self):
        hoja = leer_hoja(LIBRO, "ZLP_70")
        for fila, col, valor in [(1, "C", "OTRO"), (3, "A", hoja[2]["A"] + " "),
                                 (2, "H", ""), (2, "G", "")]:
            with self.subTest(fila=fila, col=col):
                with patch.dict(hoja[fila], {col: valor}), patch(
                    "honda_operacion.productividad.leer_hoja", return_value=hoja
                ):
                    with self.assertRaisesMessage(ValueError, f"ZLP_70!{col}{fila}"):
                        leer_control(LIBRO)
