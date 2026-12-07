# Productividad 3001 y 3005

## Alcance inicial

Registrar los valores de los dos extractos por código SAP y centro, y detectar diferencias entre el `Total` publicado y la suma de las cuatro actividades. El resultado de esta etapa es una conciliación del corte recibido. La atribución de actividad a trabajadores y el indicador operativo final requieren validar las asignaciones de `Base` y las reglas de exclusión.

## Fuentes y campos observados

| Fuente | Centro indicado por el informe de Operaciones | Filas del corte | Columnas |
| --- | --- | ---: | --- |
| `data/3001.xlsx` | 3001, operación local | 19 | A Usuario, B Nombre, C Recepción, D Picking, E Packing, F Mantenimiento, G Total |
| `data/3005.XLSX` | 3005, exportación | 16 | A Usuario, B Nombre, C Recepción, D Picking, E Packing, F Mantenimiento, G Total |

La atribución de centro y transacción ZLP70 proviene del informe de la reunión. Los libros no incluyen una fecha explícita de actividad. Los parámetros y la hora de extracción están pendientes de confirmar. El código de la columna A es único dentro de cada libro de este corte. Esa observación no garantiza unicidad en otros períodos.

El informe distingue `SP` como personal directo de Honda y `SPT` como personal de MP. Indica excluir a los usuarios `SP` y al área de Kits del indicador general de productividad. Los registros originales de ambos grupos se conservan para conciliación. El libro de seguimiento entregado después contiene la hoja `Base`, con códigos, áreas y personal, pero sin fechas de vigencia explícitas.

## Confirmaciones de Operaciones

Para 3005, según la aclaración del 3 de diciembre de 2026 sobre el procedimiento de Alberto, el cero en la columna `Total` es un error del Excel de origen. Alberto copia las actividades al seguimiento omitiendo esa columna. La fórmula de destino calcula por fila `Recepción + Picking + Packing + Mantenimiento`. La aplicación usa esa suma como total corregido de 3005 y conserva el total publicado para trazabilidad. Las exclusiones de personal se aplican al consolidar el indicador MP.

Según la confirmación de Alberto comunicada el 3 de diciembre de 2026, el código `SPT09567` corresponde a Kits y se excluye del indicador de producción. Aparece en la celda A10 del reporte de cierre `3001-2.xlsx`. Su ausencia en `Base` no constituye una asignación pendiente para este indicador. La fila se conserva en los datos de origen y en la conciliación del reporte, con el motivo de exclusión «Kits».

Alberto confirmó que, para el libro de seguimiento recibido, `SPT09668` corresponde a **BARRIENTOS ORTIZ, MIGUEL ANGEL** (`Base!A39:C39`). La segunda asignación de ese código a **DELGADO AQUINO MIGUEL ANGEL** (`Base!A45:C45`) fue un error de ingreso en el tareo. En la atribución de productividad de este corte se usa la asignación confirmada y se conserva el valor original de `Base` para poder rastrear la corrección. La asignación de otros períodos requiere su propia evidencia.

## Comportamiento definido para la primera etapa

1. Leer cada fila y conservar el archivo de origen, el centro atribuido, el código SAP y el nombre tal como aparecen. Conservar por separado los cuatro componentes y el `Total` publicado.
2. Calcular `suma_componentes = Recepción + Picking + Packing + Mantenimiento` como dato de conciliación.
3. Señalar cada fila en la que `Total` difiera de `suma_componentes`. Presentar ambos valores sin sustituir el `Total` original.
4. Clasificar los códigos `SP` y `SPT` para el cálculo de productividad, manteniendo ambas categorías en la conciliación de origen. Excluir `SPT09567` del indicador de producción por pertenecer a Kits. Aplicar la corrección confirmada de `SPT09668` para este corte. Resolver las demás identidades personales con `Base`, su vigencia o una confirmación específica de Operaciones.

## Casos de control del corte recibido

Los archivos iniciales en `data/` sirven como un primer corte de referencia:

| Libro | Resultado observado | Comprobación de la primera etapa |
| --- | --- | --- |
| 3001 | Las 19 filas concilian. Componentes y `Total` suman 250. | Se registran 19 filas y ninguna discrepancia. |
| 3005 | Las 16 filas tienen `Total = 0`. Los componentes suman 282. | Se registran 16 filas y 16 discrepancias, preservando los ceros publicados y la suma calculada. |

Estos conteos comprueban la lectura y la conciliación del corte disponible. El valor 282 todavía no es el total operativo aprobado para 3005.

## Cierre recibido el 2 de diciembre de 2026

Para este piloto se usan `data/3001-2.xlsx`, `data/3005-2.XLSX` y la hoja `Base` de `data/Seguimiento 02-12-2026.xlsx`. La fecha procede del nombre del libro de seguimiento; los dos reportes SAP no incluyen por sí mismos una fecha explícita de actividad. Los demás reportes de cierre permanecen disponibles en `data/` para los siguientes módulos.

| Centro | Filas de origen | Honda `SP` | Kits confirmados | MP `SPT` incluidos | `Total` SAP de origen | Suma de componentes de origen | Suma de componentes MP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3001 | 33 | 5 | 1 | 27 | 1460 | 1460 | 1388 |
| 3005 | 22 | 3 | 0 | 19 | 0 | 1061 | 1054 |

En 3001 concilian las 33 filas. En 3005 difieren `Total` y la suma de actividades en 21 de 22 filas. Las sumas MP usan las exclusiones conocidas de `SP` y `SPT09567`. Todavía falta confirmar si hay otros usuarios de Kits y el total de control operativo. Las 46 filas MP incluidas se resuelven de forma unívoca con `Base` o con la corrección confirmada para este corte. Hay 27 códigos SAP distintos y 19 aparecen en ambos centros.

Alberto confirmó que la versión anterior del seguimiento no estaba actualizada y se reemplazó por el archivo actualizado. En `ZLP_70`, los 27 códigos MP de 3001 suman 1388 y los 19 de 3005 suman 1054. La comparación con los reportes de cierre coincide por código y por total en ambos centros. La diferencia anterior de 3001 (1202 frente a 1388) queda resuelta para este corte.

La comparación se reprodujo por **centro y código SAP**. Las 46 claves coinciden en ambas fuentes y las cuatro actividades y el total concilian fila por fila. En el seguimiento la columna C se llama `REPOSICION` y contiene los mismos valores que `Recepción` del extracto en este cierre. La equivalencia de ambos términos como regla para otros cortes queda por confirmar.

## Alcance propuesto para el primer incremento en Django

El primer flujo es importar y conciliar un cierre de productividad 3001/3005. El cierre del 2 de diciembre sirve como caso de aceptación reproducible. El [ETL anterior](../../docs/fase_1/08_revision_codigo_anterior.md) documenta cómo se trabajaba y respalda el recálculo de `Total`. Las reglas de despacho y los indicadores derivados de LT22 tienen su propia validación. El dashboard se abordará después con los lineamientos de MP.

Cada tarea se puede entregar y revisar por separado. La tabla indica el orden propuesto y el resultado con el que se acepta cada entrega. El [script piloto](../../src/honda_operacion/productividad.py) ya reproduce el cierre. Sirve como punto de partida para revisar qué código se puede reutilizar.

| Tarea | Resultado y alcance | Evidencia y criterio de aceptación | Depende de |
| --- | --- | --- | --- |
| **P01 · Leer un reporte SAP** | Leer un archivo 3001 o 3005 y devolver sus siete valores de origen junto con el archivo, la fila y el centro recibido. Conservar el código como texto y usar una copia normalizada al verificar duplicados. | Los extractos de cierre devuelven 33 y 22 filas, respectivamente. 3005 conserva sus 22 ceros publicados. Con un encabezado distinto o un código duplicado dentro del mismo reporte, el resultado identifica el archivo y la fila o columna afectada. | Extractos disponibles. |
| **P02 · Conciliar el total por fila** | Calcular la suma de las cuatro actividades, conservar el total publicado e identificar diferencias. | La aclaración de Operaciones y los extractos de cierre permiten comprobar 0 diferencias en 3001 y 21 en 3005. En 3005 la suma de las actividades es 1061 y el total publicado suma 0. | P01. |
| **P03 · Consolidar la productividad MP del piloto** | Aplicar las exclusiones confirmadas de Honda y Kits para el corte y registrar el motivo en cada fila excluida. Calcular el total MP por centro. | Las 27 filas de 3001 suman 1388 y las 19 de 3005 suman 1054. Los 46 pares centro y código y sus valores coinciden con `ZLP_70`. | P02 y exclusiones confirmadas para el piloto. |
| **P04 · Resolver la asignación con `Base`** | Aplicar la maestra y las correcciones del corte. Mostrar los códigos sin asignación o con asignaciones en conflicto. | Contrastar los casos con la hoja `Base` y la corrección confirmada de `SPT09668`. Un código con dos asignaciones y sin corrección queda pendiente, sin atribuir actividad a una persona. | P03 y la maestra del corte. |
| **P05 · Guardar un cierre** | Persistir el resultado aprobado para este incremento con fecha operativa, hora de importación, hora de extracción cuando esté disponible y referencia a cada archivo y fila. | Un cierre guardado conserva las 55 filas de origen y permite rastrear cada fila hasta su archivo. La fecha operativa del piloto consta como fecha de referencia aportada. | P01–P04. |
| **P06 · Reimportar el mismo archivo** | Reconocer una repetición del mismo archivo para el mismo centro y cierre. | Cargar dos veces el mismo archivo en el mismo cierre deja el conteo de filas y los totales del cierre iguales a los de una sola carga. | P05. |
| **P07 · Registrar un extracto corregido** | Conservar las versiones del archivo y distinguir cuál se usa para el resultado del centro. Quien importa el archivo puede confirmar la activación. Alberto es el único operador de carga y tendrá el rol administrador. | Un extracto reemplazado permanece consultable y el resultado usa la versión seleccionada para el cierre. | P06 y confirmación del usuario sobre la activación. |

### P01 · Resultado verificado

`leer_reporte_sap(archivo, centro)` devuelve los valores del reporte en memoria, con archivo, fila y centro. `codigo_sap_original` conserva el texto de SAP. `codigo_sap` quita los espacios exteriores para los cruces y la detección de duplicados. Ambos campos conservan los ceros iniciales. El lector es reutilizable antes de aplicar cálculos y exclusiones. [Código del lector](../../src/honda_operacion/productividad.py)

Se verificaron 33 filas en `3001-2.xlsx` y 22 en `3005-2.XLSX`, con los siete valores de origen por fila. Las 22 filas de 3005 conservaron su `Total` en cero. En copias temporales, un cambio en el encabezado B1 se reportó en `Sheet1!B1` y un código de A3 que repetía el de A2 con espacios distintos se reportó en `Sheet1!A3`, con referencia a A2. Otra copia comprobó la conservación de espacios y ceros iniciales.

Para revisar los conteos y valores del cierre desde la raíz del proyecto, ejecutar `python3 src/honda_operacion/productividad.py --data-dir data --detalle`. La salida detallada añade el código original y conserva los valores que ya mostraba la conciliación del piloto.

### P02 · Resultado verificado

`conciliar_totales_reporte(archivo, centro)` reutiliza la lectura de P01. Conserva `total_sap`, calcula `suma_componentes` y marca `total_difiere` solo cuando ambos valores son distintos. El resumen por centro cuenta esas marcas. [Código de la conciliación](../../src/honda_operacion/productividad.py)

Se comprobó cada fila de los dos reportes de cierre contra sus celdas C:F para la suma de actividades y G para el total publicado. El resultado fue **0 diferencias de 33 filas en 3001** y **21 diferencias de 22 filas en 3005**. En 3005, el total publicado suma 0 y las cuatro actividades suman 1061. En `Sheet1`, la fila 7 es la única de 3005 donde ambos valores son 0, por lo que `total_difiere` vale `false`.

Para revisar los conteos por centro, ejecutar `python3 src/honda_operacion/productividad.py --data-dir data`. El campo `filas_con_diferencia_total` muestra el conteo y `--detalle` permite examinar la marca de cada fila.

### P03 · Resultado verificado

La lógica del piloto ya cumple P03. Conserva las filas de Honda y de Kits en los datos de origen y registra sus motivos de exclusión. La consolidación MP suma las actividades de las filas incluidas en cada centro de acuerdo con las confirmaciones de este corte. [Código del piloto](../../src/honda_operacion/productividad.py)

| Centro | Filas de origen | Excluidas por Honda | Excluidas por Kits | Filas MP | Total MP |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3001 | 33 | 5 | 1 | 27 | 1388 |
| 3005 | 22 | 3 | 0 | 19 | 1054 |

Se compararon las filas incluidas con `Seguimiento 02-12-2026.xlsx`, hoja `ZLP_70`, filas 2 a 47. El cruce se hizo por almacén y usuario, columnas H y A. Los 46 pares coincidieron en ambas direcciones, con los mismos valores de las cuatro actividades y del total en las columnas C:G. También se comprobó el motivo de cada fila excluida.

Para revisar el resumen, ejecutar `python3 src/honda_operacion/productividad.py --data-dir data` y consultar `filas_honda`, `filas_kits`, `filas_mp` y `suma_componentes_mp`. La validación corresponde al cierre piloto del 2 de diciembre de 2026.

### P04 · Resultado verificado

La salida identifica cada fila MP como `asignado`, `correccion_confirmada`, `sin_asignacion` o `conflicto`. Si el código está ausente, los nombres están vacíos o hay varias personas sin una corrección confirmada, la fila queda sin atribución personal. Los candidatos observados quedan disponibles en el detalle. El resumen por centro muestra los códigos sin asignación y los códigos en conflicto en campos separados. [Código de la asignación](../../src/honda_operacion/productividad.py)

En el cierre se contrastaron con la hoja `Base` las 27 filas MP de 3001 y las 19 de 3005. Las 46 encontraron una persona y las listas de incidencias están vacías. El código `SPT09668` figura con dos candidatos en `Base`, pero está ausente de ambos extractos de cierre. Su corrección se comprobó con una fila de prueba y los dos candidatos del libro. También se comprobó con datos de prueba que un conflicto sin corrección, un nombre vacío y un código ausente se informan sin atribuir la actividad a una persona.

Para revisar el cierre, ejecutar `python3 src/honda_operacion/productividad.py --data-dir data` y buscar `codigos_mp_sin_asignacion` y `codigos_mp_en_conflicto`. La resolución corresponde a la maestra y a las correcciones del piloto del 2 de diciembre de 2026.

### P05 · Resultado verificado

Django guarda un registro del cierre con su fecha operativa, el libro que respalda esa fecha, la hora de importación y el resumen. Cada reporte relacionado conserva su centro, nombre de archivo, hora de extracción cuando se informa y las filas completas de la conciliación. Los dos reportes y el cierre se guardan en una sola transacción. [Modelos del piloto](../../src/honda_operacion/models.py) · [Comandos de revisión](../../README.md)

Se guardó el cierre 1 en la base SQLite local del piloto y se leyó en otro proceso. Se recuperaron las 33 filas de `3001-2.xlsx` y las 22 de `3005-2.XLSX`, con los mismos valores, archivos y números de fila que en la conciliación de origen. Se comprobó la fecha operativa de referencia del 2 de diciembre de 2026, respaldada por el libro de seguimiento, y la hora de importación con zona horaria. Las horas de extracción quedaron nulas porque los datos del piloto no las aportan.

En una base temporal se simuló un fallo al guardar los reportes y se verificó que la transacción revirtió también el registro del cierre. En esa base se comprobó además el guardado de una hora de extracción explícita para un reporte, manteniendo vacía la del otro. La base SQLite se eligió para la verificación local de P05. La conexión de despliegue queda por definir.

### P06 · Resultado verificado

El comando busca el cierre piloto por fecha operativa. Para cada centro, compara el nombre del archivo, el número de fila y los siete valores de origen de cada fila. Al reconocer una repetición, devuelve el ID previo y conserva sus valores, totales y fechas. Así reconoce también los reportes que se guardaron en P05. En P06 los reportes diferentes se informaban antes de guardar. P07 incorpora su registro como versiones inactivas. Si hay varios cierres previos con la misma fecha, el comando pide identificar el correcto antes de guardar. [Comando de carga](../../src/honda_operacion/management/commands/guardar_cierre.py)

Se ejecutó dos veces `.venv/bin/python src/manage.py guardar_cierre --data-dir data` sobre el cierre 1. Ambas ejecuciones devolvieron el mismo ID. Se verificó un cierre, dos reportes y las 55 filas originales. Los totales MP siguieron en 1388 para 3001 y 1054 para 3005.

En una base temporal, dos cargas simultáneas dejaron un solo cierre. Una copia del archivo 3005 con una actividad modificada se detectó como diferente y se comprobó que el cierre guardado conservó todos sus valores. También se comprobó el aviso cuando ya existen dos cierres para la misma fecha.

### P07 · Resultado verificado

El usuario confirmó que quien importa el archivo puede decidir qué versión se usa. Alberto es el único operador de carga y tendrá el rol de administrador. La confirmación en este piloto es ejecutar `activar_reporte` con el ID de la versión. [Comandos del piloto](../../README.md)

`guardar_cierre` conserva las correcciones como versiones inactivas e identifica de nuevo el mismo ID al repetir una carga. La activación actualiza en una transacción la versión vigente y el resumen de su centro. La base admite una sola versión activa por cierre y centro. Cada versión anterior sigue consultable y se puede volver a seleccionar mediante una confirmación explícita.

En una base temporal se aumentó en siete la recepción de una fila MP de 3005. Tras importar la corrección, el total activo continuó en 1054. Al confirmarla, pasó a 1061 y el total de 3001 siguió en 1388. Se comprobó que el reporte original conservó sus 22 filas, que volver a cargar cualquiera de las versiones no crea un duplicado y que un fallo al guardar el resumen revierte la activación. En la base local del piloto, la migración conservó el cierre 1 y dejó activas sus versiones originales, con 33 y 22 filas respectivamente.

### P08 · Cargar un segundo cierre

El [plan de avance](../hoja_de_ruta.md) distingue la preparación técnica de la validación con otro día real.

| Tarea | Fuente y dependencias | Alcance y criterio de aceptación | Estado |
| --- | --- | --- | --- |
| P08.1 · Revisar los archivos de una fecha | P01–P02, encabezados de `Sheet1` y `Base` del piloto | Recibir juntos la fecha, el seguimiento y un archivo distinto por centro. En modo de solo lectura, mostrar totales de origen y diferencias sin atribuir actividad ni guardar. Con los extractos del piloto se esperan 0 y 21 diferencias. | Verificado |
| P08.2 · Separar cierres y versiones por fecha | P03–P07 y confirmaciones de Alberto del 3 de diciembre para el piloto | Rechazar el guardado sin reglas documentadas para la fecha y el libro. Con una fecha de prueba y reglas independientes, repetir la carga y activar otra versión sin alterar el piloto. | Verificado en base temporal |
| P08.2a · Identificar cambios en el seguimiento | P08.1, libro actualizado del piloto y `Base!A:C` | Distinguir una copia idéntica, un cambio en las asignaciones, otro cambio del archivo y la ausencia de referencia. | Verificado |
| P08.2b · Exigir revisión antes de guardar | P08.2a y decisión del usuario del 4 de diciembre de 2026 | Impedir la carga inicial y el registro de versiones ante cualquier cambio del libro. Mantener disponible la lectura de origen. | Verificado |
| P08.3 · Documentar el segundo corte | Reportes de 3001 y 3005, seguimiento y confirmación de Operaciones | Registrar fecha y su fuente, archivos, horas de extracción disponibles, vigencia de `Base`, exclusiones, correcciones y hoja de control del día. | Verificado el 03/12 |
| P08.4a · Preparar la comparación con el seguimiento | P03, P08.1 y `ZLP_70` del piloto | Reproducir 27 y 19 coincidencias MP. Detectar dos actividades intercambiadas aun con el mismo total, códigos presentes en una sola fuente y claves repetidas. | Verificado con el piloto y casos simulados |
| P08.4 · Contrastar el cierre real | P08.1–P08.3 y control del día | Comparar por centro y código las actividades y totales con `ZLP_70` si mantiene el formato. Registrar diferencias y verificar los totales MP de ambos cierres después de la carga. | Verificado el 03/12 |

Para repetir P08.1 y P08.2, ejecutar `.venv/bin/python src/manage.py test honda_operacion` y el [ejemplo de solo lectura](../../README.md#revisar-otro-día-sin-guardar). Las tres pruebas pasaron. Las 46 filas MP del piloto coinciden con `ZLP_70` en las cuatro actividades y el total. Los resultados fueron 1388 y 1054. La segunda fecha de prueba usa copias renombradas del piloto y reglas ficticias solo durante la prueba. La base local conservó las 55 filas y su resumen.

#### P08.2a y P08.2b · Revisión del seguimiento

El usuario indicó que cualquier cambio del libro requiere revisión antes de guardar, incluso si las asignaciones siguen iguales. Las referencias del piloto se calcularon el 4 de diciembre sobre el seguimiento actualizado disponible. Se verificaron sus resultados contra las 55 filas y el resumen guardados. La base original carecía de huellas del libro en el momento de la importación.

En el paquete anterior, `src/etl/jobs/usuarios.py` lee `usuarios.csv` y omite los códigos SAP ya guardados. No compara versiones de una maestra de Excel. No se encontró una función equivalente en los scripts del paquete. Se conserva la lectura de P04 y se añade una comprobación previa a la atribución y al guardado. [Diagnóstico del ETL](../../docs/fase_1/08_revision_codigo_anterior.md)

La fecha y el nombre identifican la referencia. Se calcula SHA-256 sobre los bytes del libro y por separado sobre las filas con datos de `Base!A:C`, incluidos sus números, espacios y valores originales. El control y las asignaciones se leen de la misma copia en memoria. Una huella coincidente acredita igualdad con la referencia, pero no la vigencia operativa de los datos.

Para repetir, usar la [comprobación del seguimiento](../../README.md#comprobar-si-cambió-el-seguimiento) y ejecutar `.venv/bin/python src/manage.py test honda_operacion`. Pasaron las ocho pruebas. Se rechazaron cambios en `Base!C2`, `ZLP_70!C2` y los metadatos del archivo. El piloto mantuvo 1388 y 1054. No se modifica la referencia automáticamente. Queda por acordar cómo registrar una maestra revisada para un cierre existente sin perder la anterior.

¿Quién confirma la fecha si SAP la omite? ¿Qué versión de `Base` corresponde a ese día? ¿Qué códigos de Kits y correcciones de asignación están vigentes?

#### P08.4a · Comparación de solo lectura

El cruce usa el centro y el código SAP de `ZLP_70!H` y `A`. Compara C:F con las cuatro actividades y G con la suma calculada de SAP. El total publicado por SAP permanece en el detalle de origen. En C se contrastan numéricamente `REPOSICION` y `Recepción`. La equivalencia operativa general sigue abierta. La comparación usa los valores guardados del libro y exige los encabezados del piloto en las columnas utilizadas. Una clave duplicada o un conteo ausente impide completar la comparación e identifica la celda.

Se comprobó el [comando de comparación](../../README.md#comparar-con-el-seguimiento) y pasaron las seis pruebas de Django. Con las exclusiones del piloto coinciden 27 de 27 filas en 3001 y 19 de 19 en 3005. Sin aplicar exclusiones aparecen 6 y 3 filas adicionales de SAP, respectivamente. Al intercambiar C2 y D2 en memoria, el total de 3001 siguió en 1388 y se señalaron ambos campos. La comparación no decide exclusiones ni aprueba el cierre.

#### P08.3 y P08.4 · Cierre del 3 de diciembre de 2026

El usuario indicó la fecha operativa, respaldada por el nombre de `Seguimiento 03-12-2026.xlsx`. El 4 de diciembre confirmó para este corte la vigencia de `Base`, la exclusión de `SPT09567` por Kits, la ausencia de otras exclusiones o correcciones y el guardado. Se mantuvo la exclusión de los códigos Honda de P03. No se informaron horas de extracción. Las huellas del seguimiento y de `Base!A:C` están registradas en [las reglas por corte](../../src/honda_operacion/productividad.py). Los valores de la maestra coinciden con los del día 2. La corrección previa de `SPT09668` no se trasladó al día 3.

| SAP, hoja `Sheet1` | Filas SAP | Total SAP y suma de actividades | Honda, filas / actividades | Kits, filas / actividades | Filas MP | Total MP calculado | Control `ZLP_70` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `3001-3.xlsx`, A2:G29 | 28 | 1362 | 6 / 24 | 1 / 14 | 21 | 1324 | 1324 (filas 2–22) |
| `3005-3.XLSX`, A2:G23 | 22 | 905 | 1 / 4 | 0 / 0 | 21 | 901 | 901 (filas 23–43) |

Se cruzaron las 42 claves por centro y código. Coinciden en ambas direcciones, en C:G y en la asignación de `Base` frente a `ZLP_70!J` (`USUARIO REAL`). No hay conflictos ni ausencias. `Recepción` y `REPOSICION` coinciden en las 42 filas, incluidas 20 con valor distinto de cero. La suma de la columna C es 304 en 3001 y 323 en 3005. Se confirma la coincidencia numérica en ambos días sin establecer una equivalencia para otros períodos. SAP publicó en 3005 el total correcto en las 22 filas de este día.

Al reproducir los filtros y la suma de `src/etl/jobs/produccion.py` del paquete anterior sobre estos extractos, quedan 22 filas y 1338 actividades en 3001, incluidas las 14 de Kits. En 3005 quedan 20 filas y 901 actividades. El seguimiento conserva `SPT09591` con actividad cero en `ZLP_70!A26:H26`, correspondiente a la fila 6 del extracto. La aplicación conserva esa fila en las 21 de MP. Sigue pendiente el criterio general de conteo de códigos sin actividad.

En SQLite local se guardó el cierre 2 con 50 filas y las versiones activas 3 y 4. Se compararon el cierre 1 y sus reportes completos antes y después. Todos sus valores quedaron idénticos. La [prueba de integración](../../src/honda_operacion/test_carga.py) repite la carga web de ambos días en una base temporal, contrasta las filas guardadas con el seguimiento y verifica la consulta. [Cómo reproducir la comparación](../../README.md#segundo-cierre-verificado)

### P09 · Acceso y permisos de Alberto

P07 y el [plan de entrega](../hoja_de_ruta.md) identifican a Alberto como único operador. El usuario pidió adelantar este trabajo el 4 de diciembre. El acceso no modifica la conciliación.

En `Proyecto_ETL.rar`, `src/etl/jobs/usuarios.py` carga el directorio SAP desde `usuarios.csv`. No hay un flujo equivalente de inicio de sesión o autorización web en ese paquete. Se usa la autenticación de Django sin crear cuentas a partir de SAP o de `Base`. [Diagnóstico del ETL](../../docs/fase_1/08_revision_codigo_anterior.md)

| Tarea | Fuente y dependencias | Alcance y criterio de aceptación |
| --- | --- | --- |
| P09.1 · Preparar el rol y el alta local | P07, confirmación del usuario y migraciones de Django | Crear un único administrador de productividad sin privilegios globales ni contraseña inicial. Rechazar una segunda alta. |
| P09.2 · Iniciar y cerrar sesión | Plan de entrega y P09.1 | Sin sesión, redirigir al ingreso. Con contraseña válida, mostrar los permisos. Denegar el acceso sin rol. Después de salir, exigir el ingreso de nuevo. |
| P09.3 · Autorizar la importación | P05–P07 y P09.1 | Desde la aplicación, importar el piloto con permiso. Sin permiso, rechazar antes de leer o guardar el cierre. |
| P09.4 · Autorizar la activación | P07 y P09.1 | Sin permiso, dejar la versión activa intacta. Con permiso, activar la versión seleccionada. |
| P09.5 · Conservar la sesión local | Incidencia de Daniel del 7 de diciembre y P09.2 | Tras reiniciar Django, la clave de firma local sigue igual y una sesión válida puede continuar. La clave se guarda fuera de Git con permisos locales. |

Las pruebas usan una base temporal y credenciales generadas durante la ejecución. Para repetir, ejecutar `.venv/bin/python src/manage.py test honda_operacion.test_acceso`. Se verificaron el ingreso, la salida, la denegación a otra cuenta y la revocación independiente de los dos permisos. Si el rol tiene varios miembros o la cuenta está desactivada, se deniegan ambas operaciones. La página de acceso muestra los permisos. Los formularios de carga y selección de versiones deben llamar a `ejecutar_operacion` con el usuario de la sesión.

El 4 de diciembre el usuario confirmó que `AlbertoMP-H` es una cuenta provisional y limitó la autenticación a la web. Los comandos de carga y activación por terminal mantienen el comportamiento del piloto. Pasaron las cinco pruebas de acceso y las ocho del piloto. Los datos de cierres y reportes se conservaron al migrar.

El 4 de diciembre el usuario confirmó que ingresó en la web local con `AlbertoMP-H` y vio el rol y sus permisos. Django registra el ingreso y devuelve los permisos `importar_cierre` y `activar_reporte`. El cierre de sesión se verificó en las pruebas automáticas. P09 queda verificada en el piloto local. P10 cubre la carga web y P12 la activación. Queda pendiente confirmar la cuenta definitiva antes de la entrega. [Cómo repetir la prueba de ingreso](../../README.md#acceso-local-de-alberto)

El 7 de diciembre Daniel informó que el ingreso al piloto rechazaba la contraseña escrita manualmente, mientras la misma cuenta sí permitía ingresar al ensayo. Con su confirmación se actualizó en el piloto la huella de la contraseña válida del ensayo, sin exponer la contraseña. Las dos bases mantienen cuentas independientes. Se reemplazó la clave de firma de sesiones generada por proceso por una clave local persistente en `database/.django_secret_key`. Se comprobó que las cuentas están activas, tienen la misma huella y que una firma creada en un proceso Django se valida en otro. El archivo de clave tiene permisos `600`. Pasaron `manage.py check` con ambas configuraciones y las cinco pruebas de acceso. Daniel confirmó que pudo ingresar manualmente con `AlbertoMP-H` al piloto en `127.0.0.1:8000`. Queda pendiente comprobar la continuidad de una sesión real después de reiniciar el servidor.

### P10 · Cargar un cierre desde la web

El [plan de entrega](../hoja_de_ruta.md) pide conectar la carga con el flujo de Django y mostrar el resultado o el problema. En `Proyecto_ETL.rar`, `src/etl/jobs/produccion.py` procesa un CSV. No hay formulario web equivalente en el paquete. La web llama a `guardar_cierre` mediante `ejecutar_operacion` y conserva las reglas del piloto, incluida la contabilización actual de filas sin actividad. [Diagnóstico del ETL](../../docs/fase_1/08_revision_codigo_anterior.md)

| Tarea | Fuente y dependencias | Criterio de aceptación |
| --- | --- | --- |
| P10.1 · Proteger el formulario | P09 | Sin sesión se pide ingresar. Sin permiso de importación se rechazan la consulta y el envío. |
| P10.2 · Importar los tres libros | P05 y P08.1 | Con fecha, seguimiento y ambos SAP se guardan 55 filas. Se conserva la hora de extracción si se indica y se muestra el total MP activo de cada centro. |
| P10.3 · Reconocer cargas y correcciones | P06 y P07 | Repetir la carga conserva dos reportes. Cambiar la recepción en 3005 crea una versión inactiva y conserva el total activo de 1054. |
| P10.4 · Informar errores sin guardar | P01, P08.2b y plan de entrega | Un adjunto faltante, ilegible o repetido, una fecha sin reglas o un seguimiento modificado muestran el problema sin guardar cambios. |

El 4 de diciembre pasaron las cinco pruebas de integración de P10 con el cliente de Django y una base temporal. Se obtuvieron 1388 y 1054, como en la carga por terminal. En una copia de 3005 se cambió `Sheet1!C5` de 7 a 14. Quedó inactiva y el resumen se mantuvo. En el navegador se comprobó la redirección al ingreso.

El mismo día, el usuario confirmó que la carga web del piloto mostró los resultados esperados. Una consulta de solo lectura en SQLite verificó que el cierre del 2 de diciembre conserva únicamente las dos versiones originales, ambas activas. La versión 1 de 3001 mantiene 33 filas SAP y un total MP de 1388. La versión 2 de 3005 mantiene 22 filas SAP y un total MP de 1054. P10 queda verificada para el piloto local.

Para repetir, ejecutar `.venv/bin/python src/manage.py test honda_operacion.test_carga` o seguir la [prueba web del piloto](../../README.md#cargar-el-piloto-desde-la-web). El operador identifica cada centro al elegir el campo. La web rechaza dos reportes idénticos byte por byte y limita cada XLSX a 20 MiB y 100 MiB descomprimido. El recibo refleja el resumen activo. No representa una aprobación de Operaciones ni un contraste automático con `ZLP_70`.

### P11 · Consultar cierres por fecha y centro

El [plan de entrega](../hoja_de_ruta.md) pide mostrar los totales, las incidencias de asignación y el origen de cada fila. En `Proyecto_ETL.rar`, `src/etl/views/__init__.py` está vacío. Los scripts `src/etl/jobs/produccion.py` y `usuarios.py` cargan datos desde CSV. No se encontró una consulta web equivalente. Se leen el resumen de P05 y las filas de la versión activa de P07, sin recalcular indicadores ni consultar la maestra actual. [Diagnóstico anterior](../../docs/fase_1/08_revision_codigo_anterior.md)

| Tarea | Fuente y dependencias | Alcance y criterio de aceptación |
| --- | --- | --- |
| P11.1 · Restringir la consulta | P09 y P10 | El administrador accede desde el inicio o el recibo. Sin sesión se pide ingresar. Sin acceso al módulo se rechaza la consulta. La vista no admite envíos POST. |
| P11.2 · Consultar la fecha y el centro | P03, P05 y P07 | Mostrar los totales de las versiones activas. Verificar 1388 y 1054 en el piloto y aislar las filas de otra fecha simulada. |
| P11.3 · Rastrear las filas | P01–P03 y `Sheet1` de los dos extractos | Mostrar nombre de archivo, número de fila, código original, actividades, total publicado, suma y exclusiones. Comprobar Kits en la fila 10 de 3001 y 21 diferencias de total en 3005. |
| P11.4 · Revisar asignaciones | P04 y `Base` del cierre | Separar los códigos sin asignación y en conflicto. Con un caso simulado de cada tipo, mostrar los candidatos guardados sin atribuir la actividad a una persona. |

El 4 de diciembre pasaron las cinco pruebas de P11 en una base temporal. El resumen y las 55 filas del piloto se conservaron. La vista mantiene las filas sin actividad y distingue las diferencias de total SAP de las incidencias de asignación. La consulta usa el mismo acceso que la pantalla inicial. Se conservó el estilo local hasta recibir los lineamientos de MP.

El 4 de diciembre el usuario revisó y aprobó la consulta web del piloto. Para repetir, ejecutar `.venv/bin/python src/manage.py test honda_operacion.test_consulta` o seguir la [consulta del piloto](../../README.md#consultar-un-cierre-guardado). Queda pendiente la validación de la presentación de incidencias con Operaciones.

### P12 · Revisar y activar versiones SAP desde la web

Implementada según el [plan de entrega](../hoja_de_ruta.md). En el paquete anterior, `src/etl/jobs/produccion.py` omite las claves ya guardadas por fecha, SAP y centro. Para la corrección de 3005, la clave sigue siendo la misma. El paquete carece de historial web. P07 establece el cambio de versión por confirmación del operador. La web reutiliza la autorización de P09, el comando de P07 y el detalle de P11. Los cambios del seguimiento siguen sujetos a revisión según P08.2b.

| Tarea | Fuente y dependencias | Alcance y criterio de aceptación |
| --- | --- | --- |
| P12.1 · Consultar el historial | P07, P10 y P11 | Para una fecha y un centro, mostrar archivo, ID y estado de cada versión. Una corrección de 3005 debe aparecer inactiva junto al original activo. |
| P12.2 · Revisar una corrección | P07, P11 y P12.1 | Mostrar las filas y el total MP de la versión elegida junto al total vigente. Abrir la corrección y salir sin confirmar debe conservar el total original. |
| P12.3 · Confirmar la versión activa | P07, P09.4 y P12.2 | Exigir permiso y confirmación explícita. Cambiar solo el centro elegido y permitir volver a la versión anterior. Un intento sin permiso debe dejar intacto el cierre. |

El 4 de diciembre se repitió en una base temporal el caso de P10 con `Sheet1!C5` de 3005 cambiado de 7 a 14. Los totales MP esperados y observados fueron 1054 antes de confirmar, 1061 al activar la corrección y 1054 al reactivar el original. El total de 3001 se mantuvo en 1388 y el cierre del día 3 conservó sus reportes y su resumen.

La consulta del historial usa el acceso de P11. Cada activación exige el permiso de P09, un envío POST con protección CSRF y la confirmación del ID elegido. Se comprueba en la misma transacción que el ID vigente coincida con el que vio el operador. Si cambió, se muestran los totales actuales y se pide revisar de nuevo. La comparación usa las filas guardadas y la misma función de resumen que la activación. No verifica el reporte contra `ZLP_70` ni altera la maestra.

Pasaron las cinco [pruebas de P12](../../src/honda_operacion/test_versiones.py). Para repetir, ejecutar `.venv/bin/python src/manage.py test honda_operacion.test_versiones`. El 4 de diciembre el usuario revisó el historial de 3005 del cierre 1 y confirmó su funcionamiento. La activación y la vuelta al original se probaron en una base temporal.

### P13 · Ensayo de productividad

El [plan del 16 de diciembre](../hoja_de_ruta.md) prevé una prueba con Alberto. Se reutilizan los flujos de P08 a P12 y la corrección de P10. El paquete anterior carece de un flujo web equivalente, como se documentó en P11.

1. **P13.1 · Ensayo automático.** Desde la raíz, ejecutar `.venv/bin/python src/manage.py test honda_operacion.test_ensayo`. En una sola sesión se ingresa con contraseña temporal, se cargan los dos días, se consultan los resultados, se revisa y activa la corrección, se vuelve al original y se cierra sesión. En 3005 del día 2 se esperaban y observaron 1054, 1061 y 1054. Los otros tres totales se mantuvieron. Pasaron las 30 pruebas del módulo.
2. **P13.2 · Validación interna por Daniel.** El 4 de diciembre el usuario decidió realizar personalmente el ensayo sin esperar a Alberto. Se siguió la [guía de diez pasos](../evidencia/ensayo_productividad.md) en el puerto 8001 con base y sesiones independientes. Daniel confirmó los bloqueos, la corrección inactiva, el total MP de 1061 al activarla, la vuelta a 1054 y la salida. Los diez pasos quedaron aprobados internamente el 7 de diciembre. La aceptación de Operaciones se registra por separado.

#### Ajustes de P13.2 solicitados por Daniel el 4 de diciembre

1. **P13.2a · Historial de cargas.** P05–P07 y observación del paso 3. El ETL anterior registra una marca en tbl_log desde src/etl/jobs/produccion.py sin identificar versiones. En Django cada guardado aceptado registra fecha y hora y los archivos, ID y resultado por centro en la misma transacción. Repetir conserva versiones y fechas originales. Una carga rechazada no añade entradas. No se reconstruyen eventos anteriores.
2. **P13.2b · Kits.** P03 y paso 5. En la fila 10 de 3001 del día 2 se resalta toda la celda de categoría y se mantiene el motivo escrito.
3. **P13.2c · Diferencias SAP.** P02 y paso 6. En 3005 del día 2 se muestran 21 de 22 filas con total publicado distinto de la suma, sin cambiar el total MP de 1054.

Pasaron las 30 pruebas en ambas configuraciones. Daniel confirmó la revisión visual del historial de cargas, la categoría Kits y el aviso de 21 de 22 filas con diferencias en 3005. La [guía del ensayo](../evidencia/ensayo_productividad.md) conserva las observaciones y la forma de repetir la prueba.

### P14 · Identidad visual de la demostración local

Daniel señaló FormularioMP como referencia el 7 de diciembre. Los archivos de origen están en `/Users/danielcolona/DevProjects/FormularioMP`.

| Tarea | Fuente y dependencia | Alcance y comprobación |
| --- | --- | --- |
| P14.1 · Acceso | P09 y `templates/onboarding/login.html`, `_field.html` y `static/app.css` de FormularioMP | Abrir `/ingresar/` sin sesión. Comparar la distribución, campos y botón con el login original. Los textos identifican el módulo de productividad. Probar ingreso y contraseña incorrecta con las pruebas de P09. |
| P14.2 · Encabezado y pie | P14.1, `templates/onboarding/base.html` y `static/brand/` de FormularioMP | Comprobar el logo, los favicons y el pie de página al ingresar y consultar un cierre. Contrastar los archivos servidos por Django con los originales. |
| P14.3 · Separación del login y el pie | Observación de Daniel del 7 de diciembre y P14.1 | Mantener un espacio visible debajo de la tarjeta de acceso incluso cuando la página requiera desplazamiento. Comprobarlo en Chrome con una ventana baja y otra donde se vea el pie completo. |

El cliente de pruebas recibió el CSS y los cinco recursos de marca con HTTP 200. Los cinco recursos conservan el contenido original de FormularioMP. El CSS parte del archivo original y contiene el ajuste local de P14.3. Pasaron las 30 pruebas de productividad en la configuración del ensayo. En Chrome a 1440 × 900 se comprobó el login del ensayo con el logo, el formulario de dos columnas y el pie completo. Para P14.2 se abrieron con la cuenta provisional las vistas **Mi acceso**, **Cargar un cierre**, **Consultar cierres** e **Historial de 3005**. Las cuatro devolvieron HTTP 200 y mostraron el encabezado y el pie compartidos. Se revisaron visualmente a 1440 píxeles de ancho. En la consulta y en el historial, el pie aparece después del contenido de la página. P14.2 queda verificada en el ensayo local.

Para P14.3 se añadió un margen inferior de 48 píxeles a `.login-layout` en la copia local de `app.css`. El pie compartido conserva su ubicación. Se revisó el login en Chrome a 1440 × 750 y a 1440 × 1100. En la ventana baja la página permite desplazarse hasta el pie con el espacio definido debajo de la tarjeta. En la ventana alta el espacio se ve completo.

### P15 · Ensayo de la entrega local con Alberto

El [plan de avance](../hoja_de_ruta.md) prevé que Alberto complete una carga, una consulta y una corrección en la Mac de Daniel. El ensayo interno P13 aporta el recorrido y sus controles. P14 aporta la identidad visual de la demostración.

| Tarea | Fuente y dependencias | Alcance y criterio de aceptación | Estado |
| --- | --- | --- | --- |
| P15.1 · Comprobar el piloto local | P08–P14, cierres del 2 y 3 de diciembre y plan de avance | Verificar que la base local conserve cuatro reportes activos, los totales MP 1388, 1054, 1324 y 901, y que la cuenta provisional acceda a Mi acceso, Cargar, Consultar e Historial. Ejecutar `manage.py check` con la configuración local. | Verificado en lectura local |
| P15.2 · Ensayo con Alberto | Plan del 16 de diciembre, P13 y P15.1 | Alberto ingresa con `AlbertoMP-H` en el piloto local del puerto 8000, realiza una carga, consulta el resultado y revisa una corrección. Registrar sus observaciones y el resultado de cada paso. | Daniel comunicó que Alberto validó el flujo; dos cargas constan en el piloto. Faltan sus observaciones y el resultado detallado de consulta y activación. |

La comprobación de P15.1 encontró los cierres y totales previstos en SQLite. La cuenta `AlbertoMP-H` está activa. Las cuatro vistas respondieron HTTP 200 con el encabezado y el pie de MP360. `manage.py check` no reportó problemas. Daniel confirmó que Alberto usará esa cuenta provisional y la base piloto del puerto 8000. El servidor local respondió HTTP 200 en `/ingresar/` con la identidad visual vigente. El 7 de diciembre Daniel confirmó un ingreso manual exitoso con esa cuenta en el puerto 8000. El recorrido de P15.2 sigue pendiente de Alberto.

#### Recorrido preparado para P15.2

1. Alberto ingresa en `http://127.0.0.1:8000/ingresar/` con `AlbertoMP-H`. En **Mi acceso** deben figurar los permisos de importar cierres y activar versiones.
2. En **Consultar cierres**, verifica los totales MP del 2 de diciembre, 1388 para 3001 y 1054 para 3005. En el 3 de diciembre, verifica 1324 y 901. Puede abrir **Ver filas** y **Historial** para rastrear el archivo y las versiones activas.
3. En **Cargar un cierre**, selecciona el 2 de diciembre de 2026 y los tres originales de la tabla siguiente. El recibo debe indicar que las versiones 1 y 2 ya están registradas y conservar los totales activos. El historial de cargas debe agregar una entrada de repetición.
4. Repite la carga del 2 de diciembre con el seguimiento y 3001 originales y la copia corregida de 3005 de la tabla. Debe crearse una versión inactiva para 3005. En **Historial de 3005 → Revisar**, la fila 5 debe mostrar recepción 14, total MP vigente 1054 y propuesto 1061. Salir con **Cancelar** conserva 1054.
5. Alberto activa la corrección durante el ensayo y comprueba 1061 en 3005 del día 2. Después reactiva la versión original 2 y comprueba 1054. Los otros tres totales deben conservarse.
6. Cierra sesión y comprueba que **Consultar cierres** vuelve a pedir ingreso. Registra el resultado observado y las observaciones de Alberto en esta especificación.

| Campo de carga | Original del día 2 | Corrección de 3005 |
| --- | --- | --- |
| Seguimiento del día | `/Users/danielcolona/DevProjects/Honda-Operacion/data/Seguimiento 02-12-2026.xlsx` | El mismo original |
| Reporte SAP · 3001 Local | `/Users/danielcolona/DevProjects/Honda-Operacion/data/3001-2.xlsx` | El mismo original |
| Reporte SAP · 3005 Exportación | `/Users/danielcolona/DevProjects/Honda-Operacion/data/3005-2.XLSX` | `/Users/danielcolona/DevProjects/Honda-Operacion/database/ensayo_alberto/correccion/3005-2.XLSX` |

La copia corregida tiene la misma huella SHA-256 que la de P13 y cambia `Sheet1!C5` de 7 a 14. Una conciliación de solo lectura con los tres archivos del paso 4 confirmó seguimiento idéntico, 33 filas y 1388 para 3001, y 22 filas y 1061 para 3005. El 7 de diciembre Daniel comunicó que Alberto validó el flujo. En la base piloto constan dos cargas para el 2 de diciembre: una repetición de 3001 y 3005 a las 18:12 UTC, y una repetición de 3001 con corrección de 3005 a las 18:16 UTC. La corrección es la versión 5 y quedó inactiva; las versiones originales de los cuatro reportes siguen activas. La base no registra por sí sola qué consultas hizo Alberto ni si activó y revirtió la corrección. Faltan sus observaciones y los resultados detallados de esos pasos para cerrar la evidencia de P15.2.

## Decisiones pendientes con Operaciones

- Validar la vigencia de las demás asignaciones de `Base` al incorporar otros períodos.
- Confirmar si existen otros códigos de Kits que deben excluirse y un total de control aprobado después de aplicar las exclusiones.
- Confirmar transacción, variante, parámetros, fecha, hora de extracción y período de actividad de cada libro.
- Acordar cómo se reporta un código sin asignación en la maestra o con varias asignaciones vigentes.

## Evidencia local

- `docs/fase_1/02_inventario_reportes_sap.md` documenta campos, filas y claves candidatas.
- `docs/fase_1/05_calidad_de_datos.md` documenta las conciliaciones de 3001 y 3005.
- `docs/fase_1/07_hallazgos_y_preguntas_pendientes.md` reúne las validaciones pendientes con Operaciones.
## Comparación pendiente con el proyecto anterior

En `Proyecto_ETL.rar`, `src/etl/jobs/produccion.py` selecciona códigos SPT, suma las cuatro actividades y descarta las filas cuya suma es cero. El resumen actual cuenta todas las filas clasificadas como MP. ¿Se debe excluir del conteo MP un código cuya suma de actividades sea cero, conservando la fila de origen? Este caso es distinto del cero publicado por SAP en 3005 cuando hay actividad.

