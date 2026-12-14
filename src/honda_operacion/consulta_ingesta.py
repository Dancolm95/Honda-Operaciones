"""Consulta de los cortes archivados y sus hojas vigentes."""

from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, ROUND_DOWN, ROUND_HALF_UP, localcontext
from itertools import chain

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.http import QueryDict
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from .acceso import PERMISO_VER_INGESTA
from .models import ArchivoOrigen, CargaOrigen, HojaVigente
from .movimientos import ESQUEMAS, indice_columna
from .productividad import leer_hoja


# La correspondencia se aprobó para estas hojas archivadas y sus cortes.
HUELLAS_LT22 = {
    date(2026, 12, 2): "5e0169d342f377c948b3312eb4a90f8f8ee0c9f85d8affd44f053f47be219ca6",
    date(2026, 12, 3): "62027cffbc69e7fbeda9457299099ceb22796ed9e5018887bd83673ef8c4c9dd",
}
ENCABEZADOS_MOVIMIENTOS = ESQUEMAS["69"]
NOTAS_CONFIRMACION_LT22 = {
    "R": "Primer campo · vacío en el archivo",
    "S": "Primer campo · 0 en el archivo",
    "U": "Segundo campo · fecha registrada",
    "V": "Segundo campo · hora registrada",
}
BASE_FECHA_EXCEL = date(1899, 12, 30)
DIAS_FECHA_MAXIMA = (date.max - BASE_FECHA_EXCEL).days
SEGUNDOS_POR_DIA = 86400
FORMATOS_FECHA = {14, 16, 17}
FORMATOS_HORA = {18, 19, 20, 21, 164}
FORMATOS_NUMERO = {1: ".0f", 2: ".2f", 9: ".0%", 10: ".2%"}


def hora_excel(valor):
    try:
        fraccion = Decimal(valor)
    except InvalidOperation:
        return None
    if not fraccion.is_finite() or not 0 <= fraccion < 1:
        return None
    return mostrar_hora(fraccion)


def mostrar_hora(fraccion, *, reiniciar_en_medianoche=False):
    segundos = int((fraccion * SEGUNDOS_POR_DIA).to_integral_value(rounding=ROUND_HALF_UP))
    if reiniciar_en_medianoche:
        segundos %= SEGUNDOS_POR_DIA
    horas, resto = divmod(segundos, 3600)
    minutos, segundos = divmod(resto, 60)
    return f"{horas:02d}:{minutos:02d}:{segundos:02d}"


def fecha_excel(valor):
    try:
        dias = int(valor)
    except ValueError:
        return None
    return mostrar_fecha(dias)


def mostrar_fecha(serial):
    if 61 <= serial < DIAS_FECHA_MAXIMA + 1:
        return (BASE_FECHA_EXCEL + timedelta(days=int(serial))).strftime("%d/%m/%Y")
    return None


FORMATOS_LT22 = {
    **{
        columna: hora_excel for columna, nombre in ENCABEZADOS_MOVIMIENTOS.items()
        if nombre.startswith("Hora ") and columna != "S"
    },
    "U": fecha_excel,
    "AT": fecha_excel,
    "AV": fecha_excel,
    "AW": fecha_excel,
}


def formato_declarado(celda):
    formato = celda.num_fmt_id
    if celda.tipo != "n" or not celda.valor:
        return None
    if formato not in FORMATOS_FECHA and formato not in FORMATOS_HORA and formato not in FORMATOS_NUMERO:
        return None

    try:
        numero = Decimal(celda.valor)
    except InvalidOperation:
        return None
    if not numero.is_finite():
        return None

    if formato in FORMATOS_FECHA:
        return mostrar_fecha(numero)
    if formato in FORMATOS_HORA:
        if numero < 0:
            return None
        fraccion = numero - numero.to_integral_value(rounding=ROUND_DOWN)
        return mostrar_hora(fraccion, reiniciar_en_medianoche=True)
    with localcontext() as contexto:
        contexto.rounding = ROUND_HALF_UP
        return format(numero, FORMATOS_NUMERO[formato])


def filas_para_consulta(hoja, corte, consulta, numero_pagina):
    archivo = hoja.archivo
    filas = leer_hoja(
        archivo.nombre, hoja.nombre, contenido=bytes(archivo.contenido), con_formatos=True,
    )
    columnas = sorted({columna for fila in filas.values() for columna in fila}, key=indice_columna)
    usar_movimientos = hoja.nombre == "LT22" and HUELLAS_LT22.get(corte) == hoja.sha256
    encabezados = ENCABEZADOS_MOVIMIENTOS if usar_movimientos else hoja.encabezados
    notas = NOTAS_CONFIRMACION_LT22 if usar_movimientos else {}
    formatos_lt22 = FORMATOS_LT22 if usar_movimientos else {}
    formatos_por_fila = {}
    for numero, celdas in filas.items():
        if numero == hoja.fila_encabezado:
            continue
        formatos = {}
        for columna, celda in celdas.items():
            if columna in formatos_lt22:
                texto = formatos_lt22[columna](celda.valor)
            else:
                texto = formato_declarado(celda)
            if texto is not None:
                formatos[columna] = texto
        formatos_por_fila[numero] = formatos

    termino = consulta.casefold()
    coincidencias = [
        numero for numero, celdas in sorted(filas.items())
        if numero != hoja.fila_encabezado and (
            not termino or any(
                termino in valor.casefold()
                for valor in chain(
                    (celda.valor for celda in celdas.values()), formatos_por_fila[numero].values(),
                )
            )
        )
    ]
    pagina = Paginator(coincidencias, 50).get_page(numero_pagina)
    filas_pagina = []
    for numero in pagina:
        fila, formatos = filas[numero], formatos_por_fila[numero]
        celdas = [
            (fila[columna].valor if columna in fila else "", formatos.get(columna))
            for columna in columnas
        ]
        filas_pagina.append((numero, celdas))
    return {
        "pagina": pagina,
        "encabezados_movimientos": usar_movimientos,
        "encabezados": [(encabezados.get(columna, ""), notas.get(columna)) for columna in columnas],
        "titulo_filas": "Filas del archivo" if usar_movimientos else "Filas en crudo",
        "filas": filas_pagina,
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
            contexto.update(filas_para_consulta(seleccion, corte, consulta, request.GET.get("pagina")))
        except ValueError:
            contexto["error_lectura"] = True

    return render(request, "consulta_ingesta.html", contexto)
