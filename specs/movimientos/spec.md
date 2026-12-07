# Especificación — MOVIMIENTOS

**ID:** MOVIMIENTOS
**Versión:** 0.1 (migrada desde `historial.md`)
**Estado:** borrador; alcance aprobado el 7 de diciembre de 2026
**Aprobación:** Daniel confirmó el módulo y los tres archivos. Faltan las
reglas de Operaciones para clasificar y conciliar.
**Última actualización:** 2026-12-07

## 1. Objetivo

Leer y archivar los tres reportes de MOVIMIENTOS recibidos, conservando cada
valor, su coordenada y la huella del archivo. Identificar el corte de cada
archivo cuando exista evidencia de extracción. La clasificación y la
conciliación de indicadores se incorporan solo con reglas aprobadas por
Operaciones.

## 2. Alcance y exclusiones

**Incluye:**

- Lectura de los dos formatos observados de `Sheet1` (33 y 69 columnas).
- Conservación de valores escalares, íconos anclados y huella SHA-256.
- Archivo de los bytes originales y registro de cada intento de carga.
- Inventario de filas, columnas y centros observados.

**Excluye:**

- Clasificar movimientos, aplicar filtros o producir indicadores.
- Traducir las categorías del ETL anterior a ZLP70.
- Usar la fecha de creación o modificación del archivo como hora de extracción.
- Vincular automáticamente los archivos a una fecha operativa sin confirmación.
- Una pantalla web de movimientos.

## 3. Actores y permisos

| Actor | Puede | No puede |
| --- | --- | --- |
| Daniel / Operaciones | Confirmar archivos, cortes y reglas | — |
| Administrador local | Ejecutar la lectura y archivar cargas | Sustituir la confirmación de Operaciones |

## 4. Fuentes y trazabilidad

| Fuente | Hoja y rango | Filas | Columnas | Centros | SHA-256 |
| --- | --- | ---: | ---: | --- | --- |
| `data/MOVIMIENTOS.XLSX` | `Sheet1!A1:AG393` | 392 | 33 | 3001: 107; 3005: 285 | `40e2ae04a432758cd1b8ecdc696a41703600fcc7ac953bc5616fb06db60d38c4` |
| `data/MOVIMIENTOS-2.XLSX` | `Sheet1!A1:BQ1867` | 1866 | 69 | 3001: 790; 3005: 1076 | `240e04fffde637de89bb30ee25fa8bce060bd19fb39f3701d436071cbdd173c8` |
| `data/MOVIMIENTOS-3.XLSX` | `Sheet1!A1:BQ1774` | 1773 | 69 | 3001: 855; 3005: 918 | `8cc6b41e79b015d3e78c5781b78a91808b73dc96366db1655194ab2734ccbb69` |

Otras fuentes:

- [`docs/fase_1/02_inventario_reportes_sap.md`](../../docs/fase_1/02_inventario_reportes_sap.md)
- [`docs/fase_1/03_relaciones_entre_reportes.md`](../../docs/fase_1/03_relaciones_entre_reportes.md)
- [`docs/fase_1/05_calidad_de_datos.md`](../../docs/fase_1/05_calidad_de_datos.md)
- `Proyecto_ETL_fuente/src/etl/jobs/lt22.py`

Detalle completo y evidencia: [`historial.md`](historial.md).

## 5. Reglas y estados

| ID | Regla | Fuente |
| --- | --- | --- |
| R01 | Aceptar los dos formatos observados de `Sheet1`: 33 columnas y 69 columnas. Validar los encabezados originales registrados en `movimientos_esquemas.json`. | M01, M02 |
| R02 | Devolver cada valor escalar como texto, con archivo, fila, columna y huella. Conservar espacios y ceros iniciales. | M02 |
| R03 | Las parejas A+B (orden y posición) deben estar completas y ser distintas dentro de cada archivo. No son una clave global entre archivos. | M01 |
| R04 | La columna de centro es U en el formato de 33 columnas y BE en el de 69. Es una observación del corte, no una asignación SAP aprobada. | M01 |
| R05 | Conservar la descripción y el nombre original de cada ícono anclado. No interpretarlo como filtro operativo ni como estado aprobado. | M02b |
| R06 | Archivar los bytes exactos por huella SHA-256: un solo origen por contenido. Registrar cada intento de carga, incluida una repetición, con hora de importación. | M03a; confirmación de Daniel del 7-dic-2026 |
| R07 | No inferir la fecha, hora, zona ni parámetros de extracción desde el nombre, los metadatos o la fecha de modificación del archivo. | M03b; diagnóstico |
| R08 | No aplicar el descarte de filas ni la clasificación del ETL anterior mientras Operaciones no confirme roles, estados, filtros y equivalencia con ZLP70. | M04; `lt22.py` |
| R09 | Un archivo diferente crea otro origen. Dos cargas del mismo contenido dejan un origen y dos eventos. | M03a |

## 6. Datos y validaciones

- **Formatos:** 33 o 69 columnas; el ancho se elige por la cantidad de
  encabezados observados y se valida contra el esquema.
- **Errores:** falta el dibujo de estados, ícono sin anclaje o descripción,
  ícono repetido en la misma celda, encabezado distinto, pareja A+B vacía o
  repetida. El error identifica archivo y celda.
- **Huella:** SHA-256 sobre los bytes originales.
- **Importación:** la hora del comando es la de importación, no la de
  extracción SAP.
- **Íconos:** se guardan por fila y columna con `descripcion` y `nombre`.

## 7. Criterios de aceptación

| ID | Criterio verificable | Fuente | Tareas |
| --- | --- | --- | --- |
| C01 | Los tres archivos devuelven 392, 1866 y 1773 filas, con 33 o 69 valores por fila y la huella correcta. | M02 | M02 |
| C02 | Las parejas A+B están completas y son distintas dentro de cada archivo. | M01 | M01 |
| C03 | Se recuperan 1568, 5598 y 5319 íconos; la columna K reproduce 389/2/1, 1859/3/4 y 1764/3/6. | M02b | M02b |
| C04 | Dos cargas del mismo archivo dejan un origen y dos eventos; los bytes recuperados conservan la huella y una fila conserva su celda e ícono. | M03a | M03a |
| C05 | Un corte identificado muestra fecha, hora, zona, parámetros y fuente; no se usa una fecha de creación como extracción. | M03b | M03b (bloqueada) |
| C06 | La clasificación y la conciliación reproducen un caso de control aprobado por Operaciones. | M04 | M04 (bloqueada) |

## 8. Dudas abiertas

| ID | Pregunta | Falta | Bloquea |
| --- | --- | --- | --- |
| D01 | ¿Cuál es la fecha, hora, zona y período de extracción de cada archivo? | Registro o pantalla de exportación SAP | M03b |
| D02 | ¿Qué roles corresponden a las columnas repetidas de Usuario y Fecha/Hora de confirmación? | Nombre técnico o ejemplo trazado | M04 |
| D03 | ¿Qué estados y anulaciones se incluyen en cada indicador? ¿Sigue vigente el descarte de fecha de confirmación vacía del ETL anterior? | Confirmación de Operaciones | M04 |
| D04 | ¿Cómo se traducen `ABASTECIMIENTO`, `PICKING` y `PICKING KITS` del ETL anterior a las actividades de ZLP70? | Regla de Operaciones | M04 |
| D05 | ¿La pareja orden+posición identifica una operación entre archivos o debe incluir centro, almacén u otro atributo? | Confirmación de Operaciones | M04 |

## 9. Historial de cambios

| Fecha | Versión | Cambio | Autor |
| --- | --- | --- | --- |
| 2026-12-07 | 0.1 | Migración desde `specs/movimientos.md` a la estructura SDD. Se conserva el original en `historial.md`. | Daniel |
