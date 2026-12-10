"""Lectura trazable de los dos formatos recibidos de MOVIMIENTOS."""

import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from honda_operacion.productividad import leer_hoja


ESQUEMAS = json.loads(Path(__file__).with_name("movimientos_esquemas.json").read_text(encoding="utf-8"))
DIBUJO = "xl/worksheets/drawings/drawing1.xml"
NS_DIBUJO = "{http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing}"
COLUMNAS_ICONOS = {33: {"K", "S", "T", "AC"}, 69: {"K", "BD", "BM"}}
COLUMNA_CENTRO = {33: "U", 69: "BE"}


def indice_columna(columna):
    indice = 0
    for letra in columna:
        indice = indice * 26 + ord(letra) - ord("A") + 1
    return indice


def nombre_columna(indice):
    nombre = ""
    while indice:
        indice, resto = divmod(indice - 1, 26)
        nombre = chr(ord("A") + resto) + nombre
    return nombre


def leer_iconos(contenido, ruta):
    """Conserva las propiedades originales de cada dibujo en su celda anclada."""
    with ZipFile(BytesIO(contenido)) as libro:
        if DIBUJO not in libro.namelist():
            raise ValueError(f"{ruta}: falta el dibujo de estados de Sheet1")
        raiz = ET.fromstring(libro.read(DIBUJO))

    iconos = {}
    for anclaje in raiz:
        origen = anclaje.find(f"{NS_DIBUJO}from")
        propiedades = anclaje.find(f".//{NS_DIBUJO}cNvPr")
        if origen is None or propiedades is None:
            raise ValueError(f"{ruta}: ícono sin anclaje o descripción")
        fila = int(origen.find(f"{NS_DIBUJO}row").text) + 1
        columna = nombre_columna(int(origen.find(f"{NS_DIBUJO}col").text) + 1)
        if columna in iconos.setdefault(fila, {}):
            raise ValueError(f"{ruta}, Sheet1!{columna}{fila}: ícono repetido")
        iconos[fila][columna] = {
            "descripcion": propiedades.get("descr", ""),
            "nombre": propiedades.get("name", ""),
        }
    return iconos


def leer_movimientos(archivo):
    """Devuelve las celdas originales, su fila y la huella del archivo."""
    ruta = Path(archivo)
    contenido = ruta.read_bytes()
    hoja = leer_hoja(ruta, "Sheet1", contenido=contenido)
    iconos = leer_iconos(contenido, ruta)
    encabezados = hoja.get(1, {})
    ancho_observado = max((indice_columna(col) for col in encabezados), default=0)
    ancho = min((33, 69), key=lambda candidato: abs(candidato - ancho_observado))
    esquema = ESQUEMAS[str(ancho)]

    for columna in sorted(esquema.keys() | encabezados.keys(), key=indice_columna):
        esperado = esquema.get(columna, "")
        observado = encabezados.get(columna, "")
        if observado != esperado:
            raise ValueError(
                f"{ruta}, Sheet1!{columna}1: se esperaba {esperado!r}; "
                f"se encontró {observado!r}"
            )

    registros = []
    claves = {}
    for numero, celdas in sorted(hoja.items()):
        if numero == 1 or not any(valor.strip() for valor in celdas.values()):
            continue
        for columna in sorted(celdas.keys() - esquema.keys(), key=indice_columna):
            raise ValueError(f"{ruta}, Sheet1!{columna}{numero}: columna fuera del formato")
        orden = celdas.get("A", "")
        posicion = celdas.get("B", "")
        if not orden.strip():
            raise ValueError(f"{ruta}, Sheet1!A{numero}: falta el número de orden")
        if not posicion.strip():
            raise ValueError(f"{ruta}, Sheet1!B{numero}: falta la posición")
        clave = (orden, posicion)
        if clave in claves:
            raise ValueError(
                f"{ruta}, Sheet1!A{numero}: orden y posición repetidas desde "
                f"A{claves[clave]}:B{claves[clave]}"
            )
        claves[clave] = numero
        if set(iconos.get(numero, {})) != COLUMNAS_ICONOS[ancho]:
            raise ValueError(f"{ruta}, Sheet1!A{numero}: faltan o sobran íconos de estado")
        registros.append({
            "fila": numero,
            "celdas": {col: celdas.get(col, "") for col in esquema},
            "iconos": iconos[numero],
        })
    if set(iconos) != {fila["fila"] for fila in registros}:
        raise ValueError(f"{ruta}: hay íconos fuera de las filas de datos de Sheet1")

    return {
        "archivo": str(ruta),
        "hoja": "Sheet1",
        "contenido": contenido,
        "sha256": sha256(contenido).hexdigest(),
        "columnas": ancho,
        "encabezados": esquema.copy(),
        "filas": registros,
    }


def main():
    parser = argparse.ArgumentParser(description="Valida el origen de MOVIMIENTOS sin guardarlo")
    parser.add_argument("archivos", nargs="+", type=Path)
    argumentos = parser.parse_args()
    for archivo in argumentos.archivos:
        resultado = leer_movimientos(archivo)
        centro = COLUMNA_CENTRO[resultado["columnas"]]
        print(json.dumps({
            "archivo": resultado["archivo"],
            "sha256": resultado["sha256"],
            "columnas": resultado["columnas"],
            "filas": len(resultado["filas"]),
            "centros_observados": dict(Counter(
                fila["celdas"][centro] for fila in resultado["filas"]
            )),
            "iconos": sum(len(fila["iconos"]) for fila in resultado["filas"]),
            "estados_k_observados": dict(Counter(
                fila["iconos"]["K"]["descripcion"] for fila in resultado["filas"]
            )),
        }, ensure_ascii=False))


if __name__ == "__main__":
    main()
