"""Consulta de los cortes archivados y sus hojas vigentes."""

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.http import QueryDict
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from .acceso import PERMISO_VER_INGESTA
from .models import ArchivoOrigen, CargaOrigen, HojaVigente
from .movimientos import indice_columna
from .productividad import leer_hoja


def filas_en_crudo(hoja, consulta, numero_pagina):
    archivo = hoja.archivo
    filas = leer_hoja(archivo.nombre, hoja.nombre, contenido=bytes(archivo.contenido))
    columnas = sorted({columna for fila in filas.values() for columna in fila}, key=indice_columna)
    termino = consulta.casefold()
    coincidencias = [
        numero for numero, celdas in sorted(filas.items())
        if numero != hoja.fila_encabezado
        and (not termino or any(termino in valor.casefold() for valor in celdas.values()))
    ]
    pagina = Paginator(coincidencias, 50).get_page(numero_pagina)
    return {
        "pagina": pagina,
        "encabezados": [hoja.encabezados.get(columna, "") for columna in columnas],
        "filas": [(numero, [filas[numero].get(columna, "") for columna in columnas])
                  for numero in pagina],
    }


@never_cache
@login_required
@require_safe
def consultar_ingesta(request):
    if not request.user.has_perm(PERMISO_VER_INGESTA):
        raise PermissionDenied

    cortes = list(CargaOrigen.objects.order_by("-corte").values_list("corte", flat=True).distinct())
    contexto = {"cortes": cortes}
    if not cortes:
        return render(request, "consulta_ingesta.html", contexto)

    fecha = request.GET.get("corte") or cortes[0].isoformat()
    corte = next((corte for corte in cortes if corte.isoformat() == fecha), None)
    contexto["corte"] = corte
    if corte is None:
        return render(request, "consulta_ingesta.html", contexto, status=404)

    filtros = QueryDict(mutable=True)
    filtros["corte"] = fecha
    hojas = list(
        HojaVigente.objects.filter(corte=corte).order_by("nombre")
        .select_related("hoja__archivo").defer("hoja__archivo__contenido")
    )
    nombre = request.GET.get("hoja")
    seleccion = next((vigente.hoja for vigente in hojas if vigente.nombre == nombre), None)
    contexto.update(hojas=hojas, hoja=seleccion, filtros=filtros)
    if seleccion is None:
        contexto.update(
            hoja_no_disponible=bool(nombre),
            archivos=ArchivoOrigen.objects.filter(cargas__corte=corte)
            .defer("contenido").distinct().order_by("nombre", "pk"),
        )
    else:
        consulta = request.GET.get("q", "")
        filtros["hoja"] = seleccion.nombre
        if consulta:
            filtros["q"] = consulta
        contexto["consulta"] = consulta
        try:
            contexto.update(filas_en_crudo(seleccion, consulta, request.GET.get("pagina")))
        except ValueError:
            contexto["error_lectura"] = True

    return render(request, "consulta_ingesta.html", contexto)
