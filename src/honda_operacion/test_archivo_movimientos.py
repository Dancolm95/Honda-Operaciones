"""Archivo de origen e historial de cargas repetidas de MOVIMIENTOS."""

from hashlib import sha256
from io import StringIO

from django.conf import settings
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from .models import ArchivoMovimientos, CargaMovimientos


DATA = settings.BASE_DIR / "data"


class ArchivoMovimientosTests(TestCase):
    def guardar(self, nombre):
        salida = StringIO()
        call_command("guardar_movimientos", DATA / nombre, stdout=salida)
        return salida.getvalue()

    def test_repeticion_y_otro_origen(self):
        self.assertIn("Nuevo", self.guardar("MOVIMIENTOS.XLSX"))
        self.assertIn("Repetición", self.guardar("MOVIMIENTOS.XLSX"))
        self.assertEqual(ArchivoMovimientos.objects.count(), 1)
        original = ArchivoMovimientos.objects.get()
        self.assertEqual(original.sha256, sha256(bytes(original.contenido)).hexdigest())
        self.assertEqual(len(original.filas), 392)
        self.assertEqual(original.filas[0]["celdas"]["G"], "0008173473")
        self.assertIn("Confirmado sin diferencia", original.filas[0]["iconos"]["K"]["descripcion"])
        self.assertTrue(timezone.is_aware(original.registrado_en))
        self.assertEqual(list(CargaMovimientos.objects.order_by("pk").values_list(
            "repetida", flat=True
        )), [False, True])

        self.assertIn("Nuevo", self.guardar("MOVIMIENTOS-2.XLSX"))
        self.assertEqual(ArchivoMovimientos.objects.count(), 2)
        self.assertEqual(CargaMovimientos.objects.count(), 3)
        self.assertEqual(ArchivoMovimientos.objects.get(columnas=69).filas[0]["fila"], 2)

    def test_entrada_invalida_no_registra_carga(self):
        from django.core.management.base import CommandError

        with self.assertRaisesMessage(CommandError, "No se pudo leer MOVIMIENTOS"):
            self.guardar("archivo_inexistente.xlsx")
        self.assertFalse(ArchivoMovimientos.objects.exists())
        self.assertFalse(CargaMovimientos.objects.exists())
