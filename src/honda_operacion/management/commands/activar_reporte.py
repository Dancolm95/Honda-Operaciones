from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from honda_operacion.models import ReporteProductividad
from honda_operacion.productividad import resumir_productividad


class Command(BaseCommand):
    help = "Confirma qué versión del reporte se usa en el cierre."
    requires_migrations_checks = True

    def add_arguments(self, parser):
        parser.add_argument("reporte_id", type=int, help="ID de la versión que se confirma.")

    def handle(self, *args, **options):
        reporte_id = options["reporte_id"]
        with transaction.atomic():
            try:
                reporte = ReporteProductividad.objects.select_related("cierre").get(pk=reporte_id)
            except ReporteProductividad.DoesNotExist as error:
                raise CommandError(f"No existe la versión {reporte_id}.") from error

            if reporte.activo:
                self.stdout.write(f"La versión {reporte_id} ya está activa.")
                return

            cierre = reporte.cierre
            reporte_activo = cierre.reportes.filter(centro=reporte.centro, activo=True)
            actualizadas = reporte_activo.update(activo=False)
            if actualizadas != 1:
                raise CommandError(f"El centro {reporte.centro} no tiene una versión activa en este cierre.")

            reporte.activo = True
            reporte.save(update_fields=["activo"])
            cierre.resumen[reporte.centro] = resumir_productividad(reporte.filas)
            cierre.save(update_fields=["resumen"])

        self.stdout.write(f"Versión {reporte_id} activa para {reporte.centro} en el cierre {cierre.pk}.")
