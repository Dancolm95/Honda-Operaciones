# Especificación — MOVIMIENTOS

**ID:** MOVIMIENTOS
**Versión:** 0.3 (migrada desde el historial archivado; plan técnico fusionado en §7)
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

Detalle completo y evidencia: [`movimientos_historial.md`](../archivo/movimientos_historial.md).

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

## 7. Enfoque técnico

Leer los tres XLSX recibidos, conservar sus celdas e íconos, archivar los bytes
por huella y registrar cada intento de carga. No clasifica movimientos, no
aplica filtros y no produce indicadores. La clasificación se planificará cuando
Operaciones confirme las reglas.

### 7.1 Módulos y responsabilidades

| Módulo | Responsabilidad | No hace |
| --- | --- | --- |
| `src/honda_operacion/movimientos.py` | Leer los dos formatos, validar encabezados, conservar celdas e íconos y devolver la huella. | Clasificar, filtrar ni conciliar. |
| `src/honda_operacion/movimientos_esquemas.json` | Encabezados originales de los formatos de 33 y 69 columnas. | Interpretar roles SAP. |
| `models.ArchivoMovimientos` | Guardar bytes, huella, columnas y filas. | Guardar reglas de negocio. |
| `models.CargaMovimientos` | Registrar cada intento de carga y si es repetición. | Deducir la hora de extracción. |
| `management/commands/guardar_movimientos.py` | Archivar un archivo real y registrar el intento. | Vincular el archivo a una fecha operativa. |
| `test_movimientos.py`, `test_archivo_movimientos.py` | Verificar lectura, errores, archivo e idempotencia. | — |

### 7.2 Modelo de datos y migraciones

| Modelo | Campos principales | Restricciones |
| --- | --- | --- |
| `ArchivoMovimientos` | `nombre`, `sha256`, `columnas`, `contenido`, `filas`, `registrado_en` | `sha256` único; un origen por contenido. |
| `CargaMovimientos` | `archivo`, `nombre_recibido`, `registrada_en`, `repetida` | Cada intento aceptado es un evento; no elimina eventos anteriores. |

La migración `0005` agrega ambas tablas. No se enlazan por una fecha inferida a
los cierres de productividad.

### 7.3 Entradas, salidas y errores

| Entrada | Validación | Salida | Error |
| --- | --- | --- | --- |
| `MOVIMIENTOS*.XLSX` | `Sheet1`, encabezados del esquema, dibujo de estados, parejas A+B completas y únicas | Filas con valores de texto, archivo, fila y huella; íconos por celda | Identifica archivo y celda; no archiva |
| Comando `guardar_movimientos` | Archivo legible y huella calculable | Origen y evento de carga | Falla sin agregar eventos |
| Repetición | Misma huella | Un origen y un evento nuevo con `repetida=True` | — |

### 7.4 Reutilización del ETL anterior

| Regla | Script anterior | Diferencia | Aprobación |
| --- | --- | --- | --- |
| Lectura de movimientos | `src/etl/jobs/lt22.py` recibe un CSV de 33 columnas | La aplicación lee XLSX de 33 y 69 columnas; el paquete anterior no trae lector de Excel ni un manifiesto que pruebe que estos archivos corresponden a ese CSV. | Diferencia documentada; no se puede contrastar con el mismo caso. |
| Renombrado y descarte de campos | `lt22.py` renombra, descarta columnas y elimina filas sin fecha de confirmación | La aplicación conserva todas las columnas y filas originales. | Diferencia aprobada para preservar el origen; filtros pendientes (D03). |
| Clasificación de almacenes | `lt22.py` clasifica pares de tipos de almacén en `tipo_movimiento` | La aplicación no clasifica hasta que Operaciones confirme la equivalencia con ZLP70. | Bloqueada (D04). |
| Persistencia | `lt22.py` escribe `tbl_lt22` | La aplicación archiva bytes y JSON; la tabla de indicadores no existe todavía. | Decisión de secuencia. |

La lectura de XLSX reutiliza `leer_hoja` de
`src/honda_operacion/productividad.py`. El código anterior está en
`docs/fase_1/proyecto_anterior/Proyecto_ETL_fuente/src/etl/jobs/lt22.py`.

### 7.5 Seguridad y permisos

- El comando es local y no crea una superficie web.
- Los bytes originales se guardan en SQLite, que está fuera de Git.
- No se copian credenciales ni datos del ETL anterior.
- La hora registrada es la de importación; no se presenta como extracción SAP.

### 7.6 Estrategia de pruebas

| Nivel | Comando | Cobertura |
| --- | --- | --- |
| Lectura | `.venv/bin/python src/manage.py test honda_operacion.test_movimientos` | 3 pruebas: tres formatos, encabezado alterado, clave vacía o repetida. |
| Archivo | `.venv/bin/python src/manage.py test honda_operacion.test_archivo_movimientos` | 2 pruebas: idempotencia por huella y conservación de bytes/celdas. |
| Lectura manual | `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX` | Conteos, centros e íconos sin escribir en la base. |
| Archivo real | `.venv/bin/python src/manage.py guardar_movimientos data/MOVIMIENTOS.XLSX` | Agrega un evento al historial; no repetir en el piloto sin decisión. |

### 7.7 Riesgos y decisiones abiertas

| Riesgo o decisión | Impacto | Estado |
| --- | --- | --- |
| Fecha y hora de extracción | No se puede identificar el corte | D01 bloquea M03b |
| Roles de columnas repetidas | Clasificación incorrecta | D02 bloquea M04 |
| Estados y anulaciones incluidos | Indicador incorrecto | D03 bloquea M04 |
| Equivalencia de categorías con ZLP70 | Conciliación inválida | D04 bloquea M04 |
| Clave orden+posición entre archivos | Duplicados o uniones incorrectas | D05 bloquea M04 |

### 7.8 Trazabilidad

| Criterio | Componente | Prueba o evidencia |
| --- | --- | --- |
| C01, C02 | `movimientos.py` | `test_movimientos`; conteos 392/1866/1773 |
| C03 | `leer_iconos` | `test_movimientos`; 1568/5598/5319 |
| C04 | `guardar_movimientos`, modelos | `test_archivo_movimientos`; dos cargas, un origen y dos eventos |
| C05 | `ArchivoMovimientos` | Pendiente de D01; no hay prueba de extracción |
| C06 | Clasificación futura | Pendiente de D02–D05 |

## 8. Criterios de aceptación

| ID | Criterio verificable | Fuente | Tareas |
| --- | --- | --- | --- |
| C01 | Los tres archivos devuelven 392, 1866 y 1773 filas, con 33 o 69 valores por fila y la huella correcta. | M02 | M02 |
| C02 | Las parejas A+B están completas y son distintas dentro de cada archivo. | M01 | M01 |
| C03 | Se recuperan 1568, 5598 y 5319 íconos; la columna K reproduce 389/2/1, 1859/3/4 y 1764/3/6. | M02b | M02b |
| C04 | Dos cargas del mismo archivo dejan un origen y dos eventos; los bytes recuperados conservan la huella y una fila conserva su celda e ícono. | M03a | M03a |
| C05 | Un corte identificado muestra fecha, hora, zona, parámetros y fuente; no se usa una fecha de creación como extracción. | M03b | M03b (bloqueada) |
| C06 | La clasificación y la conciliación reproducen un caso de control aprobado por Operaciones. | M04 | M04 (bloqueada) |

## 9. Dudas abiertas

| ID | Pregunta | Falta | Bloquea |
| --- | --- | --- | --- |
| D01 | ¿Cuál es la fecha, hora, zona y período de extracción de cada archivo? | Registro o pantalla de exportación SAP | M03b |
| D02 | ¿Qué roles corresponden a las columnas repetidas de Usuario y Fecha/Hora de confirmación? | Nombre técnico o ejemplo trazado | M04 |
| D03 | ¿Qué estados y anulaciones se incluyen en cada indicador? ¿Sigue vigente el descarte de fecha de confirmación vacía del ETL anterior? | Confirmación de Operaciones | M04 |
| D04 | ¿Cómo se traducen `ABASTECIMIENTO`, `PICKING` y `PICKING KITS` del ETL anterior a las actividades de ZLP70? | Regla de Operaciones | M04 |
| D05 | ¿La pareja orden+posición identifica una operación entre archivos o debe incluir centro, almacén u otro atributo? | Confirmación de Operaciones | M04 |

## 10. Historial de cambios

| Fecha | Versión | Cambio | Autor |
| --- | --- | --- | --- |
| 2026-12-07 | 0.1 | Migración desde `specs/movimientos.md` a la estructura SDD. Se conserva el original en `historial.md`. | Daniel |
| 2026-12-07 | 0.3 | Fusión del plan técnico en la spec; simplificación del proceso. Sin cambio de reglas. | Daniel |
