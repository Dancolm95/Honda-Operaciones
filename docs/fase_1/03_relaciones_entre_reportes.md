# 03 · Relaciones entre reportes

Una orden de PENDIENTES puede aparecer en varias posiciones de MOVIMIENTOS. En este corte, nueve números de orden coinciden, pero solo ocho conservan centro y fecha. El cruce por usuario entre los resúmenes y MOVIMIENTOS cubre todas las posiciones cuando se usa la columna M y se limita al centro correspondiente. Ambas observaciones describen los archivos analizados. La fecha de confirmación en MOVIMIENTOS es el 2 de diciembre de 2026. La hora de extracción de los reportes queda por validar.

El [informe de la reunión](fuentes/diagnostico_reunion_operaciones.docx) atribuye 3001 a la operación local y 3005 a exportación. Señala que los indicadores de productividad deben excluir usuarios Honda y de kits, y que la maestra debe relacionar códigos SAP con trabajadores del mes, incluso cuando un trabajador utiliza varios códigos o un código se reasigna. Esas condiciones pueden alterar la interpretación de un cruce por código. Las cifras de abajo corresponden a los archivos crudos y no presuponen esas exclusiones ni una identidad personal estable.

## Pruebas por valor

Se compararon identificadores no vacíos con igualdad exacta de sus componentes. Para cada par, «claves A/B» cuenta valores distintos no vacíos incluso si no coinciden. «Comunes» cuenta su intersección. «Filas A/B» son filas cubiertas de cada archivo. «Máx. A/B» es la mayor multiplicidad de una clave común en cada lado. «Pares» cuenta el resultado de un cruce interno sin deduplicar. Una coincidencia de usuario identifica un actor compartido y puede combinar operaciones independientes.

| A · columnas | B · columnas | Claves A / B | Comunes | Filas A / total | Filas B / total | Máx. A / B | Pares |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3001 · A | 3005 · A | 19 / 16 | 9 | 9 / 19 | 9 / 16 | 1 / 1 | 9 |
| 3001 · A+B | 3005 · A+B | 19 / 16 | 9 | 9 / 19 | 9 / 16 | 1 / 1 | 9 |
| MOVIMIENTOS · A | PENDIENTES · A | 62 / 340 | 9 | 88 / 392 | 9 / 340 | 43 / 1 | 88 |
| MOVIMIENTOS · A+W | PENDIENTES · A+E | 62 / 340 | 9 | 88 / 392 | 9 / 340 | 43 / 1 | 88 |
| MOVIMIENTOS · A+U | PENDIENTES · A+I | 77 / 340 | 8 | 47 / 392 | 8 / 340 | 12 / 1 | 47 |
| MOVIMIENTOS · A+U+W | PENDIENTES · A+I+E | 77 / 340 | 8 | 47 / 392 | 8 / 340 | 12 / 1 | 47 |
| 3001 · A | MOVIMIENTOS · L | 19 / 12 | 5 | 5 / 19 | 111 / 392 | 1 / 96 | 111 |
| 3001 · A | MOVIMIENTOS · M | 19 / 20 | 13 | 13 / 19 | 210 / 392 | 1 / 57 | 210 |
| 3005 · A | MOVIMIENTOS · L | 16 / 12 | 4 | 4 / 16 | 288 / 392 | 1 / 189 | 288 |
| 3005 · A | MOVIMIENTOS · M | 16 / 20 | 16 | 16 / 16 | 356 / 392 | 1 / 67 | 356 |
| 3001 · A | RESUMEN EXPORTACION · S | 19 / 8 | 1 | 1 / 19 | 2 / 76 | 1 / 2 | 2 |
| 3005 · A | RESUMEN EXPORTACION · S | 16 / 8 | 2 | 2 / 16 | 5 / 76 | 1 / 3 | 5 |
| MOVIMIENTOS · L | RESUMEN EXPORTACION · S | 12 / 8 | 4 | 149 / 392 | 9 / 76 | 96 / 3 | 321 |
| MOVIMIENTOS · M | RESUMEN EXPORTACION · S | 20 / 8 | 2 | 9 / 392 | 5 / 76 | 8 / 3 | 19 |
| RESUMEN EXPORTACION · D | MOVIMIENTOS · G | 76 / 182 | 4 | 4 / 76 | 148 / 392 | 1 / 76 | 148 |
| HUB · B | PACKING NUEVO · A | 7 / 22 | 0 | 0 / 7 | 0 / 22 | — | 0 |
| 3001 · B (ajustado) | PACKING NUEVO · B (ajustado) | 19 / 4 | 4 | 4 / 19 | 9 / 22 | 1 / 5 | 9 |
| 3005 · B (ajustado) | PACKING NUEVO · B (ajustado) | 16 / 4 | 0 | 0 / 16 | 0 / 22 | — | 0 |

## Qué se puede vincular

- **Orden y posición.** MOVIMIENTOS tiene 62 números de orden para 392 posiciones. Quince órdenes abarcan dos centros. Al cruzar únicamente el número se cubren 88 posiciones y quedan 304 sin pareja. Exigir el mismo centro y la misma fecha reduce la cobertura a 47 posiciones y deja 345 sin pareja. En PENDIENTES quedan 332 de 340 órdenes sin coincidencia con la clave más estricta. La fecha de creación por sí sola no discrimina las 41 posiciones que se pierden al exigir centro. La coincidencia parcial no establece una transición de estado ni el sentido temporal entre extractos.
- **Usuarios y centros.** Los nueve códigos comunes entre 3001 y 3005 conservan exactamente el mismo nombre. En MOVIMIENTOS, la columna U contiene ambos centros. Interpretando el nombre de cada archivo como centro, la pareja centro + usuario M cubre 107/107 posiciones de 3001 (13 de 19 usuarios del resumen) y 285/285 de 3005 (16 de 16). Con L se cubren 43/107 y 260/285 posiciones. L, M y N comparten el encabezado «Usuario». La asignación de roles SAP sigue abierta.
- **Usuarios de exportación.** Solo 15/76 filas de RESUMEN EXPORTACION tienen valor en S. Los cruces de S con MOVIMIENTOS.L y M son de muchos a muchos en las claves comunes. Por ejemplo, L × S produce 321 pares a partir de 149 movimientos y nueve filas de resumen. Ese cruce por actor no identifica qué movimiento atendió un documento.
- **Documento de compras y ubicación.** Cuatro de los 76 documentos de compras aparecen literalmente como ubicación de procedencia en 148 movimientos. Los 148 pertenecen al tipo de almacén de procedencia 902. Para ninguno de los cuatro documentos el número de movimientos coincide con sus líneas ingresadas. El uso del documento como referencia de ubicación es una hipótesis respaldada por los valores y el contexto de almacén. El significado de esa referencia debe validarse.
- **Nombre asignado al DT.** El cruce literal entre PACKING NUEVO.B y 3001.B da cero coincidencias. Al convertir a mayúsculas, sustituir comas por espacios y compactar espacios exteriores e interiores se reconocen cuatro nombres distintos en nueve filas de PACKING NUEVO. Las otras 13 filas tienen B vacía. Con 3005.B tampoco hay coincidencias tras este ajuste. Falta un código de usuario en esa columna de PACKING.
- **Transportes.** HUB.B conserva ceros iniciales en los siete DT. PACKING NUEVO.A tiene 22 transportes distintos. El cruce arroja cero claves comunes, tanto literal como omitiendo ceros iniciales para la prueba. Tampoco aparecen esos identificadores en las ubicaciones G o Z de MOVIMIENTOS tras ese ajuste.

## Conciliación de actividad por usuario

Se contó cada posición de MOVIMIENTOS una vez, usando U como centro, M como usuario y F/Y como par de tipos de almacén. Se comparó con cada usuario de los dos resúmenes, asignando cero al recuento cuando no había posiciones. La comparación incluye las posiciones con icono de anulación o diferencia. No se dispone de una fecha de corte dentro de los dos resúmenes.

| Medida contrastada | Centro | Posiciones del par | Suma del reporte | Usuarios con igualdad / evaluados |
| --- | --- | ---: | ---: | ---: |
| Recepción frente a 902 → 301 | 3001 | 55 | 55 | 19 / 19 |
| Recepción frente a 902 → 301 | 3005 | 94 | 94 | 16 / 16 |
| Picking frente a 301 → 914 o 916 | 3001 | 34 | 34 | 19 / 19 |
| Picking frente a 301 → 914 o 916 | 3005 | 189 | 186 | 14 / 16 |

La coincidencia en recepción respalda una posible agregación por posición y usuario. La diferencia de tres posiciones en picking de 3005 impide generalizar esa clasificación. Las reglas históricas y los filtros de estado siguen pendientes.

La [revisión del ETL anterior](08_revision_codigo_anterior.md) identificó una clasificación más específica: `902 → 301` recibía la etiqueta `ABASTECIMIENTO`, `301 → 916` la de `PICKING` y `301 → 914` la de `PICKING KITS`. Por eso la fila de conciliación que une 914 y 916 se conserva como prueba numérica de este corte y no como definición del picking general. La equivalencia entre `ABASTECIMIENTO` y la recepción de ZLP70 también requiere confirmación operativa.

## Cobertura de los 21 pares de libros

Esta tabla resume identificadores de entidad evaluados. Los centros y las fechas compartidos por varias operaciones sirven como filtros. Por sí solos no identifican una orden, un transporte ni una factura.

| Libro A | Libro B | Resultado en este corte |
| --- | --- | --- |
| 3001 | 3005 | Usuario y nombre coinciden en 9 pares exactos. |
| 3001 | HUB | HUB carece de código de usuario. Sin clave de operación comparable. |
| 3001 | MOVIMIENTOS | Usuario M + centro cubre 107 posiciones. |
| 3001 | PACKING NUEVO | Cuatro nombres tras el ajuste tipográfico. |
| 3001 | PENDIENTES | Centro I incluye 3001. El resumen carece de OT y PENDIENTES carece de usuario. |
| 3001 | RESUMEN EXPORTACION | Un usuario compartido con Tratado por. |
| 3005 | HUB | El nombre 3005 y la estructura de despacho en BD no aportan un usuario ni un DT común entre estos Excel. |
| 3005 | MOVIMIENTOS | Usuario M + centro cubre 285 posiciones. |
| 3005 | PACKING NUEVO | Cero nombres comunes incluso tras el ajuste. |
| 3005 | PENDIENTES | Centro I incluye 3005. Sin OT en el resumen ni usuario en PENDIENTES. |
| 3005 | RESUMEN EXPORTACION | Dos usuarios compartidos con Tratado por. |
| HUB | MOVIMIENTOS | Cero DT en ubicaciones G/Z con el ajuste por ceros. |
| HUB | PACKING NUEVO | Cero transportes comunes. |
| HUB | PENDIENTES | DT y número de OT pertenecen a campos distintos. Cero valores exactos comunes. |
| HUB | RESUMEN EXPORTACION | Factura y referencia vacías en HUB. Cliente frente a proveedor arroja cero nombres comunes. |
| MOVIMIENTOS | PACKING NUEVO | Cero transportes en ubicaciones G/Z con el ajuste por ceros. N de PACKING carece de códigos. |
| MOVIMIENTOS | PENDIENTES | Ocho combinaciones compartidas de OT, centro y fecha. |
| MOVIMIENTOS | RESUMEN EXPORTACION | Cuatro documentos compartidos con ubicación de procedencia. También hay usuarios comunes. |
| PACKING NUEVO | PENDIENTES | Transporte frente a OT arroja cero identificadores exactos comunes. |
| PACKING NUEVO | RESUMEN EXPORTACION | Sin identificador de documento común probado. Destinatario y proveedor dan cero nombres coincidentes. |
| PENDIENTES | RESUMEN EXPORTACION | OT frente a factura y documento de compras arroja cero valores exactos comunes. |
