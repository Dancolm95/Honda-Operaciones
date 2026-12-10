# Tareas — INGESTA

**Spec:** [`spec.md`](spec.md), versión 0.1, aprobada el 10 de diciembre de
2026; el enfoque técnico está en [`spec.md#7-enfoque-técnico`](spec.md#7-enfoque-técnico).
**Estado:** I01 verificada y mergeada; I02, I03a, I03b e I04 pendientes.
La spec está aprobada.
La carga es manual por corte; no hay vigilancia de carpetas.

## Resumen

| ID | Resultado | Depende de | Hecho cuando | Estado / evidencia |
| --- | --- | --- | --- | --- |
| I01 | Archivar el libro del corte | — | 02-12 y 03-12 archivados por SHA-256; dos cargas del mismo archivo dejan un origen y dos eventos; bytes y hash recuperables. | [x] Verificada y mergeada el 10-dic-2026. Revisión APROBADO; commit `e9e334b`. |
| I02 | Registrar hojas y contratos | I01 | El 03-12 registra 10 hojas con fila de encabezado, rango, huella y estado; hoja desconocida o encabezado distinto se reporta sin bloquear las demás. | [ ] Pendiente. |
| I03a | Carga y vista previa del libro | I02 | Subir el libro del 03-12 desde la web, ver las 10 hojas detectadas con estado y corregir errores de archivo o encabezado sin guardar. | [ ] Pendiente. |
| I03b | Consulta del libro | I03a | Elegir corte y hoja, filtrar, buscar y abrir filas en crudo; 403 sin permiso; `LRF1`, `ZLP_99`, `ZLP_75`, `ZLP_55` y tableros como `por_confirmar`; sin totales. | [ ] Pendiente. |
| I04 | Versionado y correcciones por hoja | I02 | Repetir el mismo archivo no duplica; una hoja cambiada crea versión nueva y la anterior sigue consultable. | [ ] Pendiente. |

## Tareas abiertas

### I01 — Archivar el libro del corte

- [x] Implementada el 10-dic-2026; revisada por OpenCode y mergeada a `main`
  el 10-dic-2026 (commit `e9e334b`).
- **Fuente:** `spec.md` R01, R02 y R09; M03a; confirmación de Daniel del
  10-dic-2026.
- **Alcance:** modelos `ArchivoOrigen` y `CargaOrigen`; comando
  `archivar_libro` que recibe la fecha del corte explícita, valida el XLSX y su
  tamaño, guarda los bytes, calcula SHA-256 y registra el intento. Declara los
  permisos `archivar_libro` y `ver_ingesta`. No lee hojas ni calcula
  indicadores.
- **No incluye:** registrar hojas, validar contratos, consulta del libro ni
  consumo por módulos.
- **Depende de:** —
- **Hecho cuando:** los libros del 02-12 y 03-12 se archivan; dos cargas del
  mismo archivo dejan un origen y dos eventos; un archivo distinto crea otro
  origen; bytes y hash se recuperan.
- **Evidencia (10-dic-2026):**
  - Rama `task/ingesta-I01`, creada desde `main` con
    `git status --porcelain` vacío. Solo se implementa I01.
  - Modelos `ArchivoOrigen` (SHA-256 único, bytes y recepción) y `CargaOrigen`
    (corte explícito, nombre recibido, hora e indicador de repetición), con
    transacción conjunta. Migración `0006_archivoorigen_cargaorigen` posterior
    a `0005`; declara ambos permisos y los otorga al grupo administrador
    existente. `crear_operador` también los otorga en instalaciones nuevas.
  - Servicio `ingesta.archivar_libro` y comando `archivar_libro ARCHIVO
    --fecha AAAA-MM-DD`: validan extensión, límite de 20 MiB, límite de
    100 MiB descomprimido, integridad ZIP y metadatos XLSX. No interpretan
    celdas, registran hojas, validan contratos ni calculan indicadores.
  - Reutilización revisada: `usuarios.py::main` y `lt22.py::main` del ETL
    anterior cargan CSV, transforman e insertan datos; no tienen archivo por
    contenido ni historial de intentos. Se aplica la diferencia aprobada en
    `spec.md` §7.4 y el patrón de M03a
    (`guardar_movimientos.Command.handle`: `get_or_create` por SHA-256 y un
    evento por carga). Ambos conservan un origen ante una repetición y crean
    otro ante contenido distinto, verificado con archivos reales en sus
    respectivas pruebas de regresión.
  - Integración real en `productividad_piloto.sqlite3`, justificada por el
    «Hecho cuando» de I01: respaldo SQLite previo en
    `database/respaldo_pre_ingesta_I01.sqlite3` (fuera de Git);
    `.venv/bin/python src/manage.py migrate --noinput` aplicó `0006` con éxito.
    Se ejecutaron, en orden:

    ```bash
    .venv/bin/python src/manage.py archivar_libro 'data/Seguimiento 02-12-2026.xlsx' --fecha 2026-12-02
    .venv/bin/python src/manage.py archivar_libro 'data/Seguimiento 02-12-2026.xlsx' --fecha 2026-12-02
    .venv/bin/python src/manage.py archivar_libro 'data/Seguimiento 03-12-2026.xlsx' --fecha 2026-12-03
    ```

    Resultado: archivo 1/cargas 1 y 2 (`repetida=False, True`), corte
    `2026-12-02`; archivo 2/carga 3 (`False`), corte `2026-12-03`.
    Una consulta con `manage.py shell` confirmó 2 orígenes y 3 eventos,
    bytes recuperados idénticos a ambos archivos y SHA-256 recalculados:
    902.398 bytes / `892b042d4051592391593705b48b3791f8b5224879152c7b2ec79ebfccd73bfd`
    y 787.905 bytes / `aeb255044e7b50507804ca96c500bd62c05ad39bd76fd1b163a9a617208d91e8`.
    También confirmó `user.has_perm` para ambos permisos y comparó las cinco
    tablas previas de productividad/movimientos contra el respaldo: idénticas.
  - `.venv/bin/python src/manage.py test honda_operacion.test_ingesta`:
    **12 pruebas OK**, con ambos libros reales, repetición, cambio de nombre
    y corte, fecha ausente/inválida, XLSX ilegible o dañado, ambos límites de
    tamaño, rollback, unicidad de hash, permisos independientes y migración
    sobre un grupo existente conservando sus permisos previos.
  - `.venv/bin/python src/manage.py test honda_operacion`:
    **47 pruebas OK**, incluidas las 35 previas.
  - `.venv/bin/python src/manage.py makemigrations --check --dry-run`:
    sin cambios pendientes. `manage.py check` y
    `manage.py check --settings=honda_operacion.settings_ensayo`:
    sin incidencias (ambos con `.venv/bin/python src/manage.py`).
  - `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`:
    OK; 392/1.866/1.773 filas y 33/69/69 columnas, respectivamente.
  - No verificado en esta tarea: hojas, contratos, interfaz web y versionado
    por hoja (I02–I04). La spec y `memory.md` no se modifican.
- **Revisión:** APROBADO. Diff contra `main`, 12 pruebas de I01, 47 de la
  suite, migración `0006` aplicada, respaldo y cinco tablas previas idénticas.
- **Bloqueo:** ninguno.

### I02 — Registrar hojas y contratos

- [ ] Pendiente
- **Fuente:** `spec.md` R03–R05 y R11; catálogo del 10-dic-2026.
- **Alcance:** `HojaOrigen`, `ContratoHoja` y `HojaVigente`; semilla de los 10
  contratos con fila de encabezado, encabezados requeridos, módulo y estado;
  huella por hoja; servicio `registrar_hojas` invocado por `archivar_libro`;
  hoja desconocida marcada; error con hoja y celda.
- **Decisiones adoptadas el 10-dic-2026:**
  - Hoja desconocida: se registra con estado `por_confirmar` y se reporta; no
    se consume.
  - Hoja conocida con encabezado distinto: no se guarda esa hoja; se reporta
    con hoja y celda; las demás siguen.
  - Hoja faltante: se reporta; no bloquea las demás.
  - Contratos: encabezados requeridos mínimos observados en el 03-12; se
    permiten columnas extra. Fila 1, salvo `ZLP_75` y `ZLP_55`, que usan la
    fila 2.
  - Base de prueba temporal. El piloto solo se escribe con respaldo y
    autorización previa.
  - Una hoja vigente por corte y nombre; el versionado de correcciones queda
    para I04.
- **No incluye:** consulta del libro, versionado de correcciones ni consumo por
  módulos.
- **Depende de:** I01.
- **Hecho cuando:** el 03-12 registra 10 hojas con sus conteos y estados;
  `LRF1`, `ZLP_99`, `ZLP_75`, `ZLP_55` y los tableros quedan `por_confirmar`;
  una hoja desconocida o un encabezado distinto se reporta sin bloquear las
  demás.
- **Evidencia:** pendiente.
- **Bloqueo:** ninguno.

### I03a — Carga y vista previa del libro

- [ ] Pendiente
- **Fuente:** `spec.md` R02, R04 y R07; permiso `archivar_libro` y `ver_ingesta`.
- **Alcance:** formulario web para elegir la fecha del corte y subir el libro;
  validación de tamaño y XLSX; archivo del libro y registro de hojas; vista
  previa de las 10 hojas con estado y errores. Reutiliza el servicio de I01/I02.
- **No incluye:** navegación de filas, filtros, versionado ni módulos.
- **Depende de:** I02.
- **Hecho cuando:** se sube el 03-12 desde la web y se ven las 10 hojas con su
  estado; un archivo inválido o un encabezado distinto muestra el error y no
  guarda.
- **Evidencia:** pendiente.
- **Bloqueo:** ninguno.

### I03b — Consulta del libro

- [ ] Pendiente
- **Fuente:** `spec.md` R07, R11 y C06; permiso `ver_ingesta`.
- **Alcance:** pantalla de solo lectura para elegir corte y hoja, filtrar,
  buscar, paginar y abrir filas en crudo; muestra encabezados, conteos, huella
  y estado; marca `por_confirmar`; no muestra totales.
- **No incluye:** indicadores, clasificación ni edición.
- **Depende de:** I03a.
- **Hecho cuando:** responde 200 con permiso y 403 sin permiso; muestra las 10
  hojas del 03-12; permite filtrar por corte y hoja y buscar; `LRF1`, `ZLP_99`,
  `ZLP_75`, `ZLP_55` y los tableros aparecen como `por_confirmar`; no hay
  totales.
- **Evidencia:** pendiente.
- **Bloqueo:** ninguno técnico; D06 decide quién recibe el permiso.

### I04 — Versionado y correcciones por hoja

- [ ] Pendiente
- **Fuente:** `spec.md` R05 y R10; decisión del 10-dic-2026.
- **Alcance:** reconocer la repetición por hash; para un libro nuevo del mismo
  corte, comparar huellas de hoja y crear una versión nueva solo de las
  cambiadas; conservar la anterior; mostrar qué cambió.
- **No incluye:** activar versiones de módulos ni modificar el libro.
- **Depende de:** I02.
- **Hecho cuando:** repetir el mismo archivo no duplica hojas; una copia con
  una hoja cambiada crea una versión nueva y la anterior sigue consultable; el
  cambio se identifica.
- **Evidencia:** pendiente.
- **Bloqueo:** ninguno.

## Reglas de cierre

- I01–I04 no se implementan antes de aprobar la spec.
- La aprobación de Operaciones sobre `ZLP_75`/`ZLP_55` y los tableros se
  registra por separado; no habilita su publicación.
- La suite completa debe seguir pasando en cada tarea.
