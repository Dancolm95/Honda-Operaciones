from argparse import ArgumentTypeError
from pathlib import Path
from zipfile import BadZipFile

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.dateparse import parse_datetime

from honda_operacion.models import CierreProductividad, ReporteProductividad
from honda_operacion.productividad import (
    REPORTES_PILOTO, argumentos_corte, conciliar, entradas_corte,
)


CAMPOS_FILA_ORIGEN = (
    "fila", "codigo_sap_original", "nombre_sap", "recepcion",
    "picking", "packing", "mantenimiento", "total_sap",
)


def filas_de_origen(filas):
    return [tuple(fila[campo] for campo in CAMPOS_FILA_ORIGEN) for fila in filas]


def fecha_extraccion(valor):
    try:
        fecha = parse_datetime(valor)
    except ValueError as error:
        raise ArgumentTypeError("fecha de extracción inválida") from error
    if fecha is None or fecha.utcoffset() is None:
        raise ArgumentTypeError("usa una fecha y hora ISO 8601 con zona u offset")
    return fecha


class Command(BaseCommand):
    help = "Guarda un cierre con reglas confirmadas y registra versiones de sus reportes."
    requires_migrations_checks = True

    def add_arguments(self, parser):
        argumentos_corte(parser)
        for centro in REPORTES_PILOTO:
            parser.add_argument(
                f"--extraccion-{centro}",
                type=fecha_extraccion,
                metavar="FECHA_HORA",
                help=f"Fecha y hora de extracción SAP para el centro {centro}.",
            )

    def registrar_versiones(self, cierre, archivos, filas_por_centro, options):
        centros_activos = set(cierre.reportes.filter(activo=True).values_list("centro", flat=True))
        if centros_activos != archivos.keys():
            raise CommandError(f"El cierre {cierre.pk} tiene una lista inesperada de reportes activos.")

        eventos = {}
        mensajes = [f"Cierre {cierre.pk} del {cierre.fecha_operativa} ya guardado."]
        for centro, archivo in archivos.items():
            filas = filas_por_centro[centro]
            origen = filas_de_origen(filas)
            versiones = cierre.reportes.filter(centro=centro, archivo=archivo).order_by("pk")
            guardado = next(
                (version for version in versiones if filas_de_origen(version.filas) == origen),
                None,
            )
            if guardado is not None:
                eventos[centro] = {"archivo": archivo, "version": guardado.pk, "tipo": "Repetición"}
                estado = "activa" if guardado.activo else "inactiva"
                mensajes.append(f"{centro}: versión {guardado.pk} ya registrada ({estado}).")
                continue

            version = cierre.reportes.create(
                centro=centro,
                archivo=archivo,
                extraido_en=options[f"extraccion_{centro}"],
                filas=filas,
                activo=False,
            )
            eventos[centro] = {"archivo": archivo, "version": version.pk, "tipo": "Corrección"}
            mensajes.append(f"{centro}: versión corregida {version.pk} registrada como inactiva.")
        return mensajes, eventos

    def handle(self, *args, **options):
        try:
            fecha_operativa, seguimiento, reportes = entradas_corte(options)
            resultado = conciliar(options["data_dir"], fecha_operativa, seguimiento, reportes)
        except (OSError, BadZipFile, ValueError) as error:
            raise CommandError(f"No se pudo leer el cierre: {error}") from error

        if resultado["verificacion_seguimiento"]["estado"] != "identico":
            raise CommandError(
                f"Cambió {seguimiento} respecto a la referencia de {fecha_operativa}. "
                "Base!A:C sigue igual. Se requiere revisión antes de guardar. "
                "Usa productividad.py --solo-origen --comparar-seguimiento."
            )

        archivos = {centro: Path(ruta).name for centro, ruta in reportes.items()}
        filas_por_centro = {
            centro: [fila for fila in resultado["filas"] if fila["centro"] == centro]
            for centro in archivos
        }

        with transaction.atomic():
            try:
                cierre = CierreProductividad.objects.get(fecha_operativa=fecha_operativa)
            except CierreProductividad.DoesNotExist:
                cierre = None
            except CierreProductividad.MultipleObjectsReturned as error:
                raise CommandError(
                    f"Hay varios cierres guardados para {fecha_operativa}. "
                    "Se requiere identificar el cierre correcto."
                ) from error

            if cierre is not None:
                if cierre.origen_fecha_operativa != resultado["fecha_referencia_origen"]:
                    raise CommandError("El cierre guardado tiene otro libro de seguimiento.")
                mensajes, eventos = self.registrar_versiones(cierre, archivos, filas_por_centro, options)
            else:
                cierre = CierreProductividad.objects.create(
                    fecha_operativa=fecha_operativa,
                    origen_fecha_operativa=resultado["fecha_referencia_origen"],
                    resumen=resultado["resumen"],
                )
                ReporteProductividad.objects.bulk_create([
                    ReporteProductividad(
                        cierre=cierre,
                        centro=centro,
                        archivo=archivo,
                        extraido_en=options[f"extraccion_{centro}"],
                        filas=filas_por_centro[centro],
                    )
                    for centro, archivo in archivos.items()
                ])
                mensajes = [
                    f"Cierre {cierre.pk} del {cierre.fecha_operativa} guardado con "
                    f"{len(resultado['filas'])} filas."
                ]

                eventos = {
                    r.centro: {"archivo": r.archivo, "version": r.pk, "tipo": "Inicial"}
                    for r in cierre.reportes.only("centro", "archivo")
                }
            cierre.cargas.create(reportes=eventos)

        for mensaje in mensajes:
            self.stdout.write(mensaje)
