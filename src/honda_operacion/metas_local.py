"""Parámetros manuales de Local, independientes de las cargas SAP."""

from django.db import transaction
from django.db.models import Q

from .models import CambioLocal, PerfilLocal


INDICADORES = ("picking", "packing")
COMPONENTES = ("2W", "4W", "OLVA")
HORAS = ("08:00", "09:00", "10:30", "11:30", "12:30", "13:30", "15:30", "17:30", "18:00", "20:00")


def valor_aplicable(mensual, excepcion, indicador, hora=""):
    for perfil, origen in ((excepcion, "excepción"), (mensual, "mensual")):
        if perfil is None:
            continue
        if hora:
            valor = perfil.proyecciones.get(hora, {}).get(indicador)
            if valor is not None:
                return {"valor": valor, "origen": origen}
        else:
            total = getattr(perfil, f"meta_{indicador}")
            if total is not None:
                componentes = {c: getattr(perfil, f"{indicador}_{c.lower()}") for c in COMPONENTES}
                return {"valor": total, "origen": origen, "componentes": componentes}
    return {"valor": None, "origen": None}


def parametros_del_dia(fecha):
    perfiles = PerfilLocal.objects.filter(
        Q(periodo=fecha.isoformat()[:7], fecha=None) | Q(fecha=fecha)
    )
    por_fecha = {perfil.fecha: perfil for perfil in perfiles}
    mensual, excepcion = por_fecha.get(None), por_fecha.get(fecha)
    metas = {i: valor_aplicable(mensual, excepcion, i) for i in INDICADORES}
    proyecciones = {
        hora: {i: valor_aplicable(mensual, excepcion, i, hora) for i in INDICADORES}
        for hora in HORAS
    }
    return metas, proyecciones


@transaction.atomic
def guardar_perfil(perfil, autor):
    anterior = PerfilLocal.objects.get(pk=perfil.pk) if perfil.pk else None
    mensual = None
    if perfil.fecha:
        mensual = PerfilLocal.objects.filter(periodo=perfil.periodo, fecha=None).first()
    perfil.save()
    perfil.refresh_from_db()  # Los totales son columnas generadas por la base.

    def efectivo(version, indicador, hora):
        if perfil.fecha:
            return valor_aplicable(mensual, version, indicador, hora)
        return valor_aplicable(version, None, indicador, hora)

    cambios = []
    for indicador in INDICADORES:
        for hora in ("", *HORAS):
            antes = efectivo(anterior, indicador, hora)
            despues = efectivo(perfil, indicador, hora)
            if antes != despues:
                cambios.append(CambioLocal(
                    perfil=perfil, autor=autor, indicador=indicador, hora=hora,
                    antes=antes, despues=despues,
                ))
    CambioLocal.objects.bulk_create(cambios)
