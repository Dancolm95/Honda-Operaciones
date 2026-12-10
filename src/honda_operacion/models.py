from django.db import models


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
    corte = models.DateField()
    nombre_recibido = models.CharField(max_length=255)
    registrada_en = models.DateTimeField(auto_now_add=True)
    repetida = models.BooleanField()

    class Meta:
        ordering = ["-pk"]
