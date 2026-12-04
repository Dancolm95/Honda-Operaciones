from io import BytesIO, StringIO
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse
from django.utils.timezone import localtime

from .acceso import OPERADOR, ROL
from .models import CierreProductividad
from .productividad import (
    FECHA_PILOTO, REPORTES_PILOTO, SEGUIMIENTO_PILOTO, comparar_seguimiento, leer_hoja,
)


DATA = settings.BASE_DIR / "data"


def adjuntar(nombre):
    return SimpleUploadedFile(nombre, (DATA / nombre).read_bytes())


def correccion_3005():
    editado = BytesIO()
    with ZipFile(DATA / REPORTES_PILOTO["3005"]) as origen, ZipFile(editado, "w") as destino:
        for parte in origen.infolist():
            contenido = origen.read(parte)
            if parte.filename == "xl/worksheets/sheet1.xml":
                hoja = ET.fromstring(contenido)
                hoja.find(".//{*}c[@r='C5']/{*}v").text = "14"
                contenido = ET.tostring(hoja)
            destino.writestr(parte, contenido)
    return SimpleUploadedFile(REPORTES_PILOTO["3005"], editado.getvalue())


class CargaWebTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("crear_operador", stdout=StringIO())
        cls.usuario = get_user_model().objects.get(username=OPERADOR)
        cls.url = reverse("cargar")

    def enviar(self, **cambios):
        datos = {
            "fecha": FECHA_PILOTO.isoformat(),
            "seguimiento": adjuntar(SEGUIMIENTO_PILOTO),
            "reporte_3001": adjuntar(REPORTES_PILOTO["3001"]),
            "reporte_3005": adjuntar(REPORTES_PILOTO["3005"]),
        }
        return self.client.post(self.url, {**datos, **cambios}, follow=True)

    def test_acceso_y_permiso_al_enviar(self):
        self.assertRedirects(self.client.get(self.url), reverse("ingresar") + "?next=" + self.url)
        self.client.force_login(self.usuario)
        self.assertContains(self.client.get(reverse("inicio")), "Cargar un cierre")
        self.assertContains(self.client.get(self.url), 'type="file"', count=3)
        grupo = Group.objects.get(name=ROL)
        grupo.permissions.remove(grupo.permissions.get(codename="importar_cierre"))
        self.assertNotContains(self.client.get(reverse("inicio")), "Cargar un cierre")
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.enviar().status_code, 403)
        self.assertFalse(CierreProductividad.objects.exists())

    def test_envio_sin_csrf(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.usuario)
        self.assertEqual(cliente.post(self.url, {}).status_code, 403)
        self.assertFalse(CierreProductividad.objects.exists())

    def test_importacion_repeticion_y_correccion_inactiva(self):
        self.client.force_login(self.usuario)
        respuesta = self.enviar(extraccion_3001="2026-12-02T18:30")
        self.assertEqual(respuesta.redirect_chain, [(self.url, 302)])
        for valor in ["55 filas", "1388", "1054"]:
            self.assertContains(respuesta, valor)
        cierre = CierreProductividad.objects.get()
        self.assertContains(respuesta, f'{reverse("consultar")}?cierre={cierre.pk}')
        originales = list(cierre.reportes.order_by("pk").values())
        local, exportacion = cierre.reportes.order_by("centro")
        self.assertEqual(localtime(local.extraido_en).isoformat(), "2026-12-02T18:30:00-05:00")
        self.assertIsNone(exportacion.extraido_en)
        self.assertEqual(local.filas[0]["archivo"], REPORTES_PILOTO["3001"])
        self.assertContains(self.enviar(), "ya registrada (activa)", count=2)
        self.assertEqual(cierre.reportes.count(), 2)
        respuesta = self.enviar(reporte_3005=correccion_3005())
        self.assertContains(respuesta, "registrada como inactiva")
        self.assertContains(respuesta, "1054")
        cargas = list(cierre.cargas.all())
        self.assertEqual([c.reportes["3005"]["tipo"] for c in cargas], ["Corrección", "Repetición", "Inicial"])
        self.assertEqual(cargas[1].reportes["3005"]["version"], exportacion.pk)
        vista = self.client.get(reverse("consultar"))
        self.assertContains(vista, "Historial de cargas del cierre (3)")
        self.assertContains(vista, localtime(cargas[0].registrada_en).strftime("%d/%m/%Y %H:%M:%S"))
        corregido = cierre.reportes.get(activo=False)
        self.assertEqual(cargas[0].reportes["3005"]["version"], corregido.pk)
        self.assertEqual(corregido.archivo, exportacion.archivo)
        self.assertEqual(next(f["recepcion"] for f in corregido.filas if f["fila"] == 5), 14)
        self.assertEqual(list(cierre.reportes.filter(activo=True).order_by("pk").values()), originales)
        self.assertEqual(CierreProductividad.objects.get().resumen, cierre.resumen)

    def test_segundo_cierre_real(self):
        self.client.force_login(self.usuario)
        self.enviar()
        piloto = CierreProductividad.objects.get()
        originales = list(piloto.reportes.order_by("pk").values())
        libro = DATA / "Seguimiento 03-12-2026.xlsx"
        respuesta = self.client.post(self.url, {
            "fecha": "2026-12-03", "seguimiento": adjuntar(libro.name),
            "reporte_3001": adjuntar("3001-3.xlsx"), "reporte_3005": adjuntar("3005-3.XLSX"),
        }, follow=True)
        self.assertContains(respuesta, "50 filas")
        cierre = CierreProductividad.objects.get(fecha_operativa="2026-12-03")
        filas = [f for r in cierre.reportes.filter(activo=True) for f in r.filas]
        control = comparar_seguimiento(filas, libro)["centros"]
        personas = {(r["H"].strip(), r["A"].strip()): r["J"].strip()
                    for n, r in leer_hoja(libro, "ZLP_70").items() if n > 1}
        self.assertEqual(personas, {(f["centro"], f["codigo_sap"]): f["persona_base"]
                                    for f in filas if f["categoria"] == "MP"})
        for centro, total in [("3001", 1324), ("3005", 901)]:
            self.assertEqual(control[centro], {
                "filas_seguimiento": 21, "total_seguimiento": total, "coincidencias": 21,
                "solo_en_sap": [], "solo_en_seguimiento": [], "diferencias": [],
            })
            self.assertEqual(cierre.resumen[centro]["suma_componentes_mp"], total)
            self.assertEqual(cierre.resumen[centro]["filas_con_diferencia_total"], 0)
            vista = self.client.get(reverse("consultar"), {"cierre": cierre.pk, "centro": centro})
            self.assertContains(vista, str(total))
        self.assertEqual(CierreProductividad.objects.get(pk=piloto.pk).resumen, piloto.resumen)
        self.assertEqual(list(piloto.reportes.order_by("pk").values()), originales)

    def test_seguimiento_modificado_no_altera_el_cierre(self):
        self.client.force_login(self.usuario)
        self.enviar()
        cierre = CierreProductividad.objects.get()
        editado = BytesIO((DATA / SEGUIMIENTO_PILOTO).read_bytes())
        with ZipFile(editado, "a") as libro:
            libro.comment = b"prueba"
        respuesta = self.enviar(seguimiento=SimpleUploadedFile(SEGUIMIENTO_PILOTO, editado.getvalue()))
        self.assertContains(respuesta, "Se requiere revisión")
        self.assertEqual(cierre.cargas.count(), 1)
        self.assertEqual(cierre.reportes.count(), 2)
        self.assertEqual(CierreProductividad.objects.get().resumen, cierre.resumen)

    def test_errores_identificables_sin_guardar(self):
        self.client.force_login(self.usuario)
        vacio = BytesIO()
        with ZipFile(vacio, "w") as libro:
            libro.writestr("xl/workbook.xml", "xml incompleto")
        casos = [
            ({"fecha": "2000-01-01"}, "Falta confirmar"),
            ({"reporte_3001": ""}, "obligatorio"),
            ({"reporte_3005": adjuntar(REPORTES_PILOTO["3001"])}, "idénticos"),
            ({"reporte_3005": SimpleUploadedFile("roto.xlsx", b"datos")}, "roto.xlsx"),
            ({"reporte_3001": SimpleUploadedFile("roto.xlsx", vacio.getvalue())}, "roto.xlsx"),
        ]
        for cambios, mensaje in casos:
            with self.subTest(mensaje=mensaje):
                respuesta = self.enviar(**cambios)
                self.assertContains(respuesta, "No se guardó la carga")
                self.assertContains(respuesta, mensaje)
                self.assertFalse(CierreProductividad.objects.exists())
