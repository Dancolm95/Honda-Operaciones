from django.contrib import admin

from .models import ParametroLocal


@admin.register(ParametroLocal)
class ParametroLocalAdmin(admin.ModelAdmin):
    list_display = ("periodo", "plan_picking", "plan_packing")
    ordering = ("-periodo",)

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
