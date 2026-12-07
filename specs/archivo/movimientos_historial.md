# MOVIMIENTOS · siguiente módulo

## Alcance y fuentes

Daniel confirmó el 7 de diciembre de 2026 que MOVIMIENTOS es el siguiente módulo y que debe aceptar los tres archivos recibidos. El [inventario del diagnóstico](../../docs/fase_1/02_inventario_reportes_sap.md) describe `MOVIMIENTOS.XLSX`; la [revisión del ETL anterior](../../docs/fase_1/08_revision_codigo_anterior.md) identifica `Proyecto_ETL/src/etl/jobs/lt22.py` dentro de `docs/fase_1/proyecto_anterior/Proyecto_ETL.rar` como antecedente funcional. El [cruce entre reportes](../../docs/fase_1/03_relaciones_entre_reportes.md) aporta comprobaciones numéricas del primer archivo, sin aprobar reglas de indicadores.

`lt22.py` recibe un CSV con 33 columnas, renombra campos, descarta algunos y elimina filas sin fecha de confirmación antes de escribir `tbl_lt22`. Clasifica los pares de tipos de almacén en `tipo_movimiento`. El paquete anterior no contiene un lector del Excel recibido y no hay un manifiesto que pruebe que alguno de los tres archivos corresponde a ese CSV. Por ello no se puede contrastar la transformación antigua con el mismo caso. En esta etapa se reutiliza el lector de XLSX y coordenadas de `src/honda_operacion/productividad.py`; se conservan todas las columnas y filas originales. No se aplica todavía el descarte ni la clasificación del ETL anterior. Esa diferencia evita perder el origen mientras Operaciones confirma los campos y filtros vigentes.

## M01 · Inventariar los tres archivos

| Fuente | Hoja y rango observado | Filas de datos | Columnas | Centros observados | SHA-256 del archivo |
| --- | --- | ---: | ---: | --- | --- |
| `data/MOVIMIENTOS.XLSX` | `Sheet1!A1:AG393` | 392 | 33 | 3001: 107; 3005: 285 | `40e2ae04a432758cd1b8ecdc696a41703600fcc7ac953bc5616fb06db60d38c4` |
| `data/MOVIMIENTOS-2.XLSX` | `Sheet1!A1:BQ1867` | 1866 | 69 | 3001: 790; 3005: 1076 | `240e04fffde637de89bb30ee25fa8bce060bd19fb39f3701d436071cbdd173c8` |
| `data/MOVIMIENTOS-3.XLSX` | `Sheet1!A1:BQ1774` | 1773 | 69 | 3001: 855; 3005: 918 | `8cc6b41e79b015d3e78c5781b78a91808b73dc96366db1655194ab2734ccbb69` |

**Resultado observado.** Las parejas de celdas A+B (número de orden y posición) están completas y son distintas dentro de cada archivo: 392, 1866 y 1773. La columna de centro es U en el primer formato y BE en los otros dos. Las columnas L:AG del primer formato no pueden trasladarse por posición a los otros archivos: el formato de 69 columnas inserta campos adicionales, incluidos varios encabezados repetidos de usuario y confirmación. Estas son observaciones del corte, no claves globales ni asignaciones de roles SAP aprobadas.

**Cómo repetir.** Desde la raíz, usar `leer_hoja(ruta, "Sheet1")` de `src/honda_operacion/productividad.py`, contar las filas desde la 2, los encabezados de la fila 1, las parejas `A`+`B` y los valores de U o BE según el formato. Calcular SHA-256 sobre los bytes originales.

## Tareas revisables

| Tarea | Fuente | Alcance | Dependencias | Criterio de aceptación reproducible | Estado |
| --- | --- | --- | --- | --- | --- |
| M01 · Inventario | Tres Excel de `data/`, diagnóstico e instrucción de Daniel | Identificar formatos, filas, claves candidatas y centros sin transformar valores. | Ninguna | Reproducir la tabla anterior y comprobar que no hay parejas A+B vacías ni repetidas dentro de cada archivo. | Verificado en lectura local |
| M02 · Leer y validar celdas | M01, `productividad.py:leer_hoja`, `lt22.py` anterior | Aceptar los dos formatos observados de `Sheet1`, devolver cada valor escalar con archivo, fila, columna y huella del archivo; señalar con coordenada un encabezado incorrecto o una clave A+B vacía o repetida. No clasificar movimientos. | M01 | Los tres archivos devuelven 392, 1866 y 1773 filas, con sus 33 o 69 valores por fila y las parejas A+B conservadas como texto. Una copia con encabezado o clave alterada falla indicando celda y archivo. | Verificado en lectura local |
| M02b · Leer los íconos de estado | M02 y [diagnóstico de dibujos](../../docs/fase_1/05_calidad_de_datos.md#estados-que-residen-en-dibujos) | Vincular a fila y columna la descripción y el nombre originales de cada ícono anclado, sin interpretarlo como filtro operativo. | M02 | Recuperar 1568, 5598 y 5319 anclajes en los tres archivos. En la columna K observar respectivamente 389/2/1, 1859/3/4 y 1764/3/6 para sin diferencia/anulada/con diferencia. | Verificado en lectura local |
| M03a · Archivar origen e historial de cargas | M02, M02b, patrón P05–P07 y confirmación de Daniel del 7 de diciembre | Conservar los bytes exactos y las celdas e íconos de cada archivo por huella; registrar cada carga, incluida una repetición. Guardar la hora de importación por separado. | M02 y M02b | Dos cargas del mismo archivo dejan un solo archivo de origen y dos eventos. Los bytes recuperados tienen la misma huella, y una fila conserva su celda e ícono. Un archivo diferente crea otro registro. | Verificado en base temporal y piloto |
| M03b · Identificar y consultar cortes | M03a, necesidad de cortes horarios del informe de Operaciones | Asociar a cada archivo la fecha, hora, zona y parámetros de extracción confirmados; consultar las posiciones de un corte. | M03a y datos de extracción confirmados | Un corte identificado muestra su fuente y permite consultar una fila. Una fecha de creación o confirmación de movimiento no se usa como hora de extracción. | Pendiente de datos de extracción |
| M04 · Clasificar y conciliar | `lt22.py`, diagnóstico de relaciones y confirmación de Operaciones | Clasificar pares de almacenes, aplicar filtros vigentes y comparar con los indicadores acordados. | M02 y reglas aprobadas para roles, estados, fecha y equivalencia con ZLP70 | Reproducir por centro y usuario un caso de control aprobado por Operaciones, sin usar la coincidencia 902→301 como única prueba de equivalencia. | Pendiente de reglas |

M02 usa `src/honda_operacion/movimientos.py` y los encabezados originales de ambos formatos registrados en `src/honda_operacion/movimientos_esquemas.json`. Para repetir la lectura sin modificar la base:

```sh
PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX
.venv/bin/python src/manage.py test honda_operacion.test_movimientos
```

El comando observó 392, 1866 y 1773 filas, con centros 107/285, 790/1076 y 855/918. Las tres pruebas pasaron: lectura de los tres formatos, encabezado alterado en `Sheet1!A1` y clave vacía o repetida en `A2` y `A3`. Se conservó `G2 = "0008173473"` del primer archivo. La salida contiene valores escalares originales como texto y, por separado, las descripciones y los nombres originales de los íconos anclados. M02b recuperó 1568, 5598 y 5319 íconos; la columna K reproduce los tres conteos de estado de la tabla. No se interpretan como filtros, no se producen indicadores y no se escribe en SQLite.

M03a agrega `ArchivoMovimientos` y `CargaMovimientos`, sin enlazarlos por una fecha inferida a los cierres de productividad. La huella SHA-256 identifica el contenido; cada intento aceptado registra un evento con la hora de importación. En una base temporal, dos cargas del mismo archivo produjeron un origen y dos eventos; cargar otro archivo produjo un segundo origen. Los bytes recuperados conservaron la huella y la primera fila conservó `G2` y el ícono de `K2`. Pasaron las cinco pruebas de lectura y archivo. En la base piloto se aplicó la migración `0005` y se archivaron los tres originales: archivos 1, 2 y 3, con 392, 1866 y 1773 filas, y cargas 1, 2 y 3. Se volvieron a leer sus bytes y las tres huellas coincidieron. Los dos cierres y cinco reportes de productividad siguieron registrados.

Para repetir la comprobación de M03a sin añadir nuevas cargas al piloto, ejecutar `.venv/bin/python src/manage.py test honda_operacion.test_archivo_movimientos honda_operacion.test_movimientos`. El comando de archivo real es `.venv/bin/python src/manage.py guardar_movimientos data/MOVIMIENTOS.XLSX`; repetirlo en el piloto agregará otro evento al historial, por decisión de Daniel.

## Decisiones pendientes de Operaciones

1. ¿Cuál es la fecha y hora de extracción de cada archivo y qué período cubre? Los nombres `-2` y `-3` no bastan para fijar el corte ni su relación con 3001/3005. Daniel preguntó dónde obtener esos datos. Se necesitan de la pantalla o variante de exportación SAP, del registro de descarga o de quien generó los archivos. `docProps/core.xml` solo identifica a SAP WebAS y no contiene fecha de exportación; la fecha de modificación del archivo en la Mac no prueba la hora de extracción. M03a puede archivar los originales con ese dato desconocido y M03b lo agregará cuando haya evidencia.
2. ¿Qué roles corresponden a las columnas repetidas de Usuario y Fecha/Hora de confirmación en cada variante SAP? Se requiere el nombre técnico o un ejemplo trazado.
3. ¿Qué estados y anulaciones se incluyen en cada indicador? ¿Sigue vigente el descarte de fecha de confirmación vacía del ETL anterior?
4. ¿Cómo se traducen `ABASTECIMIENTO`, `PICKING` y `PICKING KITS` del ETL anterior a las actividades de ZLP70? ¿Qué explica las tres posiciones adicionales de picking observadas en 3005 del primer corte?
5. ¿La pareja orden+posición identifica una operación entre archivos o debe incluir centro, almacén u otro atributo? La unicidad comprobada es solo interna a cada Excel.
