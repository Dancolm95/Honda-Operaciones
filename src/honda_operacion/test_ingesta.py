"""I01: archivo exacto, eventos, rechazo de entradas y permisos independientes."""

from datetime import date, datetime
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management import call_command, CommandError
from django.db import connection, IntegrityError, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from .acceso import OPERADOR, ROL, permisos_productividad
from .ingesta import archivar_libro, MAX_ARCHIVO, MAX_DESCOMPRIMIDO
from .models import ArchivoOrigen, CargaOrigen


DATA = settings.BASE_DIR / "data"
LIBRO_02 = DATA / "Seguimiento 02-12-2026.xlsx"
LIBRO_03 = DATA / "Seguimiento 03-12-2026.xlsx"
CORTE = date(2026, 12, 2)


def modificar_libro(**cambios):
    salida = BytesIO()
    with ZipFile(LIBRO_02) as origen, ZipFile(salida, "w", ZIP_DEFLATED) as destino:
        for parte in origen.infolist():
            contenido = cambios.get(parte.filename, origen.read(parte))
            if contenido is not None:
                destino.writestr(parte, contenido)
    return salida.getvalue()


class ArchivoLibroTests(TestCase):
    def guardar(self, ruta, fecha=CORTE):
        salida = StringIO()
        call_command("archivar_libro", str(ruta), "--fecha", fecha.isoformat(), stdout=salida)
        return salida.getvalue()

    def test_libros_reales_bytes_hashes_cortes_y_repeticion(self):
        self.assertIn("Nuevo", self.guardar(LIBRO_02))
        self.assertIn("Repetición", self.guardar(LIBRO_02))
        self.assertEqual(ArchivoOrigen.objects.count(), 1)
        self.assertEqual(CargaOrigen.objects.count(), 2)
        self.assertIn("Nuevo", self.guardar(LIBRO_03, date(2026, 12, 3)))
        self.assertEqual(ArchivoOrigen.objects.count(), 2)
        self.assertEqual(list(CargaOrigen.objects.order_by("pk").values_list(
            "repetida", "corte"
        )), [(False, CORTE), (True, CORTE), (False, date(2026, 12, 3))])
        for ruta, longitud, huella in (
            (LIBRO_02, 902398, "892b042d4051592391593705b48b3791f8b5224879152c7b2ec79ebfccd73bfd"),
            (LIBRO_03, 787905, "aeb255044e7b50507804ca96c500bd62c05ad39bd76fd1b163a9a617208d91e8"),
        ):
            with self.subTest(libro=ruta.name):
                archivo = ArchivoOrigen.objects.get(sha256=huella)
                self.assertEqual(archivo.nombre, ruta.name)
                self.assertEqual(bytes(archivo.contenido), ruta.read_bytes())
                self.assertEqual(len(archivo.contenido), longitud)
                self.assertEqual(sha256(bytes(archivo.contenido)).hexdigest(), huella)
                self.assertTrue(timezone.is_aware(archivo.recibido_en))
                for carga in archivo.cargas.all():
                    self.assertEqual(carga.nombre_recibido, ruta.name)
                    self.assertTrue(timezone.is_aware(carga.registrada_en))

    def test_mismos_bytes_otro_nombre_y_corte_no_duplican_origen(self):
        self.guardar(LIBRO_02)
        with TemporaryDirectory() as tmp:
            renombrado = Path(tmp) / "  copia sin fecha.XLSX"
            renombrado.write_bytes(LIBRO_02.read_bytes())
            self.guardar(renombrado, date(2026, 11, 30))
        self.assertEqual(ArchivoOrigen.objects.count(), 1)
        archivo = ArchivoOrigen.objects.get()
        carga = CargaOrigen.objects.first()
        self.assertEqual(archivo.nombre, LIBRO_02.name)
        self.assertEqual(carga.nombre_recibido, renombrado.name)
        self.assertEqual(carga.corte, date(2026, 11, 30))
        self.assertTrue(carga.repetida)

    def test_fecha_obligatoria_y_valida(self):
        with self.assertRaisesMessage(CommandError, "--fecha"):
            call_command("archivar_libro", str(LIBRO_02))
        with self.assertRaises(CommandError):
            call_command("archivar_libro", str(LIBRO_02), "--fecha", "2026-02-30")
        for fecha in (None, "2026-12-02", datetime(2026, 12, 2)):
            with self.subTest(fecha=fecha), self.assertRaisesMessage(ValueError, "explícita"):
                archivar_libro(LIBRO_02, fecha)
        self.assertFalse(ArchivoOrigen.objects.exists())
        self.assertFalse(CargaOrigen.objects.exists())

    def test_archivo_inexistente(self):
        with self.assertRaisesMessage(CommandError, "No se pudo archivar"):
            self.guardar(DATA / "no_existe.xlsx")
        self.assertFalse(ArchivoOrigen.objects.exists())
        self.assertFalse(CargaOrigen.objects.exists())

    def test_entrada_invalida_no_guarda_origen_ni_evento(self):
        zip_vacio = BytesIO()
        with ZipFile(zip_vacio, "w"):
            pass
        casos = [
            ("archivo.csv", b"SAP;Nombre"),
            ("vacio.xlsx", b""),
            ("roto.xlsx", b"no es un zip"),
            ("zip.xlsx", zip_vacio.getvalue()),
            ("sin_libro.xlsx", modificar_libro(**{"xl/workbook.xml": None})),
            ("xml_roto.xlsx", modificar_libro(**{"xl/workbook.xml": b"<workbook"})),
            ("otro_xml.xlsx", modificar_libro(**{"xl/workbook.xml": b"<otro/>"})),
            ("sin_tipos.xlsx", modificar_libro(**{"[Content_Types].xml": None})),
            ("sin_relaciones.xlsx", modificar_libro(**{"xl/_rels/workbook.xml.rels": None})),
            ("sin_raiz.xlsx", modificar_libro(**{"_rels/.rels": None})),
            ("sin_hoja.xlsx", modificar_libro(**{"xl/worksheets/sheet1.xml": None})),
        ]
        with TemporaryDirectory() as tmp:
            for nombre, contenido in casos:
                with self.subTest(nombre=nombre):
                    ruta = Path(tmp) / nombre
                    ruta.write_bytes(contenido)
                    with self.assertRaisesMessage(CommandError, "No se pudo archivar"):
                        self.guardar(ruta)
                    self.assertFalse(ArchivoOrigen.objects.exists())
                    self.assertFalse(CargaOrigen.objects.exists())

    def test_limite_comprimido(self):
        with TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "grande.xlsx"
            with ruta.open("wb") as archivo:
                archivo.truncate(MAX_ARCHIVO + 1)
            with self.assertRaisesMessage(CommandError, "20 MiB"):
                self.guardar(ruta)
        self.assertFalse(ArchivoOrigen.objects.exists())
        self.assertFalse(CargaOrigen.objects.exists())

    def test_zip_danado_no_agrega_un_evento_al_archivo_previo(self):
        self.guardar(LIBRO_02)
        contenido = bytearray(LIBRO_02.read_bytes())
        with ZipFile(BytesIO(contenido)) as libro:
            parte = libro.getinfo("xl/worksheets/sheet1.xml")
            inicio = parte.header_offset
            largo_nombre = int.from_bytes(contenido[inicio + 26:inicio + 28], "little")
            largo_extra = int.from_bytes(contenido[inicio + 28:inicio + 30], "little")
            contenido[inicio + 30 + largo_nombre + largo_extra] ^= 0xFF
        with TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "danado.xlsx"
            ruta.write_bytes(contenido)
            with self.assertRaisesMessage(CommandError, "No se pudo archivar"):
                self.guardar(ruta)
        self.assertEqual(ArchivoOrigen.objects.count(), 1)
        self.assertEqual(CargaOrigen.objects.count(), 1)
        self.assertEqual(bytes(ArchivoOrigen.objects.get().contenido), LIBRO_02.read_bytes())

    def test_limite_descomprimido(self):
        with TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "comprimido.xlsx"
            with ZipFile(ruta, "w", ZIP_DEFLATED) as libro:
                with libro.open("grande.xml", "w") as parte:
                    for _ in range(MAX_DESCOMPRIMIDO // 1024**2 + 1):
                        parte.write(b"0" * 1024**2)
            self.assertLess(ruta.stat().st_size, MAX_ARCHIVO)
            with self.assertRaisesMessage(CommandError, "100 MiB"):
                self.guardar(ruta)
        self.assertFalse(ArchivoOrigen.objects.exists())
        self.assertFalse(CargaOrigen.objects.exists())

    def test_fallo_al_registrar_evento_revierte_origen(self):
        with patch.object(CargaOrigen.objects, "create", side_effect=IntegrityError("fallo")):
            with self.assertRaises(IntegrityError):
                self.guardar(LIBRO_02)
        self.assertFalse(ArchivoOrigen.objects.exists())
        self.assertFalse(CargaOrigen.objects.exists())

    def test_hash_unico_en_la_base(self):
        self.guardar(LIBRO_02)
        archivo = ArchivoOrigen.objects.get()
        with self.assertRaises(IntegrityError), transaction.atomic():
            ArchivoOrigen.objects.create(
                nombre="copia.xlsx", sha256=archivo.sha256, contenido=archivo.contenido,
            )
        self.assertEqual(ArchivoOrigen.objects.count(), 1)


class PermisosIngestaTests(TestCase):
    def test_operador_nuevo_y_permisos_independientes(self):
        call_command("crear_operador", stdout=StringIO())
        usuario = get_user_model().objects.get(username=OPERADOR)
        self.assertTrue(usuario.has_perm("honda_operacion.archivar_libro"))
        self.assertTrue(usuario.has_perm("honda_operacion.ver_ingesta"))
        otro = get_user_model().objects.create_user("lector")
        self.assertFalse(otro.has_perm("honda_operacion.ver_ingesta"))
        permiso = Permission.objects.get(
            content_type__app_label="honda_operacion", codename="ver_ingesta",
        )
        otro.user_permissions.add(permiso)
        otro = get_user_model().objects.get(pk=otro.pk)
        self.assertTrue(otro.has_perm("honda_operacion.ver_ingesta"))
        self.assertFalse(otro.has_perm("honda_operacion.archivar_libro"))
        self.assertFalse(permisos_productividad(otro))
        grupo = Group.objects.get(name=ROL)
        grupo.permissions.remove(grupo.permissions.get(codename="archivar_libro"))
        usuario = get_user_model().objects.get(pk=usuario.pk)
        self.assertFalse(usuario.has_perm("honda_operacion.archivar_libro"))
        self.assertTrue(usuario.has_perm("honda_operacion.ver_ingesta"))
        self.assertEqual(permisos_productividad(usuario), {"importar_cierre", "activar_reporte"})


class MigracionIngestaTests(TransactionTestCase):
    def test_migrar_otorga_permisos_al_grupo_existente(self):
        anterior = [
            ("honda_operacion", "0005_archivomovimientos_cargamovimientos"),
            ("auth", "0012_alter_user_first_name_max_length"),
        ]
        actual = [("honda_operacion", "0006_archivoorigen_cargaorigen")]
        ejecutor = MigrationExecutor(connection)
        try:
            ejecutor.migrate(anterior)
            apps = ejecutor.loader.project_state(anterior).apps
            grupo = apps.get_model("auth", "Group").objects.create(name=ROL)
            tipo = apps.get_model("contenttypes", "ContentType").objects.get(
                app_label="honda_operacion", model="reporteproductividad",
            )
            previo = apps.get_model("auth", "Permission").objects.get(
                content_type=tipo, codename="importar_cierre",
            )
            grupo.permissions.add(previo)
            ejecutor = MigrationExecutor(connection)
            ejecutor.migrate(actual)
            self.assertEqual(set(Group.objects.get(pk=grupo.pk).permissions.values_list(
                "codename", flat=True
            )), {"importar_cierre", "archivar_libro", "ver_ingesta"})
        finally:
            MigrationExecutor(connection).migrate(actual)
