from django.db import models
from django.conf import settings
from django.core.validators import RegexValidator


class CierreProductividad(models.Model):
    fecha_operativa = models.DateField()
    origen_fecha_operativa = models.CharField(max_length=255)
    importado_en = models.DateTimeField(auto_now_add=True)
    resumen = models.JSONField()


class ReporteProductividad(models.Model):
    cierre = models.ForeignKey(
        CierreProductividad, on_delete=models.CASCADE, related_name="reportes"
    )
    centro = models.CharField(max_length=4)
    archivo = models.CharField(max_length=255)
    sha256 = models.CharField(max_length=64, null=True, blank=True)
    extraido_en = models.DateTimeField(null=True, blank=True)
    filas = models.JSONField()
    activo = models.BooleanField(default=True)

    class Meta:
        permissions = [
            ("importar_cierre", "Puede importar un cierre de productividad"),
            ("activar_reporte", "Puede activar una versión de un reporte"),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["cierre", "centro"],
                condition=models.Q(activo=True),
                name="un_reporte_activo_por_centro",
            ),
        ]


class CargaProductividad(models.Model):
    cierre = models.ForeignKey(CierreProductividad, on_delete=models.CASCADE, related_name="cargas")
    registrada_en = models.DateTimeField(auto_now_add=True)
    reportes = models.JSONField()

    class Meta:
        ordering = ["-pk"]


class ArchivoMovimientos(models.Model):
    nombre = models.CharField(max_length=255)
    sha256 = models.CharField(max_length=64, unique=True)
    columnas = models.PositiveSmallIntegerField()
    contenido = models.BinaryField()
    filas = models.JSONField()
    registrado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        permissions = [("ver_movimientos", "Puede consultar los movimientos archivados")]


class CargaMovimientos(models.Model):
    archivo = models.ForeignKey(ArchivoMovimientos, on_delete=models.CASCADE, related_name="cargas")
    nombre_recibido = models.CharField(max_length=255)
    registrada_en = models.DateTimeField(auto_now_add=True)
    repetida = models.BooleanField()

    class Meta:
        ordering = ["-pk"]


class ArchivoOrigen(models.Model):
    nombre = models.CharField(max_length=255)
    sha256 = models.CharField(max_length=64, unique=True)
    contenido = models.BinaryField()
    recibido_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        permissions = [
            ("archivar_libro", "Puede archivar el libro de un corte"),
            ("ver_ingesta", "Puede consultar los libros archivados"),
        ]


class CargaOrigen(models.Model):
    archivo = models.ForeignKey(
        ArchivoOrigen, on_delete=models.PROTECT, related_name="cargas"
    )
    hojas = models.ManyToManyField("HojaOrigen", related_name="cargas", blank=True)
    corte = models.DateField()
    nombre_recibido = models.CharField(max_length=255)
    registrada_en = models.DateTimeField(auto_now_add=True)
    repetida = models.BooleanField()

    class Meta:
        ordering = ["-pk"]


class EstadoHoja(models.TextChoices):
    ARCHIVADA = "archivada", "Archivada"
    POR_CONFIRMAR = "por_confirmar", "Por confirmar"
    HABILITADA = "habilitada", "Habilitada"


class ContratoHoja(models.Model):
    nombre = models.CharField(max_length=255, unique=True)
    modulo = models.CharField(max_length=50, blank=True)
    tipo = models.CharField(max_length=50)
    fila_encabezado = models.PositiveSmallIntegerField()
    encabezados_requeridos = models.JSONField(default=dict)
    columnas_clave = models.JSONField(default=list)
    estado = models.CharField(max_length=20, choices=EstadoHoja.choices)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(fila_encabezado__gte=1),
                name="contrato_encabezado_desde_uno",
            ),
        ]


class HojaOrigen(models.Model):
    archivo = models.ForeignKey(ArchivoOrigen, on_delete=models.PROTECT, related_name="hojas")
    nombre = models.CharField(max_length=255)
    fila_encabezado = models.PositiveSmallIntegerField(null=True, blank=True)
    rango = models.CharField(max_length=50, blank=True)
    sha256 = models.CharField(max_length=64)
    filas = models.PositiveIntegerField()
    columnas = models.PositiveIntegerField()
    encabezados = models.JSONField(default=dict, blank=True)
    estado = models.CharField(max_length=20, choices=EstadoHoja.choices)
    periodo = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["archivo", "nombre"], name="una_hoja_por_archivo_nombre"),
        ]


class HojaVigente(models.Model):
    corte = models.DateField()
    nombre = models.CharField(max_length=255, editable=False)
    hoja = models.ForeignKey(HojaOrigen, on_delete=models.PROTECT, related_name="vigencias")

    def save(self, *args, **kwargs):
        self.nombre = self.hoja.nombre
        if kwargs.get("update_fields") is not None:
            kwargs["update_fields"] = set(kwargs["update_fields"]) | {"nombre"}
        return super().save(*args, **kwargs)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["corte", "nombre"], name="una_hoja_vigente_por_corte_nombre"),
        ]


class ArchivoTablero(models.Model):
    tipo = models.CharField(max_length=30)
    nombre = models.CharField(max_length=255)
    sha256 = models.CharField(max_length=64, unique=True)
    filas = models.JSONField()

    class Meta:
        permissions = [("ver_tablero", "Puede consultar el tablero")]


class CargaTablero(models.Model):
    archivo = models.ForeignKey(ArchivoTablero, on_delete=models.PROTECT, related_name="cargas")
    corte = models.DateField()
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    registrada_en = models.DateTimeField(auto_now_add=True)
    repetida = models.BooleanField()

    class Meta:
        ordering = ["-pk"]


HORAS = ("08:00", "09:00", "10:30", "11:30", "12:30", "13:30", "15:30", "17:30", "18:00", "20:00")


class CrudoHorario(models.Model):
    # El XLSX conserva todas las celdas sin duplicar filas SAP de PRODUCTIVIDAD.
    tipo = models.CharField(max_length=30)
    nombre = models.CharField(max_length=255)
    sha256 = models.CharField(max_length=64, unique=True)
    contenido = models.BinaryField()


class ConjuntoHorario(models.Model):
    corte = models.DateField()
    hora = models.CharField(max_length=5, choices=[(hora, hora) for hora in HORAS])
    activo = models.BooleanField(default=True)
    reporte_3001 = models.ForeignKey(CrudoHorario, on_delete=models.PROTECT, related_name="+")
    reporte_3005 = models.ForeignKey(CrudoHorario, on_delete=models.PROTECT, related_name="+")
    packing = models.ForeignKey(CrudoHorario, on_delete=models.PROTECT, related_name="+")
    pendientes = models.ForeignKey(CrudoHorario, on_delete=models.PROTECT, related_name="+")
    exportacion = models.ForeignKey(CrudoHorario, on_delete=models.PROTECT, related_name="+")

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(hora__in=HORAS), name="hora_extraccion_local"),
            models.UniqueConstraint(
                fields=["corte", "hora"], condition=models.Q(activo=True),
                name="un_conjunto_activo_por_hora",
            ),
            models.UniqueConstraint(
                fields=["corte", "hora", "reporte_3001", "reporte_3005", "packing", "pendientes", "exportacion"],
                name="una_version_por_conjunto",
            ),
        ]


class IntentoHorario(models.Model):
    conjunto = models.ForeignKey(ConjuntoHorario, on_delete=models.PROTECT, related_name="intentos")
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    registrada_en = models.DateTimeField(auto_now_add=True)
    nombres_recibidos = models.JSONField()
    repetida = models.BooleanField()
    base = models.OneToOneField(
        CargaTablero, null=True, on_delete=models.PROTECT, related_name="intento_horario",
    )


class ParametroLocal(models.Model):
    periodo = models.CharField(
        max_length=7, unique=True,
        validators=[RegexValidator(
            r"\A(?!0000)[0-9]{4}-(0[1-9]|1[0-2])\Z",
            message="Ingrese un período con formato YYYY-MM.",
        )],
    )
    plan_picking = models.PositiveIntegerField(null=True, blank=True)
    plan_packing = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        verbose_name = "plan mensual de Local (v0.4)"
        verbose_name_plural = "planes mensuales de Local (v0.4)"

    def __str__(self):
        return self.periodo


class ParametroFactura(models.Model):
    periodo = models.CharField(
        max_length=7,
        validators=[RegexValidator(
            r"\A(?!0000)[0-9]{4}-(0[1-9]|1[0-2])\Z",
            message="Ingrese un período con formato YYYY-MM.",
        )],
    )
    factura = models.CharField(max_length=100)
    lc = models.PositiveIntegerField(null=True, blank=True)
    tipo_transporte = models.CharField(max_length=50, blank=True)
    observaciones = models.TextField(blank=True)

    class Meta:
        verbose_name = "parámetro de factura"
        verbose_name_plural = "parámetros de facturas"
        constraints = [
            models.UniqueConstraint(fields=["periodo", "factura"], name="un_parametro_por_periodo_factura"),
        ]

    def __str__(self):
        return f"{self.periodo} · {self.factura}"


def total_meta(indicador):
    return models.GeneratedField(
        expression=(models.F(f"{indicador}_2w") + models.F(f"{indicador}_4w")
                    + models.F(f"{indicador}_olva")),
        output_field=models.PositiveBigIntegerField(),
        db_persist=True,
    )


class PerfilLocal(models.Model):
    periodo = models.CharField(
        "mes", max_length=7, help_text="AAAA-MM",
        validators=[RegexValidator(
            r"\A(?!0000)[0-9]{4}-(0[1-9]|1[0-2])\Z",
            message="Ingrese un período con formato YYYY-MM.",
        )],
    )
    fecha = models.DateField("fecha de excepción", null=True, blank=True)
    picking_2w = models.PositiveIntegerField("Picking · 2W", null=True, blank=True)
    picking_4w = models.PositiveIntegerField("Picking · 4W", null=True, blank=True)
    picking_olva = models.PositiveIntegerField("Picking · OLVA", null=True, blank=True)
    packing_2w = models.PositiveIntegerField("Packing · 2W", null=True, blank=True)
    packing_4w = models.PositiveIntegerField("Packing · 4W", null=True, blank=True)
    packing_olva = models.PositiveIntegerField("Packing · OLVA", null=True, blank=True)
    meta_picking = total_meta("picking")
    meta_packing = total_meta("packing")
    proyecciones = models.JSONField(default=dict, editable=False)

    class Meta:
        verbose_name = "perfil o excepción de Local"
        verbose_name_plural = "metas y proyecciones de Local"
        constraints = [
            models.UniqueConstraint(fields=["periodo"], condition=models.Q(fecha=None),
                                    name="un_perfil_mensual_local"),
            models.UniqueConstraint(fields=["fecha"], name="una_excepcion_local_por_fecha"),
        ]

    def __str__(self):
        return f"Excepción {self.fecha}" if self.fecha else f"Perfil mensual {self.periodo}"


class CambioLocal(models.Model):
    perfil = models.ForeignKey(PerfilLocal, on_delete=models.PROTECT)
    indicador = models.CharField(max_length=7)
    hora = models.CharField(max_length=5, blank=True)
    antes = models.JSONField()
    despues = models.JSONField()
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    momento = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "cambio de Local"
        verbose_name_plural = "historial de metas y proyecciones de Local"
        ordering = ["-pk"]

    def __str__(self):
        return f"{self.perfil} · {self.indicador} · {self.hora or 'meta diaria'}"
