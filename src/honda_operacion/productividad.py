"""Conciliación de los reportes de productividad SAP y la hoja Base."""

import argparse
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import posixpath
import re
from typing import NamedTuple
from zipfile import BadZipFile, ZipFile
import zlib
import xml.etree.ElementTree as ET


MAIN_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = {"m": MAIN_NS}
CELL_REF = re.compile(r"([A-Z]+)([0-9]+)$")
ACTIVIDADES = ("C", "D", "E", "F")
REPORTES_PILOTO = {"3001": "3001-2.xlsx", "3005": "3005-2.XLSX"}
FECHA_PILOTO = date(2026, 12, 2)
SEGUIMIENTO_PILOTO = "Seguimiento 02-12-2026.xlsx"

# Cada fecha y libro requiere su propia confirmación. Véase specs/productividad/spec.md.
REGLAS_POR_CORTE = {
    (FECHA_PILOTO, SEGUIMIENTO_PILOTO): {
        "archivo_sha256": "892b042d4051592391593705b48b3791f8b5224879152c7b2ec79ebfccd73bfd",
        "base_sha256": "a3a3bed6f4ff38b40aa3a1c9ffcd49a3f61d26c78928833c3d77e30690236495",
        "kits": {"SPT09567"},
        "correcciones": {"SPT09668": "BARRIENTOS ORTIZ, MIGUEL ANGEL"},
    },
    (date(2026, 12, 3), "Seguimiento 03-12-2026.xlsx"): {
        "archivo_sha256": "aeb255044e7b50507804ca96c500bd62c05ad39bd76fd1b163a9a617208d91e8",
        "base_sha256": "a3a3bed6f4ff38b40aa3a1c9ffcd49a3f61d26c78928833c3d77e30690236495",
        "kits": {"SPT09567"},
        "correcciones": {},
    },
}


def argumentos_corte(parser):
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--fecha", type=date.fromisoformat, metavar="AAAA-MM-DD")
    parser.add_argument("--seguimiento", type=Path, metavar="LIBRO")
    for centro in REPORTES_PILOTO:
        parser.add_argument(f"--reporte-{centro}", type=Path, metavar="ARCHIVO")


def entradas_corte(opciones):
    fecha = opciones["fecha"]
    seguimiento = opciones["seguimiento"]
    reportes = {centro: opciones[f"reporte_{centro}"] for centro in REPORTES_PILOTO}
    entradas = [fecha, seguimiento, *reportes.values()]
    if all(valor is None for valor in entradas):
        return FECHA_PILOTO, SEGUIMIENTO_PILOTO, REPORTES_PILOTO
    if None in entradas:
        raise ValueError("Indica juntos --fecha, --seguimiento, --reporte-3001 y --reporte-3005.")
    return fecha, seguimiento, reportes


class CeldaXlsx(NamedTuple):
    valor: str
    tipo: str
    num_fmt_id: int | None
    codigo_formato: str | None


def leer_hoja(archivo, nombre_hoja, *, contenido=None, con_formatos=False):
    """Devuelve valores crudos o celdas con el tipo y formato declarados."""
    try:
        return _leer_hoja(archivo, nombre_hoja, contenido=contenido, con_formatos=con_formatos)
    except (BadZipFile, ET.ParseError, LookupError, RuntimeError, EOFError, zlib.error) as error:
        raise ValueError(f"{archivo}: no se pudo leer la hoja {nombre_hoja}. Revisa el XLSX.") from error


def _xml_hoja(libro, archivo, nombre_hoja):
    libro_xml = ET.fromstring(libro.read("xl/workbook.xml"))
    relaciones_xml = ET.fromstring(libro.read("xl/_rels/workbook.xml.rels"))
    destinos = {nodo.get("Id"): nodo.get("Target") for nodo in relaciones_xml}
    hojas = libro_xml.findall("m:sheets/m:sheet", NS)
    hoja = next((nodo for nodo in hojas if nodo.get("name") == nombre_hoja), None)
    if hoja is None:
        raise ValueError(f"{archivo}: falta la hoja {nombre_hoja!r}")

    relacion = hoja.get(f"{{{REL_NS}}}id")
    destino = destinos[relacion]
    if not destino:
        raise ValueError(f"{archivo}: falta la ruta de la hoja {nombre_hoja}.")
    ruta = posixpath.normpath(posixpath.join("xl", destino.lstrip("/")))
    if destino.startswith("/"):
        ruta = destino.lstrip("/")
    return ET.fromstring(libro.read(ruta))


def leer_combinadas(archivo, nombre_hoja, *, contenido=None):
    """Lee las referencias de las celdas combinadas de una hoja XLSX."""
    try:
        with ZipFile(archivo if contenido is None else BytesIO(contenido)) as libro:
            raiz = _xml_hoja(libro, archivo, nombre_hoja)
            return tuple(nodo.attrib["ref"] for nodo in raiz.findall("m:mergeCells/m:mergeCell", NS))
    except (BadZipFile, ET.ParseError, LookupError, RuntimeError, EOFError, zlib.error) as error:
        raise ValueError(f"{archivo}: no se pudo leer la hoja {nombre_hoja}. Revisa el XLSX.") from error


def _formatos_xlsx(libro):
    if "xl/styles.xml" not in libro.namelist():
        return {}
    estilos = ET.fromstring(libro.read("xl/styles.xml"))
    personalizados = {
        int(formato.attrib["numFmtId"]): formato.get("formatCode")
        for formato in estilos.findall("m:numFmts/m:numFmt", NS)
    }
    formatos = {}
    for indice, estilo in enumerate(estilos.findall("m:cellXfs/m:xf", NS)):
        num_fmt_id = int(estilo.get("numFmtId", "0"))
        formatos[indice] = (num_fmt_id, personalizados.get(num_fmt_id))
    return formatos


def _leer_hoja(archivo, nombre_hoja, *, contenido=None, con_formatos=False):
    """Lee valores y coordenadas de un XLSX, incluidos encabezados SAP con row r=0."""
    with ZipFile(archivo if contenido is None else BytesIO(contenido)) as libro:
        cadenas = []
        if "xl/sharedStrings.xml" in libro.namelist():
            raiz = ET.fromstring(libro.read("xl/sharedStrings.xml"))
            cadenas = ["".join(nodo.itertext()) for nodo in raiz.findall(f"{{{MAIN_NS}}}si")]

        raiz = _xml_hoja(libro, archivo, nombre_hoja)

        formatos = _formatos_xlsx(libro) if con_formatos else {}
        filas = defaultdict(dict)
        for celda in raiz.findall(".//m:sheetData/m:row/m:c", NS):
            referencia = celda.get("r", "")
            coincidencia = CELL_REF.fullmatch(referencia)
            if coincidencia is None:
                raise ValueError(f"{archivo}, {nombre_hoja}: referencia de celda inválida {referencia!r}")

            columna, numero_fila = coincidencia.groups()
            tipo = celda.get("t", "n")
            valor_xml = celda.find("m:v", NS)
            if tipo == "inlineStr":
                texto = celda.find("m:is", NS)
                valor = "".join(texto.itertext()) if texto is not None else ""
            elif valor_xml is None:
                valor = ""
            elif tipo == "s":
                indice = valor_xml.text or ""
                if not indice.isdecimal() or int(indice) >= len(cadenas):
                    raise ValueError(f"{archivo}, {nombre_hoja}!{referencia}: texto inválido")
                valor = cadenas[int(indice)]
            else:
                valor = valor_xml.text or ""

            if con_formatos:
                estilo = celda.get("s", "0")
                indice = int(estilo) if estilo.isdecimal() else None
                num_fmt_id, codigo = formatos.get(indice, (None, None))
                valor = CeldaXlsx(valor, tipo, num_fmt_id, codigo)
            filas[int(numero_fila)][columna] = valor

    return filas


def numero(valor, archivo, fila, columna):
    try:
        decimal = Decimal(valor)
    except InvalidOperation as error:
        raise ValueError(f"{archivo}, {columna}{fila}: número inválido {valor!r}") from error
    if not decimal.is_finite() or decimal != decimal.to_integral_value():
        raise ValueError(f"{archivo}, {columna}{fila}: se esperaba un conteo entero")
    return int(decimal)


def verificar_seguimiento(contenido, filas, reglas):
    """Compara el archivo y los valores originales de Base!A:C con el corte."""
    valores = [
        [n, *(celdas.get(c, "") for c in "ABC")]
        for n, celdas in sorted(filas.items())
        if any(celdas.get(c) for c in "ABC")
    ]
    huellas = {
        "archivo_sha256": sha256(contenido).hexdigest(),
        "base_sha256": sha256(json.dumps(valores, separators=(",", ":")).encode()).hexdigest(),
    }
    if reglas is None:
        estado = "sin_referencia"
    elif huellas["base_sha256"] != reglas["base_sha256"]:
        estado = "base_distinta"
    elif huellas["archivo_sha256"] != reglas["archivo_sha256"]:
        estado = "archivo_distinto_base_igual"
    else:
        estado = "identico"
    return {"estado": estado, **huellas}


def leer_base(archivo, filas):
    if [filas[1].get(columna) for columna in ("A", "B", "C")] != [
        "Usuario", "AREA", "Personal"
    ]:
        raise ValueError(f"{archivo}: encabezados inesperados en Base")

    personas = defaultdict(set)
    for fila, celdas in filas.items():
        if fila == 1 or not celdas.get("A", "").strip():
            continue
        personas[celdas["A"].strip()].add(celdas.get("C", "").strip())
    return personas


# Correspondencia numérica observada en el piloto. C se llama distinto en SAP.
CAMPOS_CONTROL = {
    "C": ("REPOSICION", "recepcion"),
    "D": ("PICKING", "picking"),
    "E": ("PACKING", "packing"),
    "F": ("MANTENIMIENTO", "mantenimiento"),
    "G": ("TOTAL", "suma_componentes"),
}


def leer_control(archivo, *, contenido=None):
    filas = leer_hoja(archivo, "ZLP_70", contenido=contenido)
    encabezados = {"A": "USUARIO", "H": "ALMACEN"}
    encabezados.update({col: nombre for col, (nombre, _) in CAMPOS_CONTROL.items()})
    for col, nombre in encabezados.items():
        if filas.get(1, {}).get(col) != nombre:
            raise ValueError(f"{archivo}, ZLP_70!{col}1: se esperaba {nombre!r}")

    control = {}
    for fila, celdas in filas.items():
        if fila == 1 or not any(v.strip() for v in celdas.values()):
            continue
        codigo = celdas.get("A", "").strip()
        centro = celdas.get("H", "").strip()
        if not codigo:
            raise ValueError(f"{archivo}, ZLP_70!A{fila}: falta el código SAP")
        if centro not in REPORTES_PILOTO:
            raise ValueError(f"{archivo}, ZLP_70!H{fila}: centro inesperado {centro!r}")
        clave = (centro, codigo)
        if clave in control:
            anterior = control[clave]["fila"]
            raise ValueError(f"{archivo}, ZLP_70!A{fila}: {clave} repetido desde A{anterior}")
        control[clave] = {
            "fila": fila,
            "codigo_original": celdas["A"],
            "centro_original": celdas["H"],
            **{col: numero(celdas.get(col, ""), archivo, fila, f"ZLP_70!{col}")
               for col in CAMPOS_CONTROL},
        }
    if not control:
        raise ValueError(f"{archivo}: ZLP_70 sin filas de control")
    return control


def comparar_seguimiento(filas, archivo, *, solo_origen=False, contenido=None):
    """Contrasta las claves en ambas direcciones y los valores de C:G."""
    control = leer_control(archivo, contenido=contenido)
    sap = {
        (r["centro"], r["codigo_sap"]): r
        for r in filas if solo_origen or r["categoria"] == "MP"
    }
    centros = {
        centro: {"filas_seguimiento": 0, "total_seguimiento": None,
                 "coincidencias": 0, "solo_en_sap": [], "solo_en_seguimiento": [],
                 "diferencias": []}
        for centro in REPORTES_PILOTO
    }
    for clave in sorted(sap.keys() | control.keys()):
        centro, codigo = clave
        resultado = centros[centro]
        origen = sap.get(clave)
        referencia = control.get(clave)
        detalle = {"codigo_sap": codigo}
        if origen is not None:
            detalle.update(archivo_sap=origen["archivo"], fila_sap=origen["fila"],
                           codigo_sap_original=origen["codigo_sap_original"])
        if referencia is None:
            resultado["solo_en_sap"].append(detalle)
            continue
        resultado["filas_seguimiento"] += 1
        resultado["total_seguimiento"] = (resultado["total_seguimiento"] or 0) + referencia["G"]
        detalle.update(fila_seguimiento=referencia["fila"],
                       codigo_seguimiento_original=referencia["codigo_original"],
                       centro_seguimiento_original=referencia["centro_original"])
        if origen is None:
            resultado["solo_en_seguimiento"].append(detalle)
            continue
        cambios = {
            campo: {"sap": origen[campo], "seguimiento": referencia[col],
                    "celda_seguimiento": f"ZLP_70!{col}{referencia['fila']}"}
            for col, (_, campo) in CAMPOS_CONTROL.items()
            if origen[campo] != referencia[col]
        }
        if cambios:
            resultado["diferencias"].append({**detalle, "campos": cambios})
        else:
            resultado["coincidencias"] += 1

    return {"archivo": archivo.name, "hoja": "ZLP_70",
            "alcance_sap": "todas las filas" if solo_origen else "filas MP",
            "centros": centros}


def leer_reporte_sap(archivo, centro):
    """Lee el reporte con el código original y su forma normalizada para cruces."""
    filas = leer_hoja(archivo, "Sheet1")
    encabezados = [
        "Usuario", "Nombre", "Recepción", "Picking", "Packing",
        "Mantenimiento", "Total",
    ]
    fila_encabezados = filas.get(1, {})
    for columna, esperado in zip("ABCDEFG", encabezados):
        encontrado = fila_encabezados.get(columna)
        if encontrado != esperado:
            raise ValueError(
                f"{archivo}, Sheet1!{columna}1: encabezado esperado {esperado!r}, "
                f"encontrado {encontrado!r}"
            )

    registros = []
    filas_por_codigo = {}
    for fila in sorted(filas):
        if fila == 1:
            continue
        celdas = filas[fila]
        codigo_original = celdas.get("A", "")
        codigo = codigo_original.strip()
        if not codigo:
            raise ValueError(f"{archivo}, Sheet1!A{fila}: falta el código SAP")
        if codigo in filas_por_codigo:
            raise ValueError(
                f"{archivo}, Sheet1!A{fila}: código SAP duplicado {codigo!r} "
                f"(primera aparición en A{filas_por_codigo[codigo]})"
            )
        filas_por_codigo[codigo] = fila

        componentes = [
            numero(celdas.get(columna, ""), archivo, fila, f"Sheet1!{columna}")
            for columna in ACTIVIDADES
        ]
        registros.append({
            "archivo": archivo.name,
            "fila": fila,
            "centro": centro,
            "codigo_sap": codigo,
            "codigo_sap_original": codigo_original,
            "nombre_sap": celdas.get("B", ""),
            "recepcion": componentes[0],
            "picking": componentes[1],
            "packing": componentes[2],
            "mantenimiento": componentes[3],
            "total_sap": numero(celdas.get("G", ""), archivo, fila, "Sheet1!G"),
        })
    return registros


def conciliar_totales_reporte(archivo, centro):
    """Compara el total publicado con la suma de actividades de cada fila."""
    registros = leer_reporte_sap(archivo, centro)
    for registro in registros:
        suma_componentes = (
            registro["recepcion"]
            + registro["picking"]
            + registro["packing"]
            + registro["mantenimiento"]
        )
        registro["suma_componentes"] = suma_componentes
        registro["total_difiere"] = registro["total_sap"] != suma_componentes
    return registros


def clasificar_filas(registros, kits):
    for registro in registros:
        codigo = registro["codigo_sap"]
        if codigo in kits:
            categoria, motivo = "Kits", "Kits"
        elif codigo.startswith("SPT"):
            categoria, motivo = "MP", None
        elif codigo.startswith("SP"):
            categoria, motivo = "Honda", "personal Honda"
        else:
            fila = registro["fila"]
            raise ValueError(f"{registro['archivo']}, Sheet1!A{fila}: prefijo SAP desconocido {codigo!r}")

        registro["categoria"] = categoria
        registro["motivo_exclusion"] = motivo


def resolver_asignacion_base(codigo, candidatos, correcciones):
    personas = {persona for persona in candidatos if persona}
    if codigo in correcciones:
        persona = correcciones[codigo]
        if persona not in personas:
            raise ValueError(f"La corrección de {codigo} no figura en Base")
        return persona, "correccion_confirmada"
    if len(personas) == 1:
        return next(iter(personas)), "asignado"
    if personas:
        return None, "conflicto"
    return None, "sin_asignacion"


def resumir_origen(filas):
    return {
        "filas_origen": len(filas),
        "total_sap_origen": sum(fila["total_sap"] for fila in filas),
        "suma_componentes_origen": sum(fila["suma_componentes"] for fila in filas),
        "filas_con_diferencia_total": sum(fila["total_difiere"] for fila in filas),
    }


def resumir_productividad(filas):
    mp = [fila for fila in filas if fila["categoria"] == "MP"]
    return {
        **resumir_origen(filas),
        "filas_mp": len(mp),
        "filas_honda": sum(fila["categoria"] == "Honda" for fila in filas),
        "filas_kits": sum(fila["categoria"] == "Kits" for fila in filas),
        "suma_componentes_mp": sum(fila["suma_componentes"] for fila in mp),
        "codigos_mp_sin_asignacion_unica": [
            fila["codigo_sap"] for fila in mp if fila["persona_base"] is None
        ],
        "codigos_mp_sin_asignacion": [
            fila["codigo_sap"] for fila in mp if fila["estado_asignacion_base"] == "sin_asignacion"
        ],
        "codigos_mp_en_conflicto": [
            fila["codigo_sap"] for fila in mp if fila["estado_asignacion_base"] == "conflicto"
        ],
    }


def asignar_personas(registros, base, correcciones):
    for registro in registros:
        if registro["categoria"] != "MP":
            registro["persona_base"] = None
            registro["personas_base_originales"] = []
            registro["estado_asignacion_base"] = None
            continue
        codigo = registro["codigo_sap"]
        candidatos = base.get(codigo, set())
        persona, estado = resolver_asignacion_base(codigo, candidatos, correcciones)
        registro["personas_base_originales"] = sorted(candidatos)
        registro["persona_base"] = persona
        registro["estado_asignacion_base"] = estado


def conciliar(directorio, fecha=FECHA_PILOTO, seguimiento=SEGUIMIENTO_PILOTO,
              reportes=REPORTES_PILOTO, *, solo_origen=False, comparar=False):
    archivo_base = directorio / seguimiento
    reglas = REGLAS_POR_CORTE.get((fecha, archivo_base.name))
    if not solo_origen and reglas is None:
        raise ValueError(
            f"Falta confirmar Base, Kits y correcciones para {fecha} con {archivo_base.name}. "
            "Para revisar los extractos sin guardar, usa productividad.py --solo-origen."
        )
    rutas = {centro: directorio / archivo for centro, archivo in reportes.items()}
    if rutas["3001"].samefile(rutas["3005"]):
        raise ValueError("Se indicó el mismo archivo SAP para 3001 y 3005.")
    contenido = archivo_base.read_bytes()
    filas_base = leer_hoja(archivo_base, "Base", contenido=contenido)
    base = leer_base(archivo_base, filas_base)
    verificacion = verificar_seguimiento(contenido, filas_base, reglas)
    if not solo_origen and verificacion["estado"] == "base_distinta":
        raise ValueError(
            f"{archivo_base}: cambió Base!A:C respecto a la referencia de {fecha}. "
            "Revisa el corte con --solo-origen antes de confirmar las asignaciones."
        )
    registros = []
    resumen = {}
    for centro, archivo in rutas.items():
        filas = conciliar_totales_reporte(archivo, centro)
        if solo_origen:
            resumen[centro] = {"archivo": archivo.name, **resumir_origen(filas)}
        else:
            clasificar_filas(filas, reglas["kits"])
            asignar_personas(filas, base, reglas["correcciones"])
            resumen[centro] = resumir_productividad(filas)
        registros.extend(filas)
    resultado = {
        "fecha_referencia": fecha.isoformat(),
        "fecha_referencia_origen": archivo_base.name if reglas else "fecha indicada en --fecha",
        "seguimiento": archivo_base.name,
        "verificacion_seguimiento": verificacion,
        "resumen": resumen,
        "filas": registros,
    }
    if comparar:
        resultado["comparacion"] = comparar_seguimiento(
            registros, archivo_base, solo_origen=solo_origen, contenido=contenido,
        )
    return resultado


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    argumentos_corte(parser)
    parser.add_argument("--solo-origen", action="store_true",
                        help="Revisa SAP y la estructura de Base sin asignar personas ni calcular MP.")
    parser.add_argument("--comparar-seguimiento", action="store_true",
                        help="Contrasta por centro y código las columnas C:G de ZLP_70.")
    parser.add_argument("--detalle", action="store_true", help="Incluye las filas de origen")
    argumentos = parser.parse_args()
    try:
        fecha, seguimiento, reportes = entradas_corte(vars(argumentos))
        resultado = conciliar(argumentos.data_dir, fecha, seguimiento, reportes,
                              solo_origen=argumentos.solo_origen,
                              comparar=argumentos.comparar_seguimiento)
    except (OSError, BadZipFile, ValueError) as error:
        parser.error(str(error))
    if not argumentos.detalle:
        del resultado["filas"]
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
