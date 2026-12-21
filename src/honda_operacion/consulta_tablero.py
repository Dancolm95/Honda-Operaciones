"""Consulta de solo lectura del tablero Local."""

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from .acceso import PERMISO_VER_TABLERO
from .tablero import contexto_local


@never_cache
@login_required
@require_safe
def local(request):
    usuario = request.user
    if not usuario.is_active or not (usuario.is_staff or usuario.has_perm(PERMISO_VER_TABLERO)):
        raise PermissionDenied
    return render(request, "local.html", contexto_local())
