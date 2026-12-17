# Tareas — INGESTA

**Spec:** [`spec.md`](spec.md), versión 0.4 aprobada el 14 de diciembre de
2026; el enfoque técnico está en
[`spec.md#7-enfoque-técnico`](spec.md#7-enfoque-técnico).
**Estado:** I01, I02 e I03a verificadas y mergeadas; I03a.1 hecha. I03b
verificada y mergeada. I03b.1, I03b.2 e I03b.3 están implementadas, mergeadas
en `main` (`c7baba1`, `20367dc`, `d247ecb`) y **revisadas formalmente el
17-dic-2026 con veredicto APROBADO**. I04 integrada en `main` (`cc5b073`,
`6825460`) y cerrada el 17-dic-2026 con veredicto **APROBADO**. La carga es
manual por corte.

**Impacto de la v0.3:** cambia R07 y R08 y agrega R12, R13, C10, C11, D08 y
D09. Solo afecta la presentación de la consulta del libro; no cambia modelos,
migraciones, carga, datos, huellas ni los módulos PRODUCTIVIDAD y MOVIMIENTOS.
No decide D-A: la fuente, la frecuencia y la captura siguen abiertas para la
ingesta de crudos y el avance por hora.

**Impacto de la v0.4:** cambia R07, R08 y R12, y ajusta C09 y C10.
La consulta muestra una sola representación por celda, en texto y sin flecha ni
desplegable de «Valor original»; el valor original queda en el XLSX archivado y
la búsqueda encuentra la fila por el valor original o el formateado. `LT22`
conserva la representación aprobada en C09. El cambio se registra en I03b.3,
habilitada el 14-dic-2026, y se implementa después del merge de I03b.2. Tampoco
decide D-A.

## Resumen

| ID | Resultado | Depende de | Hecho cuando | Estado / evidencia |
| --- | --- | --- | --- | --- |
| I01 | Archivar el libro del corte | — | 02-12 y 03-12 archivados por SHA-256; dos cargas del mismo archivo dejan un origen y dos eventos; bytes y hash recuperables. | [x] Verificada y mergeada el 10-dic-2026. Revisión APROBADO; commit `e9e334b`. |
| I02 | Registrar hojas y contratos | I01 | El 03-12 registra 10 hojas con fila de encabezado, rango, huella y estado; hoja desconocida o encabezado distinto se reporta sin bloquear las demás. | [x] Verificada y mergeada el 10-dic-2026. Revisión APROBADO; commit `8eb6ca8`. |
| I03a | Carga y vista previa del libro | I02 | Subir el libro desde la web y ver las 10 hojas con estado, conteos e incidencias; un archivo inválido no guarda. | [x] Verificada y mergeada el 10-dic-2026. Revisión APROBADO; commit `7e86090`. |
| I03a.1 | Preparar el piloto | I03a | `0007` aplicada y 02-12/03-12 cargados por la web; 2 orígenes, 5 eventos, 20 hojas y 20 vigencias; datos previos intactos. | [x] Hecha el 10-dic-2026; evidencia abajo. |
| I03b | Consulta del libro | I03a, I03a.1 | Elegir corte y hoja, filtrar, buscar y abrir filas en crudo; 403 sin permiso; `LRF1`, `ZLP_99`, `ZLP_75`, `ZLP_55` y tableros como `por_confirmar`; sin totales. | [x] Verificada y mergeada el 10-dic-2026. Revisión APROBADO; commits `ff77873`, `77d4ad6`, `7606429`, `b63f618`. |
| I03b.1 | Formato legible por el estilo declarado | I03b | `ZLP_55!M3/N3` = `02/12/2026` y `K3/R3` = `100.00%`; `LRF1!E2` = `26/11/2026` y `F2` = `09:13:45`; `ZLP_75!G3` = `71.20` y `AA3` entero; un número sin formato de fecha no se convierte; valor original disponible; LT22 conserva C09. | [x] Implementada en `c7baba1` y en `main`; revisión formal APROBADO el 17-dic-2026. La v0.4 reemplaza «valor original disponible» por una sola representación, sin desplegable (I03b.3). |
| I03b.2 | Bloques y secciones de la hoja | I03b, I03b.1 en `main` (`c7baba1`) | `ZLP_55` y `ZLP_75` por bloques, sin títulos ni encabezados repetidos como datos; `Local` (4 bloques), `Hub` y `Recepcion` por bloques; búsqueda y paginación por bloque; sin encabezados inventados. | [x] Implementada el 14-dic-2026, mergeada en `main` (`20367dc`) y revisada formalmente el 17-dic-2026 (APROBADO); evidencia abajo. |
| I03b.3 | Una sola representación por celda | I03b.1, I03b.2 en `main` (`20367dc`) y spec v0.4 | La tabla muestra solo el texto formateado, sin flecha ni desplegable de «Valor original», en `ZLP_55`, `LRF1`, `ZLP_75`, `Local` y `LT22`; la búsqueda encuentra la fila por el valor original o el formateado; sin formato reconocido se ve en crudo; sin escrituras. | [x] Implementada el 14-dic-2026, mergeada en `main` (`d247ecb`) y revisada formalmente el 17-dic-2026 (APROBADO); evidencia abajo. |
| I04 | Versionado y correcciones por hoja | I02 | Repetir el mismo archivo no duplica; una hoja cambiada crea versión nueva y la anterior sigue consultable. | [x] Integrada en `main` y cerrada el 17-dic-2026. Revisión APROBADO tras la corrección `6825460`. |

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

- [x] Implementada el 10-dic-2026; revisada por OpenCode y mergeada a `main`
  el 10-dic-2026 (commit `8eb6ca8`).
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
- **Evidencia (10-dic-2026):**
  - Rama `task/ingesta-I02`, creada desde `main` (`a128a50`) con
    `git status --porcelain` vacío. I01 está verificada y mergeada.
  - Modelos `ContratoHoja`, `HojaOrigen` y `HojaVigente`, con migración
    `0007_hojas_y_contratos` y semilla congelada de diez contratos mínimos
    observados en el 03-12. Las restricciones de base aseguran un contrato
    por nombre, una hoja por archivo/nombre y una vigente por corte/nombre;
    este último nombre se deriva de la hoja al guardar.
  - `registrar_hojas(carga)` lee los bytes archivados, valida los encabezados
    por columna y devuelve hojas e incidencias. El comando `archivar_libro`
    lo invoca dentro de la misma transacción del archivo y del evento.
    Encabezado distinto o celda ilegible: no guarda esa hoja y sigue con las
    demás. Hoja faltante: reporta sin bloquear. Desconocida: conserva rango,
    conteos y huella como `por_confirmar`, sin inventar fila de encabezado
    (`NULL`) ni contrato. `periodo` queda `NULL`; el corte sigue siendo explícito.
  - Los contratos permiten columnas extra y cambios fuera de sus encabezados
    mínimos. Las columnas clave comprueban la presencia de sus encabezados;
    no incorporan reglas de negocio ni de unicidad de filas. Los tableros no
    reciben claves supuestas. `ZLP_75`/`ZLP_55` exigen la fila 2.
  - SHA-256 de hoja sobre JSON UTF-8: lista de objetos con `coordenada` y
    `valor`, ordenada por fila y columna numéricas, claves ordenadas,
    `ensure_ascii=False` y separadores `(',', ':')`. Incluye celdas vacías
    presentes; conserva espacios, ceros, seriales, errores y valores cacheados
    sin evaluar fórmulas. El orden de los nodos XML no altera la huella.
    Rango y ancho salen de coordenadas observadas; las filas se cuentan sin
    rellenar huecos ni descartar las que solo tienen celdas vacías.
  - Reutilización: se revisaron `usuarios.py::limpiar_transformar_datos` y
    `lt22.py::limpiar_transformar_datos` del ETL anterior; filtran o convierten
    datos y no ofrecen catálogo de hojas ni contratos XLSX. Se aplica la
    diferencia aprobada en `spec.md` §7.4: conservar el origen sin filtrar
    `SP`/`SPT`, convertir fechas ni clasificar. Se reutilizan
    `productividad.leer_hoja` y `movimientos.indice_columna/nombre_columna`.
    La prueba de valores crudos comprueba espacios, ceros, serial `45200`,
    `#REF!`, fórmula sin valor y ambos prefijos en el mismo caso sintético.
  - `.venv/bin/python src/manage.py test honda_operacion.test_ingesta`:
    **27 pruebas OK**, incluidas las 12 de I01. Las 15 nuevas cubren catálogo
    real, desconocida, faltante, encabezado distinto, fila 2, columnas extra,
    columna clave, XML/celda ilegibles, huella canónica, repetición, dos cortes,
    restricciones, lectura desde bytes archivados y rollback conjunto.
    La prueba de migración de I01 restaura ahora la última migración disponible.
  - `.venv/bin/python src/manage.py test honda_operacion`:
    **62 pruebas OK**, incluidas las 47 previas.
  - Verificación adicional con ambos libros reales en SQLite temporal:
    `PYTHONPATH=src .venv/bin/python /private/tmp/honda_ingesta_I02_verify.py`.
    El script configura una base bajo `TemporaryDirectory`, ejecuta `migrate`
    y llama a `archivar_libro` para 02-12, 03-12 y repetición de 03-12.
    Resultado: 2 archivos, 3 eventos, 20 hojas y 20 selecciones (10 por corte);
    2.872/2.834 filas respectivamente, bytes y hashes de archivo recuperados
    idénticos. La base temporal se retira al terminar. Catálogo del 03-12:

    | Hoja | Filas | Columnas | Rango | Encabezado | Estado |
    | --- | ---: | ---: | --- | ---: | --- |
    | Base | 49 | 9 | A1:I49 | 1 | habilitada |
    | ZLP_70 | 43 | 11 | A1:K43 | 1 | habilitada |
    | LT22 | 1.774 | 69 | A1:BQ1774 | 1 | habilitada |
    | ZLP_99 | 2 | 20 | A1:T2 | 1 | por_confirmar |
    | LRF1 | 336 | 10 | A1:J337 | 1 | por_confirmar |
    | ZLP_75 | 101 | 30 | A1:AD101 | 2 | por_confirmar |
    | ZLP_55 | 263 | 19 | A1:S263 | 2 | por_confirmar |
    | Local | 64 | 14 | A1:N69 | 1 | por_confirmar |
    | Hub | 38 | 20 | A1:T38 | 1 | por_confirmar |
    | Recepcion | 164 | 27 | A1:AA164 | 1 | por_confirmar |

  - `.venv/bin/python src/manage.py makemigrations --check --dry-run`:
    sin cambios. `.venv/bin/python src/manage.py check` y
    `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`:
    sin incidencias. `git diff --check`: OK.
  - `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`:
    OK; 392/1.866/1.773 filas y 33/69/69 columnas.
  - **Límite de evidencia:** base temporal; no demuestra integración real de
    I02 en el piloto. No se escribió el piloto: tamaño (8.753.152 bytes) y
    SHA-256 anterior/posterior idénticos
    (`574d5e6205e0e3dd11b2d00b153fe60519da704531814b65cf7a74c955139221`);
    consulta SQLite de solo lectura confirmó que `0007` no está aplicada.
    Aplicarla allí requiere respaldo y autorización previa.
  - No se implementa I03 ni se consumen hojas desde módulos. La selección
    vigente inicial se conserva ante otro archivo del mismo corte; la corrección
    se reporta y queda para I04. No se editan `spec.md` ni `memory.md`.
- **Revisión:** APROBADO. 27 pruebas de ingesta, 62 de la suite, catálogo
  03-12 de 10 hojas, piloto intacto y `0007` pendiente.
- **Bloqueo:** ninguno.

### I03a — Carga y vista previa del libro

- [x] Implementada el 10-dic-2026; revisada por OpenCode y mergeada a `main`
  el 10-dic-2026 (commit `7e86090`).
- **Fuente:** `spec.md` R02, R04 y R07; permisos `archivar_libro` y
  `ver_ingesta`.
- **Alcance:** formulario web para elegir la fecha del corte y subir el libro;
  validación de tamaño y XLSX; `archivar_libro` + `registrar_hojas` en una
  transacción; vista previa de las 10 hojas con estado, conteos e incidencias;
  enlace desde «Mi acceso».
- **No incluye:** navegación de filas, filtros, versionado, módulos ni la carga
  del piloto (I03a.1).
- **Depende de:** I02.
- **Hecho cuando:** con permiso, la web responde 200 y sin permiso 403; subir el
  03-12 muestra las 10 hojas con su estado; un archivo inválido o un encabezado
  distinto muestra el error y no guarda; una repetición se reporta. La prueba se
  hace en base temporal.
- **Evidencia (10-dic-2026):**
  - Rama `task/ingesta-I03a` creada desde `main` limpio (`0c358f2`). El formulario
    multipart de `/ingesta/cargar/` exige fecha explícita y permiso
    `archivar_libro`. «Mi acceso» muestra el enlace con ese permiso. El recibo
    de carga se abre tras la redirección. La vista previa de estados, conteos e
    incidencias exige además `ver_ingesta`.
  - La web reutiliza `archivar_libro` y `registrar_hojas` en una transacción.
    La extensión, el formato y los límites de 20/100 MiB se validan con el
    servicio existente. Una hoja ilegible o un encabezado inválido revierte
    el archivo, el evento, las hojas y las vigencias de esa carga web. Las
    hojas faltantes o desconocidas aparecen como incidencias según I02.
    El comando de I02 conserva su tratamiento de errores por hoja.
  - Reutilización revisada. Para un XLSX como el del 03-12,
    `conversion_csv.py::convertir_excel_a_csv` del ETL anterior leería la
    primera hoja y emitiría un CSV, según la inspección del código. El
    formulario aplica la diferencia aprobada en `spec.md` §7.4 y conserva el
    libro completo con sus bytes y catálogo. No hay una vista web equivalente
    en el ETL anterior.
  - `.venv/bin/python src/manage.py test honda_operacion.test_ingesta honda_operacion.test_acceso`:
    **41 pruebas OK**, con 9 pruebas web nuevas en SQLite temporal. El
    cliente HTTP subió el 03-12 y obtuvo 200 tras redirección, con diez hojas
    (3 habilitadas, 7 por confirmar), conteos y cero incidencias. La segunda
    carga dejó 1 origen, 2 eventos, 10 hojas y 10 vigencias. Se verificaron
    el enlace, los permisos separados, los 403, CSRF, la fecha explícita,
    archivos inválidos, ambos límites y el rollback con error de hoja y celda.
  - `.venv/bin/python src/manage.py test honda_operacion`: **71 pruebas OK**.
    `manage.py check` en configuración normal y de ensayo, y
    `manage.py makemigrations --check --dry-run`: sin incidencias ni cambios
    de migración. `git diff --check`: OK.
  - `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`:
    OK, con 392/1.866/1.773 filas y 33/69/69 columnas.
  - **Límite de evidencia:** pruebas en base temporal. Se verificó en solo
    lectura que el piloto conserva 2 orígenes, 3 eventos y `0007` pendiente.
    La huella SHA-256 antes y después fue
    `574d5e6205e0e3dd11b2d00b153fe60519da704531814b65cf7a74c955139221`.
- **Revisión:** APROBADO. 41 pruebas de ingesta/acceso, 71 de la suite, 9
  pruebas web, piloto intacto y `0007` pendiente.
- **Bloqueo:** ninguno.

#### I03a.1 — Preparar el piloto

- [x] Hecha el 10-dic-2026.
- **Fuente:** autorización de Daniel del 10-dic-2026; `spec.md` R02 y R07.
- **Alcance:** respaldo SQLite, `migrate honda_operacion 0007` y carga por la
  web de `Seguimiento 02-12-2026.xlsx` y `Seguimiento 03-12-2026.xlsx` con sus
  fechas. No usa el comando para la carga final.
- **No incluye:** módulos, hojas nuevas ni correcciones de I04.
- **Depende de:** I03a.
- **Hecho cuando:** el piloto tiene `0007`, 2 orígenes, 5 eventos, 20 hojas y
  20 vigencias; 2.872/2.834 filas; los datos previos siguen intactos; la vista
  previa web muestra las 10 hojas por corte.
- **Evidencia (10-dic-2026):**
  - Respaldo `database/respaldo_pre_0007.sqlite3`, 8.753.152 bytes, SHA-256
    `d1cc18b1d3e77f739613c1e8b8266bf5e7016f4541397d441e6fabe9b3c5805e`.
    `migrate honda_operacion 0007` aplicada.
  - Daniel cargó por la web los cortes 02-12 y 03-12; reportó la vista previa
    de las 10 hojas por corte sin errores.
  - Verificación SQLite: 2 orígenes, 5 eventos (4 y 5 de repetición), 20 hojas,
    20 vigencias (10 por corte), 10 contratos; 2.872 y 2.834 filas.
  - Datos previos intactos: 2 cierres, 5 reportes y 3 archivos de movimientos.
    Huella posterior del piloto:
    `0a456c64d3a251c860c712fc02c73f2d0c65453a80346ffcc60643da0f7c6a65`.
- **Bloqueo:** ninguno; respaldo conservado.

### I03b — Consulta del libro

- [x] Implementada el 10-dic-2026; revisada por OpenCode y mergeada a `main`
  el 10-dic-2026 (commits `ff77873`, `77d4ad6`, `7606429`, `b63f618`).
- **Fuente:** `spec.md` R07, R11 y C06; permiso `ver_ingesta`.
- **Alcance:** pantalla de solo lectura para elegir corte y hoja, filtrar,
  buscar, paginar y abrir filas en crudo; muestra encabezados, conteos, huella
  y estado; marca `por_confirmar`; no muestra totales. El inicio muestra el
  enlace con `ver_ingesta`; un usuario con solo ese permiso entra a la consulta.
- **No incluye:** indicadores, clasificación, edición ni escritura al piloto.
- **Depende de:** I03a, I03a.1.
- **Hecho cuando:** responde 200 con `ver_ingesta` y 403 sin permiso; el inicio
  muestra el enlace; se ven los cortes 02-12 y 03-12 con sus 10 hojas; permite
  filtrar por corte y hoja y buscar; `LRF1`, `ZLP_99`, `ZLP_75`, `ZLP_55` y los
  tableros aparecen como `por_confirmar`; no hay totales.
- **Evidencia (10-dic-2026):**
  - Rama `task/ingesta-I03b` creada desde `main` limpio (`1eef498`).
    `/ingesta/` se abre desde «Mi acceso» con el permiso `ver_ingesta`.
    El corte más reciente se selecciona al entrar. Al elegir hoja se abre
    la vigencia de ese corte, con archivo, huellas, estado, encabezados y
    conteos de filas y columnas.
  - La consulta lee el XLSX archivado mediante `productividad.leer_hoja`.
    La búsqueda localiza fragmentos de valores sin distinguir mayúsculas.
    La paginación conserva corte, hoja y búsqueda, con 50 filas por página.
    La tabla conserva las coordenadas y los valores originales.
  - Para `Seguimiento 03-12-2026.xlsx`, la inspección de
    `conversion_csv.py::convertir_excel_a_csv` en el ETL anterior indica que
    habría exportado la primera hoja a CSV. La prueba de I03b abre `ZLP_75`
    del mismo libro archivado, con su encabezado en la fila 2. Se aplica la
    lectura XLSX con coordenadas aprobada en `spec.md` §7.4. El ETL anterior
    carece de una vista web equivalente.
  - `.venv/bin/python src/manage.py test honda_operacion.test_ingesta.ConsultaWebLibroTests -v 2`
    pasó las **6 pruebas web** en SQLite en memoria. Se verificaron ambos
    cortes reales con 10 hojas cada uno (3 habilitadas y 7 por confirmar),
    los permisos independientes y el 403, los orígenes y las huellas, la
    vigencia por corte, los filtros, los valores crudos, la búsqueda, la
    paginación y la ejecución de solo consultas SQL de lectura.
  - `.venv/bin/python src/manage.py test honda_operacion.test_ingesta honda_operacion.test_acceso`
    pasó **47 pruebas**. `.venv/bin/python src/manage.py test honda_operacion`
    pasó **77 pruebas**. `manage.py check` en configuración normal y de ensayo,
    `manage.py makemigrations --check --dry-run` y `git diff --check`
    terminaron sin incidencias ni cambios de migración. Las comprobaciones
    de Django usaron SQLite temporal en memoria.
  - `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`
    confirmó 392/1.866/1.773 filas y 33/69/69 columnas.
  - **Límite de evidencia.** La integración en el piloto sigue sin verificar.
    El piloto solo se leyó para calcular su SHA-256. Su archivo muestra una
    modificación a las 14:54:51 (Lima), anterior a la primera ejecución de
    pruebas. La huella observada pasó de
    `0a456c64d3a251c860c712fc02c73f2d0c65453a80346ffcc60643da0f7c6a65` a
    `0f9509c00476b5981b30139aabfd528410ae7a230a65d0855c55deb8c45d74e5`.
    La segunda huella se mantuvo durante las comprobaciones.
  - Ajuste visual tras revisar la captura de LT22. Los encabezados se leen por
    palabras, con la letra de Excel debajo. La tabla se desplaza hacia los
    lados con el número de fila fijo y las huellas se abren bajo demanda.
    En Chrome a 1440 × 1100, con el archivo real del 03-12 registrado en
    SQLite en memoria, las 69 columnas se mostraron con 168 px de ancho
    cada una y el desplazamiento quedó dentro de la tabla. Se comprobó
    la apertura de las huellas y pasaron las 77 pruebas de
    `.venv/bin/python src/manage.py test honda_operacion`. La huella del
    piloto fue la misma antes y después del ajuste.
  - Tras revisar la captura de LRF1, la consulta muestra cada encabezado
    una sola vez y sin rótulos de letras de Excel. Excluye de la búsqueda y
    la paginación la fila de encabezado registrada para cada hoja. En Chrome,
    con el libro del 03-12 en SQLite en memoria, LRF1 y LT22 empezaron en
    la fila 2. ZLP_75 conservó la fila 1 y continuó en la 3, con la
    numeración original. Pasaron las **78 pruebas** de
    `.venv/bin/python src/manage.py test honda_operacion`.
  - Daniel aprobó el 10-dic-2026 mostrar LT22 del 02-12 y 03-12 con el
    encabezado del extracto MOVIMIENTOS de 69 columnas. La consulta usa el
    esquema validado de `movimientos_esquemas.json` en las dos vigencias
    identificadas por corte y SHA-256 de hoja. Los valores mantienen sus
    coordenadas y el XLSX archivado conserva sus propios encabezados.
  - En ambos cortes, el primer par de confirmación (`R` y `S`) trae fecha
    vacía y hora `0` en todas las filas. La consulta distingue ese primer
    par del segundo (`U` y `V`), que trae la fecha y la hora registradas.
    La fecha se muestra como DD/MM/AAAA. La hora se muestra como HH:MM:SS
    con redondeo decimal al segundo, la precisión observada en ambos
    cortes. En LT22 del 03-12, `U2` muestra `03/12/2026` para `46359` y
    `V44` muestra `16:00:59` para `0.66734953703704003`. Se puede abrir
    la celda para ver el serial completo y buscar por cualquiera de las
    dos representaciones. Las horas de creación e inicio y fin de la orden
    también se muestran como HH:MM:SS.
  - Las fechas de inicio y fin de la orden (`AV` y `AW`) se muestran como
    DD/MM/AAAA en ambos cortes. En la fila 82 del 02-12 se ven
    `01/12/2026` y `02/12/2026`, con `46357` y `46358` disponibles al
    abrir las celdas. En la fila 7 del 03-12 se ven `01/12/2026` y
    `03/12/2026`, con `46357` y `46359` originales. La prueba cubre
    búsqueda por fecha y serial, y conserva los vacíos de ambos cortes.
  - La columna «Fecha-Confirmación» (`AT`), después de «Confirmación»,
    muestra `02/12/2026` y `03/12/2026` en los cortes respectivos. Se
    conservan los seriales `46358` y `46359`, visibles al abrir la celda.
    La prueba de ambos cortes comprueba también que «Confirmación» (`AS`)
    conserva su valor y su presentación originales.
  - `lt22.py::limpiar_transformar_datos` del ETL anterior convertía fechas
    y horas de CSV que ya llegaban en texto de calendario o reloj. En este
    caso se conservan los seriales XLSX y se calcula la presentación
    únicamente para la consulta.
  - `.venv/bin/python src/manage.py test honda_operacion.test_ingesta.ConsultaWebLibroTests`
    pasó **12 pruebas**. `.venv/bin/python src/manage.py test honda_operacion`
    pasó **83 pruebas**. Se cotejaron los 69 encabezados de ambos extractos,
    los valores por coordenada, la conservación de los bytes y el alcance
    de la autorización. `manage.py check` en configuración normal y de
    ensayo pasó sin incidencias. `manage.py makemigrations --check --dry-run`
    pasó sin cambios. Todas las comprobaciones de Django usaron SQLite
    en memoria. La huella del piloto fue la misma antes y después.
- **Revisión:** APROBADO. 12 pruebas web, 83 de la suite, piloto verificado
  en solo lectura (2 orígenes, 5 eventos, 20 hojas, 20 vigencias), sin
  escrituras y con la huella estable. La excepción de LT22 quedó documentada
  en `spec.md` v0.2.
- **Bloqueo:** ninguno técnico.

### I03b.1 — Formato legible por el estilo declarado

- [x] Implementada el 14-dic-2026 en `task/ingesta-I03b.1`.
- **Fuente:** `spec.md` v0.3 (aprobada el 14-dic-2026) R07, R08, R12 y C10;
  decisión de Daniel del 14-dic-2026: corregir la consulta antes de P16 y usar
  el formato que declara el propio XLSX.
- **Alcance:** leer `xl/styles.xml` (`cellXfs`, `numFmts`) y el atributo `s` de
  cada celda en una variante de lectura que **no** cambie el contrato actual de
  `leer_hoja`; aplicar en `consulta_ingesta.py` la representación legible de
  fechas, horas, porcentajes, enteros y decimales según el formato declarado;
  conservar el valor original en el detalle de la celda. En `LT22` se mantiene
  la representación aprobada en v0.2.
- **No incluye:** bloques ni secciones (I03b.2); cambios de paginación,
  búsqueda o encabezados; escritura al piloto; cambios a PRODUCTIVIDAD o
  MOVIMIENTOS.
- **Depende de:** I03b (verificada y mergeada). La spec v0.3 ya está aprobada.
- **Hecho cuando:** en base temporal, con los libros del 02-12 y 03-12,
  `ZLP_55!M3` y `N3` muestran `02/12/2026` y `K3`/`R3` muestran `100.00%`;
  `LRF1!E2` muestra `26/11/2026` y `F2` muestra `09:13:45`; `ZLP_75!G3` muestra
  `71.20` y `AA3` entero; `Local!F2` muestra `20:00` e `I2` muestra `80%`; un
  número sin formato de fecha u hora no se convierte; un formato desconocido,
  texto, `#REF!`, `@09@` y vacíos quedan en crudo; el valor original sigue
  disponible; `LT22` mantiene C09; responde 200 con permiso y 403 sin permiso;
  la suite completa pasa.
- **Evidencia (14-dic-2026):**
  - Rama creada desde `main` limpio (`a756b70`). La variante opcional de
    `leer_hoja` devuelve el tipo y el `numFmtId` por celda, con el código
    personalizado cuando está definido. La consulta conserva el valor original
    en el detalle y permite buscar por la representación o por el valor crudo.
  - En los dos XLSX archivados, `Local!F2` declara `numFmtId=20`. Daniel
    confirmó el 14-dic-2026 que debe verse `20:00:00`, conforme a `HH:MM:SS`.
    Los valores de ejemplo de `ZLP_55` y `ZLP_75` corresponden al 03-12. Las
    pruebas cotejan también los valores propios del 02-12 y conservan sus vacíos.
  - Reutilización según `spec.md` §7.4. Para ambos XLSX, el código de
    `conversion_csv.py::convertir_excel_a_csv` exportaría la primera hoja
    (`Base`) a CSV. La consulta abre las hojas archivadas por nombre y muestra
    el formato por coordenada según la decisión de Daniel del 14-dic-2026.
  - `.venv/bin/python src/manage.py test honda_operacion.test_ingesta` pasó
    **53 pruebas** en SQLite temporal. Se verificaron los dos libros reales,
    los valores crudos, la búsqueda por ambas formas, el formato personalizado
    164, la precedencia de C09 en LT22 y las respuestas 200 y 403.
  - `.venv/bin/python src/manage.py test honda_operacion` pasó **103 pruebas**
    en SQLite temporal.
  - `.venv/bin/python src/manage.py check` y
    `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
    terminaron sin incidencias.
  - `.venv/bin/python src/manage.py makemigrations --check --dry-run` terminó
    sin cambios. `git diff --check` pasó.
  - `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`
    confirmó 392/1.866/1.773 filas y 33/69/69 columnas.
  - **Límite de evidencia.** La consulta se verificó en SQLite temporal. La
    integración en el piloto queda sin verificar. La huella SHA-256 del piloto
    fue idéntica antes y después de las comprobaciones
    (`b6b2d8a98068e4f67211161bbdd95c087e904e8c96c24a52a1ce5f92a9091a29`).
- **Nota del 14-dic-2026:** esta evidencia se conserva íntegra. La spec v0.4
  reemplaza el desplegable «Valor original» que implementó esta tarea; ese
  cambio se registra en I03b.3. El 14-dic-2026 se verificó en Git que `c7baba1`
  es ancestro de `main`: el merge está hecho y falta la revisión formal antes de
  cerrar la tarea.
- **Bloqueo:** ninguno.

### I03b.2 — Bloques y secciones de la hoja

- [x] Implementada el 14-dic-2026 en `task/ingesta-I03b.2` y mergeada en
  `main` (`20367dc`).
- **Fuente:** `spec.md` v0.4 (aprobada el 14-dic-2026) R07, R08, R13 y C11;
  decisión de Daniel del 14-dic-2026. La v0.4 no cambia R13 ni C11.
- **Alcance:** detectar bloques por filas contiguas con datos; reconocer
  títulos (fila combinada en todo el ancho usado) y encabezados repetidos
  (fila igual al encabezado registrado) sin tratarlos como datos; selector de
  bloque (`bloque`, 1-based) cuando hay más de uno, con el rango de cada bloque
  y el tramo omitido antes de él; búsqueda y paginación dentro del bloque
  seleccionado; conservar los números de fila originales; omitir filas vacías
  de borde y señalar los tramos vacíos entre bloques sin mostrarlos como filas;
  usar letras de columna cuando el bloque no tenga el encabezado registrado;
  ajustar ancho de columna y aviso de desplazamiento horizontal en
  `ingesta.css`. Para leer los títulos combinados hace falta exponer
  `mergeCells` desde `productividad.py` sin cambiar el contrato por defecto de
  `leer_hoja`. La búsqueda se aplica al bloque seleccionado; si no hay
  coincidencias en él pero sí en otro, se muestra un enlace a ese bloque sin
  cambiar la selección automáticamente.
- **No incluye:** indicadores, totales, interpretación de títulos o íconos;
  cambios a la carga, al versionado de hojas o al catálogo (`HojaOrigen.filas`
  y `rango` no cambian); cambios a la representación de celdas ni al
  desplegable «Valor original» de I03b.1 (eso es I03b.3).
- **Depende de:** I03b (verificada y mergeada) e I03b.1 (en `main`,
  `c7baba1`). La spec v0.4 ya está aprobada.
- **Hecho cuando:** en el 03-12, `ZLP_55` muestra dos bloques (1–78, `FINAL DIA
  ANTERIOR`, datos 3–78; y 124–201, `ACTUALIZADO`, datos 126–201) sin las filas
  1, 2, 124 ni 125 como datos; `ZLP_75` muestra dos bloques (1–46 con datos
  3–46 y 47–101 con título 47 `ACTUAL`, encabezado repetido 48 y datos
  49–101); `Local` muestra cuatro bloques: 1–12, 14–27, 48–61 y 69, con el
  bloque 1 usando el encabezado registrado y los demás letras de columna; `Hub`
  1–11 y 13–25; `Recepcion` 1–81 y 83–89; en el 02-12 `Recepcion` es un solo
  bloque (1–79) y `Hub` termina en 24; un bloque sin encabezado registrado usa
  letras de columna; los tramos vacíos entre bloques no se muestran como filas;
  búsqueda y paginación respetan el bloque, con enlace al bloque que sí tenga
  coincidencias; `LRF1` y `LT22` conservan su presentación de una sola tabla y
  `LT22` mantiene C09 y el formato de I03b.1 (`Local!F2` = `20:00:00`); 200/403;
  sin totales ni escrituras; la suite completa pasa.
- **Evidencia (14-dic-2026):**
  - Rama creada desde `main` limpio (`c5a0261`).
    `git merge-base --is-ancestor c7baba1 main` confirmó la dependencia.
    `leer_combinadas` lee `mergeCells` del XLSX original y la consulta detecta
    los bloques a partir de los valores, los títulos y los encabezados.
  - Reutilización según `spec.md` §7.4. En ambos libros, el código de
    `conversion_csv.py::convertir_excel_a_csv` exportaría la primera hoja
    (`Base`). La consulta lee también las otras hojas archivadas, reconoce
    sus combinadas y conserva las coordenadas, según la decisión de Daniel
    del 14-dic-2026.
  - `.venv/bin/python src/manage.py test honda_operacion.test_ingesta` pasó
    **57 pruebas** en SQLite temporal. Se verificaron los rangos y las filas
    de datos de ambos cortes, los títulos y los encabezados, los tramos
    omitidos, el selector, la búsqueda dentro del bloque y el enlace cuando
    hay coincidencias en otro, la paginación de 50 filas, C09, `Local!F2`,
    `Hub!T2` y las respuestas 200/403.
  - La consulta de un bloque de `ZLP_55` ejecutó solo `SELECT`. Tras la
    consulta, `HojaOrigen.filas` y `rango` seguían en `263` y `A1:S263`.
    El XLSX archivado coincidió byte por byte con el original y las huellas
    del archivo y de la hoja se conservaron.
  - `.venv/bin/python src/manage.py test honda_operacion` pasó **107 pruebas**
    en SQLite temporal.
  - `.venv/bin/python src/manage.py check` y
    `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
    terminaron sin incidencias.
  - `.venv/bin/python src/manage.py makemigrations --check --dry-run` terminó
    sin cambios. `git diff --check` pasó.
  - `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`
    confirmó 392/1.866/1.773 filas y 33/69/69 columnas.
  - **Límite de evidencia.** La integración se verificó con el cliente HTTP
    de Django en SQLite temporal. El piloto se leyó para calcular su SHA-256,
    idéntico antes y después de las comprobaciones
    (`b6b2d8a98068e4f67211161bbdd95c087e904e8c96c24a52a1ce5f92a9091a29`).
- **Bloqueo:** ninguno; requiere que I03b.1 esté mergeada (está en `main`,
  `c7baba1`).

### I03b.3 — Una sola representación por celda

- [x] Implementada el 14-dic-2026 en `task/ingesta-I03b.3` y mergeada en `main`
  (`d247ecb`).
- **Fuente:** `spec.md` v0.4 (aprobada el 14-dic-2026) R07, R08, R12, C09 y
  C10; pedido de Daniel del 14-dic-2026.
- **Alcance:** en la tabla de la consulta y en la de `LT22`, mostrar una sola
  representación por celda: el texto formateado cuando existe y el valor en
  crudo cuando no. Quitar la flecha y el desplegable de «Valor original» y la
  apertura de celda que muestra el serial. Mantener la búsqueda por el valor
  original o por el formateado, sin distinguir mayúsculas. Conservar
  encabezados, conteos, huellas, estados, paginación y bloques tal como están en
  I03b e I03b.2.
- **No incluye:** modelos, migraciones, carga, archivo, bytes, huellas,
  catálogo (`HojaOrigen.filas` y `rango`) ni versionado por hoja; bloques ni
  secciones (I03b.2); escritura al piloto; cambios a PRODUCTIVIDAD o
  MOVIMIENTOS; una pantalla nueva para ver el valor original.
- **Depende de:** I03b.1 (implementada en `c7baba1`), I03b.2 mergeada en
  `main` (`20367dc`) y la spec v0.4, aprobada el 14-dic-2026. Toca
  `templates/consulta_ingesta.html`; `coincide_fila` ya busca por el valor
  original y el formateado. `templates/detalle_movimiento.html` queda fuera:
  es de MOVIMIENTOS.
- **Hecho cuando:** en base temporal y con los libros del 02-12 y 03-12,
  `ZLP_55!M3` y `N3` muestran `02/12/2026`, `K3` y `R3` `100.00%`; `LRF1!E2`
  muestra `26/11/2026` y `F2` `09:13:45`; `ZLP_75!G3` muestra `71.20` y `AA3`
  un entero; `Local!F2` muestra `20:00:00` e `I2` `80%`; `LT22!U2` muestra
  `03/12/2026`, `V44` `16:00:59`, y `AT`, `AV` y `AW` sus fechas; ninguna celda
  abre un desplegable ni muestra el serial junto al texto; buscar `46359` y
  `03/12/2026`, o `0.66734953703704003` y `16:00:59`, devuelve la misma fila;
  un formato desconocido, `#REF!`, `@09@`, un texto y una celda vacía se ven en
  crudo; el HTML no contiene el control de «Valor original»; responde 200 con
  permiso y 403 sin permiso; el XLSX archivado conserva bytes y huellas; no hay
  escrituras; la suite completa pasa.
- **Evidencia (14-dic-2026):**
  - Rama creada desde `main` limpio (`35c2852`).
    `git merge-base --is-ancestor 20367dc main` confirmó la dependencia.
    La plantilla muestra solo el texto formateado en las celdas convertibles
    y el valor crudo en las demás. LT22 conserva los 69 encabezados y el
    desplegable de huellas sigue disponible en la consulta.
  - Reutilización según `spec.md` §7.4. Para los libros de ambos cortes,
    `conversion_csv.py::convertir_excel_a_csv` habría exportado `Base`, la
    primera hoja. La consulta sigue leyendo el XLSX archivado y presenta una
    representación por celda según la aprobación de Daniel del 14-dic-2026.
  - `.venv/bin/python src/manage.py test honda_operacion.test_ingesta` pasó
    **57 pruebas** en SQLite en memoria. Se cotejaron en el HTML las fechas,
    horas, enteros, decimales, porcentajes y valores crudos, con un único
    desplegable para las huellas. En LT22, cada par de búsquedas por serial y
    por texto devolvió las mismas filas. Las pruebas también confirmaron los
    bloques, la paginación, los permisos 200/403 y consultas SQL de solo lectura.
  - La verificación de los libros archivados confirmó que los bytes y las
    huellas se conservaron y que `HojaOrigen.filas` y `rango` mantuvieron sus
    valores tras consultar un bloque.
  - `.venv/bin/python src/manage.py test honda_operacion` pasó **107 pruebas**
    en SQLite en memoria. `.venv/bin/python src/manage.py check` y
    `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
    terminaron sin incidencias. `.venv/bin/python src/manage.py makemigrations --check --dry-run`
    terminó sin cambios. `git diff --check` pasó.
  - `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`
    confirmó 392/1.866/1.773 filas y 33/69/69 columnas.
  - **Límite de evidencia.** La integración se verificó con el cliente HTTP
    de Django en SQLite en memoria. Entre la lectura inicial y el primer
    cierre de pruebas, `shasum -a 256 productividad_piloto.sqlite3` pasó de
    `b6b2d8a98068e4f67211161bbdd95c087e904e8c96c24a52a1ce5f92a9091a29` a
    `ce2eb0d6db20405c98bf3fdea6a87fbba22106a34509f527b1947155881a7943`.
    El origen de esa variación se aclaró por lectura en solo modo el
    17-dic-2026: la tabla `django_session` tenía 6 filas y la última expiraba el
    2026-12-28 20:22 UTC (14-dic 15:22 Lima, la misma hora de modificación del
    archivo), lo que corresponde a un inicio de sesión web y no a un cambio de
    datos de negocio. Los conteos se mantuvieron: 2 orígenes, 5 eventos, 20
    hojas, 20 vigencias, 3 archivos de movimientos, 3 cargas de movimientos,
    2 cierres, 5 reportes, 3 cargas de productividad y 23 migraciones con
    `0008` aplicada. Se repitieron todas las comprobaciones y la segunda huella
    se mantuvo idéntica antes y después. Una auditoría adicional de
    `makemigrations` con el piloto abierto en modo de solo lectura registró dos
    `SELECT` y cero escrituras.
- **Bloqueo:** ninguno; I03b.2 ya está mergeada. La spec v0.4 está aprobada.

### I04 — Versionado y correcciones por hoja

- [x] Cerrada el 17-dic-2026. Implementación `cc5b073` y corrección `6825460`
  integradas en `main`. [Revisión de cierre](#revisión-de-cierre-de-i04--17-dic-2026).
- **Fuente:** `spec.md` R05 y R10; decisión del 10-dic-2026.
- **Alcance:** reconocer la repetición por hash; para un libro nuevo del mismo
  corte, comparar huellas de hoja y crear una versión nueva solo de las
  cambiadas; conservar la anterior; mostrar qué cambió.
- **No incluye:** activar versiones de módulos ni modificar el libro.
- **Depende de:** I02.
- **Hecho cuando:** repetir el mismo archivo no duplica hojas; una copia con
  una hoja cambiada crea una versión nueva y la anterior sigue consultable; el
  cambio se identifica.
- **Evidencia del 17-dic-2026:**
  - Una repetición del mismo XLSX en su corte agrega un evento con
    `repetida=True` y conserva el origen, las versiones de hoja y sus
    vigencias. Una copia corregida reutiliza las hojas de huella igual,
    registra la hoja que cambió y selecciona la versión nueva. El recibo web
    y el comando muestran el nombre de la hoja y ambas huellas SHA-256.
  - La migración `0009_hojas_por_carga` vincula cada carga a las hojas que
    representa, incluidas las reutilizadas, y recupera los vínculos de las
    cargas archivadas. `/ingesta/` permite abrir la versión anterior dentro
    del corte con los mismos permisos, formatos, bloques y búsqueda. Se
    verificaron respuestas 200 y 403, consultas SQL de solo lectura y ausencia
    de indicadores, clasificación y totales publicados.
  - El comando reporta hoja y celda ante un error y registra las demás hojas
    válidas. La carga web revierte el archivo, el evento, las hojas y los
    cambios de vigencia cuando una hoja es inválida. Otro corte conserva su
    propia vigencia.
  - ETL anterior revisado. `usuarios.py::limpiar_transformar_datos` filtra
    `SPT`, `lt22.py::insertar_datos` borra registros del día anterior antes
    de insertar y `conversion_csv.py::convertir_excel_a_csv` exporta la
    primera hoja. El ETL carece de archivo por SHA-256 y de historial de
    versiones de hoja. Se aplicaron la conservación de origen aprobada en
    §7.4 y el patrón M03a que cita la spec.
  - `.venv/bin/python src/manage.py test honda_operacion.test_ingesta` pasó
    las 61 pruebas.
  - `.venv/bin/python src/manage.py test honda_operacion` pasó las 113 pruebas.
  - `.venv/bin/python src/manage.py check` y
    `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
    terminaron sin incidencias.
  - `.venv/bin/python src/manage.py makemigrations --check --dry-run` devolvió
    `No changes detected`.
  - `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`
    procesó 392, 1866 y 1773 filas con 33, 69 y 69 columnas, respectivamente.
  - `git diff --check` terminó sin hallazgos.
  - En una copia temporal del piloto, `0009` conservó 2 orígenes, 5 eventos,
    20 hojas y 20 vigencias. Una corrección web en memoria y dos repeticiones
    dejaron 3 orígenes, 8 eventos, 21 hojas y 20 vigencias. La versión anterior
    se abrió desde la consulta. El piloto original conservó su SHA-256
    `de01de7fe0a7da1a0e3981d2d514de1ae5237461823fe42a1d07f9438c8eb80c` y
    los dos XLSX de seguimiento conservaron las huellas de la spec.
- **Verificación de la corrección del 17-dic-2026:**
  - La migración desde I01 y dos repeticiones por comando dejaron un origen,
    tres eventos, diez hojas y diez vigencias para el corte. La carga web
    también completó las hojas faltantes de un XLSX archivado sin catálogo
    y conservó la corrección que ya estaba vigente. Ambas pruebas fallaban
    con `cc5b073` y pasaron con la corrección.
  - Pasaron 63 pruebas con `.venv/bin/python src/manage.py test honda_operacion.test_ingesta`
    y 115 con `.venv/bin/python src/manage.py test honda_operacion`.
    Ambos `check` terminaron sin incidencias, `makemigrations --check --dry-run`
    no detectó cambios y `git diff --check` pasó. MOVIMIENTOS volvió a leer
    392, 1866 y 1773 filas en los tres XLSX.
  - La migración `0009`, la corrección web, la consulta histórica y las
    dos repeticiones se verificaron de nuevo en una copia en memoria del
    piloto. La base original y los XLSX conservaron sus huellas.
- **Bloqueo:** ninguno.

## Revisión formal — 17-dic-2026 (I03b.1, I03b.2 e I03b.3)

**Alcance revisado:** `c7baba1` (I03b.1), `20367dc` (I03b.2) y `d247ecb`
(I03b.3) contra la spec v0.4 aprobada, sus «Hecho cuando», R07, R08, R12, R13,
C09, C10 y C11. `main` apunta a `d247ecb`; las tres ramas `task/ingesta-I03b.*`
están contenidas en `main`.

**Verificaciones ejecutadas el 17-dic-2026:**

- `.venv/bin/python src/manage.py test honda_operacion.test_ingesta`: **57
  pruebas OK** en SQLite en memoria. Cubren formatos declarados de ambos libros,
  `Local!F2` = `20:00:00`, `LT22` con encabezados MOVIMIENTOS y fechas/horas
  legibles, búsqueda por valor crudo o formateado, representación única sin
  «Valor original», valores crudos (`#REF!`, `@09@`, texto y vacíos), bloques
  de `ZLP_55`, `ZLP_75`, `Local`, `Hub` y `Recepcion` en ambos cortes,
  búsqueda y paginación por bloque con enlace al bloque con coincidencias,
  permisos 200/403 y consultas de solo lectura.
- `.venv/bin/python src/manage.py test honda_operacion`: **107 pruebas OK**.
- `.venv/bin/python src/manage.py check` y
  `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`:
  sin incidencias. `.venv/bin/python src/manage.py makemigrations --check --dry-run`:
  sin cambios. `git diff --check`: sin errores.
- `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`:
  OK; 392/1.866/1.773 filas y 33/69/69 columnas.
- **Piloto:** hash `eb16309f053d327d7554c7485713c3002dac4c3c579e3b756a182bbcdcb6dd7d`
  antes y después de las pruebas. Frente a `ce2eb0d6…` (14-dic) hay una fila
  nueva en `django_session` (7 en total; la última expira el 2026-12-31
  16:20:08 UTC = 17-dic-2026 11:20 Lima, misma hora de modificación del
  archivo): es un inicio de sesión web, no un cambio de datos. Los conteos de
  negocio se mantienen: 2 orígenes, 5 eventos, 20 hojas, 20 vigencias, 3
  archivos de movimientos, 3 cargas de movimientos, 2 cierres, 5 reportes, 3
  cargas de productividad y 23 migraciones con `0008` aplicada.

**Recorrido por tarea:**

- **I03b.1:** `leer_hoja(..., con_formatos=True)` expone `CeldaXlsx` con tipo,
  `num_fmt_id` y código personalizado; `formato_declarado` usa solo los
  formatos reconocidos y deja en crudo lo demás. Cumple R08, R12 y los valores
  del «Hecho cuando».
- **I03b.2:** `detectar_bloques` separa tramos contiguos, títulos y encabezados
  repetidos; `Local` queda en 1–12, 14–27, 48–61 y 69; `Hub` y `Recepcion`
  varían según el corte; las hojas de una sola tabla conservan su presentación;
  la búsqueda y la paginación respetan el bloque y se ofrece enlace al bloque
  con coincidencias. Cumple R13 y C11.
- **I03b.3:** la plantilla muestra una sola representación por celda y conserva
  solo el desplegable de huellas; la búsqueda encuentra por valor original o
  formateado; `LT22` mantiene C09; el catálogo, los bytes y las huellas del
  XLSX no cambian. Cumple R07, R08, R12, C09 y C10.

**No verificado:** la apariencia y el foco en un navegador real; la revisión se
hizo con pruebas automatizadas y lectura del código. Queda para la demostración
en vivo. No se encontraron defectos bloqueantes ni cambios de código
necesarios.

**Veredicto:** `APROBADO` para I03b.1, I03b.2 e I03b.3 (17-dic-2026).

## Revisión de cierre de I04 — 17-dic-2026

Se revisaron `cc5b073` y `6825460` contra R01, R03–R05, R07, R10 y C04 de
la spec v0.4 y el [«Hecho cuando» de I04](#i04--versionado-y-correcciones-por-hoja).
Se comprobó que `main` y `origin/main` ya contenían ambos commits.

- La revisión inicial de `cc5b073` dio `CAMBIOS NECESARIOS`. Al repetir un
  archivo válido de I01 sin catálogo, el recibo indicaba éxito y el corte
  quedaba con cero hojas. Las pruebas de regresión de `6825460` verifican la
  migración desde I01, el registro de las diez hojas y sus vigencias, un
  único origen, un evento por repetición y la conservación de una corrección
  que ya estaba vigente.
- Para un corte catalogado, un XLSX corregido crea solo la versión de la hoja
  cuya huella cambió. El recibo identifica el cambio con las dos huellas
  y la versión anterior sigue accesible en `/ingesta/`. Las pruebas cubren
  permisos 200/403, consulta de solo lectura y reversión de la carga web
  cuando falla un contrato.
- En `main` pasaron 63 pruebas de INGESTA y 115 de la suite completa. Ambos
  `check` pasaron, `makemigrations --check --dry-run` quedó sin cambios y el
  diff pasó `--check`. MOVIMIENTOS volvió a leer 392, 1866 y 1773 filas.
- La migración `0009` y el flujo de carga y consulta se verificaron en una
  copia en memoria del piloto. La lectura del piloto original al cierre
  confirmó `0008` como última migración aplicada, con 2 orígenes, 5 eventos,
  20 hojas y 20 vigencias. Aplicar `0009` al piloto queda pendiente.

**Veredicto final:** `APROBADO` (17-dic-2026). Se cumple el «Hecho cuando» de I04.

## Reglas de cierre

- I03b.1, I03b.2 e I03b.3 están aprobadas y mergeadas en `main` (`c7baba1`,
  `20367dc`, `d247ecb`), con revisión formal APROBADO del 17-dic-2026.
- I04 está cerrada en `main` (`cc5b073`, `6825460`) con la spec v0.4 aprobada.
- I03b.3 no publica totales ni expone el valor original en la consulta; el
  original queda en el XLSX archivado y la búsqueda acepta ambas formas.
- I03b.1 e I03b.2 no publican totales ni convierten `ZLP_75`/`ZLP_55`,
  `Local`, `Hub` o `Recepcion` en indicadores.
- La aprobación de Operaciones sobre `ZLP_75`/`ZLP_55` y los tableros se
  registra por separado; no habilita su publicación.
- La corrección de la consulta no decide D-A ni autoriza la ingesta de crudos
  o el avance por hora.
- La suite completa debe seguir pasando en cada tarea.
