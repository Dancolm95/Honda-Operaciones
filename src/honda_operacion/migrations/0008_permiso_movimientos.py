from django.db import migrations


ROL = "Administrador de productividad"
TIPO = {"app_label": "honda_operacion", "model": "archivomovimientos"}
CODIGO = "ver_movimientos"
NOMBRE = "Puede consultar los movimientos archivados"


def otorgar_permiso(apps, schema_editor):
    alias = schema_editor.connection.alias
    Tipo = apps.get_model("contenttypes", "ContentType")
    Permiso = apps.get_model("auth", "Permission")
    Grupo = apps.get_model("auth", "Group")
    tipo, _ = Tipo.objects.using(alias).get_or_create(**TIPO)
    permiso, _ = Permiso.objects.using(alias).get_or_create(
        content_type=tipo, codename=CODIGO, defaults={"name": NOMBRE},
    )
    grupo = Grupo.objects.using(alias).filter(name=ROL).first()
    if grupo is not None:
        grupo.permissions.add(permiso)


def retirar_permiso(apps, schema_editor):
    alias = schema_editor.connection.alias
    Grupo = apps.get_model("auth", "Group")
    grupo = Grupo.objects.using(alias).filter(name=ROL).first()
    if grupo is not None:
        permisos = grupo.permissions.using(alias).filter(
            content_type__app_label=TIPO["app_label"],
            content_type__model=TIPO["model"], codename=CODIGO,
        )
        grupo.permissions.remove(*permisos)


class Migration(migrations.Migration):
    dependencies = [("honda_operacion", "0007_hojas_y_contratos")]

    operations = [
        migrations.AlterModelOptions(
            name="archivomovimientos", options={"permissions": [(CODIGO, NOMBRE)]},
        ),
        migrations.RunPython(otorgar_permiso, retirar_permiso),
    ]
