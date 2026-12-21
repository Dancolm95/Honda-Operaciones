from io import StringIO

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management import call_command
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase, TransactionTestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils.html import escape

from .acceso import OPERADOR, PERMISO_VER_MOVIMIENTOS, ROL
from .models import ArchivoMovimientos


ARCHIVOS = {
    "MOVIMIENTOS.XLSX": (392, {"3001": 107, "3005": 285}),
    "MOVIMIENTOS-2.XLSX": (1866, {"3001": 790, "3005": 1076}),
    "MOVIMIENTOS-3.XLSX": (1773, {"3001": 855, "3005": 918}),
}


class ConsultaMovimientosTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        for nombre in [*ARCHIVOS, "MOVIMIENTOS.XLSX"]:
            call_command("guardar_movimientos", settings.BASE_DIR / "data" / nombre, stdout=StringIO())
        call_command("crear_operador", stdout=StringIO())
        cls.operador = get_user_model().objects.get(username=OPERADOR)
        cls.archivo = ArchivoMovimientos.objects.defer("contenido").get(nombre="MOVIMIENTOS.XLSX")
        cls.catalogo = reverse("consultar_movimientos")
        cls.filas = reverse("filas_movimientos", args=[cls.archivo.pk])
        cls.detalle = reverse("detalle_movimiento", args=[cls.archivo.pk, 2])

    def setUp(self):
        self.client.force_login(self.operador)

    def test_operador_nuevo_ve_enlace_en_inicio(self):
        self.assertTrue(self.operador.has_perm(PERMISO_VER_MOVIMIENTOS))
        inicio = self.client.get(reverse("inicio"))
        self.assertContains(inicio, "Consultar movimientos archivados")
        self.assertContains(inicio, f'href="{self.catalogo}"')

    def test_permiso_independiente_en_catalogo_filas_y_detalle(self):
        usuario = get_user_model().objects.create_user("lector")
        self.client.force_login(usuario)
        for ruta in (self.catalogo, self.filas, self.detalle):
            with self.subTest(ruta=ruta):
                self.assertEqual(self.client.get(ruta).status_code, 403)
        inicio = self.client.get(reverse("inicio"))
        self.assertNotContains(inicio, f'href="{self.catalogo}"', status_code=403)
        usuario.user_permissions.add(Permission.objects.get(
            content_type__app_label="honda_operacion", content_type__model="archivomovimientos",
            codename="ver_movimientos",
        ))
        self.assertContains(self.client.get(reverse("inicio")), f'href="{self.catalogo}"')
        for ruta in (self.catalogo, self.filas, self.detalle):
            with self.subTest(ruta=ruta):
                self.assertEqual(self.client.get(ruta).status_code, 200)
        self.assertEqual(self.client.get(reverse("consultar_ingesta")).status_code, 403)
        self.client.logout()
        self.assertRedirects(self.client.get(self.detalle), reverse("ingresar") + "?next=" + self.detalle)

    def test_catalogo_de_los_tres_archivos_con_conteos_y_sin_duplicar_cargas(self):
        respuesta = self.client.get(self.catalogo)
        resumenes = respuesta.context["resumenes"]
        self.assertEqual({
            item["archivo"].nombre: (len(item["archivo"].filas), dict(item["centros"]))
            for item in resumenes
        }, ARCHIVOS)
        for nombre, (_, centros) in ARCHIVOS.items():
            self.assertContains(respuesta, nombre)
            for cantidad in centros.values():
                self.assertContains(respuesta, f"{cantidad} filas")
        self.assertContains(self.client.get(self.filas), "2 cargas")

    def test_busca_orden_global_y_abre_fila_original(self):
        orden = self.archivo.filas[0]["celdas"]["A"]
        respuesta = self.client.get(self.catalogo, {"q": orden})
        self.assertContains(respuesta, f'href="{self.detalle}"')
        detalle = self.client.get(self.detalle)
        self.assertContains(detalle, self.archivo.sha256)
        self.assertContains(detalle, "Fila 2 de Sheet1")
        self.assertContains(detalle, "0008173473")
        for archivo in ArchivoMovimientos.objects.defer("contenido"):
            with self.subTest(archivo=archivo.nombre):
                fila = archivo.filas[0]
                detalle = self.client.get(reverse("detalle_movimiento", args=[archivo.pk, 2]))
                celdas = detalle.context["celdas"]
                self.assertEqual(len(celdas), archivo.columnas)
                self.assertEqual({col: valor for col, _, valor, _ in celdas}, fila["celdas"])
                self.assertEqual({col: icono for col, _, _, icono in celdas if icono}, fila["iconos"])
                for columna, icono in fila["iconos"].items():
                    self.assertContains(detalle, f'<th scope="row">{columna}2</th>', html=True)
                    self.assertContains(detalle, escape(icono["descripcion"]))
                    self.assertContains(detalle, escape(icono["nombre"]))

    def test_busca_posicion_en_archivo_y_conserva_filtro_al_paginar(self):
        posicion = self.archivo.filas[0]["celdas"]["B"]
        respuesta = self.client.get(self.filas, {"q": posicion})
        self.assertContains(respuesta, f'href="{self.detalle}"')
        primera = self.client.get(self.filas, {"q": "0"})
        self.assertContains(primera, 'href="?q=0&amp;pagina=2"')
        segunda = self.client.get(self.filas, {"q": "0", "pagina": 2})
        self.assertEqual(segunda.context["pagina"].number, 2)
        self.assertTrue(all(fila["archivo"].pk == self.archivo.pk for fila in segunda.context["pagina"]))
        self.assertContains(self.client.get(self.filas, {"q": "0008173473"}),
                            "No se encontraron filas con esa orden o posición.")

    def test_solo_lectura_sin_cargar_binarios(self):
        for ruta in (self.catalogo, self.filas, self.detalle):
            with self.subTest(ruta=ruta):
                with CaptureQueriesContext(connection) as consultas:
                    self.assertEqual(self.client.get(ruta).status_code, 200)
                for consulta in consultas:
                    self.assertTrue(consulta["sql"].lstrip().upper().startswith("SELECT"))
                    self.assertNotIn('"contenido"', consulta["sql"])
                self.assertEqual(self.client.head(ruta).status_code, 200)
                self.assertEqual(self.client.post(ruta).status_code, 405)

    def test_archivo_o_fila_inexistente_da_404(self):
        self.assertEqual(self.client.get(reverse("filas_movimientos", args=[999])).status_code, 404)
        self.assertEqual(self.client.get(reverse("detalle_movimiento", args=[999, 2])).status_code, 404)
        self.assertEqual(self.client.get(reverse("detalle_movimiento", args=[self.archivo.pk, 1])).status_code, 404)


class MigracionMovimientosTests(TransactionTestCase):
    def test_otorga_permiso_al_grupo_existente_y_lo_retira_al_revertir(self):
        anterior = [("honda_operacion", "0007_hojas_y_contratos")]
        movimientos = [("honda_operacion", "0008_permiso_movimientos")]
        ejecutor = MigrationExecutor(connection)
        actual = ejecutor.loader.graph.leaf_nodes()
        try:
            ejecutor.migrate(anterior)
            grupo = Group.objects.create(name=ROL)
            previo = Permission.objects.get(content_type__app_label="honda_operacion", codename="ver_ingesta")
            grupo.permissions.add(previo)
            otro = Group.objects.create(name="Otro grupo")

            MigrationExecutor(connection).migrate(movimientos)
            self.assertEqual(set(grupo.permissions.values_list("codename", flat=True)),
                             {"ver_ingesta", "ver_movimientos"})
            self.assertFalse(otro.permissions.exists())

            MigrationExecutor(connection).migrate(anterior)
            self.assertEqual(list(grupo.permissions.values_list("codename", flat=True)), ["ver_ingesta"])
        finally:
            MigrationExecutor(connection).migrate(actual)
