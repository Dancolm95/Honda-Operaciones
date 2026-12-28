"""Resúmenes de solo lectura para el inicio."""

import logging

from django.db import DatabaseError
from django.db.models import Count, Max
from django.urls import reverse

from .acceso import (
    PERMISO_ARCHIVAR, PERMISO_VER_INGESTA, PERMISO_VER_MOVIMIENTOS, PERMISO_VER_TABLERO,
    permisos_productividad,
)
from .metas_local import INDICADORES, parametros_del_dia
from .models import (
    ArchivoMovimientos, CargaOrigen, CargaTablero, CierreProductividad, EstadoHoja,
    HojaVigente, ReporteProductividad,
)
from .tablero import (
    BASE, EXPORTACION, conjuntos_vigentes, leer_corte_diario, resultado_local,
    resultado_local_diario, ultimo_corte,
)


logger = logging.getLogger(__name__)
EN_USO = ("En uso", "activa", "la usa Productividad")
CONTROL = ("Control", "categoria", "control de conteos de Movimientos, sin clasificar")
POR_CONFIRMAR = (EstadoHoja.POR_CONFIRMAR, "inactiva", "cargada, sin regla aprobada todavía")
SIN_CARGAR = ("Sin cargar", "excluida", "ausente en el último corte")
FUENTES_LIBRO = (
    ("Productividad", ("Base", "ZLP_70"), EN_USO),
    ("Movimientos", ("LT22",), CONTROL),
    ("Pendientes", ("LRF1",), POR_CONFIRMAR),
    ("Packing", ("ZLP_99",), POR_CONFIRMAR),
    ("Exportación", ("ZLP_75", "ZLP_55"), POR_CONFIRMAR),
    ("Áreas", ("Local", "Hub", "Recepcion"), POR_CONFIRMAR),
)


def resumen_productividad():
    cierre = (CierreProductividad.objects.order_by("-fecha_operativa", "-pk")
              .values("pk", "fecha_operativa").first())
    if cierre is None:
        return {"corte": None}
    return {
        "corte": cierre["fecha_operativa"],
        "activos": ReporteProductividad.objects.filter(cierre_id=cierre["pk"], activo=True).count(),
    }


def resumen_libro():
    cortes = list(CargaOrigen.objects.order_by("-corte").values_list("corte", flat=True).distinct())
    corte = cortes[0] if cortes else None
    hojas = set(HojaVigente.objects.filter(corte=corte).values_list("nombre", flat=True)) if corte else set()
    return {"cortes": cortes, "corte": corte, "hojas": hojas}


def resumen_movimientos():
    return ArchivoMovimientos.objects.aggregate(archivos=Count("pk"), importado=Max("registrado_en"))


def ultima_importacion_diaria(corte):
    sap = CierreProductividad.objects.filter(fecha_operativa=corte).aggregate(
        inicial=Max("importado_en"), ultima=Max("cargas__registrada_en"),
    )
    crudos = (CargaTablero.objects.filter(corte=corte).exclude(archivo__tipo=BASE)
              .aggregate(ultima=Max("registrada_en")))
    return max(fecha for fecha in (*sap.values(), crudos["ultima"]) if fecha is not None)


def ultimo_diario_completo():
    # Sin RESUMEN EXPORTACION un día nunca puede estar completo, incluso si hay cierre SAP.
    fechas = (CargaTablero.objects.filter(archivo__tipo=EXPORTACION)
              .order_by("-corte").values_list("corte", flat=True).distinct())
    for corte in fechas:
        resultado = leer_corte_diario(corte)
        if resultado["estado"] == "carga completa":
            return {"corte": corte, "resultado": resultado}
    return {"corte": None}


def resumen_diario():
    diario = ultimo_diario_completo()
    reciente = ultimo_corte()
    corte = diario["corte"]
    return {
        **diario,
        "importacion": ultima_importacion_diaria(corte) if corte else None,
        "incompleto": reciente if reciente and (corte is None or reciente > corte) else None,
    }


def resumen_local():
    conjunto = conjuntos_vigentes().order_by("-corte", "-hora").first()
    if conjunto is None:
        fechas = (CierreProductividad.objects.order_by("-fecha_operativa")
                  .values_list("fecha_operativa", flat=True).distinct())
        diario = {"corte": None}
        for corte in fechas:
            resultado = resultado_local_diario(corte)
            if resultado["estado"] == "carga completa":
                diario = {"corte": corte, "resultado": resultado}
                break
        if diario["corte"] is None:
            return diario
        return {
            "corte": diario["corte"], "resultado": diario["resultado"],
            "importacion": diario["resultado"]["importacion"],
        }
    resultado = resultado_local(conjunto)
    metas, proyecciones = parametros_del_dia(conjunto.corte)
    return {
        "corte": conjunto.corte, "hora": conjunto.hora,
        "importacion": conjunto.intentos.aggregate(ultima=Max("registrada_en"))["ultima"],
        "resultado": resultado,
        "indicadores": [
            {"nombre": clave.capitalize(), "real": resultado[clave],
             "meta": metas[clave]["valor"], "proyeccion": proyecciones[conjunto.hora][clave]["valor"]}
            for clave in INDICADORES
        ],
    }


def consultar_resumen(consulta, *args):
    try:
        return consulta(*args)
    except (DatabaseError, CierreProductividad.MultipleObjectsReturned, ValueError, OSError):
        logger.exception("No se pudo consultar %s para el inicio", consulta.__name__)
        return None


def fuentes_libro(libro):
    grupos = []
    for modulo, nombres, estado_cargado in FUENTES_LIBRO:
        filas = []
        for nombre in nombres:
            if nombre in libro["hojas"]:
                url = reverse("consultar_ingesta", query={"corte": libro["corte"], "hoja": nombre})
                estado = estado_cargado
            else:
                url = None
                estado = SIN_CARGAR
            filas.append((nombre, url, *estado))
        grupos.append((modulo, filas))
    return grupos


def contexto_panel(usuario):
    permisos = permisos_productividad(usuario)
    puede_archivar = usuario.has_perm(PERMISO_ARCHIVAR)
    puede_ver_ingesta = usuario.has_perm(PERMISO_VER_INGESTA)
    puede_ver_movimientos = usuario.has_perm(PERMISO_VER_MOVIMIENTOS)
    puede_ver_tablero = usuario.is_active and (usuario.is_staff or usuario.has_perm(PERMISO_VER_TABLERO))
    puede_cargar_tablero = usuario.is_active and usuario.is_staff
    tiene_acceso = (
        bool(permisos) or puede_archivar or puede_ver_ingesta or puede_ver_movimientos or puede_ver_tablero
    )
    contexto = {
        "usuario": usuario.get_username(), "permisos": permisos,
        "puede_archivar": puede_archivar, "puede_ver_ingesta": puede_ver_ingesta,
        "puede_ver_movimientos": puede_ver_movimientos, "puede_ver_tablero": puede_ver_tablero,
        "puede_cargar_tablero": puede_cargar_tablero, "tiene_acceso": tiene_acceso,
    }
    if puede_ver_tablero:
        contexto["recepcion"] = consultar_resumen(resumen_diario)
        contexto["local"] = consultar_resumen(resumen_local)
    if permisos:
        contexto["productividad"] = consultar_resumen(resumen_productividad)
    if puede_ver_ingesta:
        libro = consultar_resumen(resumen_libro)
        contexto["libro"] = libro
        if libro is not None:
            contexto["fuentes"] = fuentes_libro(libro)
    if puede_ver_movimientos:
        contexto["movimientos"] = consultar_resumen(resumen_movimientos)
    return contexto
