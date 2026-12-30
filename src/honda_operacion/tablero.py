"""Lectura de crudos y cálculos fijos del tablero Local y Recepción."""

from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import BytesIO

from django.db import transaction
from django.db.models import Exists, Max, Min, OuterRef

from .consulta_ingesta import mostrar_fecha
from .metas_local import INDICADORES, parametros_del_dia
from .models import (
    HORAS, CargaTablero, CierreProductividad, ConjuntoHorario, IntentoHorario,
    ParametroFactura, ParametroLocal,
)
from .productividad import (
    REGLAS_POR_CORTE, asignar_personas, clasificar_filas, conciliar_totales_reporte,
    leer_base, leer_hoja, numero, resolver_asignacion_base,
)

CENTROS = ("3001", "3005")
PACKING = "PACKING NUEVO"
PENDIENTES = "PENDIENTES"
EXPORTACION = "RESUMEN EXPORTACION"
BASE = "Base"
CRUDOS = (*CENTROS, PACKING, PENDIENTES, EXPORTACION)
CAMPOS_CRUDOS = {
    "reporte_3001": "3001", "reporte_3005": "3005", "packing": PACKING,
    "pendientes": PENDIENTES, "exportacion": EXPORTACION,
}
SIN_ASIGNAR = "Sin asignar"
# specs/tablero/spec.md R11, confirmada por Daniel el 21-dic-2026.
KITS = {"SPT09567"}
ENCABEZADOS = {
    PACKING: dict(zip("ABCDEFGHIJKLMNOPQ", (
        "Transporte", "Nombre us. asig. DT", "Fecha de creación DT", "Dest. Mercancia",
        "Fecha cierre embalaje", "% Picking", "% Segregación", "Status Embalaje", "% Avance",
        "Numero de cajas", "Total repuestos", "Número de piezas", "Cantidad entregas",
        "Usuario cierra embalaje", "Nombre del transportista", "Agencia transporte",
        "Status global Trans.",
    ))),
    PENDIENTES: dict(zip("ABCDEFGHI", (
        "Número de orden de transporte", "Cola", "Prioridad orden transporte",
        "Clase de transporte", "Fecha creación", "Hora creación", "Tmp.planif.sist.WM",
        "Un.tiempo", "Centro",
    ))),
    EXPORTACION: dict(zip("ABCDEFGHIJKLMNOPQRS", (
        "Referencia", "Documento", "Nº de factura", "Documento compras", "ETA Honda",
        "Nro Bultos", "Nombre de proveedor", "Cant. Lineas", "Lineas Ingresadas",
        "Ctd.Ln. Pendientes", "% Avance Ln.", "Estatus Ln.", "Fecha inicio", "Fecha fin",
        "Cant. Pedido", "Cant. Entregado", "Cant. por entregar", "% Avance", "Tratado por",
    ))),
    BASE: {"A": "Usuario", "B": "AREA", "C": "Personal", "H": "Personal", "I": "Personal"},
}


def hoja_validada(archivo, hoja, columnas=None):
    filas = leer_hoja(archivo, hoja, con_formatos=True)
    for fila, celdas in filas.items():
        for columna, celda in celdas.items():
            if (columnas is None or columna in columnas) and celda.tipo == "e":
                raise ValueError(f"{archivo.name}, {hoja}!{columna}{fila}: error XLSX {celda.valor}")
    return {fila: {col: celda.valor for col, celda in celdas.items()
                   if columnas is None or col in columnas}
            for fila, celdas in filas.items()}


def fecha_presentacion(valor):
    valor = valor.strip()
    if not valor:
        return None
    try:
        serial = Decimal(valor)
    except InvalidOperation:
        pass
    else:
        if serial.is_finite():
            return mostrar_fecha(serial)
    for formato in ("%d/%m/%Y", "%d.%m.%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(valor, formato).strftime("%d/%m/%Y")
        except ValueError:
            continue
    return None


def decimal_celda(valor, archivo, fila, columna):
    try:
        cantidad = Decimal(valor)
        if cantidad.is_finite():
            return cantidad
    except InvalidOperation:
        pass
    raise ValueError(f"{archivo}, Sheet1!{columna}{fila}: número inválido {valor!r}")


def validar_fila(tipo, archivo, fila, celdas):
    enteros = {EXPORTACION: "HIJOPQ"}
    fechas = {PACKING: "CE", PENDIENTES: "E", EXPORTACION: "EMN"}
    for col in enteros.get(tipo, ""):
        numero(celdas.get(col, ""), archivo, fila, f"Sheet1!{col}")
    if tipo == PACKING:
        for col in "JKLM":
            if celdas.get(col, "").strip():
                numero(celdas[col], archivo, fila, f"Sheet1!{col}")
        for col in "FGI":
            if celdas.get(col, "").strip():
                decimal_celda(celdas[col], archivo, fila, col)
    if tipo == PENDIENTES:
        decimal_celda(celdas.get("G", ""), archivo, fila, "G")
    if tipo == EXPORTACION and celdas.get("F", ""):
        numero(celdas["F"], archivo, fila, "Sheet1!F")
    for col in fechas.get(tipo, ""):
        valor = celdas.get(col, "")
        if valor.strip() and fecha_presentacion(valor) is None:
            raise ValueError(f"{archivo}, Sheet1!{col}{fila}: fecha inválida {valor!r}")


def leer_crudo(archivo, tipo):
    hoja = BASE if tipo == BASE else "Sheet1"
    encabezados = ENCABEZADOS[tipo]
    filas = hoja_validada(archivo, hoja, encabezados if tipo == BASE else None)
    for col, esperado in encabezados.items():
        encontrado = filas.get(1, {}).get(col)
        if encontrado != esperado:
            raise ValueError(f"{archivo.name}, {hoja}!{col}1: encabezado esperado {esperado!r}, encontrado {encontrado!r}")
    if tipo == BASE:
        leer_base(archivo, filas)
    registros = []
    for fila, celdas in sorted(filas.items()):
        if fila == 1 or not any(valor.strip() for valor in celdas.values()):
            continue
        validar_fila(tipo, archivo.name, fila, celdas)
        registros.append({"archivo": archivo.name, "hoja": hoja, "fila": fila, "celdas": celdas})
    return registros


def maestras(filas):
    celdas = {fila["fila"]: fila["celdas"] for fila in filas}
    celdas[1] = ENCABEZADOS[BASE]
    codigos = leer_base(BASE, celdas)
    alias = defaultdict(set)
    for fila, valores in celdas.items():
        if fila != 1 and valores.get("H", "").strip():
            alias[valores["H"].strip()].add(valores.get("I", "").strip())
    return codigos, alias


def leer_sap(archivo, centro):
    hoja_validada(archivo, "Sheet1")
    filas = conciliar_totales_reporte(archivo, centro)
    clasificar_filas(filas, KITS)
    for fila in filas:
        fila.update(hoja="Sheet1", columnas=dict(zip(
            ("codigo_sap_original", "nombre_sap", "recepcion", "picking", "packing", "mantenimiento", "total_sap"),
            "ABCDEFG",
        )))
    return filas


def asignar_sap(filas, base, corte):
    # Las correcciones individuales siguen limitadas al corte y a la maestra confirmada.
    reglas = next((reglas for (fecha, _), reglas in REGLAS_POR_CORTE.items() if fecha == corte), {})
    correcciones = {codigo: persona for codigo, persona in reglas.get("correcciones", {}).items()
                   if persona in base.get(codigo, set())}
    asignar_personas(filas, base, correcciones)


def packing_vigente(filas):
    detalle = []
    for fila in filas:
        celdas = fila["celdas"]
        # El ETL usa cero cuando no se registra avance o cantidad de repuestos.
        avance = float(celdas.get("I", "").strip() or "0")
        cierre = celdas.get("N", "")
        if not celdas.get("C", "").strip() or (not cierre.strip() and avance == 100) or cierre.startswith("SP0"):
            continue
        total = int(Decimal(celdas.get("K", "").strip() or "0"))
        # El ETL calcula con float y trunca las líneas pendientes de cada fila.
        pendientes = int(total - total * (avance / 100.0))
        detalle.append({**fila, "LINEASPENDIENTES": pendientes, "lineas_avanzadas": total - pendientes,
                        "fecha_creacion": fecha_presentacion(celdas["C"]),
                        "fecha_cierre": fecha_presentacion(celdas.get("E", ""))})
    return detalle


def conteo(filas, columna):
    return sum(int(Decimal(fila["celdas"][columna])) for fila in filas)


def persona_unica(candidatos):
    return resolver_asignacion_base("", candidatos, {})[0] or SIN_ASIGNAR


def ordenar_reparto(cantidades):
    return dict(sorted(cantidades.items(), key=lambda par: (-par[1], par[0])))


def reparto_local(local, base):
    codigos, _ = maestras(base or [])
    picking_por_persona = defaultdict(int)
    packing_por_persona = defaultdict(int)
    for fila in local:
        persona = persona_unica(codigos.get(fila["codigo_sap"], set()))
        picking_por_persona[persona] += fila["picking"]
        packing_por_persona[persona] += fila["packing"]
    return {
        "picking": sum(picking_por_persona.values()), "packing": sum(packing_por_persona.values()),
        "picking_por_persona": ordenar_reparto(picking_por_persona),
        "packing_por_persona": ordenar_reparto(packing_por_persona),
    }


def calcular(crudos, base=None, exportacion_anterior=None):
    faltantes = [tipo for tipo in CRUDOS if tipo not in crudos]
    resultado = {"estado": "carga incompleta" if faltantes else "carga completa",
                 "faltantes": faltantes, "base_pendiente": base is None}
    if faltantes:
        return resultado
    local = [fila for fila in crudos["3001"] if fila["categoria"] == "MP"]
    exportacion = [fila for fila in crudos["3005"] if fila["categoria"] == "MP"]
    # R12 conserva el detalle de transporte fuera de los reales y del reparto MP.
    detalle = packing_vigente(crudos[PACKING])
    facturas = crudos[EXPORTACION]
    avanzado = conteo(facturas, "I")
    pendiente_reposicion = sum((Decimal(fila["celdas"]["G"]) for fila in crudos[PENDIENTES]
                               if fila["celdas"].get("D") == "E"), Decimal(0))
    if pendiente_reposicion == pendiente_reposicion.to_integral_value():
        pendiente_reposicion = int(pendiente_reposicion)
    resultado.update(
        **reparto_local(local, base),
        plan_mes=conteo(facturas, "H"), avanzado=avanzado, pendiente=conteo(facturas, "J"),
        creacion=None if exportacion_anterior is None else avanzado - conteo(exportacion_anterior, "I"),
        reposicion=sum(fila["recepcion"] for fila in local + exportacion),
        pendiente_reposicion=pendiente_reposicion,
        detalle_packing=detalle, facturas=[{**fila, "fecha_inicio": fecha_presentacion(fila["celdas"].get("M", "")),
                                         "fecha_fin": fecha_presentacion(fila["celdas"].get("N", ""))} for fila in facturas],
    )
    return resultado


def carga_vigente(corte, tipo):
    # Una repetición de una versión histórica no reemplaza la versión vigente.
    carga = (CargaTablero.objects.filter(corte=corte, archivo__tipo=tipo)
             .values("archivo_id").annotate(primera=Min("pk")).order_by("-primera").first())
    if carga is None:
        return None
    return CargaTablero.objects.select_related("archivo").get(pk=carga["primera"])


def archivo_vigente(corte, tipo):
    carga = carga_vigente(corte, tipo)
    return None if carga is None else carga.archivo


def pendientes_packing_diario(corte):
    if corte is None:
        return None
    carga = carga_vigente(corte, PACKING)
    if carga is None:
        return None
    detalle = packing_vigente(carga.archivo.filas)
    return {
        "total": sum(fila["LINEASPENDIENTES"] for fila in detalle),
        "filas": len(detalle),
        "archivo": carga.archivo.nombre,
        "registrada_en": carga.registrada_en,
        "detalle": detalle,
    }


def base_vigente(corte):
    return archivo_vigente(corte, BASE)


def resultado_local_diario(corte):
    try:
        cierre = CierreProductividad.objects.only("pk").get(fecha_operativa=corte)
    except CierreProductividad.DoesNotExist:
        return {"estado": "carga incompleta"}
    centros = set(cierre.reportes.filter(activo=True).values_list("centro", flat=True))
    tipos = set(CargaTablero.objects.filter(corte=corte).values_list("archivo__tipo", flat=True))
    if any(tipo not in centros | tipos for tipo in CRUDOS):
        return {"estado": "carga incompleta"}
    # Los cinco crudos habilitan el cierre. Solo 3001 y Base aportan a los reales de Local.
    reporte = cierre.reportes.get(centro="3001", activo=True)
    base = base_vigente(corte)
    filas = [fila for fila in reporte.filas if fila["categoria"] == "MP"]
    reales = reparto_local(filas, base.filas if base else None)
    historial = cierre.cargas.order_by("-registrada_en").values_list("registrada_en", "reportes")
    importacion = next((fecha for fecha, eventos in historial
                        if eventos.get("3001", {}).get("version") == reporte.pk), None)
    return {
        "estado": "carga completa", "base_pendiente": base is None,
        "importacion": importacion, **reales,
    }


@transaction.atomic
def obtener_corte(corte):
    return leer_corte_diario(corte)


def leer_corte_diario(corte):
    """Permite al inicio consultar el mismo corte sin abrir una transacción IMMEDIATE."""
    crudos = {}
    try:
        cierre = CierreProductividad.objects.get(fecha_operativa=corte)
    except CierreProductividad.DoesNotExist:
        pass
    else:
        crudos.update({reporte.centro: reporte.filas for reporte in cierre.reportes.filter(activo=True)})
    for tipo in (PACKING, PENDIENTES, EXPORTACION):
        archivo = archivo_vigente(corte, tipo)
        if archivo is not None:
            crudos[tipo] = archivo.filas
    base = base_vigente(corte)
    anterior = (CargaTablero.objects.filter(corte__lt=corte, archivo__tipo=EXPORTACION)
                .order_by("-corte").values_list("corte", flat=True).first())
    exportacion_anterior = archivo_vigente(anterior, EXPORTACION) if anterior is not None else None
    return calcular(crudos, base.filas if base else None,
                    exportacion_anterior.filas if exportacion_anterior else None)


def conjuntos_vigentes():
    tipos = {f"{campo}__tipo": tipo for campo, tipo in CAMPOS_CRUDOS.items()}
    intentos = IntentoHorario.objects.filter(conjunto_id=OuterRef("pk"))
    return ConjuntoHorario.objects.filter(Exists(intentos), activo=True, **tipos)


def filas_horarias(crudo):
    libro = BytesIO(crudo.contenido)
    libro.name = crudo.nombre
    return leer_sap(libro, crudo.tipo) if crudo.tipo in CENTROS else leer_crudo(libro, crudo.tipo)


def mp_local(conjunto):
    return [fila for fila in filas_horarias(conjunto.reporte_3001) if fila["categoria"] == "MP"]


def reales_por_hora(corte):
    reales = dict.fromkeys(HORAS)
    for conjunto in conjuntos_vigentes().filter(corte=corte).select_related("reporte_3001"):
        filas = mp_local(conjunto)
        reales[conjunto.hora] = {
            indicador: sum(fila[indicador] for fila in filas) for indicador in ("picking", "packing")
        }
    return reales


def resultado_horario(corte, hora):
    conjunto = conjuntos_vigentes().filter(corte=corte, hora=hora).select_related("reporte_3001").first()
    if conjunto is None:
        return None
    return resultado_local(conjunto)


def resultado_local(conjunto):
    base = base_vigente(conjunto.corte)
    return {
        "estado": "carga completa", "faltantes": [], "base_pendiente": base is None,
        **reparto_local(mp_local(conjunto), base.filas if base else None),
    }


def ultimo_corte():
    fechas = (
        # Una Base adjunta a una hora de Local no inaugura un corte de Recepción.
        CargaTablero.objects.filter(intento_horario__isnull=True).aggregate(ultima=Max("corte"))["ultima"],
        CierreProductividad.objects.aggregate(ultima=Max("fecha_operativa"))["ultima"],
    )
    return max((fecha for fecha in fechas if fecha is not None), default=None)


def contexto_ultimo_corte(*, local=False):
    corte = ultimo_corte()
    if local:
        ultimo = conjuntos_vigentes().select_related("reporte_3001").order_by("-corte", "-hora").first()
        if ultimo and (corte is None or ultimo.corte >= corte):
            return {"corte": ultimo.corte, "hora": ultimo.hora,
                    "periodo": ultimo.corte.strftime("%Y-%m"), "resultado": resultado_local(ultimo)}
    if corte is None:
        return {"resultado": {"estado": "sin corte cargado"}}
    contexto = {"corte": corte, "resultado": obtener_corte(corte)}
    if contexto["resultado"]["estado"] == "carga completa":
        contexto["periodo"] = corte.strftime("%Y-%m")
    return contexto


def evolucion_local(reales, proyecciones, metas):
    filas = []
    anterior = referencia = None
    for hora, observado in reales.items():
        valores = [{
            "real": observado[clave] if observado is not None else None,
            "variacion": observado[clave] - anterior[clave]
            if observado is not None and anterior is not None else None,
            "referencia": referencia if observado is not None and anterior is not None else None,
            "proyeccion": proyecciones[hora][clave],
            "meta": metas[clave]["valor"],
        } for clave in INDICADORES]
        filas.append((hora, valores))
        if observado is not None:
            anterior, referencia = observado, hora
    return filas


@transaction.atomic
def contexto_local():
    contexto = contexto_ultimo_corte(local=True)
    resultado = contexto["resultado"]
    contexto["pendientes_packing"] = pendientes_packing_diario(contexto.get("corte"))
    if resultado["estado"] == "carga completa":
        periodo = contexto["periodo"]
        parametro = ParametroLocal.objects.filter(periodo=periodo).first()
        metas, proyecciones = parametros_del_dia(contexto["corte"])
        contexto["reales_por_hora"] = reales_por_hora(contexto["corte"])
        contexto["evolucion"] = evolucion_local(contexto["reales_por_hora"], proyecciones, metas)
        contexto["grafico_acumulados"] = {
            "horas": list(contexto["reales_por_hora"]),
            "series": [{
                "name": clave.capitalize(),
                "data": [valores[indice]["real"] for _, valores in contexto["evolucion"]],
            } for indice, clave in enumerate(INDICADORES)],
        }
        indicadores = []
        for clave in INDICADORES:
            real = resultado[clave]
            meta = metas[clave]["valor"]
            plan = getattr(parametro, f"plan_{clave}", None)
            indicadores.append({
                "nombre": clave.capitalize(),
                "real": real,
                "plan": plan,
                "avance_plan": Decimal(real) * 100 / plan if plan else None,
                "meta": meta,
                "origen": metas[clave]["origen"],
                "avance": Decimal(real) * 100 / meta if meta else None,
                "personas": resultado[f"{clave}_por_persona"],
            })
        contexto["indicadores"] = indicadores
    return contexto


def planificar_factura(fila, parametro):
    lt = int(Decimal(fila["celdas"]["I"]))
    lc = parametro.lc if parametro else None
    lp = estatus = None
    if lc is not None:
        lp = lc - lt
        estatus = 3 if lp == 0 else 2 if lt > 0 else 1
    return {
        **fila, "lc": lc, "lt": lt, "lp": lp, "estatus": estatus,
        "tipo_transporte": parametro.tipo_transporte if parametro else "",
        "observaciones": parametro.observaciones if parametro else "",
    }


@transaction.atomic
def contexto_recepcion():
    contexto = contexto_ultimo_corte()
    resultado = contexto["resultado"]
    if resultado["estado"] == "carga completa":
        parametros = {
            parametro.factura: parametro
            for parametro in ParametroFactura.objects.filter(periodo=contexto["periodo"])
        }
        contexto["planificacion"] = [
            planificar_factura(fila, parametros.get(fila["celdas"].get("C")))
            for fila in resultado["facturas"]
        ]
    return contexto


def huella(archivo):
    return sha256(archivo.read_bytes()).hexdigest()
