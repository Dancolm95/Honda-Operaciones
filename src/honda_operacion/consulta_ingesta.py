"""Consulta de los cortes archivados y sus versiones de hoja."""

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, ROUND_DOWN, ROUND_HALF_UP, localcontext
from itertools import chain, groupby

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.http import QueryDict
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from .acceso import PERMISO_VER_INGESTA
from .models import ArchivoOrigen, CargaOrigen, HojaOrigen, HojaVigente
from .movimientos import ESQUEMAS, indice_columna
from .productividad import leer_combinadas, leer_hoja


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


@dataclass
class Bloque:
    inicio: int
    fin: int
    filas: list[int]
    con_encabezados: bool
    titulo: str | None


def bloques_del_tramo(numeros, valores, encabezado, combinadas):
    columnas = sorted({columna for numero in numeros for columna in valores[numero]}, key=indice_columna)
    primera, ultima = columnas[0], columnas[-1]
    inicio, datos, con_encabezados, titulo = numeros[0], [], False, None
    for numero in numeros:
        celdas = valores[numero]
        es_titulo = len(celdas) == 1 and f"{primera}{numero}:{ultima}{numero}" in combinadas
        es_encabezado = celdas == encabezado
        # El encabezado que sigue a un título describe el mismo bloque.
        if numero > inicio and (es_titulo or (es_encabezado and (datos or con_encabezados))):
            yield Bloque(inicio, numero - 1, datos, con_encabezados, titulo)
            inicio, datos, con_encabezados, titulo = numero, [], False, None
        if es_titulo:
            titulo = next(iter(celdas.values()))
        elif es_encabezado:
            con_encabezados = True
        else:
            datos.append(numero)
    yield Bloque(inicio, numeros[-1], datos, con_encabezados, titulo)


def detectar_bloques(filas, fila_encabezado, combinadas):
    valores = {
        numero: {columna: celda.valor for columna, celda in fila.items() if celda.valor != ""}
        for numero, fila in filas.items()
    }
    encabezado = valores.get(fila_encabezado, {})
    numeros = sorted(numero for numero, fila in valores.items() if fila)
    # La diferencia entre el número de fila y su índice se mantiene en un tramo contiguo.
    for _, tramo in groupby(enumerate(numeros), key=lambda par: par[1] - par[0]):
        yield from bloques_del_tramo([numero for _, numero in tramo], valores, encabezado, combinadas)


def opciones_bloques(bloques):
    opciones = []
    fin_anterior = None
    for numero, bloque in enumerate(bloques, 1):
        rango = f"fila {bloque.inicio}"
        if bloque.inicio < bloque.fin:
            rango = f"filas {bloque.inicio}–{bloque.fin}"
        etiqueta = f"Bloque {numero} · {rango}"
        if fin_anterior is not None and fin_anterior + 1 < bloque.inicio:
            primera_omitida, ultima_omitida = fin_anterior + 1, bloque.inicio - 1
            if primera_omitida == ultima_omitida:
                etiqueta += f" · se omite {primera_omitida}"
            else:
                etiqueta += f" · se omiten {primera_omitida}–{ultima_omitida}"
        opciones.append((numero, etiqueta))
        fin_anterior = bloque.fin
    return opciones


def elegir_bloque(bloques, numero):
    try:
        indice = int(numero)
    except (TypeError, ValueError):
        indice = 0
    if 1 <= indice <= len(bloques):
        return indice
    return next((i for i, bloque in enumerate(bloques, 1) if bloque.filas), 1 if bloques else 0)


def coincide_fila(fila, formatos, termino):
    return any(termino in valor.casefold() for valor in chain(
        (celda.valor for celda in fila.values()), formatos.values(),
    ))


def filas_para_consulta(hoja, corte, consulta, numero_pagina, numero_bloque=None):
    archivo = hoja.archivo
    contenido = bytes(archivo.contenido)
    filas = leer_hoja(archivo.nombre, hoja.nombre, contenido=contenido, con_formatos=True)
    combinadas = set(leer_combinadas(archivo.nombre, hoja.nombre, contenido=contenido))
    bloques = list(detectar_bloques(filas, hoja.fila_encabezado, combinadas))
    elegido = elegir_bloque(bloques, numero_bloque)
    bloque = bloques[elegido - 1] if elegido else None
    numeros = bloque.filas if bloque else []
    opciones = opciones_bloques(bloques) if len(bloques) > 1 else []

    lt22_aprobada = hoja.nombre == "LT22" and HUELLAS_LT22.get(corte) == hoja.sha256
    usar_movimientos = bool(lt22_aprobada and bloque and bloque.con_encabezados)
    if bloque and bloque.con_encabezados:
        encabezados = ENCABEZADOS_MOVIMIENTOS if usar_movimientos else hoja.encabezados
        usadas = {columna for numero in numeros for columna in filas[numero]} | encabezados.keys()
    else:
        usadas = {columna for numero in numeros for columna, celda in filas[numero].items() if celda.valor != ""}
        encabezados = {columna: columna for columna in usadas}
    columnas = sorted(usadas, key=indice_columna)

    notas = NOTAS_CONFIRMACION_LT22 if usar_movimientos else {}
    formatos_lt22 = FORMATOS_LT22 if lt22_aprobada else {}
    formatos_por_fila = {}
    for numero in chain.from_iterable(bloque.filas for bloque in bloques):
        formatos = {}
        for columna, celda in filas[numero].items():
            if columna in formatos_lt22:
                texto = formatos_lt22[columna](celda.valor)
            else:
                texto = formato_declarado(celda)
            if texto is not None:
                formatos[columna] = texto
        formatos_por_fila[numero] = formatos

    termino = consulta.casefold()
    coincidencias = [
        numero for numero in numeros
        if not termino or coincide_fila(filas[numero], formatos_por_fila[numero], termino)
    ]
    otros_con_coincidencias = []
    if termino and not coincidencias:
        otros_con_coincidencias = [
            (indice, etiqueta) for indice, etiqueta in opciones if indice != elegido and any(
                coincide_fila(filas[numero], formatos_por_fila[numero], termino)
                for numero in bloques[indice - 1].filas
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
        "bloque_elegido": elegido,
        "opciones_bloques": opciones,
        "otros_con_coincidencias": otros_con_coincidencias,
        "encabezados_movimientos": usar_movimientos,
        "encabezados": [(encabezados.get(columna, ""), notas.get(columna)) for columna in columnas],
        "titulo_filas": bloque.titulo if bloque and bloque.titulo else (
            "Filas del archivo" if usar_movimientos else "Filas en crudo"
        ),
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
    vigente = next((actual.hoja for actual in hojas if actual.nombre == nombre), None)
    seleccion = vigente
    version = request.GET.get("version")
    if vigente is not None:
        anteriores = (
            HojaOrigen.objects.filter(cargas__corte=corte, nombre=nombre).exclude(pk=vigente.pk)
            .select_related("archivo").defer("archivo__contenido").distinct().order_by("-pk")
        )
        contexto["versiones"] = [vigente, *anteriores]
        contexto["vigente"] = vigente
        if version:
            seleccion = next((hoja for hoja in contexto["versiones"] if str(hoja.pk) == version), None)
            if seleccion is not None and seleccion != vigente:
                filtros["version"] = version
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
            contexto.update(filas_para_consulta(
                seleccion, corte, consulta, request.GET.get("pagina"), request.GET.get("bloque"),
            ))
            if contexto["opciones_bloques"]:
                filtros["bloque"] = contexto["bloque_elegido"]
        except ValueError:
            contexto["error_lectura"] = True

    return render(request, "consulta_ingesta.html", contexto, status=404 if version and seleccion is None else 200)
