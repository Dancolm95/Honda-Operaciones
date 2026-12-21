from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from honda_operacion.acceso import OPERADOR, PERMISOS, ROL
from honda_operacion.models import ArchivoOrigen


class Command(BaseCommand):
    help = "Crea la cuenta local de Alberto sin contraseña. Completar con changepassword."

    @transaction.atomic
    def handle(self, *args, **options):
        permisos = Permission.objects.filter(
            content_type__app_label="honda_operacion",
            content_type__model="reporteproductividad",
            codename__in=PERMISOS,
        )
        if permisos.count() != len(PERMISOS):
            raise CommandError("Faltan permisos. Ejecuta migrate antes de crear la cuenta.")
        permisos_ingesta = Permission.objects.filter(
            content_type__app_label="honda_operacion",
            content_type__model="archivoorigen",
            codename__in=[codigo for codigo, _ in ArchivoOrigen._meta.permissions],
        )
        if permisos_ingesta.count() != len(ArchivoOrigen._meta.permissions):
            raise CommandError("Faltan permisos de ingesta. Ejecuta migrate antes de crear la cuenta.")
        try:
            permiso_movimientos = Permission.objects.get(
                content_type__app_label="honda_operacion",
                content_type__model="archivomovimientos",
                codename="ver_movimientos",
            )
        except Permission.DoesNotExist as error:
            raise CommandError(
                "Falta el permiso de movimientos. Ejecuta migrate antes de crear la cuenta."
            ) from error
        try:
            permiso_tablero = Permission.objects.get(
                content_type__app_label="honda_operacion",
                content_type__model="archivotablero",
                codename="ver_tablero",
            )
        except Permission.DoesNotExist as error:
            raise CommandError(
                "Falta el permiso del tablero. Ejecuta migrate antes de crear la cuenta."
            ) from error
        grupo, creado = Group.objects.get_or_create(name=ROL)
        if not creado:
            raise CommandError("El rol ya existe. Revisa la cuenta sin volver a crearla.")
        usuario = get_user_model()(username=OPERADOR)
        usuario.set_unusable_password()
        try:
            usuario.full_clean()
        except ValidationError as error:
            raise CommandError(" ".join(error.messages)) from error
        usuario.save()
        grupo.permissions.set(permisos)
        grupo.permissions.add(permiso_movimientos, permiso_tablero, *permisos_ingesta)
        usuario.groups.add(grupo)
        self.stdout.write(f"Cuenta creada. Para habilitar el ingreso, usa changepassword {usuario.username}.")
