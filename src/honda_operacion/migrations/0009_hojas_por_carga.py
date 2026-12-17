from django.db import migrations, models


def vincular_hojas_archivadas(apps, schema_editor):
    Archivo = apps.get_model("honda_operacion", "ArchivoOrigen")
    Carga = apps.get_model("honda_operacion", "CargaOrigen")
    vinculos = Carga.hojas.through.objects.using(schema_editor.connection.alias)
    archivos = (
        Archivo.objects.using(schema_editor.connection.alias).only("pk")
        .prefetch_related("hojas", "cargas")
    )
    # Antes de I04, cada carga mostraba las hojas registradas para su archivo.
    for archivo in archivos.iterator(chunk_size=100):
        vinculos.bulk_create([
            vinculos.model(cargaorigen_id=carga.pk, hojaorigen_id=hoja.pk)
            for carga in archivo.cargas.all()
            for hoja in archivo.hojas.all()
        ])


class Migration(migrations.Migration):
    dependencies = [("honda_operacion", "0008_permiso_movimientos")]

    operations = [
        migrations.AddField(
            model_name="cargaorigen",
            name="hojas",
            field=models.ManyToManyField(blank=True, related_name="cargas", to="honda_operacion.hojaorigen"),
        ),
        migrations.RunPython(vincular_hojas_archivadas, migrations.RunPython.noop),
    ]
