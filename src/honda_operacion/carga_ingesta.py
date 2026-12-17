"""Carga web y vista previa del libro de seguimiento."""

from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from . import ingesta
from .acceso import PERMISO_ARCHIVAR, PERMISO_VER_INGESTA
from .models import CargaOrigen


class CargaLibro(forms.Form):
    fecha = forms.DateField(
        label="Fecha del corte", input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
    )
    archivo = forms.FileField(
        label="Libro de seguimiento",
        widget=forms.FileInput(attrs={"accept": ".xlsx"}),
    )

    def guardar(self):
        archivo = self.cleaned_data["archivo"]
        contenido = archivo.read(ingesta.MAX_ARCHIVO + 1)
        with transaction.atomic():
            carga = ingesta.archivar_libro(archivo.name, self.cleaned_data["fecha"], contenido=contenido)
            resultado = ingesta.registrar_hojas(carga, rechazar_invalidas=True)
        return carga, resultado


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def cargar_ingesta(request):
    if not request.user.has_perm(PERMISO_ARCHIVAR):
        raise PermissionDenied

    contexto = {}
    if request.method == "POST":
        form = CargaLibro(request.POST, request.FILES)
        if form.is_valid():
            try:
                carga, resultado = form.guardar()
            except ValidationError as error:
                form.add_error("archivo", error)
            except ValueError as error:
                form.add_error("archivo", str(error))
            except OSError:
                form.add_error("archivo", "No se pudo leer el archivo recibido.")
            else:
                request.session["carga_ingesta"] = {
                    "carga_id": carga.pk,
                    "incidencias": resultado["incidencias"],
                    "cambios": resultado["cambios"],
                }
                return redirect("cargar_ingesta")
    else:
        form = CargaLibro()
        recibo = request.session.pop("carga_ingesta", None)
        if recibo:
            carga = CargaOrigen.objects.get(pk=recibo["carga_id"])
            contexto["carga"] = carga
            if request.user.has_perm(PERMISO_VER_INGESTA):
                contexto.update(
                    hojas=carga.hojas.order_by("pk"),
                    incidencias=recibo["incidencias"],
                    cambios=recibo.get("cambios", []),
                    ver_ingesta=True,
                )
    return render(request, "ingesta.html", {"form": form, **contexto})
