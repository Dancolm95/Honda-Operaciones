# Tareas — PANEL

**Spec:** [`spec.md`](spec.md), versión 0.2 **aprobada** el 17-dic-2026; el
enfoque técnico está en
[`spec.md#7-enfoque-técnico`](spec.md#7-enfoque-técnico). La versión 0.1 fue
aprobada el 10-dic-2026.
La v0.3 de inicio por áreas fue **aprobada explícitamente por Daniel el
28-dic-2026**. V03 está cerrada por aceptación expresa de Daniel e
integrada en `main` en `6d0c3c2`.
V04 conserva las dependencias de V03 y TABLERO T14.
**Estado:** V01 implementada en `6ac27a5` (10-dic), mergeada a `main` el
11-dic-2026 y revisada ese mismo día. El piloto tiene `0008` aplicada el
10-dic-2026 y `ver_movimientos` verificado el 11-dic-2026. La revisión formal
consta abajo. **V02 está implementada, mergeada en `main` (`e28612c`) y
revisada formalmente el 17-dic-2026 con veredicto `APROBADO`.**
**Rediseño v0.4 (borrador):** propone V05–V08 para shell, navegación, inicio y
retiro verificado según la
[maqueta](../../docs/maqueta/Maqueta-Honda-Desempeno-General.html). Las tareas
nuevas requieren aprobación explícita de la spec v0.4 y de D11–D15; no se
implementan en esta etapa. Ver el [inventario](../inventario_rediseno_maqueta.md)
y el [ADR 0003](../../docs/adr/0003-rediseno-maqueta.md).

**Impacto de la v0.2 (aprobada):** cambia la organización visual de `/`
(`acceso.html`), la consulta de `panel.py`, los estilos de `productividad.css`
y las pruebas de `test_panel.py`; no cambia modelos, migraciones, datos, huellas,
estados ni reglas de negocio, y no publica indicadores ni totales. Hace visible
el estado de las filas 1 y 6 de la matriz de alineación (libro archivado y
fuentes por estado), sin avanzar las filas 2, 3, 4 ni 5. La demostración será
en vivo en el laptop de Daniel; no requiere exportar una maqueta.

**Impacto del rediseño v0.4 (borrador):** cambia el shell, el inicio y la
navegación; reutiliza `panel.py`, `tablero.py` y los modelos existentes, sin
cambiar cálculo ni datos. Las cifras mensuales de PBIX, HUB y Turno no se
implementan mientras no existan fuente y reglas aprobadas.

## Resumen

| ID | Resultado | Depende de | Hecho cuando | Estado / evidencia |
| --- | --- | --- | --- | --- |
| V01 | Inicio con tarjetas de todos los módulos | I03b, M06 | Tras el ingreso se ven las tarjetas de Productividad, Libro, Movimientos, Pendientes, Packing, Exportación y Áreas; con estado real, enlaces y `por_confirmar`. | [x] Commit del 10-dic-2026; mergeada a `main` y revisada el 11-dic-2026. Revisión APROBADO. Ver «Revisión formal». |
| V02 | Inicio «Estado de fuentes» claro para el dueño | V01, INGESTA I03b, MOVIMIENTOS M06 y spec v0.2 aprobada | En `/` se ve el resumen de datos cargados (cortes 02/12 y 03/12, hojas vigentes 10, último cierre y movimientos), la tabla de las 10 fuentes con su estado legible y enlaces, y los bloques de Libro, Productividad y Movimientos; sin indicadores ni totales. | [x] Implementada y verificada el 17-dic-2026; revisada formalmente el 17-dic-2026 (APROBADO) y mergeada en `main` (`e28612c`). Ver evidencia y revisión. |
| V03 | Priorizar Local y Recepción diarios en el inicio | v0.3 aprobada; TABLERO v0.5 en `main` | `/` muestra fecha y estado reales de Local y Recepción, el último corte completo de Recepción con seis cifras, Local sin hora inventada y botón diario de cinco crudos solo a staff; fuentes v0.2 siguen accesibles. | [x] Cerrada por aceptación expresa de Daniel el 28-dic-2026 e integrada en `main` en `6d0c3c2`. Ver cierre formal de V03. |
| V04 | Añadir HUB diario al inicio | V03 revisada/mergeada; TABLERO T14 revisada/mergeada; v0.3 y v0.6 aprobadas | Staff ve HUB con fecha, líneas y diferencia diaria negativa permitida; sin fuente/anterior muestra estados, botón a carga HUB; lectores sin ampliación de acceso. | [ ] Bloqueada hasta V03 y T14 revisadas/mergeadas; specs aprobadas. |
| V05 | Shell y navegación principal según maqueta | v0.4 aprobada; D11 resuelta; V03/V04 sin regresión | Cabecera, identidad, avatar, cierre de sesión y menú por rol funcionan con sesión real; sin selector `Vista de maqueta`; rutas y permisos existentes siguen disponibles en acceso secundario. | [ ] Bloqueada por aprobación de v0.4 y D11. |
| V06 | Inicio operativo según maqueta | V05; v0.4 aprobada; TABLERO T19 para el botón Cargar SAP | `/` muestra `Último corte operativo` con Local/Recepción reales, fechas, estados, drill y botones solo cuando existe destino/permiso; `Resumen mensual` muestra pendiente explícito sin cifras de ejemplo; fuentes siguen accesibles. | [ ] Bloqueada por V05 y aprobación de v0.4. |
| V07 | Resumen mensual de despacho PBIX | D12 resuelta; fuente y reglas mensuales aprobadas en TABLERO | Las tres tarjetas, el selector de mes, la fuente y el detalle diario usan datos reales verificados contra el PBIX; sin estados de ejemplo ni modo demo; errores y faltantes explícitos. | [ ] Bloqueada por D12 y por la spec/fuente mensual de TABLERO. |
| V08 | Retiro verificado de componentes visuales heredados | V05–V07 y tareas de reemplazo TABLERO T17–T23, PRODUCTIVIDAD P18–P21 revisadas; destinos de §5 del inventario verificados | Se retiran solo plantillas, estilos, JS y selectores sin uso; ninguna ruta, permiso o función conservada queda huérfana; suite, navegador y enlaces pasan. | [ ] Bloqueada hasta completar reemplazos y revisión. |

## Tareas cerradas

### V01 — Inicio con tarjetas de todos los módulos

- [x] Implementada el 10-dic-2026; revisada formalmente el 11-dic-2026
  (APROBADO).
- **Fuente:** `spec.md` R01–R08 y C01–C05; decisión de Daniel del
  10-dic-2026.
- **Alcance:** extender la vista de inicio para mostrar tarjetas con datos
  reales, estado, enlaces y etiquetas. Reutiliza `base.html` y
  `productividad.css`. Incluye la preparación del piloto: respaldo,
  `migrate honda_operacion 0008` y verificación de `ver_movimientos`.
- **No incluye:** indicadores, clasificación, pantallas nuevas de módulos ni
  administración de usuarios.
- **Depende de:** I03b, M06 y `0008` aplicada; las decisiones D01–D04 de la
  spec.
- **Hecho cuando:** tras el ingreso se ven las tarjetas de PRODUCTIVIDAD,
  Libro, Movimientos, Pendientes, Packing, Exportación y Áreas; Productividad,
  Libro y Movimientos muestran datos reales o «Sin cargar» (Movimientos con
  `ver_movimientos`); Pendientes, Packing, Exportación y Áreas enlazan a su
  hoja con `por_confirmar`; sin sesión se pide ingreso; sin permiso, la tarjeta
  no se muestra.
- **Evidencia del 10-dic-2026**
  - Rama `task/panel-V01` creada desde `main` limpio (`3b29a38`). La vista de
    inicio reutiliza `base.html` y `productividad.css`. Las tarjetas consultan
    los reportes activos del último cierre, las hojas vigentes del último corte
    y los archivos de movimientos archivados con la fecha del más reciente.
  - `.venv/bin/python src/manage.py test honda_operacion.test_panel honda_operacion.test_consulta_movimientos.MigracionMovimientosTests -v 2`
    pasó 8 pruebas en SQLite en memoria. Cubrió sesión y permisos, tarjetas y
    enlaces, datos cargados y vacíos, fallos de consulta y la migración del permiso.
    Los enlaces abrieron las siete hojas del último corte en la consulta existente.
  - `.venv/bin/python src/manage.py test honda_operacion` pasó las 98 pruebas en
    SQLite en memoria. `manage.py check` pasó con la configuración local y con
    `--settings=honda_operacion.settings_ensayo`. `git diff --check` pasó.
  - `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`
    leyó los tres archivos y reportó 392, 1.866 y 1.773 filas, respectivamente.
  - `migrate honda_operacion 0008` se probó desde `0007` en un archivo SQLite
    temporal. El operador preexistente recibió `ver_movimientos`, vio las siete
    tarjetas y obtuvo HTTP 200 en la consulta de Movimientos. La única
    escritura en el piloto fue la migración autorizada `0008`, aplicada el
    10-dic-2026 a las 16:43 (Lima) con respaldo previo. El mensaje del commit
    `6ac27a5` conserva la frase «Piloto sin escrituras», anterior a esa
    migración, que ya no refleja el estado final del piloto.
- **Bloqueo:** ninguno; aplican los valores por defecto de D01–D04.

### V02 — Inicio «Estado de fuentes» claro para el dueño

- [x] Implementada, verificada, mergeada y revisada formalmente el 17-dic-2026
  (APROBADO).
- **Fuente:** `spec.md` v0.2 (aprobada el 17-dic-2026) R01–R12, C01–C09;
  pedido de Daniel del 17-dic-2026; [`../matriz_alineacion.md`](../matriz_alineacion.md),
  filas 1 y 6.
- **Alcance:** reorganizar la vista `/` (`acceso.html`) y `panel.py` para
  mostrar:
  - resumen de datos cargados con cortes del libro (fechas 02/12/2026 y
    03/12/2026 en el piloto), hojas vigentes (10), último cierre de
    Productividad con reportes activos y archivos de movimientos;
  - tabla de las 10 fuentes del último corte agrupadas por módulo: `Base` y
    `ZLP_70` «En uso» por Productividad; `LT22` «Control» de Movimientos;
    `LRF1`, `ZLP_99`, `ZLP_75`, `ZLP_55`, `Local`, `Hub` y `Recepcion`
    `por_confirmar`; cada hoja vigente enlaza a `/ingesta/` con su corte y hoja;
  - bloques de Libro de seguimiento, Productividad y Movimientos con sus
    enlaces existentes y enlaces de carga solo con permiso;
  - explicación legible de cada estado (`por_confirmar` = «cargada, sin regla
    aprobada todavía»; «En uso» = «la usa Productividad»; «Control» = «control
    de conteos de Movimientos, sin clasificar»; «Sin cargar» = ausente en el
    último corte).
  Conserva los nombres de los siete módulos de V01, la identidad visual, el
  detalle de permisos y el cierre de sesión.
- **No incluye:** modelos, migraciones, escrituras, cambios a la carga o al
  estado almacenado, indicadores, totales de producción, metas, SLA, avance
  horario, filas 2–5 de la matriz, cambios a INGESTA, MOVIMIENTOS o
  PRODUCTIVIDAD, ni una maqueta o archivo exportado para la demostración.
- **Depende de:** V01 cerrada; INGESTA I03b.1–I03b.3 revisadas y mergeadas;
  MOVIMIENTOS M06; spec v0.2 aprobada y D05–D07 confirmadas. La implementación
  usará una rama `task/panel-V02` creada desde `main` limpio.
- **Hecho cuando:** en base temporal y sobre copia del piloto, `/` con
  administrador muestra las fechas de los dos cortes, último corte 03/12/2026,
  10 hojas vigentes, último cierre y movimientos; la tabla muestra las 10
  fuentes con los estados y explicaciones anteriores; los enlaces a las hojas
  responden 200 con `ver_ingesta` y 403 sin permiso; la hoja ausente muestra
  «Sin cargar»; un error de consulta muestra aviso sin ocultar el resto; sin
  permisos se ve «Acceso restringido»; el panel solo ejecuta `SELECT`, no
  crea modelos ni migraciones y la suite completa pasa.
- **Evidencia del 17-dic-2026 (actualizada tras revisión formal)**
  - Rama `task/panel-V02` creada desde `main` limpio en `f026cb9`. Commits
    `cc96959`, `9b0e47a`, `a11689d` y la corrección de la revisión en el último
    commit local; su hash se obtiene con
    `git log -1 --format=%H -- specs/panel/tasks.md`.
  - La revisión formal del 17-dic-2026 pidió corregir los encabezados del
    resumen (`h2` → `h3` en las tarjetas) y mostrar el estado técnico
    `por_confirmar` en lugar de «Por confirmar»; ambos cambios están en
    `acceso.html`.
  - `.venv/bin/python src/manage.py test honda_operacion.test_panel` pasó
    9 pruebas y `.venv/bin/python src/manage.py test honda_operacion` pasó
    109 pruebas, ambas sobre SQLite temporal. Se comprobaron las fechas
    distintas del nombre de archivo, la deduplicación de cortes, los permisos
    y destinos, las hojas ausentes, los fallos aislados, las consultas
    `SELECT` y la ausencia de indicadores o totales publicados.
  - `.venv/bin/python src/manage.py check` y
    `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
    pasaron sin incidencias. `.venv/bin/python src/manage.py makemigrations --check --dry-run`
    confirmó que no hay cambios de esquema. `git diff --check` pasó.
  - `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`
    leyó 392, 1.866 y 1.773 filas, respectivamente.
  - `PYTHONPATH=src DJANGO_SETTINGS_MODULE=honda_operacion.settings .venv/bin/python -`
    verificó `/` con el cliente de pruebas de Django sobre una copia SQLite
    temporal creada con `Connection.backup()` desde el piloto abierto en
    `mode=ro`. Con la migración `0008` aplicada, el administrador recibió
    HTTP 200 y el panel ejecutó 12 consultas `SELECT`. Se vieron los cortes
    02/12/2026 y 03/12/2026, 10 hojas vigentes del corte 03/12/2026, último
    cierre del 03/12/2026 con 2 reportes activos, y 3 archivos de movimientos
    con última importación el 07/12/2026 a las 14:54 (Lima).
    Las 10 fuentes mostraron 2 «En uso», 1 «Control» y 7 `por_confirmar`,
    con sus explicaciones. Los 10 enlaces devolvieron HTTP 200 con permiso y
    403 sin él. Se verificaron los 5 enlaces a consultas y cargas existentes
    con el administrador. El inicio devolvió 403 sin permiso y 302 sin sesión.
  - SHA-256 de `productividad_piloto.sqlite3` antes y después de la
    verificación, comprobado también con `shasum -a 256 productividad_piloto.sqlite3`:
    `de01de7fe0a7da1a0e3981d2d514de1ae5237461823fe42a1d07f9438c8eb80c`.
    La lectura actual tiene 9 filas en `django_session` (frente a 7 en la
    lectura previa); no se pudo determinar el origen de las dos adicionales y
    la huella se mantuvo idéntica antes y después de esta verificación. El panel
    solo ejecutó 12 consultas `SELECT` y las sesiones de prueba se crearon en
    la copia temporal. La evidencia anterior (`eb16309f…`) queda reemplazada
    por esta lectura.
  - **Límite de evidencia.** La verificación cubrió el HTML y las respuestas
    HTTP sobre una copia del piloto. Quedan fuera la sesión contra el piloto
    en vivo y la comprobación visual y de foco en navegador.
- **Bloqueo:** ninguno; la spec v0.2 está aprobada y D05–D07 fueron confirmadas
  por Daniel el 17-dic-2026 (reemplazar en `/` las siete tarjetas actuales,
  mostrar el estado técnico junto a la explicación legible y listar las fechas
  de todos los cortes cargados).
- **Nota de demostración:** el dueño la verá en vivo en el laptop de Daniel.
  Para no agregar sesiones al piloto original, la demostración se prepara sobre
  una copia temporal o una lectura controlada; no se exportan archivos.

## Revisión formal — 17-dic-2026 (V02)

**Alcance revisado:** rama `task/panel-V02` en `e28612c` contra `main`
(`f026cb9`); 6 archivos (`acceso.html`, `panel.py`, `productividad.css`,
`base.html`, `test_panel.py` y `specs/panel/tasks.md`), su «Hecho cuando» y
R01–R12, C01–C09 de [`spec.md`](spec.md) v0.2. `main` y `origin/main` quedaron
en `e28612c`.

**Veredicto inicial:** `CAMBIOS NECESARIOS`, corregido en `e28612c`:

- **B1 — Encabezados:** las tarjetas del resumen usan `<h3>` y las secciones
  `<h2>`, respetando la jerarquía de `test_panel`.
- **B2 — Estado técnico:** la tabla muestra `por_confirmar` (7) junto a su
  explicación legible, sin «Por confirmar».
- **B3 — Evidencia:** se corrigió la afirmación de pruebas y se actualizó la
  huella del piloto.

**Verificaciones ejecutadas:**

- `.venv/bin/python src/manage.py test honda_operacion.test_panel`: **9 pruebas
  OK**.
- `.venv/bin/python src/manage.py test honda_operacion`: **109 pruebas OK**.
- `.venv/bin/python src/manage.py check` y
  `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`:
  sin incidencias. `makemigrations --check --dry-run`: sin cambios.
  `git diff --check main...HEAD`: sin errores.
- `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`:
  392 / 1.866 / 1.773 filas.
- Render de `/` sobre copia temporal del piloto: HTTP 200 con administrador;
  cortes `03/12/2026` y `02/12/2026`, 10 hojas vigentes, último cierre
  `03/12/2026` con 2 reportes activos, 3 archivos de movimientos e importación
  `07/12/2026 14:54`; 2 «En uso», 1 «Control», 7 `por_confirmar` y 0 «Por
  confirmar»; 10 enlaces a hojas con HTTP 200; 12 consultas `SELECT`.
- Huella del piloto original estable antes y después:
  `de01de7fe0a7da1a0e3981d2d514de1ae5237461823fe42a1d07f9438c8eb80c`.

**Recorrido del «Hecho cuando»:** resumen con fechas de los dos cortes, 10
hojas vigentes, último cierre y movimientos; tabla de las 10 fuentes con
estados y explicaciones; 10 enlaces a hojas (200 con permiso, 403 sin él);
«Sin cargar» para hoja ausente; aviso por fallo de consulta sin ocultar el
resto; «Acceso restringido» sin permiso; solo `SELECT`, sin modelos,
migraciones ni escrituras; indicadores y totales de producción ausentes.

**Límite de evidencia:** no se verificaron visualmente la apariencia, el foco
ni la navegación en un navegador real; quedan para la demostración en vivo
sobre copia temporal del piloto.

**Veredicto final:** `APROBADO` (17-dic-2026). La observación no bloqueante
sobre `spec.md` §7.7 (D05–D07 desactualizadas) quedó sincronizada en la
actualización documental posterior.

## Revisión formal — 11-dic-2026

**Alcance revisado:** `6ac27a5` contra `3b29a38` (7 archivos, +379/−55), su
«Hecho cuando», R01–R08 y C01–C05 de [`spec.md`](spec.md). `main`,
`origin/main` y `task/panel-V01` apuntan al mismo commit.

**Veredicto inicial:** `CAMBIOS NECESARIOS`, con un solo bloqueo documental
(B1). No hubo defectos de código, pruebas ni datos.

**B1 — evidencia desactualizada del piloto.** El encabezado y la evidencia de
V01 decían que `0008` seguía pendiente en el piloto. La lectura de
`productividad_piloto.sqlite3` en modo `ro` mostró lo contrario:

| Comprobación | Resultado |
| --- | --- |
| Última migración aplicada | `honda_operacion 0008_permiso_movimientos`, 2026-12-10 21:43:43 UTC (16:43 Lima) |
| Respaldo previo | `database/respaldo_pre_0008.sqlite3`, 8.802.304 bytes, SHA-256 `79bd092423d4a490c8b7c6da63c63b6dff398c842cabc84c528923b11fa14536`; última migración `0007` |
| Permiso | `auth_permission` id 65 `ver_movimientos`; el grupo «Administrador de productividad» tiene 5 permisos, incluidos `ver_ingesta` y `ver_movimientos` |
| Usuario | `AlbertoMP-H` pertenece al grupo; `has_perm('honda_operacion.ver_movimientos')` es verdadero |
| Datos | 2 orígenes, 5 eventos, 20 hojas, 20 vigencias, 3 archivos de movimientos, 2 cierres y 5 reportes; sin cambios frente al respaldo salvo los permisos |
| Huella del piloto | `b6b2d8a98068e4f67211161bbdd95c087e904e8c96c24a52a1ce5f92a9091a29`, estable durante la revisión |

B1 quedó corregido en esta misma sección: el estado real es `0008` aplicada y
permiso verificado. El mensaje del commit no se reescribe.

**Verificaciones ejecutadas:**

- `.venv/bin/python src/manage.py test honda_operacion.test_panel honda_operacion.test_consulta_movimientos.MigracionMovimientosTests`:
  **8 pruebas OK**.
- `.venv/bin/python src/manage.py test honda_operacion`: **98 pruebas OK**.
- `.venv/bin/python src/manage.py check` y `--settings=honda_operacion.settings_ensayo`:
  sin incidencias. `makemigrations --check --dry-run`: sin cambios.
- `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`:
  392 / 1.866 / 1.773 filas.
- `git diff --check 3b29a38 6ac27a5`: sin errores. Árbol limpio al inicio y al
  cierre de la revisión.
- Render sobre una copia del piloto: 7 tarjetas en orden, datos reales, 4
  `por_confirmar`, 0 «Sin cargar», 7 enlaces con HTTP 200 y las rutas
  `/cierres/`, `/ingesta/` y `/movimientos/` con HTTP 200.
- **No verificado:** la experiencia de ingreso en el piloto en vivo y la
  apariencia/foco en navegador. Se comprobó con `test_client` y sobre una copia
  para no escribir sesiones en el piloto.

**Recorrido del «Hecho cuando»:** siete tarjetas (C01), estados reales o «Sin
cargar» (C02), sesión y permisos (C03), `por_confirmar` sin totales (C04) y
reutilización visual sin cálculos (C05) cumplen. Un usuario con solo
`archivar_libro` ve el enlace de carga sin tarjetas; es el comportamiento fijado
por las pruebas y D03 sigue abierta.

**Sugerencias no bloqueantes:**

- `spec.md` §4 y §7.2 citan `ArchivoOrigen`/`HojaOrigen`, pero `panel.py` lee
  `CargaOrigen`/`HojaVigente`. Conviene precisar la traza en una revisión futura.
- `database/ensayo_p13/ensayo.sqlite3` está en `0004`; si se usa para una
  demostración, requiere migrar. Está fuera del alcance de V01.
- Un corte con `CargaOrigen` y sin `HojaVigente` mostraría «Hojas vigentes 0»;
  no ocurre en el piloto. Confirmar si ese estado es el deseado.
- `test_panel` no cubre un usuario con `ver_ingesta` y `ver_movimientos`
  simultáneos; no lo exigen C01–C05.

**Veredicto final:** `APROBADO` (11-dic-2026). El revisor confirmó que B1 quedó
resuelto, que la corrección no contradice la evidencia y que V01 puede cerrarse.
No se reejecutó la suite porque el único cambio fue este `tasks.md`; el código
sigue en `6ac27a5`, al que apuntan `main`, `origin/main` y `task/panel-V01`.

## Reglas de cierre

- V01 no se implementa antes de I03b y M06.
- Las tarjetas no publican totales no aprobados.
- V02 está aprobada (spec v0.2, 17-dic-2026; D05–D07 confirmadas),
  implementada en `e28612c`, mergeada en `main` y revisada con veredicto
  `APROBADO` el 17-dic-2026; su alcance no incluye indicadores ni filas 2–5 de
  la matriz.
- V02 reutiliza `base.html`, `productividad.css` y las rutas existentes; no
  agrega modelos, migraciones ni escrituras.
- La suite completa debe seguir pasando.

## Inicio por áreas v0.3 — tareas aprobadas

### V03 — Priorizar Local y Recepción diarios

- [x] **Cerrada por aceptación expresa de Daniel el 28-dic-2026**,
  integrada en `main` en `6d0c3c2`.
  Daniel aprobó expresamente `spec.md` v0.3 el 28-dic-2026.
  Rama `task/panel-V03` creada desde `main` en `13adb07` tras comprobar
  `git branch --show-current` y `git status --porcelain` vacío.
- **Fuente:** `spec.md` §2.1, R13–R16, C10–C11 y §7.9;
  TABLERO v0.5 R01, R05, R09, R13 y §6.1–§6.2;
  `specs/pendientes_operacion.md` §2 y §4.
- **Alcance:** colocar primero Local y Recepción y una tarjeta HUB sin
  cifras (solo para personal con acceso mientras T14 no exista).
  Local reutiliza resumen existente de hora completa o cierre diario
  sin hora confirmada. Recepción presenta las seis cifras del último
  corte diario completo y advierte si hay una carga más reciente
  incompleta; botón para staff a `/tablero/cargar/` con instrucciones
  de fecha, modo diario y los cinco crudos de R01. Añadir al
  formulario existente un modo de actualización completa, validado
  en servidor antes de escribir, sin romper su modo parcial heredado.
  Consultar el último diario completo de Recepción entre fechas
  diarias archivadas, no la última fecha global ni un conjunto
  horario. Elegir la última hora completa propia de Local, o su
  cierre heredado rotulado como diario, sin atribuir hora a ese cierre.
  Mantener los siete
  módulos y enlaces a fuentes de V02 en nivel secundario, sin quitar
  accesos. No enviar archivos ni editar valores desde `/`.
- **No incluye:** ingestión HUB, nuevos indicadores, cálculo horario
  para Recepción, migraciones, recursos visuales MP no aportados ni
  escritura en el piloto. No ampliar los accesos de T07.
- **Depende de:** aprobación explícita de v0.3; no depende de T14
  para Local y Recepción. T12 está confirmada mergeada sin acta de
  revisión independiente documentada.
- **Hecho cuando:** con fixtures de cortes 21/22, el inicio muestra
  fechas y estados independientes, Local diario sin hora supuesta
  hasta que haya un conjunto real, Recepción solo números del último
  corte completo (22: 12882/8075/4807/489/529/602 según evidencia
  T13) y aviso de un corte posterior incompleto sin cifras parciales.
  Staff ve el enlace al formulario de cinco archivos y modo diario;
  enviar cuatro archivos por ese modo no escribe ni publica cifras,
  mientras el modo parcial anterior sigue disponible;
  solo `ver_tablero` no ve botones; módulos anteriores siguen
  accesibles. La suite, ambos `check` y acceso/errores/vacíos pasan
  en base temporal; GET del panel no escribe.
- **Evidencia requerida:** respuesta y pruebas HTTP para staff,
  lector, sin sesión y sin permiso, conteos completos/incompletos,
  consulta sin cargas, enlaces conservados, suite y checks; informar
  qué no demuestra la base temporal. No cargar XLSX en piloto.

#### Evidencia de V03 — 28-dic-2026

- `.venv/bin/python src/manage.py test honda_operacion.test_panel -v 2`
  pasó **16/16** en SQLite en memoria. Se comprobó HTTP 200 para
  personal y lector, 403 sin permiso y 302 sin sesión. Solo el personal
  activo vio HUB sin cifras y «Actualizar Recepción». Se conservaron los
  enlaces de consulta y carga autorizados y las diez fuentes de V02.
- Con los crudos del 21 y 22, el cierre diario del 22 mostró picking
  950 y packing 770 sin hora. Recepción conservó plan 12882, avanzado
  8075, pendiente 4807, creación 489, reposición 529 y pendiente de
  reposición 602 al añadir un parcial de prueba del 23. Se verificaron el
  aviso sin cifras parciales, los vacíos y los fallos aislados. En otro
  caso Local eligió 10:30 del 21 con sus metas, proyecciones y reales
  frente al diario del 22 y descartó un conjunto sin intento. Una Base
  adjunta a una hora no abrió un diario de Recepción.
- El cliente de Django capturó solo `SELECT` en GET de `/` y de
  `/tablero/cargar/?modo=recepcion` y en los POST rechazados al omitir
  cada crudo, omitir fecha o enviar hora. Los cinco crudos sin Base
  fueron aceptados. La ruta habitual siguió admitiendo entregas parciales
  y Base aparte. La búsqueda diaria comparte `leer_corte_diario` con
  `obtener_corte` para evitar abrir una transacción SQLite `IMMEDIATE`
  en el inicio. TABLERO conserva sus cálculos y su envoltura atómica.
- `.venv/bin/python src/manage.py test honda_operacion` pasó **186/186**
  en base temporal, incluida la comprobación de migraciones pendientes
  de generar. `.venv/bin/python src/manage.py check` y
  `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
  terminaron sin incidencias. `git diff --check` pasó.
- `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`
  leyó 392, 1866 y 1773 filas, respectivamente.
- `PYTHONPATH=src DJANGO_SETTINGS_MODULE=honda_operacion.settings .venv/bin/python -B -`
  con `Connection.backup()` desde `mode=ro&immutable=1` a `:memory:`
  y sesión de prueba solo en la copia. El operador obtuvo HTTP 200 en
  `/` con 30 consultas `SELECT`, las ocho cifras del 22, Base pendiente,
  cierre sin hora y enlace de actualización. `shasum -a 256 productividad_piloto.sqlite3`
  antes y después dio `89f0ce37ad59d60d4b5a05da7aeb7ade14e5757ab22233c1d55cf657bc95ed01`.
- **Límites.** Se verificaron respuestas HTTP y HTML con el cliente de
  Django. Quedan sin comprobar la apariencia y el foco en navegador,
  el ingreso real y una serie horaria operativa. No se escribió en el
  piloto ni se implementaron T14 o V04.

#### Corrección de la revisión de V03 — R14

La revisión de `3fe06a2` detectó que Local diario heredaba la fecha
máxima de importación de Recepción. Ahora usa el último evento del centro
3001 que referencia la versión activa de su reporte. Si falta ese evento,
muestra «Fecha de importación sin confirmar».

La prueba HTTP registra una importación posterior de RESUMEN EXPORTACION
del mismo corte. Recepción pasa al 24/12 y Local conserva el 22/12.
También comprueba el texto visible cuando falta el historial del 3001.
`.venv/bin/python src/manage.py test honda_operacion.test_panel` pasó
17/17 y `.venv/bin/python src/manage.py test honda_operacion` pasó 187/187.
Se repitieron ambos `check`, el control de MOVIMIENTOS (392, 1866 y
1773 filas) y `git diff --check`, todos conformes. El GET sobre la copia
en memoria del piloto devolvió HTTP 200 con 33 SELECT y las ocho cifras
del 22. Se mantienen los límites de verificación indicados arriba.
La corrección queda pendiente de revisión independiente.

#### Segunda corrección de la revisión de V03

La revisión de `ea5691b` detectó dos bloqueos. Local diario dependía del
resumen final de Recepción y un fallo de su fecha de importación ocultaba
ambas tarjetas. Ahora cada área consulta el último diario completo y
obtiene su propia fecha de importación. La plantilla muestra el plan
calculado igual a cero y reserva «sin plan» para un valor ausente.

Se añadieron dos regresiones HTTP con cortes completos en base temporal.
Una provoca un fallo exclusivo de la importación de Recepción y comprueba
que Local conserva su fecha, su importación, el 950/770 y el estado diario.
La otra usa un crudo de exportación con plan cero y comprueba el cálculo
de TABLERO y el cero publicado en el HTML.

- `.venv/bin/python src/manage.py test honda_operacion.test_panel`
  pasó 19/19.
- `.venv/bin/python src/manage.py test honda_operacion` pasó 189/189
  en base temporal.
- `.venv/bin/python src/manage.py check` y
  `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
  terminaron sin incidencias.
- `.venv/bin/python src/manage.py makemigrations --check --dry-run`
  informó que no hay cambios.
- `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`
  leyó 392, 1866 y 1773 filas.
- `PYTHONPATH=src DJANGO_SETTINGS_MODULE=honda_operacion.settings .venv/bin/python -B -`
  verificó una copia en memoria del piloto desde conexión de solo lectura.
  GET respondió HTTP 200 con 46 SELECT y las ocho cifras del 22.
  Se reprodujo el fallo de importación de Recepción y Local conservó
  950/770 como cierre diario.
- `git diff --check` pasó. La huella del piloto sigue en
  `89f0ce37ad59d60d4b5a05da7aeb7ade14e5757ab22233c1d55cf657bc95ed01`.

Se mantienen los límites de comprobación visual, ingreso real y serie
horaria operativa. La corrección espera revisión independiente.

#### Tercera corrección de la revisión de V03 — aislamiento del cálculo

La revisión de `0f5c5e4` detectó que Local diario seguía llamando al cálculo
completo de TABLERO, incluidas las cifras de Recepción. Se añadió
`tablero.resultado_local_diario`, que verifica la existencia de los cinco
crudos aceptados y aplica `reparto_local` al reporte 3001 vigente y su Base.
La selección del diario de Local consulta ese resultado por fecha de cierre.
Así, un error en el conteo de Exportación o en el detalle de Packing deja
visible el cierre válido de Local.

La regresión HTTP con los crudos 21/22 provoca un ValueError en `conteo`
y otro en `packing_vigente`. En ambos casos Recepción muestra el aviso
y Local conserva el corte 22, 950/770, su importación y «sin carga horaria».
GET sigue ejecutando solo SELECT.

- `.venv/bin/python src/manage.py test honda_operacion.test_panel`
  pasó 20/20.
- `.venv/bin/python src/manage.py test honda_operacion` pasó 190/190
  en base temporal.
- `.venv/bin/python src/manage.py check` y
  `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
  pasaron sin incidencias.
- `.venv/bin/python src/manage.py makemigrations --check --dry-run`
  terminó sin cambios.
- `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`
  leyó 392, 1866 y 1773 filas.
- `PYTHONPATH=src DJANGO_SETTINGS_MODULE=honda_operacion.settings .venv/bin/python -B -`
  verificó una copia en memoria del piloto creada desde conexión de solo
  lectura. El GET normal respondió HTTP 200 con 39 SELECT y las ocho
  cifras esperadas. Al provocar ValueError en el conteo de Exportación,
  respondió HTTP 200 con 35 SELECT, aviso de Recepción y el cierre diario
  de Local del 22 con 950/770.
- `git diff --check` pasó. La huella del piloto permaneció en
  `89f0ce37ad59d60d4b5a05da7aeb7ade14e5757ab22233c1d55cf657bc95ed01`.

Se mantienen los límites de comprobación visual, ingreso real y serie
horaria operativa. La corrección espera revisión independiente.

#### Cuarta corrección de la revisión de V03 — versión e importación de Local

La revisión de `8d76835` detectó una segunda selección del 3001 activo
después de calcular los reales. Una corrección confirmada entre esas
lecturas podía mezclar las cifras anteriores con la importación nueva.
`resultado_local_diario` obtiene ahora el historial usando el identificador
del reporte que produjo sus reales y entrega esa importación en el mismo
resultado. El panel consume ese resultado.

La regresión HTTP intercala una corrección después de calcular el 950 y
antes de consultar su historial. El GET conserva 950 con la importación
del 24/12 y el siguiente muestra 951 con la del 28/12.

- `.venv/bin/python src/manage.py test honda_operacion.test_panel`
  pasó 21/21.
- `.venv/bin/python src/manage.py test honda_operacion` pasó 191/191
  en base temporal.
- `.venv/bin/python src/manage.py check` y
  `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
  terminaron sin incidencias.
- `.venv/bin/python src/manage.py makemigrations --check --dry-run`
  terminó sin cambios.
- `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`
  leyó 392, 1866 y 1773 filas.
- `PYTHONPATH=src DJANGO_SETTINGS_MODULE=honda_operacion.settings .venv/bin/python -B -`
  reprodujo el intercalado sobre una copia SQLite temporal del piloto
  creada desde conexión de solo lectura. Una segunda conexión confirmó la
  corrección del reporte y su evento entre el cálculo y la consulta del
  historial. El GET intercalado conservó 950 y 24/12 y el siguiente
  mostró 951 y 28/12. El GET normal respondió HTTP 200 con 37 SELECT.
- `git diff --check` pasó. La huella del piloto permaneció en
  `89f0ce37ad59d60d4b5a05da7aeb7ade14e5757ab22233c1d55cf657bc95ed01`.

Se mantienen los límites de comprobación visual, ingreso real y serie
horaria operativa. La corrección espera revisión independiente.

#### Cierre formal de V03 — 28-dic-2026

Daniel solicitó expresamente el cierre formal de V03. Se registra su
aceptación de la implementación final `6d0c3c28def134f08bea737bbf8e19771ed0da09`.
Al iniciar el cierre, `main` y `origin/main` apuntaban a ese commit
y `git status --porcelain` estaba vacío.

La evidencia final registra 21 pruebas del panel y 191 de la suite,
ambos `check`, comprobación de migraciones y control de MOVIMIENTOS
conformes. Las regresiones cubren fechas independientes, cortes completos
e incompletos, plan cero, permisos, cargas rechazadas sin escritura,
aislamiento de errores y correspondencia entre cifras y versión ante una
corrección intercalada. Las pruebas sobre copias conservaron la huella
del piloto indicada arriba.

Las revisiones comunicadas identificaron bloqueos de trazabilidad,
estados y aislamiento, corregidos en la implementación final. El acta final de revisión
independiente queda pendiente de incorporar. La base del cierre es la
aceptación expresa de Daniel y la evidencia técnica registrada.

Quedan pendientes la apariencia y el foco en navegador, el ingreso real
y una serie horaria operativa. V04 conserva sus dependencias documentadas.
Este cierre actualiza el estado y la continuidad del trabajo.
`git diff --check` pasó para los cuatro documentos modificados.

### V04 — Incorporar HUB diario al inicio

- [ ] **Bloqueada:** v0.3 y TABLERO v0.6 ya están aprobadas; requiere V03
  revisada y mergeada, T14 revisada y mergeada. Una sola tarea en
  `task/panel-V04`; no adelantarla durante V03 o T14.
- **Fuente:** `spec.md` §2.1, R13–R16, C12, §7.9;
  TABLERO v0.6 R16–R18, C09–C10 y T14.
- **Alcance:** sustituir el estado sin datos de HUB del personal por
  total diario de líneas, fecha y diferencia con el día anterior
  confirmado; el enlace protegido «Actualizar HUB» abre el formulario
  de T14 para fecha y XLSX. No leer `Hub` de INGESTA como si fuera una
  carga HUB; mantener fuentes secundarias y los accesos anteriores.
- **No incluye:** cambios a reglas HUB, ingesta, permisos de lectores,
  proyecciones/horas, cargar datos reales ni migrar el piloto.
- **Hecho cuando:** con archivos aceptados del 21/22 en base temporal,
  staff ve 8368 y 8366/−2 según la fecha vigente; sin anterior ve
  «sin corte anterior» y sin archivo «sin cargar». Solo staff ve el
  botón, lectores ven Local/Recepción según D02 sin cifras HUB;
  errores de HUB no ocultan las otras áreas. Pasan pruebas de permisos,
  ausencia de escrituras en GET, ambos `check` y suite completa.
- **Evidencia requerida:** casos antes/después de T14 en fixture,
  enlace, accesos, vacíos, errores, suite, controles de crudos y límites
  de no haber publicado una serie horaria real.

## Rediseño de la maqueta v0.4 — tareas propuestas (borrador)

Estas tareas no están habilitadas. Cada una cita la sección de
[`docs/maqueta/Maqueta-Honda-Desempeno-General.html`](../../docs/maqueta/Maqueta-Honda-Desempeno-General.html)
que implementa y cómo se verificará, además de la prueba automática. Las cifras,
operarios, fechas y el selector `Vista de maqueta` de la maqueta son ejemplos,
no requisitos de datos.

### V05 — Shell y navegación principal

- [ ] **Bloqueada:** requiere spec v0.4 aprobada, D11 resuelta y V03/V04 sin
  regresión. Una sola tarea en `task/panel-V05`.
- **Fuente:** `spec.md` §2.2, R17, R19, C13; maqueta, cabecera con marca,
  `Vista de maqueta`, avatar y menú (`Turno`, `Histórico`, `Configuración`;
  lector solo `Histórico`).
- **Alcance:** adaptar `mp360.html`/`base.html` y estilos al shell de la
  maqueta; identidad real de la sesión, avatar, cierre de sesión y menú según
  el rol que defina D11. La marca o inicio vuelve a `/`. No se copia el
  selector `Vista de maqueta` ni se confía el rol al cliente; las escrituras
  siguen siendo POST protegidas. Mantener accesibles las rutas existentes
  conservadas desde «Fuentes y accesos» (D13/D15).
- **Sección de la maqueta:** cabecera y navegación principal; menú de roles
  `editor`/`lector` (solo como referencia de permisos).
- **No incluye:** inicio nuevo, pantallas internas de Turno/Histórico/
  Configuración, cambios de autenticación, permisos nuevos ni borrar vistas
  anteriores.
- **Hecho cuando:** con sesión real se ve la marca, identidad y cierre de
  sesión; cada rol ve solo la navegación aprobada; no existe el selector de
  demostración; GET no escribe; las rutas conservadas responden según permiso.
- **Verificación:** pruebas Django de sesión, permisos, enlaces y métodos HTTP
  (sin escrituras por GET); `test_panel` y suite completa; ambos `check`;
  contraste en navegador con la cabecera y menú de la maqueta, declarando los
  límites de la base temporal. D14 se aplicará al retiro posterior.

### V06 — Inicio operativo según maqueta

- [ ] **Bloqueada:** requiere V05, spec v0.4 aprobada; el botón `Cargar SAP`
  usa el formulario protegido existente o T19 cuando esté revisado. Una sola
  tarea en `task/panel-V06`.
- **Fuente:** `spec.md` §2.2, R18–R19, C14–C15; maqueta, vista `overview`
  (`Resumen mensual de despacho` y `Último corte operativo`) y tarjetas
  `local`/`recepcion`; `hub` solo con los estados aprobados por R13–R16.
- **Alcance:** reorganizar `/` con los dos bloques de la maqueta. El bloque
  mensual muestra estado pendiente de definición (D12), sin cifras, metas ni
  ejemplos; el bloque operativo reutiliza `panel.py`/`tablero.py` para Local y
  Recepción reales, con fecha, estado y corte completo, sin interpolar ni
  publicar parciales. Las tarjetas enlazan al destino existente o aprobado;
  `Cargar SAP` enlaza al formulario protegido y `Gestionar turno` no aparece
  hasta que exista Turno aprobado. Conservar «Fuentes y accesos» y sus enlaces.
- **Sección de la maqueta:** `Resumen mensual de despacho`, `Último corte
  operativo`, botones `Cargar SAP` y `Gestionar turno`, tarjetas y drill;
  tarjeta HUB solo como estado real o pendiente.
- **No incluye:** cálculo PBIX, modo demo, gráficos mensuales, pantalla Turno,
  reemplazo de `/local/` o `/recepcion/`, ni datos de ejemplo.
- **Hecho cuando:** con fixtures de cortes completos/incompletos Local y
  Recepción, cada tarjeta muestra solo datos reales y fecha correcta; lectores
  y editores ven las acciones aprobadas; `Resumen mensual` no publica cifras;
  los enlaces responden y no hay escritura por GET.
- **Verificación:** pruebas de vista y permisos en base temporal con los casos
  completos, incompletos, vacíos y error de un área; contraste en navegador con
  `overview` de la maqueta comprobando jerarquía, textos de estado, ausencia de
  cifras de ejemplo y ausencia del selector de demostración; suite y checks.

### V07 — Resumen mensual de despacho (PBIX)

- [ ] **Bloqueada:** requiere D12 resuelta, fuente y reglas aprobadas en
  TABLERO y T23 revisada. Una sola tarea en `task/panel-V07`.
- **Fuente:** `spec.md` §2.2, R18, C14; maqueta, `Resumen mensual de despacho`
  (`Local Lead`, `HUB Lead`, `Producción Local`, selector de mes y detalle
  diario), hoy con datos de ejemplo de `REPORTE HDP_V3.pbix`.
- **Alcance:** sustituir el estado pendiente por las tres tarjetas y el
  selector de mes solo cuando exista fuente, fórmula, período y validación
  aprobadas; conservar procedencia, estados sin dato y detalle diario asociado.
- **Sección de la maqueta:** bloque `Resumen mensual de despacho` y
  `detail-prod`/detalle diario mensual.
- **No incluye:** importar PBIX en el cliente, usar sus números de ejemplo,
  modo demo, ni convertir el PBIX en regla sin aprobación.
- **Hecho cuando:** los valores coinciden con los controles aprobados de la
  fuente real y se distingue sin dato de cero; el mes y el detalle concilian;
  sin fuente se conserva el estado pendiente y no hay cifras ilustrativas.
- **Verificación:** casos de control contra la fuente aprobada en base
  temporal, pruebas de meses vacíos y errores, y contraste en navegador con las
  tres tarjetas y el selector de la maqueta; documentar los límites de datos.

### V08 — Retiro verificado de componentes visuales heredados

- [ ] **Bloqueada:** requiere V05–V07 y las tareas de reemplazo TABLERO
  T17–T23 y PRODUCTIVIDAD P18–P21 revisadas, D14 resuelta y el destino de cada
  función de §5 del [inventario](../inventario_rediseno_maqueta.md) verificado.
  Una sola tarea en `task/panel-V08`.
- **Fuente:** `spec.md` R20, C15, D14; inventario §2 y §5; maqueta, shell y
  pantallas que sustituyen las vistas anteriores.
- **Alcance:** retirar solo plantillas, selectores, estilos y JS heredados sin
  uso una vez que cada función tiene destino verificado: bloques viejos de
  `acceso.html`, `local.html`, `recepcion.html`, `carga_tablero.html` y estilos
  exclusivos. No eliminar rutas, modelos, permisos, cálculos ni pantallas
  conservadas (técnicas, Productividad, login, admin).
- **Sección de la maqueta:** todas las pantallas nuevas que reemplazan a las
  heredadas; pie y diálogo solo si están implementados.
- **Hecho cuando:** cada función de §5 tiene prueba de acceso o pantalla de
  reemplazo; no quedan enlaces muertos ni funciones huérfanas; la suite, ambos
  `check` y la navegación real pasan.
- **Verificación:** búsqueda de referencias a plantillas/estilos retirados,
  pruebas de enlaces y regresiones de permisos; recorrido en navegador de cada
  superficie conservada; `git diff` acotado y suite completa. Sin base piloto
  se declara la evidencia como temporal.
