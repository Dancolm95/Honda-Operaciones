"""Consulta de los valores e íconos archivados de MOVIMIENTOS."""

from collections import Counter

from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.http import Http404, QueryDict
from django.shortcuts import get_object_or_404, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from .acceso import PERMISO_VER_MOVIMIENTOS
from .models import ArchivoMovimientos
from .movimientos import COLUMNA_CENTRO, ESQUEMAS, indice_columna


def resumen_archivo(archivo):
    columna = COLUMNA_CENTRO[archivo.columnas]
    centros = Counter(fila["celdas"][columna] for fila in archivo.filas)
    return {"archivo": archivo, "centros": sorted(centros.items())}


def filas_para_consulta(archivos, consulta):
    termino = consulta.casefold()
    for archivo in archivos:
        columna = COLUMNA_CENTRO[archivo.columnas]
        for fila in archivo.filas:
            celdas = fila["celdas"]
            orden, posicion = celdas["A"], celdas["B"]
            if termino in orden.casefold() or termino in posicion.casefold():
                yield {
                    "archivo": archivo, "numero": fila["fila"],
                    "orden": orden, "posicion": posicion, "centro": celdas[columna],
                }


@never_cache
@login_required
@permission_required(PERMISO_VER_MOVIMIENTOS, raise_exception=True)
@require_safe
def consultar_movimientos(request, archivo_id=None):
    archivos = ArchivoMovimientos.objects.defer("contenido").order_by("nombre", "pk")
    archivo = None
    if archivo_id is not None:
        archivo = get_object_or_404(archivos, pk=archivo_id)
        archivos = [archivo]

    consulta = request.GET.get("q", "")
    contexto = {"archivo": archivo, "consulta": consulta}
    if archivo is None and not consulta:
        contexto["resumenes"] = [resumen_archivo(origen) for origen in archivos]
    else:
        filtros = QueryDict(mutable=True)
        if consulta:
            filtros["q"] = consulta
        coincidencias = list(filas_para_consulta(archivos, consulta))
        contexto.update(
            pagina=Paginator(coincidencias, 50).get_page(request.GET.get("pagina")),
            filtros=filtros,
        )
        if archivo is not None:
            contexto["cargas"] = archivo.cargas.count()

    return render(request, "movimientos.html", contexto)


@never_cache
@login_required
@permission_required(PERMISO_VER_MOVIMIENTOS, raise_exception=True)
@require_safe
def detalle_movimiento(request, archivo_id, numero):
    archivo = get_object_or_404(ArchivoMovimientos.objects.defer("contenido"), pk=archivo_id)
    fila = next((fila for fila in archivo.filas if fila["fila"] == numero), None)
    if fila is None:
        raise Http404
    esquema = ESQUEMAS[str(archivo.columnas)]
    celdas = [
        (columna, esquema[columna], fila["celdas"][columna], fila["iconos"].get(columna))
        for columna in sorted(esquema, key=indice_columna)
    ]
    return render(request, "detalle_movimiento.html", {
        "archivo": archivo, "numero": numero, "celdas": celdas,
    })
