from datetime import date
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from honda_operacion.ingesta import archivar_libro, registrar_hojas


class Command(BaseCommand):
    help = "Archiva el libro, registra sus hojas y reporta incidencias con un corte explícito."
    requires_migrations_checks = True

    def add_arguments(self, parser):
        parser.add_argument("archivo", type=Path)
        parser.add_argument("--fecha", required=True, type=date.fromisoformat, metavar="AAAA-MM-DD")

    def handle(self, *args, **options):
        try:
            with transaction.atomic():
                carga = archivar_libro(options["archivo"], options["fecha"])
                resultado = registrar_hojas(carga)
        except (OSError, ValueError) as error:
            raise CommandError(f"No se pudo archivar el libro: {error}") from error
        tipo = "Repetición" if carga.repetida else "Nuevo"
        self.stdout.write(
            f"{tipo}: archivo {carga.archivo_id}, carga {carga.pk}, "
            f"corte {carga.corte.isoformat()}, SHA-256 {carga.archivo.sha256}."
        )
        for hoja in resultado["hojas"]:
            self.stdout.write(
                f"{hoja.nombre}: {hoja.filas} filas, {hoja.columnas} columnas, "
                f"rango {hoja.rango}, encabezado {hoja.fila_encabezado}, "
                f"estado {hoja.estado}, SHA-256 {hoja.sha256}."
            )
        for cambio in resultado["cambios"]:
            self.stdout.write(
                f"{cambio['nombre']}: hoja corregida, SHA-256 anterior {cambio['anterior']}, "
                f"SHA-256 nueva {cambio['nueva']}."
            )
        for incidencia in resultado["incidencias"]:
            self.stdout.write(self.style.WARNING(f"{carga.nombre_recibido}, {incidencia}"))
