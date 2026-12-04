"""Consulta de cierres e historial de sus reportes SAP."""

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from .acceso import ejecutar_operacion, permisos_productividad
from .models import CierreProductividad, ReporteProductividad
from .productividad import resumir_productividad


@never_cache
@login_required
@require_safe
def consultar(request):
    permisos = permisos_productividad(request.user)
    if not permisos:
        raise PermissionDenied
    fechas = list(CierreProductividad.objects.order_by("-fecha_operativa", "-pk")
                  .values("pk", "fecha_operativa"))
    contexto = {"fechas": fechas, "permisos": permisos}
    if not fechas:
        return render(request, "consulta.html", contexto)

    seleccion = request.GET.get("cierre", str(fechas[0]["pk"]))
    if not any(str(f["pk"]) == seleccion for f in fechas):
        raise Http404("No existe el cierre seleccionado.")
    centro = request.GET.get("centro")
    if centro is None:
        contexto["cierre"] = get_object_or_404(CierreProductividad, pk=seleccion)
    else:
        reporte = get_object_or_404(
            ReporteProductividad.objects.select_related("cierre"),
            cierre_id=seleccion, centro=centro, activo=True,
        )
        contexto.update(cierre=reporte.cierre, reporte=reporte,
                        resumen=reporte.cierre.resumen[centro])
    return render(request, "consulta.html", contexto)


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def versiones(request, cierre_id, centro):
    permisos = permisos_productividad(request.user)
    if not permisos or (request.method == "POST" and "activar_reporte" not in permisos):
        raise PermissionDenied

    reportes = ReporteProductividad.objects.filter(cierre_id=cierre_id, centro=centro)
    with transaction.atomic():
        historial = list(reportes.order_by("-pk").values("pk", "archivo", "activo"))
        activa = next((v for v in historial if v["activo"]), None)
        if activa is None:
            raise Http404("Este centro no tiene una versión activa en el cierre.")
        seleccion = request.GET.get("version", str(activa["pk"]))
        if not any(str(v["pk"]) == seleccion for v in historial):
            raise Http404("La versión no pertenece al centro y cierre elegidos.")

        error = None
        estado = 200
        if request.method == "POST":
            if request.POST.get("confirmar") != seleccion or "version" not in request.GET:
                error, estado = "Falta confirmar la versión elegida. No se guardaron cambios.", 400
            elif request.POST.get("vigente") != str(activa["pk"]):
                error, estado = "Cambió la versión vigente. Vuelve a revisar los totales.", 409
            else:
                ejecutar_operacion(request.user, "activar_reporte", seleccion)
                return redirect("versiones", cierre_id=cierre_id, centro=centro)

        reporte = get_object_or_404(reportes.select_related("cierre"), pk=seleccion)
    vigente = reporte.cierre.resumen[centro]
    return render(request, "versiones.html", {
        "permisos": permisos, "cierre": reporte.cierre, "reporte": reporte,
        "historial": historial, "activa": activa, "vigente": vigente,
        "resumen": vigente if reporte.activo else resumir_productividad(reporte.filas),
        "error": error,
    }, status=estado)
