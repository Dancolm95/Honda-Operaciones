from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import render
from django.urls import path
from django.views.static import serve
from pathlib import Path
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from .acceso import PERMISO_ARCHIVAR, permisos_productividad
from .carga import cargar
from .carga_ingesta import cargar_ingesta
from .consulta import consultar, versiones


@never_cache
@login_required
@require_safe
def inicio(request):
    permisos = permisos_productividad(request.user)
    puede_archivar = request.user.has_perm(PERMISO_ARCHIVAR)
    return render(request, "acceso.html", {
        "usuario": request.user.get_username(), "permisos": permisos,
        "puede_archivar": puede_archivar,
    }, status=200 if permisos or puede_archivar else 403)


urlpatterns = [
    path("static/<path:path>", serve, {"document_root": Path(__file__).with_name("static")}),
    path("", inicio, name="inicio"),
    path("cargar/", cargar, name="cargar"),
    path("ingesta/cargar/", cargar_ingesta, name="cargar_ingesta"),
    path("cierres/", consultar, name="consultar"),
    path("cierres/<int:cierre_id>/<str:centro>/versiones/", versiones, name="versiones"),
    path("ingresar/", LoginView.as_view(template_name="login.html"), name="ingresar"),
    path("salir/", LogoutView.as_view(), name="salir"),
]
