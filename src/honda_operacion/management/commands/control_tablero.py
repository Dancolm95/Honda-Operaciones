"""Compara las fórmulas con los crudos reales aprobados del 02 y 03 de diciembre."""

from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from honda_operacion.tablero import BASE, CENTROS, CRUDOS, EXPORTACION, calcular, leer_crudo, leer_sap


CONTROL_03 = {
    "picking": 429, "packing": 570, "plan_mes": 11531, "avanzado": 2464,
    "pendiente": 9067, "creacion": 383, "reposicion": 627, "pendiente_reposicion": 402,
}


def archivos_control(directorio, dia):
    return {
        **{tipo: directorio / f"{tipo}-{dia}.{'xlsx' if tipo == '3001' else 'XLSX'}" for tipo in CRUDOS},
        BASE: directorio / f"Seguimiento {dia:02d}-12-2026.xlsx",
    }


def leer_control(directorio, dia, anterior=None):
    rutas = archivos_control(directorio, dia)
    crudos = {tipo: leer_sap(rutas[tipo], tipo) if tipo in CENTROS else leer_crudo(rutas[tipo], tipo)
              for tipo in CRUDOS}
    return calcular(crudos, leer_crudo(rutas[BASE], BASE), anterior), crudos[EXPORTACION]


class Command(BaseCommand):
    help = "Comprueba los números de TABLERO de los crudos reales 02/03-12-2026."

    def add_arguments(self, parser):
        parser.add_argument("--data-dir", type=Path, default=Path("data"))

    def handle(self, *args, **options):
        try:
            dia02, anterior = leer_control(options["data_dir"], 2)
            dia03, _ = leer_control(options["data_dir"], 3, anterior)
        except (ValueError, OSError) as error:
            raise CommandError(str(error)) from error
        for fecha, resultado, esperado in (("02-12-2026", dia02, {"packing": 581}),
                                           ("03-12-2026", dia03, CONTROL_03)):
            self.stdout.write(fecha)
            diferencias = []
            for campo, valor in esperado.items():
                actual = resultado.get(campo)
                self.stdout.write(f"  {campo}: {actual} (esperado {valor})")
                if actual != valor:
                    diferencias.append(campo)
            if diferencias:
                raise CommandError(f"Control {fecha}: diferencias en {', '.join(diferencias)}.")
        self.stdout.write(self.style.SUCCESS("Control TABLERO correcto."))
