from django.contrib import admin

from .models import ParametroFactura, ParametroLocal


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
