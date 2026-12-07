# Honda Operación

El proyecto parte de los reportes SAP, el libro diario de seguimiento y el diagnóstico de `docs/fase_1/`. Las reglas del primer módulo se documentan en `specs/productividad/spec.md`.

El [plan de avance](specs/hoja_de_ruta.md) indica el estado del piloto, el próximo cierre que se debe validar y los pasos para la primera entrega.

## Primera conciliación

Con Python 3, ejecutar desde la raíz del proyecto:

```bash
python3 src/honda_operacion/productividad.py --data-dir data
```

El comando lee los reportes `3001-2.xlsx`, `3005-2.XLSX` y la hoja `Base` de `Seguimiento 02-12-2026.xlsx`. Muestra conteos, totales de origen, sumas de actividades, exclusiones conocidas y códigos MP sin asignación única. `--detalle` incluye cada fila y la asignación observada en `Base` para revisar diferencias. Los archivos de origen se leen sin modificarse.

El resultado corresponde al corte del 2 de diciembre de 2026. Las cifras MP son preliminares hasta confirmar si existen otras exclusiones de Kits y el total operativo de control.

## Guardar el cierre piloto en Django

Para preparar una instalación local desde la raíz del repositorio, usar Python 3.14 y ejecutar los siguientes comandos. `migrate` crea las tablas en el archivo local `productividad_piloto.sqlite3`.

```bash
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python src/manage.py migrate
```

Para guardar por primera vez el cierre piloto del Excel de seguimiento y los dos reportes de SAP, ejecutar:

```bash
.venv/bin/python src/manage.py guardar_cierre --data-dir data
```

Al repetir el comando con los mismos reportes, se muestran los ID de las versiones guardadas. La comparación usa el nombre del archivo, el número de fila y los siete valores de SAP por centro. Si el contenido cambia, el comando guarda otra versión inactiva para ese centro y muestra su ID.

Si se conoce la fecha y hora de extracción al registrar un reporte, pasarla con `--extraccion-3001` o `--extraccion-3005` en formato ISO 8601 con offset. Por ejemplo, `2026-12-02T17:00:00-05:00` representa una hora en Lima. En el cierre piloto la hora de extracción es desconocida para ambos reportes.

Para registrar una corrección, preparar una carpeta con los dos reportes y el libro de seguimiento del piloto. Ejecutar `guardar_cierre --data-dir` con la ruta de esa carpeta. Si los reportes tienen otros nombres, indicar también las cuatro entradas del corte descritas abajo. Alberto puede confirmar directamente qué versión se usa. Para ello, ejecutar el siguiente comando con el ID de la versión elegida.

```bash
.venv/bin/python src/manage.py activar_reporte ID_DE_LA_VERSION
```

Al activar una versión se actualiza el resumen del centro y la versión anterior queda disponible. Alberto también puede confirmar el cambio desde el historial web.

Para revisar los ID, archivos, cantidad de filas y estado activo de las versiones guardadas, ejecutar:

```bash
.venv/bin/python src/manage.py shell -c 'from honda_operacion.models import ReporteProductividad; print([(r.pk, r.cierre_id, r.centro, r.archivo, len(r.filas), r.activo) for r in ReporteProductividad.objects.order_by("cierre_id", "centro", "pk")])'
```

## Revisar otro día sin guardar

Conservar los originales en una carpeta por cierre. Sustituir en este ejemplo la carpeta, la fecha operativa y los tres nombres por los recibidos. El centro se indica con cada opción porque los extractos tienen los mismos encabezados.

```bash
python3 src/honda_operacion/productividad.py --solo-origen --data-dir data \
  --fecha 2026-12-02 --seguimiento "Seguimiento 02-12-2026.xlsx" \
  --reporte-3001 3001-2.xlsx --reporte-3005 3005-2.XLSX
```

La revisión comprueba los encabezados de `Base` y muestra por centro las filas, el total publicado, la suma de actividades y el número de diferencias. Añadir `--detalle` para localizar las filas. Este modo no atribuye actividad, calcula productividad MP ni escribe en SQLite.

`guardar_cierre` acepta las mismas cuatro entradas sin `--solo-origen`. Si se omiten las cuatro, usa el piloto. Para guardar otro cierre, primero hay que documentar y registrar en el código las reglas confirmadas para la fecha y el libro. El nombre del libro por sí solo no acredita la vigencia de `Base`.

Para repetir las pruebas con los tres archivos de cada día (2 y 3 de diciembre) en `data/` y una base temporal, ejecutar `.venv/bin/python src/manage.py test honda_operacion`.

## Segundo cierre verificado

El 3 de diciembre de 2026 ya está guardado en el piloto local. Para repetir la comparación sin escribir en la base, ejecutar desde la raíz del proyecto.

```bash
python3 src/honda_operacion/productividad.py --comparar-seguimiento \
  --fecha 2026-12-03 --seguimiento "Seguimiento 03-12-2026.xlsx" \
  --reporte-3001 3001-3.xlsx --reporte-3005 3005-3.XLSX
```

Se esperan 21 coincidencias por centro y totales MP de 1324 y 901. Para repetir la prueba de carga de ambos días en una base temporal, ejecutar `.venv/bin/python src/manage.py test honda_operacion.test_carga.CargaWebTests.test_segundo_cierre_real`.

## Comparar con el seguimiento

Para comparar las filas MP del piloto con la hoja `ZLP_70` sin guardar, ejecutar desde la raíz del proyecto.

```bash
python3 src/honda_operacion/productividad.py --comparar-seguimiento
```

Para otro día sin reglas confirmadas, añadir `--comparar-seguimiento` al ejemplo de `--solo-origen` con los archivos de ese día. En ese modo entran todas las filas SAP. Un código que solo aparece en SAP puede corresponder a una exclusión. Revisar `alcance_sap` antes de interpretar las diferencias.

En `comparacion.centros` se muestran la suma de la columna G del seguimiento, las coincidencias, los códigos presentes en una sola fuente dentro del alcance y las diferencias por campo con sus valores y filas. Si el centro carece de filas de control, su total aparece como `null`. La comparación es informativa y no activa versiones. Lee los valores guardados por Excel, sin recalcular sus fórmulas.

## Comprobar si cambió el seguimiento

Ejecutar `python3 src/honda_operacion/productividad.py --solo-origen` para el piloto o indicar las cuatro entradas de otro corte. En `verificacion_seguimiento` aparecen las huellas SHA-256 del archivo y de los valores de `Base!A:C`.

| Estado | Qué significa para la carga |
| --- | --- |
| `identico` | Coincide con la referencia registrada para la fecha y el nombre. Se puede continuar con las validaciones de carga. |
| `archivo_distinto_base_igual` | Cambió el archivo, aunque las filas y los valores de `Base!A:C` coinciden. Se requiere revisión antes de guardar. |
| `base_distinta` | Cambiaron los valores o las posiciones de las filas en `Base!A:C`. Se suspenden la atribución, el cálculo MP y el guardado. |
| `sin_referencia` | Aún no hay una referencia para esa fecha y ese nombre. Solo se permite revisar el origen. |

Conservar ambos libros en carpetas separadas. Un cambio de formato o de metadatos también detiene el guardado. Para revisar el control, añadir `--comparar-seguimiento`. Las referencias se mantienen en el código y el comando nunca las reemplaza automáticamente.

## Acceso local de Alberto

La cuenta provisional `AlbertoMP-H` ya tiene contraseña en la base local del piloto. Para probar el acceso basta con iniciar el servidor. Los pasos de alta y contraseña se reservan para una instalación nueva, después de `migrate`.

```bash
.venv/bin/python src/manage.py crear_operador
```

Alberto define su contraseña en la terminal local. El comando la solicita dos veces sin mostrarla. Debe tener al menos 12 caracteres. Hasta completar este paso no podrá iniciar sesión.

```bash
.venv/bin/python src/manage.py changepassword AlbertoMP-H
```

Para iniciar el servidor local, ejecutar desde la raíz del proyecto.

```bash
.venv/bin/python src/manage.py runserver 127.0.0.1:8000
```

Abrir [Honda Operación en este equipo](http://127.0.0.1:8000/). Tras ingresar, la página muestra el rol y los permisos, ofrece el enlace de carga y permite cerrar sesión. Para verificar los permisos con una cuenta temporal, ejecutar `.venv/bin/python src/manage.py test honda_operacion.test_acceso`.

Usar el servidor de desarrollo solo en este equipo. La clave local que firma las sesiones se guarda en `database/.django_secret_key`, fuera de Git, con permisos de lectura para el usuario local. `DJANGO_SECRET_KEY` puede sustituirla si se configura en el entorno. La cuenta `AlbertoMP-H` existe por separado en el piloto del puerto 8000 y en el ensayo del puerto 8001. Para cambiar su contraseña en el ensayo se necesita `--settings=honda_operacion.settings_ensayo`. Los comandos locales `guardar_cierre` y `activar_reporte` siguen sin pedir credenciales. Restringir el acceso local a la base y a la terminal de administración. No compartir contraseñas por chat ni guardarlas en el repositorio.

## Cargar el piloto desde la web

1. Ingresar con `AlbertoMP-H` y pulsar [Cargar un cierre](http://127.0.0.1:8000/cargar/).
2. Seleccionar el 2 de diciembre de 2026. Adjuntar `Seguimiento 02-12-2026.xlsx`, `3001-2.xlsx` en Local y `3005-2.XLSX` en Exportación. Dejar vacías las horas de extracción del piloto.
3. Pulsar **Validar y guardar**. Si el cierre ya estaba guardado, aparecen los ID existentes. Con las versiones originales activas deben verse 1388 y 1054 como totales MP, respectivamente.

El formulario asigna el centro según el campo elegido. Los dos extractos tienen los mismos encabezados. Comprobar los nombres antes de enviar y conservar los originales fuera de la aplicación. Los adjuntos se procesan en una carpeta temporal. El límite web por XLSX es de 20 MiB y de 100 MiB descomprimido.

El recibo muestra las versiones activas. Un reporte SAP corregido queda inactivo hasta la confirmación desde el historial o la terminal. Un seguimiento distinto o una fecha sin reglas registradas impiden el guardado. La comparación detallada con `ZLP_70` sigue disponible por terminal.

## Consultar un cierre guardado

1. Con la sesión de Alberto, abrir [Consultar cierres](http://127.0.0.1:8000/cierres/) desde **Mi acceso** o desde el recibo de carga. No hace falta volver a subir archivos.
2. Elegir una fecha y pulsar **Consultar**. Al entrar desde el inicio se muestra la fecha más reciente. El número de cierre identifica el registro.
3. Pulsar **Ver filas** en un centro. El encabezado identifica la versión activa y el archivo. La primera columna indica la fila de `Sheet1`. Abrir un código para ver el nombre SAP, la asignación y los candidatos de `Base` guardados para ese día.

En el piloto, 3005 muestra 0 publicado por SAP, 1061 al sumar las cuatro actividades de todas las filas y 1054 de MP. Las 21 marcas «Difiere» comparan el total SAP con la suma de cada fila. En 3001, la fila 10 está excluida por Kits. La pantalla muestra referencias y valores guardados. Los archivos originales se conservan por separado.

## Revisar y activar versiones SAP

1. En [Consultar cierres](http://127.0.0.1:8000/cierres/), elegir la fecha y abrir **Historial** en el centro correspondiente. La lista muestra el ID, el archivo y el estado. Al entrar se ve el detalle de la versión activa.
2. Si hay otra versión, pulsar **Revisar**. Comparar los totales MP y revisar las filas. **Cancelar** vuelve al historial sin modificar el cierre.
3. Para aplicar el cambio, pulsar **Confirmar y activar versión** debajo de las filas. Si cambió la versión vigente durante la revisión, comprobar los nuevos totales antes de confirmar otra vez.
4. Para volver al original, seleccionarlo en el historial y repetir la confirmación.

Con una sola versión no hay nada que activar. Para probar el cambio y la vuelta al original sin agregar datos ficticios al historial local, ejecutar `.venv/bin/python src/manage.py test honda_operacion.test_versiones`. La prueba usa una base temporal.

## Ensayo interno de diez pasos

La [guía de validación interna](specs/evidencia/ensayo_productividad.md) contiene la lista de diez pasos, los archivos exactos y los resultados esperados. El ensayo manual usa el puerto **8001** y una base independiente. Las instrucciones anteriores de carga y consulta corresponden al piloto local del puerto 8000.

## MOVIMIENTOS · lectura de origen

La [especificación de MOVIMIENTOS](specs/movimientos/spec.md) separa los dos formatos observados y las reglas operativas pendientes. Para validar los tres archivos recibidos y ver el número de filas y centros sin guardarlos en la base, ejecutar desde la raíz:

```sh
PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX
```

Los tres originales ya están archivados en la base piloto. Para archivar un archivo nuevo o registrar una repetición, ejecutar `.venv/bin/python src/manage.py guardar_movimientos RUTA_DEL_ARCHIVO`. Cada carga aceptada queda en el historial y los bytes originales se conservan una sola vez por huella SHA-256. La hora del comando es la hora de **importación**, no la de extracción SAP. Esta última no aparece en las propiedades de los tres libros recibidos; puede consultarse en la variante o pantalla de exportación LT22, el registro de descarga o con quien generó el archivo. Hasta contar con esa evidencia, los archivos no se vinculan automáticamente a una fecha operativa.
