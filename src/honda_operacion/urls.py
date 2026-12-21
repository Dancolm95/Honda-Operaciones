from django.contrib import admin
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import render
from django.urls import path
from django.views.static import serve
from pathlib import Path
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from .carga import cargar
from .carga_ingesta import cargar_ingesta
from .carga_tablero import cargar_tablero
from .consulta import consultar, versiones
from .consulta_ingesta import consultar_ingesta
from .consulta_movimientos import consultar_movimientos, detalle_movimiento
from .consulta_tablero import local, recepcion
from .panel import contexto_panel


@never_cache
@login_required
@require_safe
def inicio(request):
    contexto = contexto_panel(request.user)
    return render(request, "acceso.html", contexto, status=200 if contexto["tiene_acceso"] else 403)


urlpatterns = [
    path("static/<path:path>", serve, {"document_root": Path(__file__).with_name("static")}),
    path("", inicio, name="inicio"),
    path("admin/", admin.site.urls),
    path("local/", local, name="local"),
    path("recepcion/", recepcion, name="recepcion"),
    path("cargar/", cargar, name="cargar"),
    path("tablero/cargar/", cargar_tablero, name="cargar_tablero"),
    path("ingesta/", consultar_ingesta, name="consultar_ingesta"),
    path("ingesta/cargar/", cargar_ingesta, name="cargar_ingesta"),
    path("movimientos/", consultar_movimientos, name="consultar_movimientos"),
    path("movimientos/<int:archivo_id>/", consultar_movimientos, name="filas_movimientos"),
    path(
        "movimientos/<int:archivo_id>/filas/<int:numero>/", detalle_movimiento, name="detalle_movimiento",
    ),
    path("cierres/", consultar, name="consultar"),
    path("cierres/<int:cierre_id>/<str:centro>/versiones/", versiones, name="versiones"),
    path("ingresar/", LoginView.as_view(template_name="login.html"), name="ingresar"),
    path("salir/", LogoutView.as_view(), name="salir"),
]
