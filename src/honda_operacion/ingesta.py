"""Archivo del libro original, sin interpretar sus hojas ni sus valores."""

from datetime import date, datetime
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import posixpath
from zipfile import BadZipFile, ZipFile
import xml.etree.ElementTree as ET
import zlib

from django.db import transaction

from .models import ArchivoOrigen, CargaOrigen


MAX_ARCHIVO = 20 * 1024**2
MAX_DESCOMPRIMIDO = 100 * 1024**2
MAIN_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
TIPOS_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
DOC_REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
TIPO_LIBRO = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"


def validar_xlsx(contenido):
    if len(contenido) > MAX_ARCHIVO:
        raise ValueError("El archivo supera 20 MiB.")
    try:
        with ZipFile(BytesIO(contenido)) as libro:
            if sum(parte.file_size for parte in libro.infolist()) > MAX_DESCOMPRIMIDO:
                raise ValueError("El libro supera 100 MiB descomprimido.")
            # El CRC verifica los bytes sin interpretar el XML de las hojas.
            if libro.testzip() is not None:
                raise ValueError("El XLSX tiene contenido dañado.")
            tipos = ET.fromstring(libro.read("[Content_Types].xml"))
            if tipos.tag != f"{{{TIPOS_NS}}}Types" or not any(
                nodo.get("PartName") == "/xl/workbook.xml"
                and nodo.get("ContentType") == TIPO_LIBRO
                for nodo in tipos
            ):
                raise ValueError("El archivo no declara un libro XLSX.")
            paquete = ET.fromstring(libro.read("_rels/.rels"))
            if not any(
                nodo.get("Type") == f"{DOC_REL_NS}/officeDocument"
                and nodo.get("Target", "").lstrip("/") == "xl/workbook.xml"
                and nodo.get("TargetMode") != "External"
                for nodo in paquete.findall(f"{{{REL_NS}}}Relationship")
            ):
                raise ValueError("El XLSX no contiene una referencia al libro.")
            raiz = ET.fromstring(libro.read("xl/workbook.xml"))
            if raiz.tag != f"{{{MAIN_NS}}}workbook":
                raise ValueError("El archivo no contiene un libro XLSX válido.")
            relaciones = ET.fromstring(libro.read("xl/_rels/workbook.xml.rels"))
            destinos = {nodo.get("Id"): nodo for nodo in relaciones.findall(f"{{{REL_NS}}}Relationship")}
            hojas = raiz.findall(f"{{{MAIN_NS}}}sheets/{{{MAIN_NS}}}sheet")
            if not hojas:
                raise ValueError("El libro XLSX no declara hojas.")
            for hoja in hojas:
                relacion = destinos[hoja.attrib[f"{{{DOC_REL_NS}}}id"]]
                destino = relacion.attrib["Target"]
                ruta = posixpath.normpath(
                    destino.lstrip("/") if destino.startswith("/")
                    else posixpath.join("xl", destino)
                )
                if relacion.get("TargetMode") == "External" or ruta not in libro.namelist():
                    raise ValueError("El XLSX contiene una referencia de hoja ilegible.")
    except (BadZipFile, ET.ParseError, KeyError, RuntimeError, EOFError,
            NotImplementedError, UnicodeError, zlib.error) as error:
        raise ValueError("No se pudo abrir el archivo como XLSX legible.") from error


def archivar_libro(ruta, corte):
    if not isinstance(corte, date) or isinstance(corte, datetime):
        raise ValueError("Indica la fecha del corte explícita (AAAA-MM-DD).")
    ruta = Path(ruta)
    if ruta.suffix.lower() != ".xlsx":
        raise ValueError("El archivo debe tener extensión .xlsx.")
    if len(ruta.name) > 255:
        raise ValueError("El nombre del archivo supera 255 caracteres.")
    with ruta.open("rb") as origen:
        contenido = origen.read(MAX_ARCHIVO + 1)
    validar_xlsx(contenido)
    with transaction.atomic():
        archivo, nuevo = ArchivoOrigen.objects.get_or_create(
            sha256=sha256(contenido).hexdigest(),
            defaults={"nombre": ruta.name, "contenido": contenido},
        )
        return CargaOrigen.objects.create(
            archivo=archivo, corte=corte, nombre_recibido=ruta.name, repetida=not nuevo,
        )
