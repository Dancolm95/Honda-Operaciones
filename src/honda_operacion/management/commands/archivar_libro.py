from datetime import date
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from honda_operacion.ingesta import archivar_libro


class Command(BaseCommand):
    help = "Archiva los bytes del libro y registra la carga con un corte explícito."
    requires_migrations_checks = True

    def add_arguments(self, parser):
        parser.add_argument("archivo", type=Path)
        parser.add_argument("--fecha", required=True, type=date.fromisoformat, metavar="AAAA-MM-DD")

    def handle(self, *args, **options):
        try:
            carga = archivar_libro(options["archivo"], options["fecha"])
        except (OSError, ValueError) as error:
            raise CommandError(f"No se pudo archivar el libro: {error}") from error
        tipo = "Repetición" if carga.repetida else "Nuevo"
        self.stdout.write(
            f"{tipo}: archivo {carga.archivo_id}, carga {carga.pk}, "
            f"corte {carga.corte.isoformat()}, SHA-256 {carga.archivo.sha256}."
        )
