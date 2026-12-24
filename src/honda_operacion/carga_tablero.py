"""Carga del corte de tablero con historial y validación atómica."""

from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from .carga import libro
from .management.commands.guardar_cierre import filas_de_origen
from .models import ArchivoTablero, CargaTablero, CierreProductividad
from .productividad import resumir_productividad
from .tablero import (
    BASE, CENTROS, EXPORTACION, PACKING, PENDIENTES, asignar_sap, base_vigente,
    huella, leer_crudo, leer_sap, maestras, obtener_corte,
)

CAMPOS = {
    "reporte_3001": "3001", "reporte_3005": "3005", "packing": PACKING,
    "pendientes": PENDIENTES, "exportacion": EXPORTACION, "base": BASE,
}


def libro_opcional(label):
    campo = libro(label)
    campo.required = False
    return campo


class FormularioTablero(forms.Form):
    corte = forms.DateField(label="Fecha de corte", input_formats=["%Y-%m-%d"],
                            widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}))
    reporte_3001 = libro_opcional("3001")
    reporte_3005 = libro_opcional("3005")
    packing = libro_opcional(PACKING)
    pendientes = libro_opcional(PENDIENTES)
    exportacion = libro_opcional(EXPORTACION)
    base = libro_opcional("Base del Seguimiento del día del corte (opcional)")

    def importar(self, usuario, carpeta):
        rutas = {}
        for campo, tipo in CAMPOS.items():
            adjunto = self.cleaned_data.get(campo)
            if adjunto is None:
                continue
            ruta = carpeta / campo / Path(adjunto.name).name
            ruta.parent.mkdir()
            with ruta.open("xb") as destino:
                for bloque in adjunto.chunks():
                    destino.write(bloque)
            rutas[tipo] = ruta
        return guardar_corte(self.cleaned_data["corte"], rutas, usuario)


def registrar_archivo(corte, tipo, ruta, sha, filas, usuario):
    archivo, creado = ArchivoTablero.objects.get_or_create(
        sha256=sha, defaults={"tipo": tipo, "nombre": ruta.name, "filas": filas},
    )
    if archivo.tipo != tipo:
        raise ValueError(f"{ruta.name}: ya se cargó este archivo como {archivo.tipo}.")
    if tipo == BASE and archivo.cargas.exclude(corte=corte).exists():
        raise ValueError(f"{ruta.name}: Base ya registrada para otro corte. Adjunta el Seguimiento del día.")
    CargaTablero.objects.create(archivo=archivo, corte=corte, usuario=usuario, repetida=not creado)


def registrar_sap(cierre, centro, ruta, sha, filas, usuario):
    versiones = cierre.reportes.filter(centro=centro)
    version = versiones.filter(sha256=sha).order_by("pk").first()
    if version is None:
        # Los cierres anteriores a T01 identificaban el origen por nombre y filas.
        origen = filas_de_origen(filas)
        version = next((reporte for reporte in versiones.filter(sha256__isnull=True, archivo=ruta.name)
                        if filas_de_origen(reporte.filas) == origen), None)
        if version is not None:
            version.sha256 = sha
            for anterior, actual in zip(version.filas, filas):
                anterior.update(hoja=actual["hoja"], columnas=actual["columnas"])
            version.save(update_fields=["sha256", "filas"])
    if version is not None:
        evento = "Repetición"
    else:
        evento = "Corrección" if versiones.exists() else "Inicial"
        versiones.filter(activo=True).update(activo=False)
        version = cierre.reportes.create(archivo=ruta.name, centro=centro, sha256=sha, filas=filas)
        cierre.resumen[centro] = resumir_productividad(filas)
    return {"archivo": ruta.name, "version": version.pk, "tipo": evento, "usuario": usuario.pk}


def guardar_corte(corte, archivos, usuario):
    if not usuario.is_authenticated or not usuario.is_active or not usuario.is_staff:
        raise PermissionDenied
    # Todos los adjuntos se leen antes de iniciar cualquier escritura.
    preparados = {}
    for tipo, ruta in archivos.items():
        filas = leer_sap(ruta, tipo) if tipo in CENTROS else leer_crudo(ruta, tipo)
        preparados[tipo] = (ruta, huella(ruta), filas)
    reportes_sap = {centro: preparados[centro] for centro in CENTROS if centro in preparados}
    with transaction.atomic():
        for tipo, (ruta, sha, filas) in preparados.items():
            if tipo not in CENTROS:
                registrar_archivo(corte, tipo, ruta, sha, filas, usuario)
        if not reportes_sap:
            return obtener_corte(corte)

        cierre, _ = CierreProductividad.objects.get_or_create(
            fecha_operativa=corte, defaults={"origen_fecha_operativa": "fecha indicada en /tablero/cargar/", "resumen": {}},
        )
        hashes_centros = {r.centro: r.sha256 for r in cierre.reportes.filter(activo=True)}
        hashes_centros.update({centro: sha for centro, (_, sha, _) in reportes_sap.items()})
        if hashes_centros.get("3001") and hashes_centros.get("3001") == hashes_centros.get("3005"):
            raise ValueError("3001 y 3005: los reportes SAP son idénticos. Revisa el archivo de cada centro.")
        base = base_vigente(corte)
        codigos, _ = maestras(base.filas if base else [])
        eventos = {}
        for centro, (ruta, sha, filas) in reportes_sap.items():
            asignar_sap(filas, codigos, corte)
            eventos[centro] = registrar_sap(cierre, centro, ruta, sha, filas, usuario)
        cierre.save(update_fields=["resumen"])
        cierre.cargas.create(reportes=eventos)
        return obtener_corte(corte)


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def cargar_tablero(request):
    if not request.user.is_active or not request.user.is_staff:
        raise PermissionDenied
    recibo = None
    if request.method == "POST":
        form = FormularioTablero(request.POST, request.FILES)
        if form.is_valid():
            with TemporaryDirectory() as tmp:
                try:
                    form.importar(request.user, Path(tmp))
                except (ValueError, OSError, CierreProductividad.MultipleObjectsReturned) as error:
                    form.add_error(None, str(error).replace(tmp + "/", ""))
                else:
                    request.session["carga_tablero"] = form.cleaned_data["corte"].isoformat()
                    return redirect("cargar_tablero")
    else:
        form = FormularioTablero()
        corte = request.session.pop("carga_tablero", None)
        if corte:
            recibo = obtener_corte(date.fromisoformat(corte))
            recibo["corte"] = corte
    return render(request, "carga_tablero.html", {"form": form, "recibo": recibo})
