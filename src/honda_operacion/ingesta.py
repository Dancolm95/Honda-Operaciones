"""Archivo del libro y catálogo de hojas con sus valores originales."""

from datetime import date, datetime
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import posixpath
from zipfile import BadZipFile, ZipFile
import xml.etree.ElementTree as ET
import zlib

from django.core.exceptions import ValidationError
from django.db import transaction

from .models import ArchivoOrigen, CargaOrigen, ContratoHoja, EstadoHoja, HojaOrigen, HojaVigente
from .movimientos import indice_columna, nombre_columna
from .productividad import leer_hoja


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


def archivar_libro(ruta, corte, *, contenido=None):
    if not isinstance(corte, date) or isinstance(corte, datetime):
        raise ValueError("Indica la fecha del corte explícita (AAAA-MM-DD).")
    ruta = Path(ruta)
    if ruta.suffix.lower() != ".xlsx":
        raise ValueError("El archivo debe tener extensión .xlsx.")
    if len(ruta.name) > 255:
        raise ValueError("El nombre del archivo supera 255 caracteres.")
    if contenido is None:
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


def nombres_hojas(contenido):
    with ZipFile(BytesIO(contenido)) as libro:
        raiz = ET.fromstring(libro.read("xl/workbook.xml"))
    nombres = [hoja.get("name") for hoja in raiz.findall(f"{{{MAIN_NS}}}sheets/{{{MAIN_NS}}}sheet")]
    if any(not nombre or len(nombre) > 255 for nombre in nombres) or len(set(nombres)) != len(nombres):
        raise ValueError("El XLSX contiene nombres de hoja inválidos o repetidos.")
    return nombres


def validar_encabezados(nombre, filas, contrato):
    numero = contrato.fila_encabezado
    encabezados = filas.get(numero, {})
    errores = []
    for columna, esperado in contrato.encabezados_requeridos.items():
        observado = encabezados.get(columna, "")
        if observado != esperado:
            errores.append(
                f"{nombre}!{columna}{numero}: encabezado distinto; "
                f"se esperaba {esperado!r}; se encontró {observado!r}."
            )
    for columna in contrato.columnas_clave:
        if not encabezados.get(columna):
            errores.append(f"{nombre}!{columna}{numero}: falta el encabezado de la columna clave.")
    return errores


def metadatos_hoja(filas, contrato):
    celdas = [
        {"coordenada": f"{columna}{numero}", "valor": valor}
        for numero, valores in sorted(filas.items())
        for columna, valor in sorted(valores.items(), key=lambda celda: indice_columna(celda[0]))
    ]
    columnas = [indice_columna(columna) for valores in filas.values() for columna in valores]
    rango = ""
    if columnas:
        rango = (
            f"{nombre_columna(min(columnas))}{min(filas)}:"
            f"{nombre_columna(max(columnas))}{max(filas)}"
        )
    canonico = json.dumps(celdas, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return {
        "fila_encabezado": contrato.fila_encabezado if contrato else None,
        "rango": rango,
        "sha256": sha256(canonico.encode("utf-8")).hexdigest(),
        "filas": len(filas),
        "columnas": max(columnas, default=0),
        "encabezados": filas.get(contrato.fila_encabezado, {}) if contrato else {},
        "estado": contrato.estado if contrato else EstadoHoja.POR_CONFIRMAR,
        "periodo": None,
    }


def registrar_version(carga, nombre, metadatos, cambios, *, permitir_correccion):
    vigente = (
        HojaVigente.objects.select_for_update().select_related("hoja")
        .filter(corte=carga.corte, nombre=nombre).first()
    )
    if vigente and vigente.hoja.sha256 == metadatos["sha256"]:
        return vigente.hoja

    hoja, _ = HojaOrigen.objects.get_or_create(
        archivo=carga.archivo, nombre=nombre, defaults=metadatos,
    )
    if vigente is None:
        HojaVigente.objects.create(corte=carga.corte, hoja=hoja)
    elif permitir_correccion:
        cambios.append({"nombre": nombre, "anterior": vigente.hoja.sha256, "nueva": hoja.sha256})
        vigente.hoja = hoja
        vigente.save(update_fields=["hoja"])
    return hoja


@transaction.atomic
def registrar_hojas(carga, *, rechazar_invalidas=False):
    archivo = carga.archivo
    contenido = bytes(archivo.contenido)
    nombres = nombres_hojas(contenido)
    contratos = {contrato.nombre: contrato for contrato in ContratoHoja.objects.all()}
    previa = archivo.cargas.filter(corte=carga.corte, pk__lt=carga.pk).first()
    # Una repetición conserva las versiones registradas y completa el catálogo de cargas antiguas.
    registradas = {hoja.nombre: hoja for hoja in (previa or carga).hojas.all()}
    resultado = {"hojas": [], "incidencias": [], "cambios": []}
    errores_hojas = []
    for nombre in sorted(contratos.keys() - set(nombres)):
        resultado["incidencias"].append(f"{nombre}: hoja faltante.")
    for nombre in nombres:
        contrato = contratos.get(nombre)
        try:
            filas = leer_hoja(archivo.nombre, nombre, contenido=contenido)
        except ValueError as error:
            errores = [f"{nombre}: {error}"]
        else:
            errores = validar_encabezados(nombre, filas, contrato) if contrato else []
        if errores:
            errores_hojas.extend(errores)
            resultado["incidencias"].extend(errores)
            continue
        if contrato is None:
            resultado["incidencias"].append(f"{nombre}: hoja desconocida; se registra por_confirmar.")
        hoja = registradas.get(nombre)
        if hoja is None:
            hoja = registrar_version(
                carga, nombre, metadatos_hoja(filas, contrato), resultado["cambios"],
                permitir_correccion=previa is None,
            )
        else:
            HojaVigente.objects.get_or_create(
                corte=carga.corte, nombre=nombre, defaults={"hoja": hoja},
            )
        resultado["hojas"].append(hoja)
    if rechazar_invalidas and errores_hojas:
        raise ValidationError(errores_hojas)
    carga.hojas.add(*resultado["hojas"])
    return resultado
