# Tareas — MOVIMIENTOS

**Spec:** [`spec.md`](spec.md), versión 0.4, aprobada el 10 de diciembre de
2026 para M05/M06; el enfoque técnico está en
[`spec.md#7-enfoque-técnico`](spec.md#7-enfoque-técnico).
**Estado del corte:** M01, M02, M02b y M03a verificadas. M05 pendiente de
INGESTA. M06 verificada y mergeada. M03b y M04 bloqueadas por datos y reglas
de Operaciones.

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
| M05 | LT22 como control de movimientos | I02, spec v0.4 | Comparar conteos por centro LT22 vs MOVIMIENTOS del 03-12; mostrar diferencias; no clasificar ni producir indicador. | [ ] Pendiente. |
| M06 | Consulta web de movimientos | M03a, spec v0.4 | Lista archivos archivados, conteos por centro, búsqueda y detalle; 200/403; el inicio muestra el enlace; no clasifica ni produce indicador. | [x] Verificada y mergeada el 10-dic-2026. Revisión APROBADO; commit `d49faba`. |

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

## Tareas abiertas

### M05 — LT22 como control de movimientos

- [ ] Pendiente
- **Fuente:** `spec.md` R10, C07 y D06; INGESTA I02.
- **Alcance:** leer la hoja `LT22` vigente del corte, comparar conteos por
  centro con el archivo `MOVIMIENTOS` y mostrar las diferencias. No clasifica
  ni produce indicadores.
- **No incluye:** usar `LT22` como detalle, interpretar sus columnas ni
  reemplazar los íconos del SAP.
- **Depende de:** I02 de INGESTA y la aprobación de la spec v0.4.
- **Hecho cuando:** el 03-12 compara las 1.773 filas de datos de `LT22` contra
  `MOVIMIENTOS-3` por centro; las diferencias son visibles; no hay
  clasificación ni indicador.
- **Evidencia:** pendiente.
- **Bloqueo:** ninguno técnico; D06 limita la interpretación a control.

### M06 — Consulta web de movimientos

- [x] Implementada el 10-dic-2026; revisada por OpenCode y mergeada a `main`
  el 10-dic-2026 (commit `d49faba`).
- **Fuente:** `spec.md` R11 y C08; M03a; permiso `ver_movimientos`.
- **Alcance:** pantalla de solo lectura en `/movimientos/` que lista los
  archivos archivados, sus conteos por centro, búsqueda por orden o posición y
  detalle de filas e íconos. Declara el permiso `ver_movimientos` en
  `ArchivoMovimientos`, lo otorga al grupo y lo incluye en `crear_operador` y
  en «Mi acceso» con su enlace. No clasifica ni produce indicadores.
- **No incluye:** clasificación, filtros de estado, extracción o edición.
- **Depende de:** M03a y la aprobación de la spec v0.4.
- **Hecho cuando:** responde 200 con permiso y 403 sin permiso; el inicio
  muestra el enlace; lista los tres archivos con sus conteos por centro;
  permite buscar y abrir una fila; no hay indicador.
- **Evidencia (10-dic-2026):**
  - `manage.py test honda_operacion.test_consulta_movimientos` pasó 8 pruebas
    en SQLite temporal. Se archivaron los tres XLSX mediante
    `guardar_movimientos`. El catálogo mostró 392, 1866 y 1773 filas, con
    107/285, 790/1076 y 855/918 para los centros 3001/3005. La carga repetida
    conservó una entrada en el catálogo para ese archivo y dos eventos.
  - Se verificaron el enlace en «Mi acceso», HTTP 200/403 en las tres rutas,
    HTTP 405 con `POST` autorizado, la búsqueda parcial por orden o posición
    y la paginación. El detalle conservó los valores originales, incluido
    `G2 = "0008173473"`, la huella y las coordenadas, descripciones y nombres
    de los íconos. Las consultas de la pantalla ejecutaron solo `SELECT`.
  - La migración `0008_permiso_movimientos` otorgó `ver_movimientos` al grupo
    existente y lo retiró al revertirla. `crear_operador` otorgó el permiso al
    crear el grupo en una instalación nueva.
  - `manage.py test honda_operacion` pasó 91 pruebas. `manage.py check` con
    configuración local y de ensayo pasó sin incidencias. `makemigrations
    --check --dry-run` en memoria confirmó que no hay cambios pendientes.
    La lectura CLI de los tres XLSX reprodujo los conteos del catálogo y
    recuperó 1568, 5598 y 5319 íconos.
  - Reutilización según `spec.md` §7.4. `lt22.py` del ETL anterior transforma
    un CSV en `limpiar_transformar_datos` y escribe `tbl_lt22` en
    `insertar_datos`. La consulta usa el JSON archivado por M03a. El paquete
    anterior no trae una consulta web ni un CSV trazable a los mismos XLSX.
  - Verificación con base temporal y archivos locales. Integración con el
    piloto pendiente de verificación.
- **Revisión:** APROBADO. 8 pruebas de M06, 91 de la suite, piloto verificado
  en solo lectura con 3 archivos y 3 cargas; sin escrituras. `0008` sigue
  pendiente en el piloto; la tarjeta requiere aplicarla.
- **Bloqueo:** D01 no impide listar archivos; la fecha de extracción sigue sin
  identificarse.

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
