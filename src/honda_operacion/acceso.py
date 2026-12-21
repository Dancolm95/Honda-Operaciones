"""Autorización del único administrador de productividad."""

from io import StringIO

from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from django.core.management import call_command

from .models import ReporteProductividad


ROL = "Administrador de productividad"
OPERADOR = "AlbertoMP-H"
PERMISOS = {codigo for codigo, _ in ReporteProductividad._meta.permissions}
PERMISO_ARCHIVAR = "honda_operacion.archivar_libro"
PERMISO_VER_INGESTA = "honda_operacion.ver_ingesta"
PERMISO_VER_MOVIMIENTOS = "honda_operacion.ver_movimientos"
PERMISO_VER_TABLERO = "honda_operacion.ver_tablero"


def permisos_productividad(usuario):
    if not usuario.is_authenticated or not usuario.is_active:
        return set()
    grupo = Group.objects.filter(name=ROL).first()
    if grupo is None:
        return set()
    miembros = list(grupo.user_set.values_list("pk", "username", "is_active")[:2])
    if miembros != [(usuario.pk, OPERADOR, True)]:
        return set()
    return set(grupo.permissions.filter(
        content_type__app_label="honda_operacion",
        content_type__model="reporteproductividad",
        codename__in=PERMISOS,
    ).values_list("codename", flat=True))


def ejecutar_operacion(usuario, accion, *argumentos):
    """Entrada para la aplicación. Recibe el usuario de la sesión."""
    comandos = {"importar_cierre": "guardar_cierre", "activar_reporte": "activar_reporte"}
    if accion not in comandos or accion not in permisos_productividad(usuario):
        raise PermissionDenied("Tu cuenta no tiene permiso para realizar esta operación.")
    salida = StringIO()
    call_command(comandos[accion], *argumentos, stdout=salida)
    return salida.getvalue()
