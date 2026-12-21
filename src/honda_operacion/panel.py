"""Resúmenes de solo lectura para el inicio."""

import logging

from django.db import DatabaseError
from django.db.models import Count, Max
from django.urls import reverse

from .acceso import (
    PERMISO_ARCHIVAR, PERMISO_VER_INGESTA, PERMISO_VER_MOVIMIENTOS, PERMISO_VER_TABLERO,
    permisos_productividad,
)
from .models import (
    ArchivoMovimientos, CargaOrigen, CierreProductividad, EstadoHoja, HojaVigente, ReporteProductividad,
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


def consultar_resumen(consulta):
    try:
        return consulta()
    except DatabaseError:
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
