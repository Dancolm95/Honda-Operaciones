# 02 · Inventario de reportes SAP

Los siete libros contienen una hoja visible llamada `Sheet1`. Se perfilaron las 872 filas de datos y las 119 columnas de origen, incluidas las columnas sin contenido escalar. El conteo de filas excluye el encabezado y conserva todas las posiciones de detalle.

## Contexto aportado por la reunión de operaciones

El [informe de la reunión](fuentes/diagnostico_reunion_operaciones.docx) identifica los resúmenes **3001** y **3005** como salidas de productividad **ZLP70** para operación local y exportación, respectivamente. Describe **MOVIMIENTOS** como una salida de **LT22**, **PENDIENTES** como carga pendiente **LRF1** y **PACKING NUEVO** como control de packing local **ZLP99**. Estas equivalencias proceden del informe, no de un nombre de transacción impreso en las hojas. La equivalencia de **HUB** con alguno de los reportes mencionados y la de **RESUMEN EXPORTACION** con **ZLP75** o **ZLP55** siguen sin identificar. El informe menciona una tabla maestra de usuarios y seis reportes SAP, mientras que el proyecto contiene siete Excel y ningún archivo de maestra. La lista exacta de entradas debe conciliarse con operaciones.

| Libro | Rango de Sheet1 | Filas | Columnas | Clave candidata en este corte |
| --- | --- | --- | --- | --- |
| [3001.xlsx](../../data/3001.xlsx) | A1:G20 | 19 | 7 | A · Usuario |
| [3005.XLSX](../../data/3005.XLSX) | A1:G17 | 16 | 7 | A · Usuario |
| [HUB.XLSX](../../data/HUB.XLSX) | A1:Z8 | 7 | 26 | B · # DT |
| [MOVIMIENTOS.XLSX](../../data/MOVIMIENTOS.XLSX) | A1:AG393 | 392 | 33 | A + B · Orden y posición |
| [PACKING NUEVO.XLSX](../../data/PACKING%20NUEVO.XLSX) | A1:Q23 | 22 | 17 | A · Transporte |
| [PENDIENTES.XLSX](../../data/PENDIENTES.XLSX) | A1:J341 | 340 | 10 | A · Número de orden |
| [RESUMEN EXPORTACION.XLSX](../../data/RESUMEN%20EXPORTACION.XLSX) | A1:S77 | 76 | 19 | C · Nº de factura y D · Documento compras, cada uno por separado |

## Lectura de los originales

En los siete XML, el nodo que contiene los encabezados lleva `row r="0"`, aunque las celdas apuntan a A1, B1, etc. Se recuperaron las etiquetas desde las referencias de celda y el diccionario de cadenas del libro. Se verificaron las coordenadas de todas las filas de datos desde la fila 2 hasta el final. Los perfiles usan valores de celda y formatos temporales. Los dibujos anclados se auditaron por separado. No hay celdas con fórmula.

«Vacías» incluye ausencia de valor y texto vacío o compuesto solo por espacios. «Distintos» excluye esos vacíos y conserva los caracteres originales, incluidos los ceros iniciales. Se describe el tipo observado en celdas con valor. Una columna enteramente vacía carece de tipo observable. Las fechas se muestran en formato ISO.

## 3001

Actividad de recepción, picking, packing y mantenimiento por usuario. El número de centro se infiere del nombre del archivo y del cruce de usuarios con MOVIMIENTOS.

Clave candidata: A · Usuario. Columnas completas con valores únicos en el corte: A, B. Nombre también es único en el archivo, pero su estabilidad como identificador queda abierta. Falta una fecha explícita de actividad.

| Col. | Encabezado original | Tipo observado | Vacías | Distintos | Rango o longitud |
| --- | --- | --- | --- | --- | --- |
| A | Usuario | texto | 0 | 19 | 8–8 caracteres |
| B | Nombre | texto | 0 | 19 | 11–37 caracteres |
| C | Recepción | número | 0 | 7 | 0 a 18 |
| D | Picking | número | 0 | 3 | 0 a 18 |
| E | Packing | número | 0 | 6 | 0 a 51 |
| F | Mantenimiento | número | 0 | 3 | 0 a 2 |
| G | Total | número | 0 | 11 | 1 a 51 |

## 3005

Misma estructura de actividad por usuario que 3001. La columna Total presenta una discrepancia cuantificada en el informe de calidad.

Clave candidata: A · Usuario. Columnas completas con valores únicos en el corte: A, B. Nombre también es único en el archivo, pero su estabilidad como identificador queda abierta. Falta una fecha explícita de actividad.

| Col. | Encabezado original | Tipo observado | Vacías | Distintos | Rango o longitud |
| --- | --- | --- | --- | --- | --- |
| A | Usuario | texto | 0 | 16 | 8–8 caracteres |
| B | Nombre | texto | 0 | 16 | 17–37 caracteres |
| C | Recepción | número | 0 | 11 | 0 a 41 |
| D | Picking | número | 0 | 6 | 0 a 67 |
| E | Packing | número | 0 | 1 | 0 a 0 |
| F | Mantenimiento | número | 0 | 2 | 0 a 2 |
| G | Total | número | 0 | 1 | 0 a 0 |

## HUB

Seguimiento de un DT por fila, con cliente, vía, líneas y avance de picking y packing.

Clave candidata: B · # DT. Columnas completas con valores únicos en el corte: B, E, F, I. La unicidad de las líneas y los dos estados de avance puede cambiar al variar las cantidades.

| Col. | Encabezado original | Tipo observado | Vacías | Distintos | Rango o longitud |
| --- | --- | --- | --- | --- | --- |
| A | F.Creación | fecha | 0 | 2 | 2026-12-01 a 2026-12-02 |
| B | # DT | texto | 0 | 7 | 10–10 caracteres |
| C | Cliente | texto | 0 | 3 | 25–35 caracteres |
| D | Vía | texto | 0 | 4 | 12–15 caracteres |
| E | # de Líneas | número | 0 | 7 | 21 a 3038 |
| F | Status Picking | texto | 0 | 7 | 6–11 caracteres |
| G | % Picking | número | 0 | 4 | 0.0 a 90.91 |
| H | Estado | texto | 0 | 2 | 4–4 caracteres |
| I | Status Packing | texto | 0 | 7 | 6–10 caracteres |
| J | % Packing | número | 0 | 3 | 0.0 a 100.0 |
| K | Estado | texto | 0 | 3 | 4–4 caracteres |
| L | L. Time | texto | 1 | 3 | 1–2 caracteres |
| M | Tiempo Operativo Real | texto | 0 | 2 | 1–1 caracteres |
| N | Fecha Fin Packing | fecha | 5 | 2 | 2026-12-01 a 2026-12-02 |
| O | Factura | indeterminado | 7 | 0 | — |
| P | F.Factura | indeterminado | 7 | 0 | — |
| Q | Referencia | indeterminado | 7 | 0 | — |
| R | Total F. | número | 0 | 1 | 0.0 a 0.0 |
| S | Despacho Honda | indeterminado | 7 | 0 | — |
| T | ETD Callao | indeterminado | 7 | 0 | — |
| U | ETA Plan | indeterminado | 7 | 0 | — |
| V | ETA Genpo | indeterminado | 7 | 0 | — |
| W | Lead Total Time | texto | 0 | 2 | 6–6 caracteres |
| X | BL o AWB | indeterminado | 7 | 0 | — |
| Y | Almacenaje | número | 0 | 1 | 0 a 0 |
| Z | DUA | indeterminado | 7 | 0 | — |

## MOVIMIENTOS

Una posición de orden de transporte por fila, con material, centro, ubicaciones, cantidades y confirmación.

Clave candidata: A + B · Orden y posición. Ninguna columna aislada es única. Las 392 combinaciones de A y B son distintas.

| Col. | Encabezado original | Tipo observado | Vacías | Distintos | Rango o longitud |
| --- | --- | --- | --- | --- | --- |
| A | Número de orden de transporte | texto | 0 | 62 | 7–7 caracteres |
| B | Posición de orden de transporte | texto | 0 | 43 | 1–2 caracteres |
| C | Material | texto | 0 | 295 | 4–16 caracteres |
| D | Diferenciación stock | texto | 384 | 1 | 1–1 caracteres |
| E | Stock especial | indeterminado | 392 | 0 | — |
| F | Tipo alm.procedencia | texto | 0 | 4 | 3–3 caracteres |
| G | Ubic.proced. | texto | 0 | 182 | 6–10 caracteres |
| H | Ctd teórica 'desde' | número | 0 | 50 | 1 a 1620 |
| I | Unidad de medida alternativa | texto | 0 | 2 | 2–2 caracteres |
| J | Cl.confirmación | texto | 0 | 1 | 1–1 caracteres |
| K | Status confirmación | indeterminado | 392 | 0 | — |
| L | Usuario | texto | 0 | 12 | 8–8 caracteres |
| M | Usuario | texto | 0 | 20 | 8–8 caracteres |
| N | Usuario | indeterminado | 392 | 0 | — |
| O | Fecha confirmación | indeterminado | 392 | 0 | — |
| P | Hora de confirmación | hora | 0 | 1 | 00:00:00 a 00:00:00 |
| Q | Fecha confirmación | fecha | 0 | 1 | 2026-12-02 a 2026-12-02 |
| R | Hora de confirmación | hora | 0 | 364 | 07:55:29 a 10:23:53 |
| S | Posición a subsist. | indeterminado | 392 | 0 | — |
| T | Subsitema stat.conf. | indeterminado | 392 | 0 | — |
| U | Centro | texto | 0 | 2 | 4–4 caracteres |
| V | Lote | indeterminado | 392 | 0 | — |
| W | Fecha creación | fecha | 0 | 3 | 2026-11-20 a 2026-12-02 |
| X | CpoRell. | indeterminado | 392 | 0 | — |
| Y | Tipo almacén destino | texto | 0 | 4 | 3–3 caracteres |
| Z | Ubicación de destino | texto | 0 | 156 | 5–10 caracteres |
| AA | Ctd. teór. hacia | número | 0 | 50 | 1 a 1620 |
| AB | CpoRell. | indeterminado | 392 | 0 | — |
| AC | Stat.confirm.procedencia/destino | indeterminado | 392 | 0 | — |
| AD | CpoRell. | indeterminado | 392 | 0 | — |
| AE | Tipo-alm retorno | indeterminado | 392 | 0 | — |
| AF | Ubicación de retorno | indeterminado | 392 | 0 | — |
| AG | Ctd. teórica retorno | número | 0 | 1 | 0 a 0 |

## PACKING NUEVO

Una fila por transporte con destinatario, avance, cajas, repuestos, piezas y agencia.

Clave candidata: A · Transporte. Columnas completas con valores únicos en el corte: A.

| Col. | Encabezado original | Tipo observado | Vacías | Distintos | Rango o longitud |
| --- | --- | --- | --- | --- | --- |
| A | Transporte | texto | 0 | 22 | 6–6 caracteres |
| B | Nombre us. asig. DT | texto | 13 | 4 | 21–37 caracteres |
| C | Fecha de creación DT | fecha | 0 | 1 | 2026-12-01 a 2026-12-01 |
| D | Dest. Mercancia | texto | 0 | 19 | 19–43 caracteres |
| E | Fecha cierre embalaje | indeterminado | 22 | 0 | — |
| F | % Picking | número | 0 | 1 | 0.0 a 0.0 |
| G | % Segregación | número | 0 | 1 | 0.0 a 0.0 |
| H | Status Embalaje | indeterminado | 22 | 0 | — |
| I | % Avance | número | 0 | 4 | 0.0 a 90.0 |
| J | Numero de cajas | número | 0 | 3 | 0 a 2 |
| K | Total repuestos | número | 0 | 12 | 1 a 34 |
| L | Número de piezas | número | 0 | 17 | 1 a 315 |
| M | Cantidad entregas | número | 0 | 1 | 1 a 1 |
| N | Usuario cierra embalaje | indeterminado | 22 | 0 | — |
| O | Nombre del transportista | texto | 0 | 1 | 15–15 caracteres |
| P | Agencia transporte | texto | 8 | 11 | 14–32 caracteres |
| Q | Status global Trans. | texto | 0 | 1 | 1–1 caracteres |

## PENDIENTES

Una fila por número de orden de transporte en el extracto de pendientes, con cola, clase, fecha de creación y centro.

Clave candidata: A · Número de orden. Columnas completas con valores únicos en el corte: A.

| Col. | Encabezado original | Tipo observado | Vacías | Distintos | Rango o longitud |
| --- | --- | --- | --- | --- | --- |
| A | Número de orden de transporte | texto | 0 | 340 | 7–7 caracteres |
| B | Cola | texto | 0 | 13 | 3–10 caracteres |
| C | Prioridad orden transporte | texto | 0 | 1 | 1–1 caracteres |
| D | Clase de transporte | texto | 0 | 2 | 1–1 caracteres |
| E | Fecha creación | fecha | 0 | 6 | 2026-11-20 a 2026-12-02 |
| F | Hora creación | hora | 0 | 146 | 08:14:54 a 20:15:07 |
| G | Tmp.planif.sist.WM | número | 0 | 18 | 0.0 a 44 |
| H | Un.tiempo | texto | 130 | 1 | 3–3 caracteres |
| I | Centro | texto | 0 | 2 | 4–4 caracteres |
| J | *(sin encabezado)* | indeterminado | 340 | 0 | — |

## RESUMEN EXPORTACION

Una fila con una factura y un documento de compras, proveedor y avance por líneas y cantidades. El título del archivo y el sentido comercial de la operación requieren validación.

Clave candidata: C · Nº de factura y D · Documento compras, cada uno por separado. Columnas completas con valores únicos en el corte: C, D. La correspondencia factura–documento es 1:1 en estas 76 filas. Su estabilidad entre períodos está pendiente.

| Col. | Encabezado original | Tipo observado | Vacías | Distintos | Rango o longitud |
| --- | --- | --- | --- | --- | --- |
| A | Referencia | indeterminado | 76 | 0 | — |
| B | Documento | texto | 0 | 2 | 13–16 caracteres |
| C | Nº de factura | texto | 0 | 76 | 4–20 caracteres |
| D | Documento compras | texto | 0 | 76 | 10–10 caracteres |
| E | ETA Honda | texto | 0 | 22 | 10–10 caracteres |
| F | Nro Bultos | texto | 1 | 26 | 1–4 caracteres |
| G | Nombre de proveedor | texto | 0 | 9 | 20–34 caracteres |
| H | Cant. Lineas | número | 0 | 55 | 1 a 922 |
| I | Lineas Ingresadas | número | 0 | 13 | 0 a 431 |
| J | Ctd.Ln. Pendientes | número | 0 | 49 | 0 a 922 |
| K | % Avance Ln. | texto | 0 | 8 | 6–8 caracteres |
| L | Estatus Ln. | texto | 0 | 3 | 9–10 caracteres |
| M | Fecha inicio | fecha | 61 | 7 | 2025-10-22 a 2026-12-02 |
| N | Fecha fin | fecha | 61 | 5 | 2025-10-22 a 2026-12-02 |
| O | Cant. Pedido | número | 0 | 66 | 1 a 104129 |
| P | Cant. Entregado | número | 0 | 14 | 0 a 41138 |
| Q | Cant. por entregar | número | 0 | 61 | 0 a 104129 |
| R | % Avance | texto | 0 | 8 | 6–8 caracteres |
| S | Tratado por | texto | 61 | 8 | 8–8 caracteres |

Los íconos y la repetición de encabezados se detallan en [Calidad de datos](05_calidad_de_datos.md).
