"""Carga web del cierre mediante el mismo comando que usa el piloto."""

from filecmp import cmp
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.management import CommandError
from django.core.validators import FileExtensionValidator
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from .acceso import ejecutar_operacion, permisos_productividad
from .models import CierreProductividad


def validar_libro(archivo):
    if archivo.size > 20 * 1024**2:
        raise forms.ValidationError("El archivo supera el límite web de 20 MiB.")
    try:
        with ZipFile(archivo) as libro:
            if sum(parte.file_size for parte in libro.infolist()) > 100 * 1024**2:
                raise forms.ValidationError("El libro supera 100 MiB descomprimido.")
    except (BadZipFile, UnicodeError, NotImplementedError) as error:
        raise forms.ValidationError(f"No se pudo abrir {archivo.name} como XLSX.") from error
    finally:
        archivo.seek(0)


def libro(label):
    return forms.FileField(
        label=label, validators=[FileExtensionValidator(["xlsx"]), validar_libro],
        widget=forms.FileInput(attrs={"accept": ".xlsx"}),
    )


def extraccion(centro):
    return forms.DateTimeField(
        label=f"Extracción {centro} (opcional)", required=False,
        widget=forms.DateTimeInput(format="%Y-%m-%dT%H:%M:%S",
                                   attrs={"type": "datetime-local", "step": "1"}),
    )


class CargaCierre(forms.Form):
    fecha = forms.DateField(label="Fecha operativa", input_formats=["%Y-%m-%d"],
                            widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}))
    seguimiento = libro("Seguimiento del día")
    reporte_3001 = libro("Reporte SAP · 3001 Local")
    reporte_3005 = libro("Reporte SAP · 3005 Exportación")
    extraccion_3001 = extraccion("3001")
    extraccion_3005 = extraccion("3005")

    def importar(self, usuario, carpeta):
        datos = self.cleaned_data
        args = ["--fecha", datos["fecha"].isoformat(), "--data-dir", str(carpeta)]
        rutas = {}
        for campo in ("seguimiento", "reporte_3001", "reporte_3005"):
            archivo = datos[campo]
            ruta = carpeta / campo / Path(archivo.name).name
            ruta.parent.mkdir()
            with ruta.open("xb") as destino:
                for bloque in archivo.chunks():
                    destino.write(bloque)
            rutas[campo] = ruta
            args.extend(["--" + campo.replace("_", "-"), str(ruta.relative_to(carpeta))])
        if cmp(rutas["reporte_3001"], rutas["reporte_3005"], shallow=False):
            raise CommandError("Los dos reportes SAP son idénticos. Revisa el archivo de cada centro.")
        for centro in ("3001", "3005"):
            fecha_hora = datos[f"extraccion_{centro}"]
            if fecha_hora:
                args.extend([f"--extraccion-{centro}", fecha_hora.isoformat()])
        return ejecutar_operacion(usuario, "importar_cierre", *args)


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def cargar(request):
    if "importar_cierre" not in permisos_productividad(request.user):
        raise PermissionDenied
    contexto = {}
    if request.method == "POST":
        form = CargaCierre(request.POST, request.FILES)
        if form.is_valid():
            with TemporaryDirectory() as tmp:
                try:
                    salida = form.importar(request.user, Path(tmp))
                except CommandError as error:
                    form.add_error(None, str(error).replace(tmp + "/", ""))
                except OSError:
                    form.add_error(None, "No se pudieron preparar los archivos de la carga.")
                else:
                    request.session["carga"] = {
                        "fecha": form.cleaned_data["fecha"].isoformat(),
                        "mensajes": salida.splitlines(),
                    }
                    return redirect("cargar")
    else:
        form = CargaCierre()
        recibo = request.session.pop("carga", None)
        if recibo:
            cierre = CierreProductividad.objects.get(fecha_operativa=recibo["fecha"])
            contexto.update(recibo=recibo, resumen=cierre.resumen, cierre_id=cierre.pk)
    return render(request, "carga.html", {"form": form, **contexto})
