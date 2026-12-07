"""Archiva un MOVIMIENTOS sin asignarle una fecha de extracción inferida."""

from pathlib import Path
from zipfile import BadZipFile

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from honda_operacion.models import ArchivoMovimientos, CargaMovimientos
from honda_operacion.movimientos import leer_movimientos


class Command(BaseCommand):
    help = "Guarda el origen de MOVIMIENTOS y registra cada carga, incluso una repetición."
    requires_migrations_checks = True

    def add_arguments(self, parser):
        parser.add_argument("archivo", type=Path)

    def handle(self, *args, **options):
        ruta = options["archivo"]
        try:
            lectura = leer_movimientos(ruta)
        except (OSError, BadZipFile, ValueError) as error:
            raise CommandError(f"No se pudo leer MOVIMIENTOS: {error}") from error

        with transaction.atomic():
            archivo, nuevo = ArchivoMovimientos.objects.get_or_create(
                sha256=lectura["sha256"],
                defaults={
                    "nombre": ruta.name,
                    "columnas": lectura["columnas"],
                    "contenido": lectura["contenido"],
                    "filas": lectura["filas"],
                },
            )
            carga = CargaMovimientos.objects.create(
                archivo=archivo,
                nombre_recibido=ruta.name,
                repetida=not nuevo,
            )

        tipo = "Nuevo" if nuevo else "Repetición"
        self.stdout.write(
            f"{tipo}: archivo {archivo.pk}, carga {carga.pk}, "
            f"{len(lectura['filas'])} filas. Extracción SAP: desconocida."
        )
