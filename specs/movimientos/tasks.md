# Tareas — MOVIMIENTOS

**Spec:** [`spec.md`](spec.md), versión 0.3, borrador con alcance aprobado el
7 de diciembre de 2026; el enfoque técnico está en
[`spec.md#7-enfoque-técnico`](spec.md#7-enfoque-técnico).
**Estado del corte:** M01, M02, M02b y M03a verificadas. M03b y M04 bloqueadas
por datos y reglas de Operaciones.

Los IDs se conservan desde el
[`movimientos_historial.md`](../archivo/movimientos_historial.md). La evidencia
detallada está en ese documento.

## Resumen

| ID | Resultado | Depende de | Hecho cuando | Estado / evidencia |
| --- | --- | --- | --- | --- |
| M01 | Inventariar los tres archivos | Tres Excel de `data/` | Reproducir 392/1866/1773 filas, 33/69 columnas, centros y hashes; A+B completas y únicas. | [x] Verificado en lectura local. |
| M02 | Leer y validar celdas | M01, `leer_hoja` | Los tres formatos devuelven sus filas y valores; encabezado o clave alterada falla con celda. | [x] Verificado. `test_movimientos` (3 pruebas). |
| M02b | Leer los íconos de estado | M02, diagnóstico de dibujos | Recuperar 1568/5598/5319 anclajes; columna K reproduce 389/2/1, 1859/3/4, 1764/3/6. | [x] Verificado en lectura local. |
| M03a | Archivar origen e historial | M02, M02b, P05–P07, confirmación de Daniel | Dos cargas del mismo archivo dejan un origen y dos eventos; bytes y celda/ícono se recuperan; otro archivo crea otro origen. | [x] Verificado en base temporal y piloto. `test_archivo_movimientos` (2 pruebas). |
| M03b | Identificar y consultar cortes | M03a, datos de extracción confirmados | Un corte muestra fecha, hora, zona, parámetros y fuente; una fecha de creación no se usa como extracción. | [ ] Bloqueada por D01. |
| M04 | Clasificar y conciliar | `lt22.py`, diagnóstico, reglas de Operaciones | Reproducir un caso de control aprobado por centro y usuario, sin usar la coincidencia 902→301 como prueba única. | [ ] Bloqueada por D02–D05. |

## Evidencia de M01–M03a

- **M01:** los tres archivos tienen parejas A+B completas y distintas: 392,
  1866 y 1773. La columna de centro es U en el primer formato y BE en los otros
  dos. Los SHA-256 están en `spec.md` §4.
- **M02:** `leer_movimientos` observó 392, 1866 y 1773 filas, con centros
  107/285, 790/1076 y 855/918. Conservó `G2 = "0008173473"` del primer archivo.
  Una copia con encabezado alterado falló en `Sheet1!A1`; una clave vacía o
  repetida falló en `A2`/`A3`.
- **M02b:** recuperó 1568, 5598 y 5319 íconos. La columna K reprodujo los
  conteos 389/2/1, 1859/3/4 y 1764/3/6. No se interpretan como filtros.
- **M03a:** en base temporal, dos cargas del mismo archivo produjeron un origen
  y dos eventos; otro archivo produjo un segundo origen. Los bytes recuperados
  conservaron la huella y la primera fila conservó `G2` y el ícono de `K2`. En
  el piloto se aplicó la migración `0005` y se archivaron los tres originales:
  392, 1866 y 1773 filas; cargas 1, 2 y 3. Los dos cierres y cinco reportes de
  productividad siguieron registrados.

## Tareas bloqueadas

### M03b — Identificar y consultar cortes

- [ ] Pendiente
- **Fuente:** `spec.md` R07 y D01; diagnóstico de calidad de datos.
- **Alcance:** asociar a cada archivo la fecha, hora, zona y parámetros de
  extracción confirmados; consultar las posiciones de un corte.
- **No incluye:** inferir la fecha desde el nombre `-2`/`-3`, los metadatos del
  XLSX o la fecha de modificación local.
- **Depende de:** M03a y D01.
- **Hecho cuando:** un corte identificado muestra su fuente y permite consultar
  una fila; una fecha de creación no se usa como hora de extracción.
- **Evidencia:** `ArchivoMovimientos` conserva bytes, hash, filas e íconos; no
  existe el dato de extracción.
- **Bloqueo:** D01. `docProps/core.xml` solo identifica a SAP WebAS y no trae
  fecha de exportación.

### M04 — Clasificar y conciliar

- [ ] Pendiente
- **Fuente:** `spec.md` R08 y D02–D05; `lt22.py`; diagnóstico de relaciones.
- **Alcance:** clasificar pares de almacenes, aplicar filtros vigentes y
  comparar con los indicadores acordados.
- **No incluye:** reutilizar el descarte de filas sin fecha de confirmación ni
  la clasificación del ETL anterior sin confirmación.
- **Depende de:** M02 y D02–D05.
- **Hecho cuando:** se reproduce por centro y usuario un caso de control
  aprobado por Operaciones, sin usar la coincidencia 902→301 como única prueba
  de equivalencia.
- **Evidencia:** M02 lee los tres archivos; no hay reglas aprobadas ni caso de
  control.
- **Bloqueo:** D02–D05.

## Reglas de cierre

- M03b y M04 no se implementan ni se marcan como hechas mientras sus decisiones
  sigan abiertas.
- La lectura y el archivo ya verificados no habilitan por sí solos una
  clasificación.
- La aprobación de Operaciones se registra con fecha y alcance.
