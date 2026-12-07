# 05 · Calidad de los datos

El resultado que más afecta una conciliación de producción está en 3005. Los componentes de actividad suman 282, mientras que Total vale cero en sus 16 filas. La segunda diferencia importante es de formato: una columna sin texto puede conservar el estado de la operación en un ícono anclado.

El [informe de la reunión](fuentes/diagnostico_reunion_operaciones.docx) describe el Total de 3005 como un error conocido y señala que debe recalcularse mediante una fórmula. También informa espacios ocultos en códigos SAP, uso de varios códigos por una persona y reutilización de códigos entre trabajadores. El perfil de los siete libros confirma la discrepancia numérica y algunos espacios exteriores en nombres. La historia de asignaciones de códigos, los espacios en códigos y la fórmula concreta requieren la maestra y los cortes correspondientes para verificarse.

El [ETL anterior](08_revision_codigo_anterior.md) contiene una fórmula explícita para `tbl_produccion.total`: suma recepción, picking, packing y mantenimiento después de filtrar códigos `SPT`. En ese código no se conserva el `Total` de origen como campo separado en la tabla. La fórmula explica una transformación histórica, pero no convierte los 282 componentes crudos de 3005 en un total operativo aprobado tras las exclusiones.

## Cobertura, vacíos y duplicación

Se evaluaron todas las filas de cada hoja. «Ausente» indica una celda leída sin valor y «texto vacío» una cadena vacía. No se encontró texto formado exclusivamente por espacios. «Columnas vacías» cuenta campos sin valores escalares en toda la hoja. «Duplicados» cuenta repeticiones adicionales de filas completas sobre valores de celda y conserva los códigos de texto originales. Los estados gráficos se detallan debajo.

| Reporte | Filas | Ausentes | Texto vacío | Columnas vacías (escalares) | Duplicados |
| --- | --- | --- | --- | --- | --- |
| 3001 | 19 | 0 | 0 | 0 | 0 |
| 3005 | 16 | 0 | 0 | 0 | 0 |
| HUB | 7 | 40 | 29 | 9 · O, P, Q, S, T, U, V, X, Z | 0 |
| MOVIMIENTOS | 392 | 392 | 5088 | 13 · E, K, N, O, S, T, V, X, AB, AC, AD, AE, AF | 0 |
| PACKING NUEVO | 22 | 22 | 65 | 3 · E, H, N | 0 |
| PENDIENTES | 340 | 0 | 470 | 1 · J | 0 |
| RESUMEN EXPORTACION | 76 | 122 | 138 | 1 · A | 0 |

Las 872 filas tienen completa su clave candidata del [inventario SAP](02_inventario_reportes_sap.md). No hay colisiones en esas claves dentro de cada archivo. En MOVIMIENTOS, usar solo el número de OT deja 330 posiciones adicionales sobre 62 números distintos; la combinación número y posición sí identifica cada fila. Las 15 órdenes con dos centros hacen necesario explicitar el centro al comparar con PENDIENTES.

## Conciliaciones y excepciones

| Prueba y universo | Resultado medido | Lectura operativa |
| --- | --- | --- |
| 3001 · Total frente a Recepción + Picking + Packing + Mantenimiento | 19/19 filas concilian. Componentes 55 + 34 + 157 + 4 = 250. Total = 250. | La suma reproduce este corte. |
| 3005 · Misma prueba | 0/16 concilian. Componentes 94 + 186 + 0 + 2 = 282. Total = 0. | Usar el Total publicado omite 282 unidades frente a sumar actividades. Definición de Total pendiente. |
| MOVIMIENTOS · Cantidades teóricas H y AA | Son iguales en 392/392. K incluye un ícono de confirmación con diferencia. | Las cantidades están etiquetadas como teóricas. La diferencia observada en K no puede cuantificarse con H y AA. |
| HUB · Razones de picking y packing | En 14/14 razones el denominador coincide con # de Líneas y el porcentaje con 100 × numerador / denominador, redondeado a dos decimales. | En un DT, packing alcanza 100 % y picking 90,91 %. Validar si las etapas se actualizan en momentos distintos. |
| HUB · Lead Total Time | En las siete filas W contiene como texto 739952 o 739953. Para las dos fechas de creación observadas, W aumenta en uno cuando la fecha avanza un día. | Falta saber qué calcula el reporte y en qué unidad. |
| PACKING NUEVO · Porcentajes | Picking y segregación valen cero en 22/22. Avance llega a 90 %. | Los tres campos son medidas distintas en este corte. |
| PENDIENTES · Tiempo planificado y unidad | 205 filas de tiempo distinto de cero llevan unidad. De las 135 filas con tiempo cero, 130 omiten unidad y cinco la incluyen. | Las 130 unidades vacías se concentran en tiempos cero. |
| RESUMEN EXPORTACION · Balances | En 76/76, líneas = ingresadas + pendientes y cantidad pedida = entregada + por entregar. Los dos porcentajes reproducen sus fracciones con tolerancia de 0,0051 puntos porcentuales. | Hay denominadores positivos en las 76 filas. El símbolo % forma parte del texto en K y R. |
| RESUMEN EXPORTACION · Estado, fechas y usuario | Las 61 filas PENDIENTE carecen de inicio, fin y Tratado por. Las nueve CONCLUIDO y seis EN CONTROL completan los tres campos. Las seis EN CONTROL conservan líneas pendientes. | La fecha fin puede coexistir con pendientes. Su significado necesita confirmación. |
| RESUMEN EXPORTACION · Fechas | Las 76 ETA Honda escritas como DD.MM.AAAA son fechas válidas. Una corresponde a 2025 y 75 a 2026. También hay fechas de inicio y fin de 2025. | El libro abarca más de un año. El nombre del reporte no establece su ventana temporal. |

## Estados que residen en dibujos

Se leyeron los anclajes de dibujo y el atributo de descripción del ícono por celda, además de los valores escalares. El XML contiene un ícono en cada fila de las siguientes columnas.

| Libro y columna | Filas con ícono | Descripción o código observado |
| --- | ---: | --- |
| MOVIMIENTOS.K · Status confirmación | 392 | 389 «Confirmado sin diferencia», 2 «Posición anulada», 1 «Confirmado con diferencia». |
| MOVIMIENTOS.S · Posición a subsist. | 392 | 392 con descripción «Vacío». |
| MOVIMIENTOS.T · Subsitema stat.conf. | 392 | 392 con descripción «Vacío». |
| MOVIMIENTOS.AC · Stat.confirm.procedencia/destino | 392 | 392 «Confirmar toma y transporte». |
| PACKING NUEVO.H · Status Embalaje | 22 | 13 con código `@5C@` y 9 con `@5D@`. El archivo no da una descripción verbal en esos anclajes. |

Los dos movimientos anulados pertenecen al centro 3005 y al par de tipos 902 → 301. Al excluirlos, ese par baja de 94 a 92 posiciones frente a 94 recepciones en el resumen. La única confirmación con diferencia pertenece al par 301 → 916 del mismo centro. La presencia de estados especiales no basta para deducir el filtro histórico.

## Encabezados, identificadores y formatos

- En MOVIMIENTOS se repiten Usuario (L/M/N), Fecha confirmación (O/Q), Hora de confirmación (P/R) y CpoRell. (X/AB/AD). O está vacía y P contiene 392 medianoches. Q contiene una fecha común y R contiene 364 horas distintas. La etiqueta sola es ambigua. En HUB, H y K comparten el encabezado Estado.
- PENDIENTES.J carece tanto de encabezado como de contenido. Todos los libros conservan los nombres de columna en celdas de la fila 1 de un nodo XML enumerado como 0.
- Los siete DT de HUB tienen ceros iniciales. También los conservan tres celdas G y 223 celdas Z de MOVIMIENTOS. Convertir esos identificadores en números alteraría su representación.
- Hay espacios exteriores en un nombre de 3001, dos nombres de PACKING NUEVO y las 14 cadenas de razón de HUB.F/I. El cruce normalizado de nombres se presenta por separado del cruce literal.
- RESUMEN EXPORTACION.F tiene 75 recuentos de bultos almacenados como texto de dígitos y un vacío. El extracto mezcla fechas Excel con ETA en texto y porcentajes textuales con cantidades numéricas.
- La ausencia de filas en PostgreSQL permite verificar las restricciones declaradas. Las tasas históricas de nulos, duplicados y huérfanos en la base quedan indeterminadas.
