"""Consultas de solo lectura de Local y Recepción."""

from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from .acceso import PERMISO_VER_TABLERO
from .tablero import contexto_local, contexto_recepcion


def exigir_acceso_tablero(vista):
    @wraps(vista)
    def verificar(request):
        usuario = request.user
        if not usuario.is_active or not (usuario.is_staff or usuario.has_perm(PERMISO_VER_TABLERO)):
            raise PermissionDenied
        return vista(request)

    return verificar


@never_cache
@login_required
@exigir_acceso_tablero
@require_safe
def local(request):
    return render(request, "local.html", contexto_local())


@never_cache
@login_required
@exigir_acceso_tablero
@require_safe
def recepcion(request):
    return render(request, "recepcion.html", contexto_recepcion())
