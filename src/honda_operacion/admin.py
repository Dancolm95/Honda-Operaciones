from django import forms
from django.contrib import admin

from .metas_local import COMPONENTES, HORAS, INDICADORES, guardar_perfil
from .models import CambioLocal, ParametroFactura, ParametroLocal, PerfilLocal


class ParametroAdmin(admin.ModelAdmin):
    def has_module_permission(self, request):
        return request.user.is_active and request.user.is_staff

    def has_view_permission(self, request, obj=None):
        return self.has_module_permission(request)

    def has_add_permission(self, request):
        return self.has_module_permission(request)

    def has_change_permission(self, request, obj=None):
        return self.has_module_permission(request)

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ParametroLocal)
class ParametroLocalAdmin(ParametroAdmin):
    list_display = ("periodo", "plan_picking", "plan_packing")
    ordering = ("-periodo",)


@admin.register(ParametroFactura)
class ParametroFacturaAdmin(ParametroAdmin):
    list_display = ("periodo", "factura", "lc", "tipo_transporte", "observaciones")
    ordering = ("-periodo", "factura")

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "factura":
            kwargs["strip"] = False
        return super().formfield_for_dbfield(db_field, request, **kwargs)


def campo_hora(indicador, hora):
    return f"{indicador}_{hora.replace(':', '')}"


class FormularioPerfil(forms.ModelForm):
    class Meta:
        model = PerfilLocal
        exclude = ("proyecciones",)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            # Cambiar el alcance de una versión reetiquetaría todo su historial.
            self.fields["periodo"].disabled = self.fields["fecha"].disabled = True
        for hora, valores in self.instance.proyecciones.items():
            for indicador, cantidad in valores.items():
                self.initial[campo_hora(indicador, hora)] = cantidad

    def clean(self):
        datos = super().clean()
        if self.instance.pk:
            # Solo un campo enviado vacío retira un valor. Omitirlo conserva la edición previa.
            for campo, valor in self.initial.items():
                if campo not in self.data and campo in self.fields:
                    datos[campo] = valor
        fecha = datos.get("fecha")
        if fecha and fecha.isoformat()[:7] != datos.get("periodo"):
            self.add_error("fecha", "La fecha debe pertenecer al mes indicado.")
        for indicador in INDICADORES:
            campos = [f"{indicador}_{c.lower()}" for c in COMPONENTES]
            if sum(datos.get(c) is not None for c in campos) in (1, 2):
                self.add_error(None, f"Complete 2W, 4W y OLVA de {indicador} o deje los tres vacíos.")
        proyecciones = {}
        for hora in HORAS:
            for indicador in INDICADORES:
                valor = datos.get(campo_hora(indicador, hora))
                if valor is not None:
                    proyecciones.setdefault(hora, {})[indicador] = valor
        self.instance.proyecciones = proyecciones
        if not self.instance.pk and not proyecciones and not any(
            datos.get(f"{i}_2w") is not None for i in INDICADORES
        ):
            self.add_error(None, "Ingrese al menos una meta o una proyección.")
        return datos


@admin.register(PerfilLocal)
class PerfilLocalAdmin(ParametroAdmin):
    form = type("PerfilConProyecciones", (FormularioPerfil,), {
        campo_hora(i, hora): forms.IntegerField(
            label=f"{hora} · {i.capitalize()}", required=False, min_value=0,
        )
        for hora in HORAS for i in INDICADORES
    })
    list_display = ("__str__", "meta_picking", "meta_packing")
    list_filter = ("periodo",)
    ordering = ("-periodo", "fecha")
    fieldsets = (
        ("Vigencia", {
            "description": "Deje la fecha vacía para el perfil mensual. Indique una fecha "
                           "para corregir solo ese día. En una excepción, los valores vacíos "
                           "heredan el mes. Borre una corrección para volver a heredar.",
            "fields": ("periodo", "fecha"),
        }),
        ("Metas diarias", {
            "description": "Para cada meta ingrese los tres componentes o deje los tres vacíos.",
            "fields": tuple(tuple(f"{i}_{c.lower()}" for c in COMPONENTES) for i in INDICADORES),
        }),
        ("Proyecciones manuales en líneas", {
            "fields": tuple(tuple(campo_hora(i, hora) for i in INDICADORES) for hora in HORAS),
        }),
    )

    def save_model(self, request, obj, form, change):
        guardar_perfil(obj, request.user)


def describir_valor(dato, hora):
    if dato["valor"] is None:
        return "sin proyección" if hora else "sin meta"
    detalle = ""
    if not hora:
        detalle = " · " + ", ".join(f"{c} {dato['componentes'][c]}" for c in COMPONENTES)
    return f"{dato['valor']} ({dato['origen']}){detalle}"


@admin.register(CambioLocal)
class CambioLocalAdmin(ParametroAdmin):
    list_display = ("momento", "autor", "perfil", "indicador", "concepto", "anterior", "nuevo")
    list_select_related = ("perfil", "autor")
    list_filter = ("perfil__periodo", "perfil__fecha", "indicador", "hora", "autor")
    fields = readonly_fields = list_display

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    @admin.display(description="Meta u hora")
    def concepto(self, obj):
        return obj.hora or "Meta diaria"

    @admin.display(description="Antes")
    def anterior(self, obj):
        return describir_valor(obj.antes, obj.hora)

    @admin.display(description="Después")
    def nuevo(self, obj):
        return describir_valor(obj.despues, obj.hora)
