"""T16: acumulados y diferencias observadas, con XLSX sintéticos y SQLite de pruebas."""

import json
import re

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from .models import ConjuntoHorario, IntentoHorario
from .tablero import contexto_recepcion
from . import test_tablero as fixtures
from .test_tablero import DIA21, DIA22, datos_diarios


class AcumuladosT16Tests(TestCase):
    datos = fixtures.ConjuntosHorariosTests.datos
    aceptar = fixtures.ConjuntosHorariosTests.aceptar

    @classmethod
    def setUpTestData(cls):
        cls.staff = get_user_model().objects.create_user("staff-t16", is_staff=True)
        cls.lector = get_user_model().objects.create_user("lector-t16")
        cls.lector.user_permissions.add(Permission.objects.get(codename="ver_tablero"))
        cls.url = reverse("cargar_tablero")

    def setUp(self):
        self.client.force_login(self.staff)

    def consultar(self):
        respuesta = self.client.get(reverse("local"))
        self.assertEqual(respuesta.status_code, 200)
        grafico = json.loads(re.search(
            r'<script id="datos-acumulados-local" type="application/json">(.*?)</script>',
            respuesta.content.decode(),
        )[1])
        evolucion = respuesta.context["evolucion"]
        self.assertEqual(grafico["horas"], [hora for hora, _ in evolucion])
        self.assertEqual(len(grafico["horas"]), 10)
        self.assertEqual([s["name"] for s in grafico["series"]], ["Picking", "Packing"])
        for indice, serie in enumerate(grafico["series"]):
            self.assertEqual(serie["data"], [valores[indice]["real"] for _, valores in evolucion])
        return respuesta, dict(evolucion), grafico

    def test_c15_primer_corte_hueco_positivo_negativo_y_variacion_cero(self):
        for hora, picking, packing in (
            ("09:00", 120, 80), ("11:30", 180, 110),
            ("12:30", 150, 100), ("13:30", 150, 100),
        ):
            self.aceptar(self.datos(hora, picking, packing))
        respuesta, filas, grafico = self.consultar()
        self.assertEqual(grafico["series"][0]["data"], [None, 120, None, 180, 150, 150, None, None, None, None])
        self.assertEqual(grafico["series"][1]["data"], [None, 80, None, 110, 100, 100, None, None, None, None])
        for hora in ("08:00", "09:00", "10:30", "15:30", "20:00"):
            for dato in filas[hora]:
                self.assertIsNone(dato["variacion"])
                self.assertIsNone(dato["referencia"])
        for hora, referencia, diferencias in (
            ("11:30", "09:00", [60, 30]),
            ("12:30", "11:30", [-30, -10]),
            ("13:30", "12:30", [0, 0]),
        ):
            for dato, diferencia in zip(filas[hora], diferencias):
                self.assertEqual((dato["variacion"], dato["referencia"]), (diferencia, referencia))
                signo = "+" if diferencia >= 0 else ""
                self.assertContains(respuesta, f"{signo}{diferencia} desde las {referencia}")
        self.assertEqual([i["real"] for i in respuesta.context["indicadores"]], [150, 100])

    def test_cero_observado_no_es_hora_sin_carga(self):
        self.aceptar(self.datos("08:00", 0, 0))
        self.aceptar(self.datos("10:30", 10, 0))
        respuesta, filas, grafico = self.consultar()
        for serie in grafico["series"]:
            self.assertEqual(serie["data"][0], 0)
            self.assertIsNone(serie["data"][1])
        self.assertEqual([d["variacion"] for d in filas["10:30"]], [10, 0])
        self.assertContains(respuesta, '<td class="real">0</td>', html=True)
        self.assertContains(respuesta, '<td>sin carga</td>', html=True)
        self.assertContains(respuesta, "+0 desde las 08:00")

    def test_correcciones_recalculan_diferencias_y_reenvios_no_duplican(self):
        for hora, picking, packing in (("09:00", 120, 80), ("11:30", 180, 110), ("12:30", 200, 120)):
            self.aceptar(self.datos(hora, picking, packing))
        self.aceptar(self.datos("11:30", 110, 70))
        _, filas, grafico = self.consultar()
        self.assertEqual([d["variacion"] for d in filas["11:30"]], [-10, -10])
        self.assertEqual([d["variacion"] for d in filas["12:30"]], [90, 50])
        self.assertEqual(grafico["series"][0]["data"][3], 110)
        self.aceptar(self.datos("09:00", 130, 90))
        _, filas, vigente = self.consultar()
        self.assertEqual([d["variacion"] for d in filas["11:30"]], [-20, -20])
        self.assertEqual([d["variacion"] for d in filas["12:30"]], [90, 50])
        for picking, packing in ((110, 70), (180, 110)):
            self.assertTrue(self.aceptar(self.datos("11:30", picking, packing))["repetida"])
            self.assertEqual(self.consultar()[2], vigente)
        self.assertEqual(ConjuntoHorario.objects.count(), 5)
        self.assertEqual(ConjuntoHorario.objects.filter(activo=True).count(), 3)
        self.assertEqual(IntentoHorario.objects.count(), 7)

    def test_incompleto_o_sin_intento_valido_no_aporta_punto_ni_referencia(self):
        self.aceptar(self.datos("09:00", 120, 80))
        incompleto = self.datos("10:30", 150, 100)
        del incompleto["packing"]
        self.assertContains(self.client.post(self.url, incompleto), "carga incompleta")
        self.aceptar(self.datos("11:30", 180, 110))
        self.aceptar(self.datos("12:30", 200, 120))
        IntentoHorario.objects.filter(conjunto__hora="11:30").delete()
        _, filas, grafico = self.consultar()
        self.assertIsNone(grafico["series"][0]["data"][2])
        self.assertIsNone(grafico["series"][0]["data"][3])
        self.assertEqual((filas["12:30"][0]["variacion"], filas["12:30"][0]["referencia"]), (80, "09:00"))

    def test_otro_dia_no_hereda_valores_ni_referencia(self):
        self.aceptar(self.datos("20:00", 250, 200, DIA21))
        self.aceptar(self.datos("09:00", 0, 0, DIA22))
        respuesta, filas, grafico = self.consultar()
        self.assertEqual(respuesta.context["corte"], DIA22)
        self.assertEqual(grafico["series"][0]["data"], [None, 0, None, None, None, None, None, None, None, None])
        self.assertIsNone(filas["09:00"][0]["variacion"])
        self.assertIsNone(filas["09:00"][0]["referencia"])

    def test_cierre_sin_hora_no_se_convierte_en_punto_y_t15_se_conserva(self):
        self.aceptar(datos_diarios(3))
        respuesta, filas, grafico = self.consultar()
        self.assertContains(respuesta, "Cierre diario sin hora confirmada")
        self.assertEqual([i["real"] for i in respuesta.context["indicadores"]], [429, 570])
        for serie in grafico["series"]:
            self.assertEqual(serie["data"], [None] * 10)
        for valores in filas.values():
            self.assertTrue(all(d["variacion"] is None for d in valores))
        self.assertEqual(respuesta.context["pendientes_packing"]["total"], 867)
        self.assertContains(respuesta, 'class="packing-detalle"')

    def test_permisos_lectura_sin_escrituras_y_recepcion_conservada(self):
        self.aceptar(datos_diarios(2))
        self.aceptar(datos_diarios(3))
        recepcion = contexto_recepcion()
        self.aceptar(self.datos("09:00", 120, 80, corte=recepcion["corte"]))
        self.aceptar(self.datos("11:30", 180, 110, corte=recepcion["corte"]))
        for usuario in (self.staff, self.lector):
            self.client.force_login(usuario)
            with CaptureQueriesContext(connection) as consultas:
                respuesta, _, _ = self.consultar()
                nueva_recepcion = contexto_recepcion()
            self.assertFalse(any(re.match(r"\s*(INSERT|UPDATE|DELETE|REPLACE|CREATE|ALTER|DROP)\b", q["sql"], re.I)
                                 for q in consultas))
            self.assertEqual(nueva_recepcion, recepcion)
            self.assertEqual(respuesta.context["pendientes_packing"]["total"], 867)
            self.assertEqual([i["real"] for i in respuesta.context["indicadores"]], [180, 110])
            self.assertEqual(self.client.post(reverse("local")).status_code, 405)
            self.assertEqual(self.client.get(reverse("recepcion")).status_code, 200)
        self.assertEqual(self.client.post(self.url, self.datos()).status_code, 403)
        self.client.force_login(get_user_model().objects.create_user("sin-permiso-t16"))
        self.assertEqual(self.client.get(reverse("local")).status_code, 403)
        self.client.logout()
        self.assertRedirects(self.client.get(reverse("local")), reverse("ingresar") + "?next=/local/")
