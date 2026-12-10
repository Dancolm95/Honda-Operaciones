"""Resúmenes de solo lectura para el inicio."""

import logging

from django.db import DatabaseError
from django.db.models import Count, Max
from django.urls import reverse

from .acceso import (
    PERMISO_ARCHIVAR, PERMISO_VER_INGESTA, PERMISO_VER_MOVIMIENTOS, permisos_productividad,
)
from .models import ArchivoMovimientos, CargaOrigen, CierreProductividad, HojaVigente, ReporteProductividad


logger = logging.getLogger(__name__)
MODULOS_LIBRO = (
    ("Pendientes", ("LRF1",)),
    ("Packing", ("ZLP_99",)),
    ("Exportación", ("ZLP_75", "ZLP_55")),
    ("Áreas", ("Local", "Hub", "Recepcion")),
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
    corte = CargaOrigen.objects.aggregate(corte=Max("corte"))["corte"]
    hojas = set(HojaVigente.objects.filter(corte=corte).values_list("nombre", flat=True)) if corte else set()
    return {"corte": corte, "hojas": hojas}


def resumen_movimientos():
    return ArchivoMovimientos.objects.aggregate(archivos=Count("pk"), importado=Max("registrado_en"))


def consultar_resumen(consulta):
    try:
        return consulta()
    except DatabaseError:
        logger.exception("No se pudo consultar %s para el inicio", consulta.__name__)
        return None


def enlaces_hojas(libro):
    corte = {"corte": libro["corte"]} if libro and libro["corte"] else {}
    hojas = libro["hojas"] if libro else set()
    return [
        (modulo, [
            (nombre, reverse("consultar_ingesta", query={**corte, "hoja": nombre}), nombre in hojas)
            for nombre in nombres
        ])
        for modulo, nombres in MODULOS_LIBRO
    ]


def contexto_panel(usuario):
    permisos = permisos_productividad(usuario)
    puede_archivar = usuario.has_perm(PERMISO_ARCHIVAR)
    puede_ver_ingesta = usuario.has_perm(PERMISO_VER_INGESTA)
    puede_ver_movimientos = usuario.has_perm(PERMISO_VER_MOVIMIENTOS)
    tiene_acceso = bool(permisos) or puede_archivar or puede_ver_ingesta or puede_ver_movimientos
    contexto = {
        "usuario": usuario.get_username(), "permisos": permisos,
        "puede_archivar": puede_archivar, "puede_ver_ingesta": puede_ver_ingesta,
        "puede_ver_movimientos": puede_ver_movimientos, "tiene_acceso": tiene_acceso,
    }
    if permisos:
        contexto["productividad"] = consultar_resumen(resumen_productividad)
    if puede_ver_ingesta:
        libro = consultar_resumen(resumen_libro)
        contexto.update(libro=libro, modulos_libro=enlaces_hojas(libro))
    if puede_ver_movimientos:
        contexto["movimientos"] = consultar_resumen(resumen_movimientos)
    return contexto
