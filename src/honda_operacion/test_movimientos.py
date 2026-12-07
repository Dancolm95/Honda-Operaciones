"""Casos de lectura de los tres formatos recibidos de MOVIMIENTOS."""

from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from django.conf import settings
from django.test import SimpleTestCase

from .movimientos import leer_movimientos


DATA = settings.BASE_DIR / "data"
NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"


class LecturaMovimientosTests(SimpleTestCase):
    def test_tres_formatos_conservan_origen(self):
        casos = [
            ("MOVIMIENTOS.XLSX", 33, 392, "U", {"3001": 107, "3005": 285},
             (389, 2, 1)),
            ("MOVIMIENTOS-2.XLSX", 69, 1866, "BE", {"3001": 790, "3005": 1076},
             (1859, 3, 4)),
            ("MOVIMIENTOS-3.XLSX", 69, 1773, "BE", {"3001": 855, "3005": 918},
             (1764, 3, 6)),
        ]
        for nombre, columnas, cantidad, centro, esperados, estados in casos:
            with self.subTest(archivo=nombre):
                lectura = leer_movimientos(DATA / nombre)
                self.assertEqual(lectura["columnas"], columnas)
                self.assertEqual(len(lectura["filas"]), cantidad)
                self.assertEqual(lectura["filas"][0]["fila"], 2)
                self.assertEqual(len(lectura["filas"][0]["celdas"]), columnas)
                self.assertEqual(len({
                    (fila["celdas"]["A"], fila["celdas"]["B"])
                    for fila in lectura["filas"]
                }), cantidad)
                self.assertEqual({c: sum(
                    fila["celdas"][centro] == c for fila in lectura["filas"]
                ) for c in esperados}, esperados)
                self.assertEqual(sum(len(fila["iconos"]) for fila in lectura["filas"]),
                                 cantidad * (4 if columnas == 33 else 3))
                self.assertEqual(tuple(sum(
                    texto in fila["iconos"]["K"]["descripcion"]
                    for fila in lectura["filas"]
                ) for texto in ("sin diferencia", "anulada", "con diferencia")), estados)
        self.assertEqual(
            leer_movimientos(DATA / "MOVIMIENTOS.XLSX")["filas"][0]["celdas"]["G"],
            "0008173473",
        )

    def copia_con_celda(self, destino, celda, *, copiar_de=None, vaciar=False):
        origen = DATA / "MOVIMIENTOS.XLSX"
        with ZipFile(origen) as entrada, ZipFile(destino, "w") as salida:
            for item in entrada.infolist():
                contenido = entrada.read(item.filename)
                if item.filename == "xl/worksheets/sheet1.xml":
                    raiz = ET.fromstring(contenido)
                    actual = raiz.find(f".//{{{NS}}}c[@r='{celda}']/{{{NS}}}v")
                    if vaciar:
                        actual.text = ""
                    else:
                        referencia = raiz.find(
                            f".//{{{NS}}}c[@r='{copiar_de}']/{{{NS}}}v"
                        )
                        actual.text = referencia.text
                    contenido = ET.tostring(raiz, encoding="utf-8", xml_declaration=True)
                salida.writestr(item, contenido)

    def test_encabezado_incorrecto_indica_celda(self):
        with TemporaryDirectory() as temporal:
            archivo = Path(temporal) / "encabezado.xlsx"
            self.copia_con_celda(archivo, "A1", copiar_de="B1")
            with self.assertRaisesMessage(ValueError, "Sheet1!A1"):
                leer_movimientos(archivo)

    def test_clave_vacia_y_repetida_indican_celda(self):
        with TemporaryDirectory() as temporal:
            vacia = Path(temporal) / "vacia.xlsx"
            repetida = Path(temporal) / "repetida.xlsx"
            self.copia_con_celda(vacia, "A2", vaciar=True)
            self.copia_con_celda(repetida, "A3", copiar_de="A2")
            with self.assertRaisesMessage(ValueError, "Sheet1!A2"):
                leer_movimientos(vacia)
            with self.assertRaisesMessage(ValueError, "Sheet1!A3"):
                leer_movimientos(repetida)
