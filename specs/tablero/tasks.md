# Tareas — TABLERO (MVP e incremento Local)

**Spec:** [`spec.md`](spec.md), versión 0.5 **aprobada explícitamente
por Daniel el 23-dic-2026**.
La v0.6 para HUB diario fue **aprobada explícitamente por Daniel el
28-dic-2026**, limitada a líneas y diferencia con el día calendario
anterior para personal autorizado. T14 está habilitada para código,
sin permiso para escrituras en el piloto.
T01–T07 documentan el MVP v0.4 aprobado explícitamente por Daniel
el 21-dic-2026; T08–T12 se implementan una por sesión, respetando
sus dependencias y sin adelantar la tarea siguiente. El enfoque técnico está en
[`spec.md#7-enfoque-técnico`](spec.md#7-enfoque-técnico).
**Estado:** T01–T04 revisadas con veredicto `APROBADO` y en `main`
(`5ef2391`, `457dec3`, `2303bc6` y `46dfc6a`). T04 recibió veredicto de
revisión y confirmación explícita de Daniel el 22-dic-2026; su commit ya estaba
en `main` antes de la revisión. El MVP está cerrado a nivel de desarrollo.
T05 (decisión operativa D02) y T06 (verificación en copia) recibieron
veredicto `APROBADO` el 22-dic-2026. Daniel aprobó explícitamente el
alcance de T06.1 (respaldo y migraciones del piloto original) y autorizó
esas escrituras el mismo día. T06.1 se ejecutó y recibió veredicto
`APROBADO`. Daniel autorizó después la escritura de cuentas de T07
en el piloto original. T07 tiene las cuentas aplicadas y queda abierta
para revisión independiente. Pasaron las pruebas HTTP simuladas en copia.
Faltan la activación segura de los lectores y la verificación del ingreso real.
El siguiente incremento planifica **solo Local**: packing MP `3001` sin sumar
`PACKING NUEVO`, maestra confirmada, meta diaria y proyecciones manuales,
cortes por hora y pantalla compacta. Recepción mantiene el MVP; HUB
queda para una especificación posterior. Ambos se contrastarán
después con `Seguimiento` en sus propios alcances, sin dar por
aprobadas fórmulas no conciliadas. No se habilitan cargas ni
escrituras al piloto por el solo hecho de redactar estas tareas.
T08 se revisó `APROBADO` retrospectivamente el 24-dic-2026 sobre
`b2785f3`, ya en `main`. T09 (`4e98b23`) y T10 (`43531dc`) recibieron
veredicto `APROBADO` el 24-dic-2026; ambos commits ya están en `main`,
pero las migraciones de T10 se probaron solo en bases temporales.
T11 (`44a63de`) recibió veredicto `APROBADO` el 24-dic-2026,
ya en `main`. T12 se implementó el 24-dic-2026 en `task/tablero-T12`;
Daniel confirmó su aprobación y merge a `main` (`a76ae73`).
No consta un acta de revisión independiente de T12 ni se autorizaron
escrituras en el piloto.
T07 permanece abierta para activación segura, ingreso real y
revisión independiente; este handoff no la cierra.
Daniel aprobó explícitamente T13 y autorizó la escritura de las migraciones
`0013` y `0014` en el piloto original el 24-dic-2026, en esta conversación.
La ejecución sigue condicionada a sus comprobaciones previas; la autorización
no incluye cargar datos ni modificar cuentas.
T13 se ejecutó en `main` (`029e24e`) y recibió revisión independiente
`APROBADO` el 24-dic-2026 para su alcance de migración; no acredita ingresos
HTTP reales ni una serie histórica horaria. T07 permanece abierta.
**Rediseño v0.9 (borrador):** propone T17–T23 para pantallas de área, modal
`Cargar SAP`, histórico de cortes y metas según la
[maqueta](../../docs/maqueta/Maqueta-Honda-Desempeno-General.html). Requieren
aprobación explícita de la spec v0.9 y de las decisiones D11–D13; no se
implementan en esta etapa. Ver el [inventario](../inventario_rediseno_maqueta.md)
y el [ADR 0003](../../docs/adr/0003-rediseno-maqueta.md).

## Resumen

| ID | Resultado | Depende de | Hecho cuando | Estado / evidencia |
| --- | --- | --- | --- | --- |
| T01 | Carga delgada de los cinco crudos y control de fórmulas | spec v0.4 aprobada; PRODUCTIVIDAD | Con la fecha 03-12-2026, los cinco crudos y `Base`, la carga queda completa y el cálculo devuelve los ocho números de control; repetir un archivo no duplica; falta un crudo se marca incompleto; el caso 02-12 da packing 581 según R10. | [x] Implementada 21-dic-2026. Revisada `APROBADO` y mergeada en `main` (`5ef2391`). |
| T02 | Pantalla Local y plan mensual | T01 | `/local/` muestra 429/570, plan mensual y `% avance`, listas por usuario con nombres de `Base`, «Sin asignar» cuando corresponda y las 47 filas del detalle de `PACKING NUEVO`; cambiar el plan recalcula sin tocar crudos. | [x] Implementada 21-dic-2026. Revisada `APROBADO` y mergeada en `main` (`457dec3`). |
| T03 | Pantalla Recepción y parámetros por factura | T01 | `/recepcion/` muestra plan 11531, avanzado 2464, pendiente 9067, creación 383 contra 02-12, reposición 627 y pendiente de reposición 402; la tabla por factura muestra `LC`, `LT`, `LP`, estatus, proveedor, tipo y observaciones; sin corte anterior muestra «sin corte anterior». | [x] Implementada 21-dic-2026. Revisada `APROBADO` y mergeada en `main` (`2303bc6`). |
| T04 | Accesos, permisos y regresión | T01–T03 | Sin sesión redirige al login; sin `ver_tablero` devuelve 403; solo `is_staff` carga o edita parámetros; `/` enlaza `/local/` y `/recepcion/`; no hay edición de valores y la suite completa sigue pasando. | [x] Implementada 21-dic-2026; revisión `APROBADO` y confirmación de Daniel 22-dic-2026. En `main` (`46dfc6a`). |
| T05 | Definir responsable de los parámetros (D02) | Confirmación de Daniel | Identificados quién mantiene el plan mensual y quién mantiene `LC`, tipo de transporte y observaciones por factura; decisión y forma de habilitar su acceso registradas sin inventar cuentas. | [x] Decisión documentada y revisión documental `APROBADO`, 22-dic-2026. No se habilitaron cuentas. |
| T06 | Verificar integración de TABLERO en copia del piloto | Spec v0.4 y alcance aprobados; T01–T04 | Migraciones y flujo de TABLERO comprobados en copia aislada, con evidencia de estado y huella del piloto original antes/después; incidencias y límites documentados. | [x] Ejecutada en copia y revisada `APROBADO` el 22-dic-2026. No valida despliegue real. |
| T06.1 | Respaldar y migrar el piloto original | T06 revisada; autorización expresa para migrar el original | Respaldo externo a Git, íntegro y recuperable antes de escribir; migraciones pendientes aplicadas solo al piloto original identificado; datos previos conservados y evidencia posterior registrada. | [x] Ejecutada el 22-dic-2026; revisión `APROBADO` y confirmación explícita de Daniel. Respaldo conservado, 7 migraciones aplicadas, 0 pendientes. |
| T07 | Habilitar cuentas operativas y de consulta | T05 y T06.1 revisadas; autorización específica para escribir cuentas | Alberto puede cargar y editar parámetros desde la web con su cuenta existente; Ricardo y Anderson solo ven Local y Recepción con sus cuentas individuales, sin otros permisos ni módulos. | [ ] Cuentas aplicadas, permisos verificados en el original y HTTP simulado conforme en copia el 22-dic-2026. Pendientes activación segura de lectores, ingreso real y revisión independiente. |
| T08 | Separar packing SAP de `PACKING NUEVO` en Local | v0.5 aprobada | Local calcula packing y reparto por colaborador solo desde MP `3001`; el 21-12 da 1123, el 22-12 770, el 02-12 572 y el 03-12 570; no se pierden archivos ni cambia Recepción. | [x] Implementada el 23-dic-2026 (`b2785f3`); revisión retrospectiva `APROBADO` el 24-dic-2026, ya en `main`. |
| T09 | Conciliar colaboradores con `Base` diaria | T08 revisada; v0.5 aprobada | Las tablas del 21 concilian con `Base` de ese día; las del 22 suman 950/770 desde SAP + `Base` del 22 y documentan que la tabla de picking del libro suma solo 693, sin ajustar ni asumir personas del 21. | [x] Implementada el 24-dic-2026 (`4e98b23`); revisión `APROBADO` el 24-dic-2026, ya en `main`. |
| T10 | Componentes de meta y proyecciones manuales con historial | v0.5 aprobada; inspección de parámetros existentes | Alberto ingresa `2W`, `4W` y `OLVA` para cada indicador (total = suma), edita meta y solo las horas necesarias para una fecha, y consulta versiones anteriores; las proyecciones iguales del libro del 22 fueron un descuido, no un patrón a copiar. | [x] Implementada el 24-dic-2026 (`43531dc`); revisión `APROBADO` el 24-dic-2026, ya en `main`. Migración no aplicada al piloto. |
| T11 | Registrar conjuntos y reales por hora | D03 resuelta; v0.5 aprobada | Fecha/hora de extracción elegidas, **cinco crudos obligatorios por hora**, versiones por hora con archivos SAP íntegros, repetición idempotente y horas sin carga vacías; Recepción y datos heredados sin alteración. | [x] Implementada el 24-dic-2026 (`44a63de`); revisión `APROBADO` el 24-dic-2026, ya en `main`. Migración solo en base temporal. |
| T12 | Vista compacta y evolución horaria de Local | T08–T11 | Pantalla distingue meta, proyección y real para cada hora cargada, presenta ambas tablas por colaborador y omite el detalle extenso de transporte; permisos existentes y Recepción sin regresión. | [x] Implementada el 24-dic-2026 (`a76ae73`), aprobada y mergeada en `main` según confirmación de Daniel. Sin acta de revisión independiente documentada. |
| T13 | Preparar y aplicar `0013` y `0014` al piloto original | T10–T11 revisadas, código en `main`; T13 y escritura de ambas migraciones aprobadas el 24-dic-2026 | Estado y plan verificados; respaldo recuperable y ensayo conforme en copia; migraciones previstas aplicadas y datos previos preservados en el original, con comprobaciones posteriores. | [x] Ejecutada en el original el 24-dic-2026 (`029e24e`); revisión independiente `APROBADO` para migración y conservación de datos. Sin prueba de ingreso real ni serie horaria. |
| T14 | Archivar y resumir HUB diario | Aprobación explícita de v0.6, incluidas R16–R18 y el alcance mínimo D08 | Se archivan XLSX y versiones por fecha con intentos; HUB 21 da 8368, HUB 22 da 8366 y −2 con ambos días; sin anterior se indica faltante, sin alterar Local/Recepción ni lectores. | [ ] Habilitada por aprobación expresa del 28-dic-2026; sin autorización de escritura en el piloto. |
| T15 | Consultar líneas pendientes de packing por corte en Local | v0.7 y recorte aprobado; `PACKING NUEVO` y cálculo existente | Cumple C14 con tres XLSX de control, procedencia y estados sin cambiar ingesta ni métricas vigentes. | [x] Cerrada el 29-dic-2026 con revisión `APROBADO`; integrada en `main` local (`ffc93dd`). |
| T16 | Visualizar acumulados y variación de picking y packing por corte | v0.8 aprobada; T11, T12 y T15 integradas; documentación en `main` limpio | Cumple C15 con la serie de cortes fijos y controles aislados. | [x] Implementada por Codex el 30-dic-2026 (`5383f01`); revisada `APROBADO` por OpenCode e integrada en `main`. D10 operativa pendiente. |
| T17 | Pantalla de Local y detalle diario según maqueta | v0.9 aprobada; PANEL V05; T12, T15 y T16 revisadas | Local muestra snapshot, estados y series reales, conserva evolucion horaria, tablas, pendientes y plan; detalle diario solo con cortes reales y sin cifras de ejemplo. | [ ] Bloqueada por aprobación de v0.9 y D11. |
| T18 | Pantalla de Recepción y detalle diario según maqueta | v0.9 aprobada; PANEL V05; T03 revisada | Recepción muestra seis cifras, completitud y planificacion por factura; conserva estados `sin corte anterior`/`Base pendiente`; detalle diario real sin publicar parciales. | [ ] Bloqueada por aprobación de v0.9 y D11. |
| T19 | Modal `Cargar Excel SAP` según maqueta | v0.9 aprobada; T17/T18 o acceso al formulario; D11 | Local por hora y Recepción diaria con fecha, hora, cinco crudos y Base opcional; mismas validaciones, permisos, rechazo atomico e historial; GET no escribe. | [ ] Bloqueada por v0.9 y decisión de integración. |
| T20 | Histórico de cortes y archivos de origen | v0.9 aprobada; D11 resuelta; T17/T18 | Lista solo cortes/cargas/archivos reales, expande archivos por corte, muestra fecha/hora/estado y conserva permisos; sin nombres inventados. | [ ] Bloqueada por D11. |
| T21 | `Configuración → Metas del área` | v0.9 aprobada; D12 resuelta; T10 revisada | Edita solo Local con componentes, meta, excepciones y proyecciones de `metas_local.py`, guarda por POST con permiso, registra `CambioLocal` y conserva admin hasta verificar. | [ ] Bloqueada por D12. |
| T22 | Pantalla HUB según maqueta | T14 revisada y decidido su alcance de pantalla; v0.9 aprobada | Muestra solo resumen diario real aprobado de v0.6 o estado de pendiente; sin resumen/detalle diario ni cifras de ejemplo; permisos conservados. | [ ] Bloqueada por T14 y decisión de datos. |
| T23 | Resumen mensual de despacho PBIX | D13 resuelta; fuente y reglas aprobadas | Tarjetas, selector de mes y detalle diario usan la fuente aprobada con controles; sin modo demo ni cifras ilustrativas; estados sin dato explícitos. | [ ] Bloqueada por D13. |

## Detalle de tareas

### T01 — Carga de cinco crudos y control de fórmulas

- [x] Habilitada e implementada el 21-dic-2026 en `task/tablero-T01`.
  Pendiente de revisión por OpenCode.
- **Fuente:** `spec.md` R01, R02, R04, R05, R07, R08, R10, R11 y C01; §6 y §7.2–§7.3.
- **Alcance:**
  - Crear `ArchivoTablero` (`tipo`, `nombre`, `sha256` único, `filas` JSON con
    procedencia por archivo, hoja, fila y columna) y `CargaTablero` (`archivo`,
    `corte`, `usuario`, `registrada_en`, `repetida`). Añadir el permiso
    `ver_tablero` en la migración siguiente a la última aplicada y otorgarlo al
    grupo «Administrador de productividad» existente, como en `0008`.
  - Implementar `carga_tablero.py` con `/tablero/cargar/`, solo para
    `is_staff`: fecha de corte, los cinco crudos (`3001`, `3005`,
    `PACKING NUEVO`, `PENDIENTES`, `RESUMEN EXPORTACION`) y `Base` opcional
    (se reutiliza la última `Base` aceptada si ya existe). Validar XLSX con el
    límite y el lector existentes; un error de encabezado o celda rechaza toda
    la carga completa e identifica archivo, hoja y celda.
  - Leer `3001` y `3005` con `productividad.leer_reporte_sap` y guardarlos en
    `CierreProductividad`/`ReporteProductividad` sin duplicar filas ni crear
    un segundo almacén; reutilizar la función de clasificación MP de PRODUCTIVIDAD
    con la regla R11 de TABLERO y no exigir un `Seguimiento` diario.
    Leer `PACKING NUEVO`, `PENDIENTES`,
    `RESUMEN EXPORTACION` y `Base` en `ArchivoTablero`, conservando códigos y
    documentos como texto y la fecha serial solo para presentación.
  - Crear `tablero.py` con las lecturas y los cálculos fijos de §6: Local
    (picking/packing real, listas por persona, detalle por transporte) y
    Recepción (plan, avanzado, pendiente, creación contra el corte anterior
    con `RESUMEN EXPORTACION`, reposición y pendiente de reposición). Aplicar
    R10 a `PACKING NUEVO`: excluir solo filas sin fecha de creación, usuario de
    cierre vacío con `% Avance = 100`, o usuario de cierre `SP0...`; calcular
    `LINEASPENDIENTES` por fila y truncarla a entero; usar
    `Total repuestos - LINEASPENDIENTES` como líneas avanzadas. Extender la
    lectura de `Base` para `H:I` sin cambiar la salida actual de `leer_base`.
  - Agregar el comando `control_tablero` para comprobar el último corte
    completo contra los ocho números de control del 03-12 y el caso 02-12
    (packing 581). La comprobación se ejecuta con los archivos reales; no es
    una pantalla ni una tarea periódica.
  - Si falta alguno de los cinco crudos, registrar el estado «carga
    incompleta» con la lista de faltantes y no devolver totales parciales. Si
    falta `Base`, mantener los totales y marcar «Base pendiente».
- **No incluye:** parámetros de admin, pantallas `/local/` o `/recepcion/`,
  enlaces desde el inicio, selector histórico, gráficos, exportación, KPI
  genéricos, snapshots, calendario o integración SAP.
- **Depende de:** aprobación explícita de `spec.md` v0.4, incluida R11, y de
  PRODUCTIVIDAD.
- **Hecho cuando:** con los archivos del 03-12 y `Base`, la carga es completa y
  el cálculo coincide con 429, 570, 11531, 2464, 9067, 383, 627 y 402; repetir
  un archivo con el mismo SHA-256 no duplica filas ni cambia números; una
  versión corregida del mismo corte y tipo queda vigente conservando el intento
  anterior; falta un crudo se muestra como carga incompleta sin totales
  parciales; el caso 02-12 da 581 con R10.
- **Evidencia (21-dic-2026):**
  - `spec.md` v0.4 R11 formaliza la confirmación explícita de Daniel del
    21-dic-2026 de que `SPT09567` pertenece a Kits hasta que se confirme lo
    contrario. La exclusión se aplica en las cargas de TABLERO, incluidas las
    fechas nuevas; las correcciones individuales siguen por corte.
  - Migración `0010_tablero`: modelos `ArchivoTablero` y `CargaTablero`, permiso
    `ver_tablero` otorgado al grupo existente y campo SHA-256 en el almacén de
    PRODUCTIVIDAD. Los reportes anteriores conservan sus versiones; al recibir
    un archivo con el mismo nombre y filas de origen se registra la huella de
    esa carga en la versión existente. Los crudos restantes guardan las celdas
    originales con sus coordenadas y huella de archivo. Las faltas se derivan
    de los archivos vigentes del corte; la Base se reutiliza por corte.
  - Comparación con `produccion.py` y `usuarios.py`: se conservan las filas SP y
    Kits y los totales publicados según PRODUCTIVIDAD; las asignaciones salen
    de `Base!A:C` y `Base!H:I`. Frente a `despacho_3001.py`, se aplicaron los tres
    filtros aprobados por Daniel en R10 y el truncamiento de `LINEASPENDIENTES`
    por fila. En 02-12 se conservaron 57 filas, con 9 líneas avanzadas y packing
    581 (SAP 572); en 03-12 se conservaron 47 filas y packing 570. No se consultó
    `ZLP_99`. `despacho_3005.py` solo es antecedente del truncamiento.
  - `.venv/bin/python src/manage.py test honda_operacion.test_tablero` — 12
    pruebas, OK. Cargas HTTP reales, repetición y corrección de ambos almacenes,
    reutilización de cierre, faltantes, Base pendiente, alias ambiguos,
    creación, controles R10, procedencia, rechazo atómico, permisos y CSRF.
  - `.venv/bin/python src/manage.py test honda_operacion` — 127 pruebas, OK.
  - `.venv/bin/python src/manage.py check` — sin incidencias.
  - `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
    — sin incidencias.
  - `.venv/bin/python src/manage.py makemigrations --check --dry-run` — sin
    cambios pendientes.
  - `.venv/bin/python src/manage.py control_tablero --data-dir data` — control
    correcto con XLSX reales: 02-12 packing 581; 03-12 picking 429, packing
    570, plan 11531, avanzado 2464, pendiente 9067, creación 383, reposición
    627 y pendiente de reposición 402.
  - `git diff --check` — sin incidencias.
  - Persistencia, migración y permisos verificados con SQLite temporal de
    pruebas. Integración en la base piloto real pendiente de revisión; no se
    aplicaron migraciones ni cargas sobre ella.
  - Corrección B1 de revisión (21-dic-2026). La carga de crudos sin `3001` ni
    `3005` conserva los cuatro archivos de TABLERO y sus cuatro cargas, muestra
    «carga incompleta» y deja `CierreProductividad`, `ReporteProductividad` y
    `CargaProductividad` en cero. El POST solo con fecha deja también en cero
    los archivos y cargas de TABLERO. Las dos pruebas de regresión reproducían
    B1 antes de la corrección; al aportar después ambos reportes SAP, el corte
    pasa a completo y registra un cierre, dos reportes y una carga.
  - Revalidación de B1: `.venv/bin/python src/manage.py test honda_operacion.test_tablero`
    (14 pruebas, OK); `.venv/bin/python src/manage.py test honda_operacion`
    (129 pruebas, OK). Ambos `check`, normal y `--settings=honda_operacion.settings_ensayo`,
    sin incidencias. `control_tablero --data-dir data` mantiene los ocho números
    del 03-12 y packing 581 del 02-12; `git diff --check`, sin incidencias.
    Pruebas con SQLite temporal, sin cargas en la base piloto real.

### T02 — Pantalla Local y plan mensual

- [x] Implementada el 21-dic-2026 en `task/tablero-T02`. Revisada `APROBADO`
  y mergeada en `main` (`457dec3`).
- **Fuente:** `spec.md` R02, R03, R05, C02 y §6.1; `data/Seguimiento
  03-12-2026.xlsx`.
- **Alcance:**
  - Crear `ParametroLocal` (`periodo` único, `plan_picking`, `plan_packing`) y
    registrarlo en el admin de Django. El plan se edita aparte y no modifica
    ni vuelve a cargar los crudos.
  - Crear `/local/` con `local.html`, solo lectura, para usuarios con
    `ver_tablero` (o `is_staff`): picking real 429, packing real 570, plan
    mensual y `% avance` de cada indicador; listas de picking y packing por
    usuario con el nombre resuelto por `Base` y «Sin asignar» cuando no haya
    una única persona; detalle de las 47 filas de `PACKING NUEVO` del 03-12
    con las columnas de §6.1.
  - Mostrar «sin plan» si no hay plan mensual, «Base pendiente» si falta la
    maestra y «carga incompleta» con faltantes si el corte no está completo.
    Cambiar el plan en admin recalcula solo la vista.
- **Decisiones confirmadas por Daniel (21-dic-2026):**
  - **`ParametroLocal.periodo`:** `CharField(max_length=7)` con formato
    `YYYY-MM` (ej. `2026-12`), único; la vista lo deriva del corte con
    `corte.strftime("%Y-%m")`. `plan_picking` y `plan_packing` son enteros
    positivos; `0` o vacío significa «sin plan». Se usa el mismo formato para
    el `periodo` de `ParametroFactura` en T03.
  - **«Último corte aceptado» (R09):** el máximo `corte`/`fecha_operativa` de
    la unión de `CargaTablero.corte` y `CierreProductividad.fecha_operativa`.
    Sin ningún corte cargado se muestra «sin corte cargado», sin totales. Si
    el último corte está incompleto se muestra «carga incompleta» con sus
    faltantes y sin totales parciales.
  - **Admin de Django:** habilitar el admin mínimo (`django.contrib.admin` y
    `django.contrib.messages`, `MessageMiddleware`, los tres context
    processors de admin en `settings.py` y `settings_ensayo.py`, `admin/` en
    `urls.py` y `admin.py`). Un `ModelAdmin` de `ParametroLocal` permite ver,
    agregar y cambiar a cualquier usuario activo con `is_staff`; no se crean
    roles ni grupos nuevos. El login del admin ya exige `is_staff`. Los
    estáticos del admin pueden quedar sin CSS/JS si no se sirven; no bloquea
    el «Hecho cuando». D02 (quién mantiene el plan) sigue pendiente como
    decisión operativa.
- **No incluye:** editar valores o fórmulas desde la pantalla, catálogo de KPI,
  gráficos, histórico, exportación, N+1/SLA, metas por trabajador ni rankings.
- **Depende de:** T01.
- **Hecho cuando:** `/local/` del 03-12 muestra los números y listas indicados,
  el detalle contiene las 47 filas, los nombres de `Base` aparecen o se marcan
  «Sin asignar», y modificar el plan actualiza `% avance` sin cambiar los crudos.
- **Evidencia (21-dic-2026):**
  - Migración `0011_parametro_local` desde `0010_tablero`: período único con
    validación YYYY-MM, planes enteros no negativos y opcionales. Edición en
    el admin de Django habilitada para staff activo, sin grupos nuevos.
  - `/local/` reutiliza `tablero.obtener_corte()` y el cálculo de T01, basado en
    `produccion.py`, `usuarios.py` y `despacho_3001.py` según §7.3 y R10/R11.
    Con cinco crudos más Base del 03-12, muestra 429 picking, 570 packing,
    las listas por persona (incluido «Sin asignar») y las 47 filas de detalle
    con las 14 columnas de §6.1. Se conservan las fechas de presentación de T01.
  - Alta de planes 858 y 760 en el admin: avances de 50% y 75%. Cambio de
    planes a 429 y 1140: avances de 100% y 50%. La comparación de filas
    completas de `ArchivoTablero`, `CargaTablero`, `CierreProductividad`,
    `ReporteProductividad` y `CargaProductividad` antes y después del cambio
    y las consultas confirmó igualdad de origen, huellas, totales e historial.
  - Pruebas HTTP de los estados «sin plan» (ausente, 0 y vacío, por indicador),
    «Base pendiente» con totales, «carga incompleta» con faltantes sin totales
    parciales y «sin corte cargado». Se verifica que el máximo de la unión
    selecciona tanto un corte posterior de crudos no SAP como uno de cierre
    heredado sin CargaTablero. Acceso, solo lectura, permisos y validación
    del admin comprobados.
  - `.venv/bin/python src/manage.py test honda_operacion.test_tablero` — 22
    pruebas, OK.
  - `.venv/bin/python src/manage.py test honda_operacion` — 137 pruebas, OK.
  - `.venv/bin/python src/manage.py check` — sin incidencias.
  - `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
    — sin incidencias.
  - `.venv/bin/python src/manage.py makemigrations --check --dry-run` — sin
    cambios pendientes.
  - `.venv/bin/python src/manage.py control_tablero --data-dir data` — control
    correcto con XLSX reales: 02-12 packing 581; 03-12 picking 429, packing
    570, plan 11531, avanzado 2464, pendiente 9067, creación 383, reposición
    627 y pendiente de reposición 402.
  - `git diff --check` — sin incidencias.
  - Migraciones, persistencia, permisos y admin probados con SQLite temporal;
    integración real pendiente de revisión. No se aplicaron migraciones ni
    cargas a la base piloto. Los estáticos del admin quedan sujetos a la
    configuración de servicio existente, según la decisión de T02.

### T03 — Pantalla Recepción y parámetros por factura

- [x] Implementada el 21-dic-2026 en `task/tablero-T03`. Revisada `APROBADO`
  y mergeada en `main` (`2303bc6`).
- **Fuente:** `spec.md` R02, R03, R05, R09, C03 y §6.2; `RESUMEN EXPORTACION`,
  `PENDIENTES` y `Seguimiento` del 02-12 y 03-12.
- **Alcance:**
  - Crear `ParametroFactura` (`periodo`, `factura`, `lc`, `tipo_transporte`,
    `observaciones`, único por período y factura) y registrarlo en el admin de
    Django. `factura` se conserva como texto.
  - Crear `/recepcion/` con `recepcion.html`, solo lectura, para usuarios con
    `ver_tablero` (o `is_staff`): plan del mes 11531, avanzado 2464, pendiente
    9067, creación 383 contra el corte anterior 02-12, reposición 627 y
    pendiente de reposición 402.
  - Mostrar la tabla de planificación por factura con los datos del resumen y
    los parámetros administrados: `LC`, `LT`, `LP = LC - LT`, estatus (`3` si
    `LP = 0`, `2` si `LT > 0`, `1` en otro caso), proveedor, tipo de transporte
    y observaciones. Sin `LC`, mostrar «sin LC» y no calcular `LP`.
  - Mostrar «sin corte anterior» cuando no exista un corte previo con
    `RESUMEN EXPORTACION`, «carga incompleta» con faltantes cuando corresponda
    y «sin plan» cuando no haya plan.
- **Decisiones confirmadas por Daniel (21-dic-2026):**
  - **`ParametroFactura` y admin:**
    - `periodo`: `CharField(max_length=7)` con la validación `YYYY-MM`; único
      junto con `factura` mediante `UniqueConstraint`, no único por sí solo.
    - `factura`: `CharField(max_length=100)`, texto exacto que conserva
      espacios exteriores y ceros iniciales (R07); el formulario del admin no
      recorta espacios (`strip=False`) y la búsqueda contra
      `RESUMEN EXPORTACION!C` es por igualdad exacta.
    - `lc`: `PositiveIntegerField(null=True, blank=True)`; solo nulo o vacío
      significa «sin LC»; `0` es un LC numérico válido.
    - `tipo_transporte`: `CharField(max_length=50, blank=True)`, texto libre
      sin catálogo ni `choices`.
    - `observaciones`: `TextField(blank=True)`.
    - Registrar `ParametroFactura` en el admin con el patrón de T02: cualquier
      usuario activo con `is_staff` puede ver, agregar y cambiar; borrado
      deshabilitado; no se crean roles ni grupos nuevos. Los estáticos del
      admin siguen sin servirse.
  - **Estados de la tabla y del plan:**
    - Sin `LC`: mostrar «sin LC» en `LC`; `LT` conserva
      `Lineas Ingresadas` del crudo; `LP` y estatus se muestran como «—» y no
      se calculan.
    - Con `LC`: `LT = Lineas Ingresadas` de la factura; `LP = LC - LT`;
      estatus en este orden: `3` si `LP = 0`, `2` si `LT > 0`, `1` en otro
      caso.
    - **Sin plan:** si `resultado["plan_mes"] == 0`, mostrar «sin plan» en
      lugar de `0`; los demás números y la tabla siguen visibles. Si el corte
      está incompleto prevalece «carga incompleta» sin totales.
  - **Tabla de planificación:** columnas del libro `Recepcion`: factura (`C`),
    OC (`D`), fecha inicio (`M` formateada), fecha fin (`N` formateada), `LC`,
    `LT` (`I`), `LP`, estatus, proveedor (`G`), tipo de transporte y
    observaciones; además `Cant. Líneas` (`H`), `Líneas Ingresadas` (`I`),
    `Ctd.Ln. Pendientes` (`J`), `Cant. Pedido` (`O`), `Cant. Entregado` (`P`)
    y `Cant. por entregar` (`Q`). Reutilizar `obtener_corte()`,
    `ultimo_corte()` y `resultado["facturas"]`; no duplicar fórmulas.
- **No incluye:** edición de valores o fórmulas desde la pantalla, catálogo de
  KPI, gráficos, histórico, exportación ni integración SAP.
- **Depende de:** T01.
- **Hecho cuando:** `/recepcion/` del 03-12 con 02-12 cargado muestra los seis
  números de control de Recepción y la tabla de planificación por factura con
  `LC`, `LT`, `LP` y estatus correctos; la ausencia de corte anterior se muestra
  como estado; cambiar parámetros actualiza la tabla sin tocar los crudos.
- **Evidencia (21-dic-2026):**
  - Migración `0012_parametro_factura` desde `0011_parametro_local`. El admin
    valida período, LC no negativo y unicidad por período y factura. Staff
    activo puede consultar, dar de alta y cambiar parámetros. Se comprobó
    el rechazo del borrado y del acceso sin staff, sin cambios de grupos.
  - Con los XLSX del 02 y 03 de diciembre, `/recepcion/` mostró los seis
    controles de `Seguimiento`, 76 filas en orden de origen y las 17 columnas.
    Para `447-A-433`, `HDP260903-S` y `90301921908` se verificaron los valores
    LC/LT/LP/estatus de 14/14/0/3, 211/210/1/2 y 5/0/5/1. Con LC cero y LT
    cero se obtuvo LP cero y estatus 3. Con LC vacío se mantuvo LT y se
    mostraron «sin LC» y guiones en LP y estatus. Una copia editada del XLSX
    verificó espacios, ceros iniciales, coincidencia exacta y filas repetidas.
  - Se reutilizó el cálculo de T01 según §7.3. Al reproducir el filtro SPT y
    total recalculado distinto de cero de `produccion.py`,
    `limpiar_transformar_datos`, la suma de Recepción coincidió con la de
    las filas MP de R11 en ambos cortes (556 y 627). El ETL anterior carece
    de un proceso directo para `RESUMEN EXPORTACION` y `PENDIENTES`.
    La planificación sigue las decisiones de Daniel del 21-dic-2026.
  - Pruebas HTTP de acceso, solo lectura y estados sin corte, último corte
    incompleto, sin corte anterior, sin plan y Base pendiente. Cambiar LC,
    transporte y observaciones en el admin solo modificó la fila prevista.
    Se compararon el resultado de `obtener_corte()` y las filas completas de
    `ArchivoTablero`, `CargaTablero`, `CierreProductividad`,
    `ReporteProductividad` y `CargaProductividad`, incluidas huellas e historial.
  - `.venv/bin/python src/manage.py test honda_operacion.test_tablero` — 31 pruebas, OK.
  - `.venv/bin/python src/manage.py test honda_operacion` — 146 pruebas, OK.
  - `.venv/bin/python src/manage.py check` — sin incidencias.
  - `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
    — sin incidencias.
  - `.venv/bin/python src/manage.py makemigrations --check --dry-run` — sin
    cambios pendientes.
  - `.venv/bin/python src/manage.py control_tablero --data-dir data` — control
    correcto. Packing 581 el 02-12. El 03-12 se obtuvieron picking 429,
    packing 570, plan 11531, avanzado 2464, pendiente 9067, creación 383,
    reposición 627 y pendiente de reposición 402.
  - `git diff --check` — sin incidencias.
  - Migración y escritura probadas con SQLite temporal. La base piloto conservó
    su SHA-256, sin migraciones ni cargas. Queda sin verificar la integración
    en esa base. Se mantuvo la configuración de estáticos del admin de T02.

### T04 — Accesos, permisos y regresión

- [x] Implementada el 21-dic-2026 en `task/tablero-T04`. Revisada `APROBADO`
  y confirmada por Daniel el 22-dic-2026. En `main` (`46dfc6a`).
- **Fuente:** `spec.md` R06 y C04; §3.
- **Alcance:**
  - Asegurar que `/local/` y `/recepcion/` exijan sesión (redirección al
    login) y `ver_tablero` o `is_staff` (403 en otro caso); que
    `/tablero/cargar/` y la edición de parámetros exijan `is_staff`.
  - Agregar en `/` los accesos a `/local/` y `/recepcion/` para quien tenga
    `ver_tablero` o `is_staff`, y el acceso de carga solo para `is_staff`.
    Actualizar `crear_operador` para incluir `ver_tablero` en nuevas
    instalaciones.
  - Verificar que los tableros no ofrecen formularios ni enlaces de edición de
    valores y que la suite existente no se degrada.
- **No incluye:** nuevos roles, flujos de recuperación de contraseña, permisos
  genéricos de KPI ni cambios a PRODUCTIVIDAD, MOVIMIENTOS o INGESTA.
- **Depende de:** T01, T02 y T03.
- **Hecho cuando:** se cumplen las cuatro filas de acceso de §3 en pruebas HTTP
  reales; `/` enlaza los tableros solo con permiso; los parámetros siguen
  siendo editables solo por staff y la suite completa pasa.
- **Evidencia (21-dic-2026):**
  - Nueve pruebas nuevas en `AccesosT04Tests` con el cliente HTTP de Django y
    permisos reales. Sin sesión, la aplicación y el admin redirigen a sus
    respectivos logins. Las cuentas inactivas pierden el acceso. Sin permiso
    ni staff, las consultas y la carga devuelven 403 en GET y POST. Se reprodujo
    el 405 previo en ambos tableros y se corrigió el orden de autorización.
  - El inicio muestra Local y Recepción con `ver_tablero` o staff activo.
    Solo staff ve el enlace de carga y los seis campos de archivo. El acceso
    exclusivo al tablero no genera un resumen vacío. Se verificaron también
    el permiso aislado de ingesta, el superusuario sin staff y las consultas
    de solo lectura del panel.
  - Staff sin permisos adicionales creó y cambió ambos parámetros en el admin.
    Los intentos sin staff dejaron intactos los parámetros y no guardaron
    archivos ni cargas. Para quienes pueden consultar, ambos tableros rechazan
    POST con 405 y no ofrecen formularios, selectores ni enlaces al admin.
  - `crear_operador` conserva los cinco permisos anteriores y añade
    `ver_tablero` al grupo. El operador consulta sin ser staff. Si falta el
    permiso, el comando indica ejecutar `migrate` y no crea grupo ni cuenta.
    Pasó también la prueba de la migración 0010 para el grupo existente.
  - `.venv/bin/python src/manage.py test honda_operacion.test_tablero` — 40 pruebas, OK.
  - `.venv/bin/python src/manage.py test honda_operacion` — 155 pruebas, OK.
  - `.venv/bin/python src/manage.py check` — sin incidencias.
  - `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
    — sin incidencias.
  - `.venv/bin/python src/manage.py makemigrations --check --dry-run` — `No changes detected`.
  - `.venv/bin/python src/manage.py control_tablero --data-dir data` — XLSX reales
    conformes con §4 y C01. Packing 581 el 02-12 y los ocho controles del 03-12 correctos.
  - `git diff --check` — sin incidencias.
  - Pruebas con SQLite temporal. La base piloto conservó su SHA-256, sin
    migraciones ni cargas. La integración en esa base queda sin verificar.

## Revisión de T04 — 22-dic-2026

**Veredicto: `APROBADO`.** Daniel confirmó explícitamente la aprobación de T04
el 22-dic-2026. La revisión se hizo sobre `a1c38dc..46dfc6a`, porque `main`
ya apuntaba a `46dfc6a` antes del veredicto; no se presume una revisión previa
al merge. El árbol de trabajo estaba limpio.

- C04 y las cuatro filas de acceso de la spec §3: `consulta_tablero.py` exige
  sesión y autorización antes de rechazar métodos; la carga y el admin quedan
  restringidos a staff. Las nueve pruebas de `AccesosT04Tests` cubren login,
  403 sin permiso, GET/POST, cuentas inactivas, solo lectura y cambios de
  parámetros por staff.
- El inicio enlaza `/local/` y `/recepcion/` para `ver_tablero` o staff, y
  muestra la carga solo a staff. `crear_operador` otorga `ver_tablero` a
  nuevas instalaciones sin crear grupo ni cuenta si falta el permiso.
- Reejecución del 22-dic-2026: `.venv/bin/python src/manage.py test
  honda_operacion` — 155 pruebas, OK; `.venv/bin/python src/manage.py check`
  y `check --settings=honda_operacion.settings_ensayo` — sin incidencias.
  `git diff --check` — sin incidencias. Los controles XLSX y migraciones
  constan en la evidencia de implementación del 21-dic-2026; no se
  reejecutaron en esta revisión.

**Pendiente fuera del cierre de T04:** la integración en la base piloto real
no está verificada; no se aplicaron migraciones ni cargas durante esta revisión.
D02 se resolvió después, el 22-dic-2026; ver T05.

## Puesta en marcha — tareas definidas el 22-dic-2026

Estas tareas **no cambian las reglas ni los criterios de aceptación** de
`spec.md` v0.4. Daniel confirmó la decisión de T05 y los nombres de cuenta,
y aprobó explícitamente el alcance de T06 y T07 el 22-dic-2026.
Después aprobó T06.1 y autorizó migrar el piloto original identificado,
previo respaldo. Esta autorización se limita a T06.1: la aprobación de T07
no autoriza modificar cuentas ni cargar datos. No se infieren contraseñas.

### T05 — Responsable de los parámetros (D02)

- [x] Decisión confirmada por Daniel el 22-dic-2026, registrada en D02 y
  revisada `APROBADO` ese día. No se habilitaron cuentas.
- **Fuente:** `spec.md` §2.1 (Parámetros), §3 y D02; `tasks.md` T02 y T03.
- **Alcance:** registrar que Alberto mantiene por la web el plan mensual de
  Local y `LC`, tipo de transporte y observaciones por factura de Recepción,
  además de cargar los XLSX. Reutilizará `AlbertoMP-H`; la habilitación
  técnica de `is_staff` queda en T07. Ricardo (supervisor) usará
  `RicardoMP360` y Anderson (dueño) `AndersonMP360`, ambos solo para consultar
  Local y Recepción; sus cuentas se habilitarán en T07.
- **No incluye:** crear usuarios o credenciales, modificar permisos, añadir
  roles, cambiar el admin ni escribir parámetros reales sin autorización.
- **Depende de:** confirmación de Daniel sobre responsables; no depende de T06.
- **Hecho cuando:** D02 registra el responsable de ambos tipos de parámetros,
  las cuentas previstas y la separación entre decisión y habilitación real.
- **Evidencia:** Daniel confirmó los tres usuarios, sus nombres de cuenta y
  la separación de la provisión en T07 el 22-dic-2026; se actualizó
  `spec.md` D02 y esta tarea. No se verificaron ni modificaron cuentas.
  Si una decisión futura exige cambiar la regla de
  acceso de staff, antes de avanzar se actualiza la spec a borrador para
  nueva aprobación.
- **Revisión documental (22-dic-2026): `APROBADO`.** La decisión D02 identifica
  a Alberto para ambos tipos de parámetros, las cuentas de Ricardo y Anderson
  solo para consulta y T07 como paso separado para habilitarlas. La regla
  `is_staff`/`ver_tablero` de §3 no cambió; la revisión no acredita la
  existencia ni los permisos efectivos de esas cuentas.

### T06 — Verificación de integración en copia del piloto

- [x] Alcance aprobado explícitamente por Daniel el 22-dic-2026, ejecutado
  en copia aislada y revisado `APROBADO` ese día.
- **Fuente:** `spec.md` R01, R04–R09, C01–C04 y §7.4; evidencia y límites de
  T01–T04. Es una verificación de puesta en marcha, no otra implementación.
- **Alcance:** registrar ruta, estado de migraciones, conteos de referencia y
  SHA-256 del piloto original mediante lectura; crear una copia aislada fuera
  de Git; aplicar en la **copia** las migraciones pendientes (`0009`–`0012`
  según su estado real, sin presuponer que falten todas); comprobar
  `manage.py check`, permisos y accesos, carga y repetición con los XLSX
  reales de control del 02-12 y 03-12 en la copia, y los ocho números del
  03-12 y packing 581 del 02-12. Registrar comandos, resultados, diferencias
  y SHA-256 del original antes y después. No imprimir datos personales en
  la evidencia.
- **No incluye:** migrar o cargar el piloto original, crear cuentas reales,
  asignar responsables o parámetros operativos, alterar archivos de datos,
  ampliar el MVP ni afirmar que una prueba sobre copia valida el despliegue
  real. Si falta un archivo o acceso, registrar el bloqueo en vez de
  completar valores supuestos.
- **Depende de:** T01–T04 y aprobación explícita de este alcance (cumplidas).
  No depende de la revisión de T05; la comprobación de parámetros puede usar
  estados sin valores operativos, sin atribuirlos a personas.
- **Hecho cuando:** consta la compatibilidad o incidencia de migración y
  carga en copia aislada, la verificación de permisos y controles indicados,
  y el original conserva la misma huella antes y después. Si alguna
  comprobación no puede hacerse, se informa «no verificable» con su causa,
  no se da por cerrada.
- **Evidencia:** comandos y resultados sobre la copia, estado de migraciones,
  controles cotejados, huellas del original y límites de la verificación;
  revisión formal posterior según `AGENTS.md`. Cualquier aplicación futura
  al piloto original requiere decisión y autorización separadas.

#### Evidencia de T06 — 22-dic-2026

**Original y aislamiento.** En `main` (`5854949`), `git status --porcelain`
sin salida y `git merge-base --is-ancestor` correcto para T01–T04.
Ruta desde la raíz del repositorio: `./productividad_piloto.sqlite3`
(8.802.304 bytes). Con `.venv/bin/python -`, lectura binaria y SQLite
`mode=ro&immutable=1`, `PRAGMA query_only=ON`, sin archivos auxiliares.
`PRAGMA quick_check` dio `ok` antes y después. Se compararon las huellas con
`hashlib.file_digest` y SHA-256.

| Piloto original | SHA-256 |
| --- | --- |
| Antes | `4165311da28a9decd59d69c7bb9be6c4c3b6babe7a00c99e58f1a15130200286` |
| Después | `4165311da28a9decd59d69c7bb9be6c4c3b6babe7a00c99e58f1a15130200286` |

- `SELECT app, name FROM django_migrations ORDER BY app, name` registró
  23 aplicadas en el original: `auth` 0001–0012, `contenttypes` 0001–0002,
  `sessions` 0001 y `honda_operacion` 0001–0008 (`0008_permiso_movimientos`).
  Ninguna de `admin`. Mismo estado al terminar.
- `SELECT COUNT(*)` por tabla antes de copiar y tras migrar la copia:
  2 orígenes, 5 cargas de origen, 20 hojas, 20 vigencias, 10 contratos,
  3 archivos y 3 cargas de movimientos, 2 cierres (02 y 03-12), 5 reportes
  y 3 cargas de productividad. Sin diferencias en esos conteos.
- `tempfile.mkdtemp` y `shutil.copyfileobj` de `rb` a `xb` en
  `/private/tmp/t06-tchbsutd/copia.sqlite3` (directorio 0700, archivo 0600).
  Archivo independiente con la misma huella inicial. Configuración temporal
  `t06_settings` derivada de la local, con `DATABASES.default.NAME` dirigido
  a la copia. Se verificó el destino con `PRAGMA database_list` y se bloqueó
  por auditoría de `sqlite3.connect` toda otra base en disco en Django.

**Migraciones en copia.** Con `PYTHONPATH=$T06:src` y
`DJANGO_SETTINGS_MODULE=t06_settings` (`$T06` era el directorio temporal),
se ejecutó `.venv/bin/python src/manage.py` con estos argumentos:

- `showmigrations`, `migrate --plan` y `migrate --noinput`. Faltaban también
  las tres de `admin` (0001–0003). Se aplicaron esas tres y únicamente
  `0009_hojas_por_carga`, `0010_tablero`, `0011_parametro_local` y
  `0012_parametro_factura` de la aplicación. Las siete dieron `OK`.
- `migrate --plan` quedó vacío, `migrate --check` y `check` sin errores.
  30 migraciones aplicadas. Los 50 vínculos de 0009 coinciden con las
  hojas de cada archivo (10 por carga). 0010 creó un único permiso
  `ver_tablero` y lo vinculó al grupo de administración de productividad
  existente en la copia. Las cuatro tablas nuevas estaban vacías.

**Accesos en copia.** Se usaron scripts temporales con
`.venv/bin/python "$T06/verificar.py"` y `.venv/bin/python "$T06/cargas.py"`,
cliente Django con CSRF activo y `force_login` para tres usuarios temporales
sin contraseña utilizable, grupos ni privilegios de superusuario.

| Perfil | GET inicio, Local y Recepción | POST Local y Recepción | GET / POST carga | Admin de ambos parámetros |
| --- | --- | --- | --- | --- |
| Sin sesión | 302 al login | 302 | 302 / 302 | 302 al login del admin |
| Sin permisos | 403 | 403 | 403 / 403 | 302 al login del admin |
| Solo `ver_tablero` | 200 | 405 | 403 / 403 | 302 al login del admin |
| Solo `is_staff` | 200 | 405 | 200 / 302 al recibo | Listas y altas 200, permiso de cambio y sin borrado |

El inicio enlazó ambas consultas y solo ofreció carga a staff. Tableros
sin formularios de edición. Staff sin token recibió 403. Los rechazos no
alteraron los conteos de cargas ni parámetros. Al inicio, el cierre heredado
del 03-12 se mostró incompleto, con Base pendiente y sin totales parciales.

**Carga real en copia.** Se enviaron cuatro POST a `/tablero/cargar/` con
token válido, en orden 02, 02, 03, 03 de diciembre de 2026. En cada envío
se usaron los seis XLSX de `archivos_control(Path("data"), dia)` asignados
según `CAMPOS`: 3001, 3005, PACKING NUEVO, PENDIENTES, RESUMEN EXPORTACION
y la hoja Base del Seguimiento del día. Los cuatro recibos dieron 200 y
«carga completa». Se contrastaron los SHA-256 de los adjuntos con lo guardado.

| Tras cada envío | Archivos TABLERO | Intentos TABLERO | Cierres | Reportes SAP | Cargas PRODUCTIVIDAD |
| --- | ---: | ---: | ---: | ---: | ---: |
| 02-12 | 4 | 4 | 2 | 5 | 4 |
| Repetición 02-12 | 4 | 8 | 2 | 5 | 5 |
| 03-12 | 8 | 12 | 2 | 5 | 6 |
| Repetición 03-12 | 8 | 16 | 2 | 5 | 7 |

Cada repetición conservó íntegros los archivos, cierres, reportes y el
resultado de `obtener_corte`. Quedaron 8 intentos TABLERO marcados como
repetidos. Ambos centros SAP ya existían en ambos cortes y registraron
«Repetición» desde el primer envío. Los 4 reportes activos quedaron con
huella y el histórico inactivo siguió sin ella.

- **02-12:** packing **581** (572 + 9 líneas avanzadas en 57 filas, R10).
  Avanzado 2081 y «sin corte anterior». Se verificó por recibo y por
  `obtener_corte` porque las vistas ya seleccionaban el cierre del 03 (R09).
- **03-12:** recibo, contexto y HTML de Local y Recepción conformes.
  Picking **429**, packing **570**, plan **11531**, avanzado **2464**,
  pendiente **9067**, creación **383** (2464 − 2081), reposición **627**
  y pendiente de reposición **402**. Detalle de 47 filas y planificación
  de 76 filas. Local mostró «sin plan» y Recepción «sin LC».
- Al cerrar y reabrir la conexión se confirmaron los nueve controles.
  `PRAGMA integrity_check` dio `ok` y `PRAGMA foreign_key_check` cero filas.
  Los 12 XLSX de control y los 3 de movimientos conservaron sus SHA-256.
  Se retiró el directorio temporal con la copia, identidades y scripts.

**Comprobaciones separadas de la integración.** Con el mismo intérprete y
`src/manage.py`, `test honda_operacion.test_tablero` (40/40) y
`test honda_operacion` (155/155, incluye las 40) con
`--settings=honda_operacion.settings` pasaron en bases de prueba temporales.
`check` con `--settings=honda_operacion.settings` y con
`--settings=honda_operacion.settings_ensayo` sin incidencias.
`control_tablero --data-dir data` confirmó los nueve valores por lectura
directa. `PYTHONPATH=$T06:src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`
validó 392, 1866 y 1773 filas respectivamente.

**Límites.** Sin errores de migración, carga ni controles en copia. La
edición con valores se probó solo en la suite temporal. Quedan sin verificar
el despliegue real, el inicio con credenciales definitivas y los parámetros
operativos. No se habilitaron cuentas ni se escribió en el piloto original.
La revisión independiente consta a continuación.

#### Revisión independiente de T06 — 22-dic-2026

**Veredicto: `APROBADO` para la verificación sobre copia.** La revisión
inspeccionó el cambio documental de `aa66523`, ya en `main` (por ello
`git diff main...HEAD` estaba vacío), y contrastó la evidencia anterior con
la spec y el «Hecho cuando». Reejecutó 155 pruebas (OK), ambos `check`
(sin incidencias) y `control_tablero --data-dir data` (nueve controles
correctos). Leyó el original en modo solo lectura: `quick_check` dio `ok`,
había 23 migraciones aplicadas hasta `honda_operacion 0008`, y el SHA-256
`4165311da28a9decd59d69c7bb9be6c4c3b6babe7a00c99e58f1a15130200286`
se mantuvo estable. El informe de ejecución registra migraciones, cargas,
repeticiones, controles y accesos en una copia temporal que fue retirada;
el revisor no pudo reproducir por sí mismo esa integración. La aprobación
no valida el despliegue real ni habilita escrituras en el piloto original.

### T06.1 — Respaldo y migraciones del piloto original

- [x] Alcance aprobado explícitamente por Daniel el 22-dic-2026, incluida la
  autorización para escribir **solo las migraciones de esta tarea** en
  `productividad_piloto.sqlite3`. Ejecutada ese día y pendiente de revisión
  independiente.
- **Fuente:** `spec.md` §7.2, §7.4 y R04/R06; `tasks.md` T06 y su revisión;
  `AGENTS.md` (base piloto solo se escribe cuando una tarea lo justifica).
  Las migraciones de `admin` y `honda_operacion` se verificaron en copia en T06.
- **Alcance:**
  - Confirmar que la ruta absoluta corresponde al piloto original y que no
    está en uso por la aplicación u otro proceso de escritura. Registrar
    SHA-256, integridad, migraciones, cuentas/permisos y conteos de datos
    antes de actuar; contrastar con la evidencia T06. Si difieren o no se
    puede garantizar exclusividad, detenerse y consultar.
  - Crear **antes de migrar** un respaldo consistente y recuperable, en un
    lugar protegido fuera de Git, sin sobrescribir respaldos existentes.
    Comprobar su integridad, estado lógico previo y capacidad de abrirse
    de forma aislada; registrar ruta, tamaño y SHA-256 sin divulgar datos.
    Conservar el respaldo después de terminar.
  - Inspeccionar el plan de migraciones y aplicar al piloto original
    exclusivamente las que falten de `admin` y `honda_operacion`
    (incluidas `0009`–`0012` solo si siguen pendientes); no suponer que
    conserva el mismo estado de T06. Verificar que Django apunta
    inequívocamente al archivo autorizado antes de cualquier comando que
    escriba. Si el plan difiere de lo validado en T06, detenerse y consultar.
  - Comprobar `migrate --check`, `manage.py check`, integridad y relaciones
    SQLite, permiso `ver_tablero` en el grupo existente, y persistencia de
    cuentas, cierres, reportes y conteos anteriores. Registrar migraciones
    finales y huellas del respaldo y del original: **se espera que la huella
    del original cambie** al migrarlo; la del respaldo debe permanecer igual.
- **No incluye:** crear o modificar usuarios, asignar contraseñas, `is_staff`
  ni permisos individuales, cargar XLSX o parámetros, cambiar código,
  ampliar el alcance de la spec, hacer push o restaurar/descartar datos de
  forma automática. T07 es una sesión y autorización diferentes.
- **Depende de:** T06 revisada `APROBADO` y autorización explícita de Daniel
  del 22-dic-2026 para las escrituras limitadas de T06.1. El respaldo
  verificado y la ausencia de escritores concurrentes son condiciones
  **obligatorias antes de la primera migración**.
- **Hecho cuando:** el respaldo está identificado, íntegro y se conserva;
  las migraciones previstas se aplicaron sin incidencias y no quedan
  pendientes; la base original pasa controles de integridad, mantiene
  cuentas y datos anteriores y tiene el permiso esperado, sin altas ni
  cambios de cuentas. Si falla una comprobación, detenerse, preservar
  original y respaldo, informar el estado exacto y no declarar cierre.
- **Evidencia:** comandos, plan y resultado de migraciones, comprobaciones
  previas y posteriores, rutas y huellas, comparativa de conteos y límites,
  sin contraseñas ni datos personales. Revisión independiente antes de T07.

#### Evidencia de T06.1 — 22-dic-2026

**Identificación y exclusividad.** `git status --porcelain` sin salida en
`main` (`84d6b82`). `git diff --stat 5854949 HEAD -- src` sin diferencias
desde T06. Se contrastaron las rutas absolutas con `Path.resolve(strict=True)`.
Se abrevia el directorio personal como `$HOME` para omitir el nombre local.

- Piloto original: `$HOME/DevProjects/Honda-Operacion/productividad_piloto.sqlite3`.
- Respaldo conservado: `$HOME/Honda-Operacion-respaldo-T06.1-20261222-dqdmvluo/productividad_piloto_pre_0009.sqlite3`.

Antes del respaldo y de migrar, `/bin/ps -axww -o pid=,ppid=,command=` sin
procesos de la aplicación ni escritores detectados. `/usr/sbin/lsof -nP -t "$piloto"`
y `/usr/sbin/lsof -nP -t -iTCP:8000 -sTCP:LISTEN` sin PID ni avisos.
Piloto sin enlaces adicionales ni archivos auxiliares. Se comprobó además
la exclusividad durante la migración desde un segundo proceso.

**Estado previo y recuperación.** Con `.venv/bin/python -B -u -`, SQLite
`mode=ro&immutable=1` y `PRAGMA query_only=ON`, se consultaron
`django_migrations`, conteos por tabla, cuentas y permisos. Integridad
correcta y cero errores de claves foráneas. Huella, tamaño, 23 migraciones
y datos de referencia coincidentes con T06. El plan de Django en modo
lectura coincidió en aplicaciones, nombres, orden y sentido con T06.

Con SQLite en modo de diario `delete`, se mantuvo una transacción de
lectura (`mode=ro`, `BEGIN` y consulta) mientras `shutil.copyfileobj` copió
el archivo de `rb` a `xb` en un directorio nuevo fuera de Git. Se aplicó
`fsync`. Directorio 0700 y respaldo 0400. Antes de migrar se abrió solo el
respaldo, se verificó `PRAGMA database_list` y se recuperó con
`sqlite3.Connection.backup` en `:memory:`. Ambos pasaron `integrity_check`
(`ok`), `foreign_key_check` (0 filas), las 23 migraciones y los conteos
previos. La recuperación en memoria no tocó el piloto.

| Archivo y momento | Bytes | SHA-256 |
| --- | ---: | --- |
| Original antes de migrar | 8.802.304 | `4165311da28a9decd59d69c7bb9be6c4c3b6babe7a00c99e58f1a15130200286` |
| Respaldo antes y después | 8.802.304 | `4165311da28a9decd59d69c7bb9be6c4c3b6babe7a00c99e58f1a15130200286` |
| Original después de migrar | 8.880.128 | `3dd8985e51821c237747da83dec149130c5d93d9abd8ad018d3c08ff57082ddf` |

**Migración del original.** Django 5.2.20 con `honda_operacion.settings`
y SQLite 3.54.1. Única conexión configurada, `default`. Se exigió que
`DATABASES.default.NAME` y `PRAGMA database_list` coincidieran exactamente
con la ruta del piloto. Con `PRAGMA locking_mode=EXCLUSIVE` y
`BEGIN EXCLUSIVE` seguido de `COMMIT`, se verificó `SQLITE_BUSY` en otro
proceso antes y después de migrar, sin cerrar la conexión entre pasos.
Se volvió a cotejar el SHA-256 y el plan de `MigrationExecutor` bajo bloqueo.
Se denegaron por autorizador SQLite las escrituras en usuarios, grupos,
membresías y permisos individuales. En esa conexión se ejecutó
`call_command("migrate", "--noinput", database="default")`.

| Aplicación | Antes | Aplicadas, todas con resultado OK | Después |
| --- | --- | --- | --- |
| `admin` | Ninguna | `0001_initial`, `0002_logentry_remove_auto_add`, `0003_logentry_add_action_flag_choices` | 0001–0003 |
| `honda_operacion` | 0001–0008 | `0009_hojas_por_carga`, `0010_tablero`, `0011_parametro_local`, `0012_parametro_factura` | 0001–0012 |
| `auth` | 0001–0012 | Ninguna | 0001–0012 |
| `contenttypes` | 0001–0002 | Ninguna | 0001–0002 |
| `sessions` | 0001 | Ninguna | 0001 |

**Verificación posterior.** 30 migraciones en total. Tras cerrar la conexión,
`.venv/bin/python src/manage.py migrate --check` terminó con código 0,
`.venv/bin/python src/manage.py check` sin incidencias y
`.venv/bin/python src/manage.py migrate --plan` sin operaciones. En lectura
aislada, `PRAGMA integrity_check` dio `ok` y `PRAGMA foreign_key_check` cero
filas tanto en el original como en el respaldo. `shasum -a 256` confirmó
las huellas finales de ambos.

Se compararon todas las filas, con su multiplicidad y columnas previas, de
las 19 tablas de aplicación y Django del respaldo contra el original migrado.
Se conservaron todas, incluidas las sesiones y la cuenta completa.

| Control | Antes | Después |
| --- | ---: | ---: |
| Cuentas / activas / staff / superusuarios | 1 / 1 / 0 / 0 | 1 / 1 / 0 / 0 |
| Grupos / membresías / permisos individuales | 1 / 1 / 0 | 1 / 1 / 0 |
| Tipos de contenido / permisos del catálogo / permisos de grupo | 15 / 65 / 5 | 20 / 86 / 6 |
| Orígenes / cargas / hojas / vigencias / contratos | 2 / 5 / 20 / 20 / 10 | 2 / 5 / 20 / 20 / 10 |
| Archivos / cargas de movimientos | 3 / 3 | 3 / 3 |
| Cierres / reportes / reportes activos / cargas de productividad | 2 / 5 / 4 / 3 | 2 / 5 / 4 / 3 |

Los 50 vínculos nuevos de 0009 coinciden exactamente con las hojas de cada
archivo. Los cierres del 02 y 03-12 permanecen intactos. Los cinco reportes
conservan sus datos y tienen la nueva columna `sha256` a NULL. La única
asignación adicional de grupo es `honda_operacion.ver_tablero` sobre
`archivotablero` para el grupo existente `Administrador de productividad`
por 0010. Su miembro hereda la consulta. No cambiaron la cuenta, contraseña,
`is_staff`, membresía ni permisos individuales.

**Límites.** Sin incidencias. Las cuatro tablas de TABLERO y el registro
del admin quedaron vacíos. No se cargaron XLSX ni parámetros, no se inició
sesión con cuentas reales ni se ejecutó T07. El respaldo se conserva en el
mismo equipo. La revisión independiente consta a continuación.

#### Revisión independiente de T06.1 — 22-dic-2026

**Veredicto: `APROBADO`, confirmado explícitamente por Daniel.** El revisor
inspeccionó el cambio documental de `6bb1615`, ya en `main` (por ello
`git diff main...HEAD` estaba vacío), y contrastó la evidencia con el «Hecho
cuando». Comprobó en lectura aislada el respaldo conservado (SHA-256
`4165311da28a9decd59d69c7bb9be6c4c3b6babe7a00c99e58f1a15130200286`,
directorio 0700, archivo 0400) y el original migrado (SHA-256
`3dd8985e51821c237747da83dec149130c5d93d9abd8ad018d3c08ff57082ddf`).
Ambos pasaron `integrity_check` y `foreign_key_check`. El original tiene
30 migraciones hasta `admin 0003` y `honda_operacion 0012`; se conservaron
cuentas y datos anteriores, y `ver_tablero` se asignó al grupo existente.
La suite completa pasó 155 pruebas y ambos `check`, sin incidencias.
La ausencia de escritores antes de migrar solo puede contrastarse con la
evidencia registrada en la ejecución, no retrospectivamente. No se
habilitaron cuentas ni se cargaron datos de TABLERO.

### T07 — Habilitación de cuentas de operación y lectura

- [ ] Alcance aprobado explícitamente por Daniel el 22-dic-2026. T05,
  T06 y T06.1 revisadas `APROBADO`; Daniel autorizó específicamente
  escribir las cuentas de T07 en `productividad_piloto.sqlite3` el
  22-dic-2026. Cuentas aplicadas y accesos simulados en copia ese día.
  Pendientes ingreso real y revisión independiente. No se autorizan
  cargas de XLSX ni escrituras de parámetros operativos.
- **Fuente:** `spec.md` §3, D02 y R06; `tasks.md` T04–T06. No cambia las
  reglas existentes; si se desea exclusividad técnica para Alberto frente a
  otras cuentas staff, primero debe decidirse y aprobarse una nueva spec.
- **Alcance:** comprobar primero el estado real de `AlbertoMP-H`; habilitar
  `is_staff` para que esa cuenta existente pueda cargar TABLERO y editar
  parámetros en el admin sin sustituirla ni perder sus permisos anteriores.
  Crear cuentas individuales activas `RicardoMP360` y `AndersonMP360` con
  únicamente `ver_tablero`, sin `is_staff`, `is_superuser` ni pertenencia a
  grupos que den otros permisos. Comprobar con las tres identidades el inicio,
  `/local/`, `/recepcion/`, carga y admin, y que Ricardo y Anderson solo vean
  los dos accesos del tablero en el inicio. Acordar por canal seguro la
  activación de contraseñas, sin registrar secretos en Git ni en evidencias.
  Antes de escribir, constatar estado e integridad y conservar un respaldo
  actualizado del piloto migrado; verificar la base destino. Las pruebas
  HTTP que creen sesiones se hacen sobre una copia, no sobre el original.
- **No incluye:** crear una segunda cuenta para Alberto, cambiar los permisos
  existentes del grupo «Administrador de productividad», otorgar acceso a
  otros módulos a Ricardo o Anderson, modificar reglas de acceso, divulgar
  contraseñas, cargar XLSX o parámetros reales, ni escribir sobre el piloto
  original sin autorización específica.
- **Depende de:** T05 revisada, T06 verificada, T06.1 ejecutada y revisada
  `APROBADO`, aprobación del alcance y autorización específica de Daniel
  para escribir **solo las cuentas y sus permisos** en el piloto original
  (cumplidas). Ni T06 sobre copia ni la autorización de migraciones de
  T06.1 cubrían por sí solas la provisión de cuentas.
- **Hecho cuando:** las tres cuentas y los permisos efectivos coinciden con
  D02 en el entorno autorizado; Alberto entra a la carga y al admin, Ricardo
  y Anderson consultan ambos tableros pero reciben `403` al cargar y no
  pueden editar parámetros; el inicio de estos últimos no muestra módulos
  ajenos. Se registran estado anterior y posterior y las pruebas de acceso
  sin contraseñas ni datos personales innecesarios. Las pruebas simuladas
  en copia no acreditan un ingreso real con credenciales definitivas.
- **Evidencia:** autorización de la base destino, comprobaciones de usuarios
  y permisos, respaldo verificado, resultados HTTP en copia y estado final.
  Si la activación de contraseñas no se puede acordar por un canal seguro,
  registrar los ingresos reales como no verificados y no declarar cumplido
  ese tramo del «Hecho cuando», sin inventar ni divulgar credenciales.

#### Evidencia de T07 — 22-dic-2026

**Autorización y estado inicial.** Daniel autorizó únicamente las cuentas
y sus permisos en el piloto original según D02. `git status --porcelain`
sin salida en `main` (`b7f57bf`). `git check-ignore -v` confirmó la exclusión
del piloto. `Path.resolve(strict=True)`, la configuración local de Django y
`PRAGMA database_list` identificaron el mismo archivo. Se abrevia el
directorio personal como `$HOME`.

- Original en `$HOME/DevProjects/Honda-Operacion/productividad_piloto.sqlite3`.
- Respaldo nuevo en `$HOME/Honda-Operacion-respaldo-T07-20261222-whkagdnx/productividad_piloto_pre_T07.sqlite3`.
- Se conservó el respaldo previo en la ruta de T06.1.

`/bin/ps -axww -o pid=,ppid=,command=` filtrado sin procesos de la
aplicación. `/usr/sbin/lsof -nP -t "$piloto"` y
`/usr/sbin/lsof -nP -t -iTCP:8000 -sTCP:LISTEN` sin PID ni avisos,
también antes de la transacción. Sin enlaces adicionales ni auxiliares
SQLite. Diario `delete`. Tamaño, SHA-256, conteos y migraciones conformes
con la revisión de T06.1.

**Respaldo y escritura.** Se ejecutaron comprobaciones por entrada estándar
con `PYTHONPATH=src .venv/bin/python -B -u -` (Django 5.2.20, SQLite 3.54.1).
En lectura con `mode=ro`, `PRAGMA query_only=ON` y `BEGIN`, se comprobó
el estado previo y se mantuvo la lectura durante `shutil.copyfileobj`
de `rb` a `xb`. Directorio nuevo fuera de Git (0700), archivo 0400 y
`fsync`. Se abrió ese respaldo por separado y se recuperó mediante
`sqlite3.Connection.backup` en `:memory:`. Esquema y filas de las 26
tablas coincidentes en original, respaldo y recuperación. En los tres,
`PRAGMA integrity_check` dio `ok` y `PRAGMA foreign_key_check` cero filas.

Se usó una única conexión Django al original con `mode=rw`, espera cero
y `transaction.atomic()` con `BEGIN EXCLUSIVE`. Un segundo proceso confirmó
`SQLITE_BUSY` al iniciar la transacción y justo antes del `COMMIT`. Bajo
bloqueo se repitieron huella, comparación completa, control de permisos y
`MigrationExecutor.migration_plan` (vacío). El autorizador SQLite limitó
los cambios a actualizar `auth_user.is_staff` e insertar en `auth_user`
y `auth_user_user_permissions`. Se usó `update(is_staff=True)` por clave
y usuario, y para cada alta `set_unusable_password()`, `full_clean()`,
`save(force_insert=True)` y `user_permissions.add(ver_tablero)`.
Cinco cambios de fila. Antes del `COMMIT` pasaron integridad, relaciones,
permisos efectivos y comparación de datos.

| Archivo y momento | Bytes | SHA-256 |
| --- | ---: | --- |
| Original antes y respaldo T07 verificado | 8.880.128 | `3dd8985e51821c237747da83dec149130c5d93d9abd8ad018d3c08ff57082ddf` |
| Original tras el cambio de cuentas | 8.880.128 | `4ebcefd250ca16c5fcfd7fc782ee0b0eff75d9df59416ae87ac35a117a1971ea` |
| Respaldo T06.1 conservado | 8.802.304 | `4165311da28a9decd59d69c7bb9be6c4c3b6babe7a00c99e58f1a15130200286` |

**Incidencias y relectura.** Después del `COMMIT`, el filtro de conexiones
del proceso de escritura rechazó la URI `mode=ro` porque solo admitía
la URI `mode=rw`. Se detuvieron las escrituras. En otro proceso de solo
lectura, tras comprobar datos y permisos, una aserción que esperaba solo
`main` falló al aparecer también `temp`. El diagnóstico con
`PRAGMA database_list` mostró el piloto como único archivo y el esquema
interno `temp` con ruta vacía. No se repitió la transacción ni se restauró
o descartó información.

La relectura independiente con `mode=ro` y `query_only` confirmó
integridad `ok`, cero errores de claves foráneas y los siguientes resultados
frente al respaldo mediante comparación de filas y `get_all_permissions()`.

| Cuenta | Antes | Después |
| --- | --- | --- |
| `AlbertoMP-H` | Activa, sin staff, seis permisos de grupo | Misma fila salvo `is_staff=True`. Conserva contraseña, grupo, seis permisos heredados y cero directos. |
| `RicardoMP360` | Ausente | Activa, solo `honda_operacion.ver_tablero` directo, sin grupos, staff ni contraseña utilizable. |
| `AndersonMP360` | Ausente | Activa, solo `honda_operacion.ver_tablero` directo, sin grupos, staff ni contraseña utilizable. |

Cero superusuarios. Las únicas diferencias adicionales son los dos
contadores de altas de `sqlite_sequence`. Se conservaron el esquema, el grupo, su única
membresía, los 86 permisos del catálogo, las 9 sesiones, las 30 migraciones,
los 2 cierres, 5 reportes (4 activos), 3 cargas de productividad y todos
los datos de origen y movimientos. Las cuatro tablas de TABLERO y el
registro del admin siguen vacíos. `shasum -a 256` confirmó las tres huellas
de la tabla tras la relectura.

**Pruebas HTTP simuladas en copia posterior.** Tras la pausa, Daniel
autorizó continuar solo en copia y registrar la evidencia. Con el mismo
comando de Python se abrió el original en lectura, se comparó con el respaldo
y se copió mediante `shutil.copyfileobj` a un archivo independiente en
`/private/tmp/T07-http-bvzn4337/posterior.sqlite3` (0700/0600). Su SHA-256
inicial coincidió con el del original posterior a T07. El filtro de
`sqlite3.connect` en Django solo admitió la URI de la copia. Se comprobó
antes y después de cada petición que `main` era esa copia y que cualquier
`temp` carecía de ruta. El autorizador solo permitió escrituras de sesiones
y de `last_login` en la copia.

Se usó un `Client(enforce_csrf_checks=True)` por identidad, `force_login`
y POST sin archivos ni valores de parámetros, con token CSRF válido.

| Identidad | GET inicio, Local y Recepción | POST Local y Recepción | Carga TABLERO | Admin y ambos parámetros |
| --- | --- | --- | --- | --- |
| `RicardoMP360` | 200, solo dos enlaces en el inicio | 405 | GET y POST 403 | 302 al login del admin, sin alta ni cambio |
| `AndersonMP360` | 200, solo dos enlaces en el inicio | 405 | GET y POST 403 | 302 al login del admin, sin alta ni cambio |
| `AlbertoMP-H` | 200, incluye enlace de carga | 405 | GET 200, seis campos de archivo | Índice, listas y altas 200, permiso de alta y cambio |

Para cada lector se comprobaron los enlaces exactos `/local/` y
`/recepcion/`, sin resumen de otros módulos. El admin redirigió al login
en el índice, listas y GET/POST de alta y cambio de ambos modelos. Se
comprobaron además `has_add_permission`, `has_change_permission` y la
ausencia de permiso de borrado para los tres. Ambos tableros mostraron
«carga incompleta» y «Base pendiente», sin formularios de edición.

La copia pasó integridad y claves foráneas. Solo cambiaron `last_login`
y las sesiones (9 a 12). Su SHA-256 final fue
`e59dc6ae92fdff1a1b944ba0da8b934307531dfa8a84ef3dc8490f02157e1ee3`.
Se retiró únicamente la copia temporal de prueba. El piloto y ambos
respaldos conservaron sus huellas.

**Límites.** Sin canal seguro acordado, queda pendiente activar las dos
cuentas nuevas. **Ingreso real sin verificar para las tres cuentas.**
No se cargaron XLSX ni se guardaron parámetros. Se verificó el acceso
de Alberto a los formularios y sus permisos, sin enviar datos. T07 queda
abierta para revisión independiente.

## Incremento Local v0.5 — tareas aprobadas

La spec v0.5 fue **aprobada explícitamente por Daniel el 23-dic-2026**.
T08–T11 fueron implementadas y revisadas `APROBADO` el
24-dic-2026. T12 está implementada y mergeada en `main`, con aprobación
confirmada por Daniel; no consta un acta de revisión independiente.
Esta aprobación **no** autoriza cambios en la base piloto. Cada tarea
se implementa en su propia rama `task/tablero-Txx` y en una sola
sesión, tras resolver sus dependencias. El revisor contrasta cada
«Hecho cuando» y registra
evidencia y veredicto antes del merge/push del usuario. El resultado
anterior de T01–T07 no se reescribe.

### T08 — Packing SAP sin sumar `PACKING NUEVO`

- [x] Implementada el 23-dic-2026 en `task/tablero-T08` desde
  `main` limpio (`d1e8da4`). Revisión retrospectiva `APROBADO`
  el 24-dic-2026; `b2785f3` ya estaba en `main` y `origin/main`.
- **Fuente:** `spec.md` R10, R12, §4, §6.1, §7.3, C05.
- **Alcance:** modificar solo el cálculo de Local para que picking y
  packing MP procedan de `3001`. Dejar intactos `PACKING NUEVO`, su
  carga, huellas e intentos y los cálculos de Recepción. Ajustar las
  pruebas que esperaban 581 para Local en el 02-12; conservar la
  evidencia histórica del resultado aprobado en v0.4.
- **Depende de:** aprobación de v0.5 (cumplida). No depende de cargar
  `Base` al piloto.
- **Hecho cuando:** packing de Local es 572 (02-12), 570 (03-12),
  1123 (21-12) y 770 (22-12), picking del 21 es 1187 y
  del 22 es 950; las 9/40/46 líneas de
  `PACKING NUEVO` no se suman ni al total ni al reparto. Sin cambios
  a Recepción, permisos ni a los orígenes guardados.
- **Evidencia:** comparación con los cuatro libros, pruebas de regresión,
  hashes/filas conservados, suite y ambos `check`. Distinguir pruebas
  con copia temporal de cualquier comprobación en el piloto original.

#### Evidencia de T08 — 23-dic-2026

**Cuatro libros y base de pruebas de Django.** El cliente de pruebas cargó los
cinco crudos y la hoja `Base` de cada `Seguimiento`. Los reales de
`/local/` y las sumas de los repartos coinciden con las filas MP del
`3001` activo y con `Local!B7:B8`. El 21 corresponde a los archivos
con sufijo `4`. Las huellas de `PACKING NUEVO` guardadas coinciden con
los XLSX. La tabla muestra los primeros 12 caracteres del SHA-256.

| Diciembre 2026 | Picking / packing | Packing v0.4 | Avanzadas excluidas | Filas guardadas | SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| 02 | 565 / 572 | 581 | 6 + 3 = 9 | 57 | `45e61d2ea88b` |
| 03 | 429 / 570 | 570 | 0 | 47 | `c7efe9e690e0` |
| 21 | 1187 / 1123 | 1163 | 21 + 14 + 5 = 40 | 72 | `7e7a09baed49` |
| 22 | 950 / 770 | 816 | 45 + 1 = 46 | 45 | `ddab023acbf4` |

Se contrastó `limpiar_transformar_datos` de `produccion.py` y
`despacho_3001.py` (§7.3). Se conserva la clasificación R11 y el
detalle con filtro y truncamiento por fila. Por R12, aprobada por
Daniel el 23-dic, las líneas del detalle quedan fuera de ambos
repartos y totales. Antes del cambio las regresiones reprodujeron
581, 1163 y 816. En el caso del 02 con alias único y ambiguo, el
colaborador conserva sus 112 líneas SAP y las 3 del alias ambiguo
ya no generan una fila «Sin asignar». Sin maestra, las 572 líneas
SAP quedan «Sin asignar».

Sin `PACKING NUEVO` la carga sigue incompleta. Al aportarlo dos veces
el 02 se conserva un archivo de 57 filas y dos intentos, inicial y
repetido. Antes y después de consultar Local se compararon todos los
campos de archivos, cargas, cierres y reportes, sin cambios. Se mantiene
el detalle de transporte hasta T12. La vigencia diaria de la maestra
y la conciliación por persona quedan para T09.

**Piloto original en solo lectura.** Se consultó `obtener_corte` con
SQLite `mode=ro&immutable=1`. En la comprobación final se usaron
`query_only=ON` y transacciones `DEFERRED` solo en el proceso de
verificación. El 21 y el 22 dieron los mismos reales de la tabla,
íntegros en «Sin asignar» por falta de Base. Coincidieron las cinco
huellas por corte y las filas de los tres crudos no SAP con los XLSX,
salvo los nombres originales de archivo. Hay un intento inicial de
`PACKING NUEVO` por día. El 02 y el 03 carecen de `PACKING NUEVO`,
`PENDIENTES` y `RESUMEN EXPORTACION` en el piloto y siguen incompletos.
No se cargaron archivos ni se modificó la base. La huella SHA-256 de
`productividad_piloto.sqlite3` antes y después fue
`270fca46036fce1e0925e7ba83fbf88b60431841201a2eacaa391302ccb035e0`.

Recepción conservó plan, avanzado, pendiente, creación, reposición y
pendiente de reposición en el piloto. El 21 dio 12018, 7586, 4432,
sin corte anterior, 504 y 625. El 22 dio 12882, 8075, 4807, 489,
529 y 602. No se tocaron permisos, plantillas, carga ni migraciones.

**Verificación del 23-dic-2026**

- `.venv/bin/python src/manage.py test honda_operacion.test_tablero`
  pasó las 42 pruebas, incluidos Recepción y permisos.
- `.venv/bin/python src/manage.py control_tablero` confirmó 572 el 02
  y los ocho controles del 03, incluida creación 383.
- `.venv/bin/python src/manage.py check` y
  `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
  terminaron sin incidencias.
- `.venv/bin/python src/manage.py test honda_operacion` en el árbol
  de trabajo registró 7 errores por la ausencia de `data/MOVIMIENTOS.XLSX`.
  Se copiaron `src/` y `data/` a un directorio temporal y se completó
  únicamente esa copia con el XLSX original de `ArchivoMovimientos`,
  leído del piloto en modo de solo lectura. Se verificaron sus 88209 bytes
  y SHA-256 `40e2ae04a432758cd1b8ecdc696a41703600fcc7ac953bc5616fb06db60d38c4`.
  Con el mismo intérprete, `src/manage.py test honda_operacion` pasó
  **157 de 157** en la copia. El control `python -m honda_operacion.movimientos`
  de `AGENTS.md` leyó 392, 1866 y 1773 filas. Se retiró la copia temporal.

#### Revisión independiente de T08 — 24-dic-2026

**Veredicto: `APROBADO` para T08.** La revisión fue posterior al merge:
`main`, `origin/main` y `task/tablero-T08` ya apuntaban a `b2785f3`.
Por ello `git diff main...HEAD` estaba vacío; se inspeccionó el diff
`b2785f3^..b2785f3` y `git diff --check`, sin incidencias. El cambio
excluye `PACKING NUEVO` del total y reparto de Local, conserva su detalle
y no toca la carga, los permisos, las migraciones ni el cálculo de Recepción.
La revisión no acredita una aprobación anterior al merge.

Tras incorporar `data/MOVIMIENTOS.XLSX` (SHA-256
`40e2ae04a432758cd1b8ecdc696a41703600fcc7ac953bc5616fb06db60d38c4`),
se reejecutó en el árbol de trabajo
`.venv/bin/python src/manage.py test honda_operacion`: **157/157**, OK;
`test honda_operacion.test_tablero`: **42/42**, OK; ambos `manage.py check`,
sin incidencias; `control_tablero --data-dir data`, packing **572** el
02-12 y los ocho controles del 03-12 correctos. La lectura CLI de los
tres archivos de MOVIMIENTOS dio 392, 1866 y 1773 filas. Las regresiones
de T08 comparan los cuatro libros, totales por colaborador, completitud,
repetición y conservación de huellas y filas.

Lectura independiente del piloto original con SQLite
`mode=ro&immutable=1` y `query_only=ON`: `quick_check` dio `ok` y
`foreign_key_check`, cero filas. Los reportes MP `3001` activos sumaron
**1187/1123** (21-12) y **950/770** (22-12); `PACKING NUEVO` conservó
72 y 45 filas con huellas `7e7a09baed49…` y `ddab023acbf4…`.
La huella SHA-256 del piloto antes y después fue
`270fca46036fce1e0925e7ba83fbf88b60431841201a2eacaa391302ccb035e0`.
Esta lectura no equivale a una carga ni autoriza escribir en el piloto.

### T09 — Atribución por colaborador

- [x] Implementada el 24-dic-2026 en `task/tablero-T09` desde `main`
  limpio (`db9043f`). D04 resuelta, v0.5 aprobada y T08 revisada
  `APROBADO`. Revisada `APROBADO` el 24-dic-2026; commit `4e98b23`
  ya en `main` al registrar el veredicto.
- **Fuente:** `spec.md` R05, R07, R15, §4, §6.1, C06.
- **Alcance:** resolver picking y packing MP `3001` con la `Base!A:C`
  correspondiente al corte, conservar códigos SAP como texto y
  mostrar «Sin asignar» ante ausencia o ambigüedad. Con maestra
  confirmada para el 21, contrastar ambas tablas con `Local!E17:F28`
  y `E48:F69`. Para el 22, usar su `Base` (que reasigna
  `SPT09701`) y contrastar 950/770 del crudo frente a la tabla
  del libro de 693/770; registrar la diferencia sin forzar un
  resultado. Ordenar por cantidad descendente, desempatar
  por nombre y mantener «Sin asignar» visible.
- **Depende de:** revisión de T08; v0.5 aprobada. La `Base` confirmada de
  cada `Seguimiento` corresponde solo a ese día: adaptar el contrato
  actual de carga/reutilización mensual para conservar esa vigencia
  diaria y no atribuir un día con la `Base` del anterior. Si se
  requiere cambiar otras reglas fuera del alcance, actualizar y
  aprobar la spec antes de implementar. No cargar `Base` en el
  piloto sin permiso específico. No hace falta inventar la causa
  de los 693 del libro para iniciar T09.
- **Hecho cuando:** con `Base` aceptada, el 21 suma 1187/1123 y
  concilia por persona; el 22 suma 950/770 y se explicita que la
  tabla de picking del libro suma 693 (diferencia 257). Sin
  maestra, se conservan los totales sin inventar atribuciones.
- **Evidencia:** casos con maestra confirmada, ausente y ambigua;
  comparación por persona con libro y crudo, pruebas y ambos `check`.
  Una copia de ensayo no prueba vigencia de la maestra en el piloto.

#### Evidencia de T09 — 24-dic-2026

**Vigencia y atribución.** La carga de SAP y la consulta de Local buscan
la versión vigente de `Base` solo en la fecha explícita de `CargaTablero`.
El formulario identifica el Seguimiento del día. Si la huella del libro
completo ya está vinculada a otro corte, se rechaza la carga íntegra,
incluso al renombrarlo. Dos libros distintos pueden compartir los valores
de `Base!A:C`, como el 02 y el 03. Se conservan la repetición y la
corrección del mismo día, sin migración ni cambios al origen.

**Contraste por persona.** Se usaron los cinco crudos y el Seguimiento
de cada día en la base temporal de Django. Se compararon los repartos
de `/local/` con `Local!E17:F28` y `E48:F69`, incluidos los totales
`F28` y `F69`. Se cotejaron todos los nombres con aporte en cualquiera
de las dos fuentes. El libro incluye algunas filas en cero y omite otras.
Una lectura independiente de los XLSX con `openpyxl` en modo de solo
lectura y valores guardados reprodujo los resultados. Huellas SHA-256
abreviadas a 12 caracteres.

| Diciembre 2026 | 3001 | Seguimiento | MP + Base del día, picking / packing | Tablas del libro | Diferencia |
| --- | --- | --- | ---: | ---: | ---: |
| 21 | `3001-4.xlsx` · `6ae55e84eef6` | `0861af7d40b9` | 1187 / 1123 | 1187 / 1123 | 0 / 0 |
| 22 | `3001-22.xlsx` · `73a38cde238c` | `8cc2f08d893e` | 950 / 770 | 693 / 770 | +257 / 0 |

El 21 ambas tablas coinciden por colaborador. Peña suma 30 de picking
entre dos códigos (2 + 28). El 22 su packing suma 180 (1 + 179) y
todo el packing concilia. `SPT09701` figura a nombre de Bazan el 21
(`Base!A46:C46`, sin fila en el 3001 de ese día) y de Villate el 22
(`Base!A52:C52`, 33 líneas de picking en `Sheet1!D33` del 3001).

| Picking del 22 | SAP + Base del 22 | Tabla del libro | Diferencia |
| --- | ---: | ---: | ---: |
| Cabrera | 49 | Ausente | +49 |
| Castañeda | 170 | 131 | +39 |
| Inaga | 122 | 84 | +38 |
| Negrette | 119 | 102 | +17 |
| Paez | 90 | 6 | +84 |
| Rosales | 152 | 149 | +3 |
| Villate | 33 | 6 | +27 |

Las demás cantidades coinciden. Se conservan los **950** de SAP,
también publicados en `Local!B7`. La diferencia frente a los **693**
de `F28` es **257**. La causa sigue sin confirmar. No se ajustaron datos.

**Antecedente (§7.3).** Se revisó `limpiar_transformar_datos` de
`src/etl/jobs/usuarios.py` y `produccion.py` del ETL anterior. El primero
filtra SPT y concatena nombre y apellido, sin resolver vigencia diaria.
Con el filtro SPT del segundo, el picking de los mismos crudos suma
1197 y 972 antes de excluir las 10 y 22 líneas de Kits (`SPT09567`)
por R11. Se mantiene la clasificación de TABLERO. Por R15 y D04,
aprobadas por Daniel el 23-dic, se toma la persona única de `Base!A:C`
del día. No intervienen los alias de transporte ni `PACKING NUEVO`.

**Regresiones.** Con Base del 21 y sin la del 22, el recibo y Local
indican «Base pendiente» y el 22 conserva 950/770 en «Sin asignar».
Al aportar solo la Base del 22 se resuelve el reparto sin reescribir SAP
ni cambiar el 21. Una corrección controlada del 03 con un código ambiguo
y otro ausente agrupa 16/381 en una fila visible por indicador. Se
comprobaron el orden descendente, el desempate por nombre, los espacios
y ceros de ` SPT00001 ` en los dos orígenes y que repetir la versión
inicial no desplace la corregida.

**Verificación del 24-dic-2026**

- `.venv/bin/python src/manage.py test honda_operacion.test_tablero`
  pasó **46/46** y `.venv/bin/python src/manage.py test honda_operacion`
  pasó **161/161** en el árbol de trabajo.
- `.venv/bin/python src/manage.py check` y
  `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
  terminaron sin incidencias.
- `.venv/bin/python src/manage.py control_tablero --data-dir data`
  confirmó packing 572 el 02 y los ocho controles del 03. La lectura de
  MOVIMIENTOS de `AGENTS.md` dio 392, 1866 y 1773 filas.
- `git diff --check` sin incidencias. Sin carga de Base ni escrituras
  en el piloto. `shasum -a 256 productividad_piloto.sqlite3` dio
  `270fca46036fce1e0925e7ba83fbf88b60431841201a2eacaa391302ccb035e0`
  antes y después. Las pruebas no acreditan una Base vigente en el piloto.

#### Revisión independiente de T09 — 24-dic-2026

**Veredicto: `APROBADO` para T09.** Se inspeccionó el diff
`main...task/tablero-T09` de `4e98b23` antes de su incorporación a
`main`, sin cambios fuera de `carga_tablero.py`, `tablero.py`, pruebas y
esta tarea. `base_vigente` consulta solo la fecha del corte y la carga
rechaza reutilizar el mismo libro íntegro en otra fecha. Los repartos
conservan códigos como texto, agrupan ausentes y ambiguos en «Sin
asignar» y ordenan por cantidad y nombre. Las pruebas contrastan
**1187/1123** el 21 y **950/770** el 22 con la `Base` de cada día y
registran **693** en la tabla de picking del libro del 22 (diferencia
**257**) sin alterar SAP ni atribuirle una causa. Se cotejó el
antecedente `limpiar_transformar_datos` de `usuarios.py` y
`produccion.py` según §7.3.

Reejecución: `test honda_operacion.test_tablero` **46/46** y
`test honda_operacion` **161/161**, ambos `manage.py check` sin
incidencias, `control_tablero --data-dir data` correcto y lectura de
MOVIMIENTOS con 392, 1866 y 1773 filas. Lectura independiente del
piloto con SQLite `mode=ro&immutable=1` y `query_only=ON`: integridad
`ok`, cero errores de claves foráneas, **ninguna Base cargada** y SHA-256
estable `270fca46036fce1e0925e7ba83fbf88b60431841201a2eacaa391302ccb035e0`.
Las pruebas temporales no verifican vigencia diaria en el piloto;
no se autorizó cargarle `Base`. El formulario identifica la maestra
como la del día, pero seleccionar correctamente un libro nuevo sigue
siendo responsabilidad operativa.

### T10 — Meta diaria y proyecciones manuales

- [x] Implementada el 24-dic-2026 en `task/tablero-T10` desde `main`
  limpio (`4e98b23`). D05, aprobación de v0.5 e inspección previa
  cumplidas. Revisada `APROBADO` el 24-dic-2026; commit `43531dc`
  ya en `main` al registrar el veredicto.
- **Fuente:** `spec.md` R03, R05, R14, §6.1, §7.2, C07.
- **Alcance:** permitir que Alberto ingrese desde la interfaz
  autorizada los tres componentes **`2W`, `4W`, `OLVA`** para
  cada meta diaria de picking y packing (total = suma: 1243
  para ambas en el ejemplo 21-12 y 864 el 22-12, sin
  insertarlas automáticamente), y dos proyecciones manuales
  para cada hora de R13. Registrar un perfil mensual y
  excepciones por fecha **solo para las horas editadas**:
  el resto hereda el mes, y los demás días no cambian.
  Conservar historial consultable de ediciones del perfil
  mensual y excepciones (antes y después, autor, momento,
  fecha y hora afectadas) sin borrar versiones previas.
  Permitir editar
  manualmente ambos valores cuando cambia la dotación: el 22 había
  seis trabajadores menos; las proyecciones del libro quedaron
  iguales por descuido y no se deben precargar como excepción.
  Identificar procedencia del valor (mensual o excepcional) e
  impedir que un plan v0.4 pase a ser meta diaria sin
  confirmar su significado. Mostrar «sin meta»/«sin proyección»
  cuando falte dato; nunca inferirlos de los crudos.
- **Depende de:** inspección de `ParametroLocal` real; v0.5 aprobada.
  La inspección es de solo lectura; cualquier migración o
  escritura en el piloto exige autorización específica.
- **Hecho cuando:** las sumas de los tres componentes dan las
  metas de cada indicador; un cambio del perfil mensual no
  requiere recargar SAP. La excepción afecta solo la fecha y
  horas editadas, las otras heredan el mes; se pueden consultar
  las versiones anteriores y el responsable de cada cambio.
  No existe fórmula automática de dotación ni cambia Recepción;
  los planes antiguos permanecen identificables.
- **Evidencia:** casos de suma por componente, perfil mensual,
  excepción de una hora con otras heredadas, cambio posterior
  de la misma hora con historial, dato ausente y compatibilidad
  con parámetros existentes; migración en base temporal,
  pruebas y ambos `check`.

#### Evidencia de T10 — 24-dic-2026

**Piloto en solo lectura.** Daniel informó la inspección previa de
`ParametroLocal` con cero registros, `quick_check` correcto y SHA-256
`270fca46036fce1e0925e7ba83fbf88b60431841201a2eacaa391302ccb035e0`.
La primera lectura de la huella en esta sesión coincidió. **La huella
cambió durante la sesión** a
`3b83a7d7059dc587070e3a787ebf4bc246174f72f520c6b9fa554ab6b2c42e19`.
La última modificación del archivo fue a las 11:12:45 de Lima, antes
de crear la rama (11:12:57 según `git reflog`) y antes de ejecutar Django.
El último `last_login` coincide con ese segundo. Se desconoce el origen
del cambio. La comprobación posterior con SQLite `mode=ro&immutable=1`
y `query_only=ON` dio `quick_check` correcto, cero planes, cero entradas
en el registro del admin y última migración de la aplicación `0012`.
No se hizo login, migración ni escritura en el piloto como parte de T10.
Esta comprobación no acredita el ingreso de ninguna cuenta ni cierra T07.

**Parámetros y antecedente.** En el ETL anterior,
`src/etl/jobs/produccion.py`, función `limpiar_transformar_datos` (§7.3),
procesa actividades reales y calcula su total. No se encontró un cálculo
equivalente de metas por componentes o proyecciones manuales. Con los
crudos del 21, la prueba conserva 1187/1123 y muestra «sin meta» y
«sin proyección» aun con planes v0.4. Por R14 y D05, aprobadas por
Daniel el 23-dic, solo se usan valores ingresados por personal autorizado.
Los planes conservan su identificación y avance v0.4 por separado.

**Pruebas de administración y consulta.** El cliente de Django con
`is_staff` ingresó en el admin componentes de prueba de 800 + 400 + 43
y 700 + 300 + 243 para obtener 1243 en ambos indicadores. Cambiar OLVA
de picking a cero dio 1200/1243 sin recarga ni cambios en los crudos o
Recepción. La excepción del 22 con 559 + 137 + 168 dio 864 por indicador.
Estas cifras solo se usaron en pruebas. Se rechazan ternas incompletas,
valores negativos, fechas de otro mes y vigencias duplicadas. Sin una
suma positiva no se calcula avance.

Se probaron las dos proyecciones de las diez horas R13. Corregir solo
picking a las 10:30 del 22 dejó packing y las demás horas vinculadas al
mes, incluso tras editar el perfil. El 21 mantuvo sus valores mensuales.
Un segundo caso registró packing a las 09:00 del 22 con 45 mensual,
50 y 61 excepcionales y, al retirar la corrección, 70 del mes actualizado.
Se conservaron la excepción de las 18:00, la procedencia y el historial
de componentes y horas con valores anteriores y nuevos, autor y momento.
Se verificaron la consulta del historial, la denegación de cambios y
borrados y el bloqueo del admin para el lector. Se conserva el detalle
de transporte. Sin cambios en cargas horarias ni pantalla compacta.

**Migración y verificación.** `0013_metas_local` se generó y aplicó en
SQLite en memoria con configuración temporal. `makemigrations --check
--dry-run` no detectó cambios. La regresión con `MigrationExecutor`
partió de `0012` con un plan y una factura y comprobó todos sus campos
tras migrar, sin generar perfiles ni historial. Estas pruebas no
demuestran integración en el piloto.

- `.venv/bin/python src/manage.py test honda_operacion.test_tablero`
  pasó **52/52** y `.venv/bin/python src/manage.py test honda_operacion`
  pasó **167/167**.
- `.venv/bin/python src/manage.py check` y
  `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
  terminaron sin incidencias.
- `.venv/bin/python src/manage.py control_tablero --data-dir data`
  confirmó packing 572 el 02 y los ocho controles del 03. La lectura
  de MOVIMIENTOS de `AGENTS.md` dio 392, 1866 y 1773 filas.
  `git diff --check` sin incidencias.

#### Revisión independiente de T10 — 24-dic-2026

**Veredicto: `APROBADO` para T10.** Se inspeccionó el diff
`main...task/tablero-T10` de `43531dc` antes de su incorporación a
`main`: añade perfiles mensuales, excepciones por fecha e indicador,
proyecciones de las diez horas R13 e historial consultable con
valores anteriores, autor y momento; mantiene `ParametroLocal` v0.4
separado y no cambia Recepción. La revisión comprobó pruebas de
componentes `2W + 4W + OLVA`, herencia de horas no editadas,
correcciones sucesivas, procedencia, ausencia de valores, permisos
del admin y migración desde `0012` con planes antiguos conservados.
El antecedente `limpiar_transformar_datos` de `produccion.py` no
equivale a un cálculo de metas manuales (§7.3).

Reejecución: `test honda_operacion.test_tablero` **52/52**,
`test honda_operacion` **167/167**, ambos `manage.py check` sin
incidencias, `makemigrations --check --dry-run` sin cambios y
`control_tablero --data-dir data` correcto. La migración `0013` se
probó solo en base temporal, **no** en el piloto. En lectura
independiente del piloto se confirmó integridad `ok`, cero errores
de claves foráneas, cero planes v0.4 y última migración `0012`.
Su huella actual es
`3b83a7d7059dc587070e3a787ebf4bc246174f72f520c6b9fa554ab6b2c42e19`,
distinta de la previa a T10; la evidencia de implementación sitúa
la modificación antes de crear la rama, pero no identifica quién
la hizo. No se atribuye a T10 ni se declara verificado un
despliegue real o autorizado escribir en el piloto.

### T11 — Conjuntos de crudos por hora de extracción

- [x] Implementada el 24-dic-2026 en `task/tablero-T11` desde `main`
  limpio (`2f814b1`). D03 y aprobación explícita de v0.5 cumplidas,
  T08–T10 revisadas `APROBADO`. Revisada `APROBADO` el 24-dic-2026;
  commit `44a63de` ya en `main` al registrar el veredicto.
- **Fuente:** `spec.md` R01, R04, R08, R09, R13, §7.2, C08.
- **Alcance:** fecha y hora seleccionadas por Alberto antes de subir
  los **cinco crudos obligatorios** (`3001`, `3005`, `PACKING NUEVO`,
  `PENDIENTES`, `RESUMEN EXPORTACION`) del conjunto definido en D03.
  El desplegable ofrece
  **08:00, 09:00, 10:30, 11:30, 12:30, 13:30, 15:30, 17:30,
  18:00 y 20:00**. Guardar versiones, usuario,
  momento de carga, huellas y archivos con procedencia. Cada real
  horario lee únicamente el `3001` de ese conjunto. Definir versión
  vigente, corrección y repetición de una hora sin alterar otra.
  Revisar `CierreProductividad`/`ReporteProductividad` por fecha
  antes de diseñar persistencia: un campo `hora` en `CargaTablero`
  no conserva versiones SAP distintas por hora. Mantener Recepción
  compatible y dejar cierres v0.4 sin hora de extracción confirmada.
- **Depende de:** aprobación explícita de v0.5 (cumplida). D03 confirmó
  que los cinco crudos son obligatorios por hora, incluso
  `PACKING NUEVO`, que se conserva para futuras funciones.
  Si el versionado obliga
  a cambiar reglas de PRODUCTIVIDAD o Recepción, detenerse y pedir
  aprobación documental antes de modificar esos módulos.
- **Hecho cuando:** los cinco archivos son necesarios por cada
  hora; la ausencia de cualquiera impide publicar su real.
  Dos horas del mismo día preservan ambos reales,
  repetir un conjunto no duplica, corregir una hora conserva la
  versión anterior sin modificar otra, y una hora sin carga no tiene
  real ni se rellena. Carga inválida o incompleta no publica real.
- **Evidencia:** fixtures de dos horas y corrección/repetición,
  huellas y trazabilidad, migración en copia, suite y ambos `check`.
  Sin crudos intermedios reales del 21-12 no afirmar conciliación
  histórica real por hora.

#### Evidencia de T11 — 24-dic-2026

**Persistencia y compatibilidad.** Se inspeccionaron `CierreProductividad`,
`ReporteProductividad`, `guardar_cierre`, `registrar_sap` y `obtener_corte`.
El flujo diario busca un cierre por fecha y la base limita a uno los
reportes activos por cierre y centro. Activar el SAP de cada hora en
ese cierre cambiaría la referencia diaria. Por eso la migración aditiva
`0014_conjuntos_horarios` conserva los originales horarios de Local en
`CrudoHorario` (XLSX íntegro por SHA-256). `ConjuntoHorario` tiene cinco
referencias obligatorias y una única versión activa por fecha y hora R13.
`IntentoHorario` registra versión, usuario, momento, nombres recibidos,
repetición y vínculo a la carga de Base si se adjuntó. No se copian
filas SAP procesadas a un segundo almacén. Los lectores existentes
recuperan archivo, hoja, fila, columna y valores desde el XLSX archivado.

El formulario de personal permite elegir la hora de Local o guardar
explícitamente el corte diario sin hora, incluida la Base por separado.
La Base adjunta a una hora conserva su vigencia diaria y por sí sola
no desplaza el corte de Recepción. Las cargas horarias dejan intactos
los reportes diarios, su activación y el histórico de exportaciones.
Para el resumen actual de Local se usa la última extracción del día
si existe, aunque se corrija después una hora anterior. Un día heredado
sin conjuntos mantiene el flujo diario y sus diez reales horarios vacíos.
No se modificaron las plantillas de Local ni de Recepción.

**Pruebas con XLSX sintéticos.** Se ejercitaron por HTTP las diez horas,
los permisos, la fecha y hora obligatorias de Local y el rechazo de
horas ajenas a R13. Los mismos cinco archivos en diez horas ocuparon
cinco originales y diez conjuntos. Se verificaron sus bytes, SHA-256,
coordenadas, código ` SPT00001 `, total SAP 999 frente a suma 19,
cambio de nombre y segundo usuario en una repetición.

| Caso controlado | 08:00 picking / packing | 09:00 | 10:30 picking / packing |
| --- | ---: | --- | ---: |
| Carga en orden inverso | 11 / 7 | Sin carga | 37 / 25 |
| Corrección del 3001 de las 08:00 | 14 / 7 | Sin carga | 37 / 25 |
| Reenvío de la versión inicial | 14 / 7 | Sin carga | 37 / 25 |
| Corrección solo de PENDIENTES | 14 / 7 | Sin carga | 37 / 25 |

La primera versión sigue consultable con 11/7. Se distinguió un 0/0
observado en otra fecha de una hora sin carga. Omitir cada crudo por
turno, enviar SAP idénticos o una celda inválida de PENDIENTES impidió
publicar o reemplazar reales. Una Base ya vinculada a otra fecha revirtió
la transacción. Se comprobaron las restricciones de hora, vigencia y
referencias obligatorias. Una referencia de tipo equivocado y una
versión sin intento aceptado tampoco aportaron reales. Un cierre diario
del mismo día y una exportación horaria intermedia con otro avanzado
dejaron invariables el resultado de Recepción y su creación diaria.

**Antecedente de §7.3.** En `src/etl/jobs/produccion.py`,
`limpiar_transformar_datos` forma la llave con fecha, SAP y centro.
Las dos observaciones de la misma persona y centro compartirían llave.
Con los códigos normalizados de la fixture de las 08:00, el filtro
SPT incluiría 40/30 de Kits además de 11/7. TABLERO aplica R11 y
conserva solo 11/7 en el indicador. Las 45 líneas avanzadas que daría
`despacho_3001.py` con 90 repuestos al 50 % tampoco se suman por R12.
La separación por hora y los cinco originales aplican R13 y D03,
aprobadas por Daniel el 23-dic. Los archivos reales disponibles **no
acreditan una conciliación histórica por hora**.

**Migración y controles.** En SQLite temporal se aplicó la cadena hasta
`0014`. La prueba con `MigrationExecutor` partió de `0013`, comparó
antes y después todos los campos del cierre, reportes, archivos e
intentos diarios y verificó que no se crearon horas. En configuración
temporal, `makemigrations --check --dry-run` no detectó cambios.

- `.venv/bin/python src/manage.py test honda_operacion.test_tablero`
  pasó **61/61** y `.venv/bin/python src/manage.py test honda_operacion`
  pasó **176/176**.
- `.venv/bin/python src/manage.py check` y
  `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
  terminaron sin incidencias.
- `control_tablero --data-dir data` confirmó packing 572 el 02-12
  y los ocho controles diarios del 03-12. La lectura de MOVIMIENTOS de
  `AGENTS.md` dio 392, 1866 y 1773 filas. `git diff --check` sin incidencias.
- Sin migraciones ni escrituras en el piloto. Su SHA-256 antes y después
  fue `3b83a7d7059dc587070e3a787ebf4bc246174f72f520c6b9fa554ab6b2c42e19`.
  La base temporal no demuestra integración en el piloto.

#### Revisión independiente de T11 — 24-dic-2026

**Veredicto: `APROBADO` para T11.** Se inspeccionó el diff
`main...task/tablero-T11` de `44a63de` antes de su incorporación a
`main`. El diseño guarda cinco XLSX por conjunto de fecha y hora,
registra los intentos aceptados y conserva las versiones anteriores
al corregir una hora; no activa los reportes SAP diarios ni asigna
hora a cierres heredados. Las pruebas cubren dos horas, repetición,
corrección aislada, ausencia de archivos, carga inválida, permisos,
procedencia y compatibilidad de Recepción.

Reejecución: `test honda_operacion.test_tablero` **61/61**,
`test honda_operacion` **176/176**, ambos `manage.py check` sin
incidencias, `makemigrations --check --dry-run` sin cambios y
`control_tablero --data-dir data` correcto. La lectura de los tres
archivos de MOVIMIENTOS dio 392, 1866 y 1773 filas; `git diff
main...HEAD --check`, sin incidencias. En lectura aislada del piloto,
`quick_check` dio `ok`, `foreign_key_check` cero filas, la última
migración fue `0012` y no existía tabla de conjuntos horarios. Su
SHA-256 antes y después fue
`3b83a7d7059dc587070e3a787ebf4bc246174f72f520c6b9fa554ab6b2c42e19`.
Las horas múltiples se verificaron con XLSX sintéticos, no con una
serie real. La migración `0014` se probó solo en base temporal;
no se verificó el despliegue en el piloto ni se autorizaron
escrituras en él.

### T12 — Pantalla compacta de Local

- [x] Implementada el 24-dic-2026 en `task/tablero-T12` desde `main`
  limpio (`8dc98e6`), con v0.5 aprobada y T08–T11 revisadas
  `APROBADO`. Daniel confirmó después su aprobación y merge a `main`
  (`a76ae73`); no consta un acta de revisión independiente.
- **Fuente:** `spec.md` R05, R06, R12–R15, §6.1, C07–C08.
- **Alcance:** reorganizar `/local/` para mostrar picking y packing
  reales, meta diaria, avance y proyecciones manuales por hora junto
  a los reales de cada conjunto aceptado; mostrar las dos tablas
  por colaborador y retirar el detalle extenso de `PACKING NUEVO`.
  Distinguir fecha/hora de extracción de «sin carga» y cierres
  antiguos sin hora. Mantener lectura para `ver_tablero`, edición
  solo por personal autorizado y Recepción sin rediseño. No incluir HUB.
- **Hecho cuando:** para el 21-12 el cuadro presenta 1187/1123 y
  meta 1243 solo si Alberto la ingresó; presenta cada proyección
  manual por separado del real cargado, sin interpolación, y ambas
  tablas concilian cuando hay `Base` válida. No aparece tabla por
  transporte ni se pierden archivos.
- **Evidencia:** pruebas de plantilla y permisos con valores presentes,
  faltantes, excepción diaria, múltiples horas y cierre heredado;
  suite, ambos `check` y contraste visual documentado. La fila
  `Local!H11=L11=864` del libro del 22 no prueba un corte SAP:
  los crudos finales registran 950/770.

#### Evidencia de T12 — 24-dic-2026

**Contraste visual.** Se revisaron en Chrome las respuestas de `/local/`
del cliente Django con SQLite en memoria y las hojas de estilo locales.
A 1024–1366 px se ven juntos los dos resúmenes, las diez horas con
columnas de real observado, proyección manual y meta por actividad,
y las dos tablas por colaborador en paralelo con sus totales. A 360 y
390 px los bloques se apilan y la tabla horaria admite desplazamiento
horizontal. El plan mensual v0.4 queda plegado aparte. Se retiró el
detalle por transporte. Los archivos, huellas e intentos se conservan.

| Cierre diario con Base del día | Real picking / packing | Meta ingresada en prueba | Avance picking / packing |
| --- | --- | --- | --- |
| 21-12, antes del alta | 1187 / 1123 | sin meta | sin meta |
| 21-12, con perfil mensual | 1187 / 1123 | 1243 / 1243 | 95,49 % / 90,35 % |
| 22-12, con excepción diaria | 950 / 770 | 864 / 864 | 109,95 % / 89,12 % |

Los tres casos muestran «Cierre diario sin hora confirmada» y diez
horas «sin carga». `Local!H11=L11=864` del 22 no genera una observación
SAP. Las pruebas contrastan las filas y totales de ambas tablas con el
reparto de `3001` y la Base diaria. El 21 concilian con el libro. El 22
se conserva el cambio de persona de `SPT09701` y la diferencia de 257
líneas de picking frente a las 693 del libro, sin presumir la causa.

**Horas y permisos.** Con cinco XLSX sintéticos por hora, a las 08:00
se observaron 11/7 y tras corregir esa hora, 14/7. Las 09:00 conservaron
una proyección de picking de 23 sin real. A las 10:30 el resumen y
«Sin asignar» mostraron 37/25 sin Base. La proyección de picking pasó
de 36 a 38 por excepción y packing mantuvo 28 del mes. Otro caso
distingue el real 0/0 y la proyección cero de los datos ausentes.
Estas fixtures comprueban la presentación y el aislamiento de las
horas. Faltan crudos intermedios del 21 para validar una serie real.
Se comprobó login, 403 sin permiso, consulta con `ver_tablero` o personal,
POST a Local rechazado (405) y carga y edición en admin restringidas
al personal. Recepción conserva su plantilla y controles.

**Antecedente de §7.3.** `limpiar_transformar_datos` de
`src/etl/jobs/produccion.py` usa fecha, SAP y centro, sin hora de
extracción. Las dos observaciones de la misma persona compartirían
llave. `usuarios.py` forma nombres sin la vigencia diaria de R15.
El cálculo de `despacho_3001.py` aportaba 40 líneas adicionales el 21
en v0.4. Según R12–R15 aprobadas por Daniel el 23-dic, Local muestra
1123 de packing, separa cada extracción y usa solo parámetros ingresados.

**Verificación en bases de prueba y límites.**

- `.venv/bin/python src/manage.py test honda_operacion.test_tablero`
  pasó **64/64** y `.venv/bin/python src/manage.py test honda_operacion`
  pasó **179/179**.
- `.venv/bin/python src/manage.py check` y
  `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`
  finalizaron sin incidencias. `control_tablero --data-dir data` confirmó
  572 de packing el 02 y los ocho controles del 03. La lectura de
  MOVIMIENTOS de `AGENTS.md` dio 392, 1866 y 1773 filas.
- **Cambió la huella del piloto durante la sesión.** SHA-256 inicial
  `3b83a7d7059dc587070e3a787ebf4bc246174f72f520c6b9fa554ab6b2c42e19`
  y posterior
  `d89718f3379bcd6b2d64bbe44f76f537de62701f17d23fb0b6f557838d4b0350`.
  La modificación coincide con el último `last_login` a las 12:02:44
  de Lima. Se desconoce el origen del cambio. La inspección posterior
  con SQLite de solo lectura, `immutable=1` y `query_only=ON`, dio
  `quick_check` correcto, cero infracciones de claves foráneas, cero
  planes v0.4 y última migración de la aplicación `0012`. T12 no
  inició sesión, escribió ni migró el piloto. No se acreditó despliegue
  ni ingreso operativo. T07 sigue abierta.

#### Estado posterior de T12 — 24-dic-2026

Daniel confirmó en esta conversación que T12 ya fue aprobada y mergeada
en `main`. Se verificó que `main` contiene `a76ae73`, commit de T12,
con el árbol de trabajo limpio antes de esta actualización documental.
La evidencia de implementación consta arriba; no se registra un veredicto
de revisión independiente sin su acta. El merge no acredita despliegue
en el piloto ni autoriza aplicar las migraciones `0013` y `0014`.

## Puesta en marcha de Local v0.5 — tarea aprobada

### T13 — Respaldo y aplicación de `0013` y `0014` al piloto

- [ ] **Alcance y escritura aprobados expresamente por Daniel el 24-dic-2026
  en esta conversación. Ejecutada y pendiente de revisión independiente.**
  La autorización se limita a aplicar
  `0013_metas_local` y `0014_conjuntos_horarios` al piloto original después
  de cumplir todas las comprobaciones previas de T13. No autoriza cargas,
  parámetros ni cambios de cuentas. Las autorizaciones de T06.1 y T07
  tampoco se amplían.
- **Fuente:** `spec.md` v0.5 aprobada, §7.2, §7.4, R03–R06, R13–R15 y
  C07–C08; T10 (`0013_metas_local`) y T11 (`0014_conjuntos_horarios`);
  precedente T06/T06.1; `specs/pendientes_operacion.md` §1.
  Es una operación de despliegue de reglas ya aprobadas, sin regla de
  negocio nueva ni reutilización adicional de lógica del ETL anterior.
- **Alcance:**
  - En solo lectura, identificar la ruta absoluta del piloto original,
    configuración efectiva de Django, estado de `django_migrations`,
    integridad y claves foráneas, SHA-256 y conteos de referencia.
    Inspeccionar `ParametroLocal` v0.4, cuentas y permisos, cierres,
    reportes, cargas, archivos, vigencias e historiales existentes sin
    imprimir datos personales. La última lectura documentada (24-dic-2026)
    encontró `0012` y ningún plan v0.4; no presumir que siga así.
    La huella cambió durante T12 por una causa no determinada: comparar
    con el estado actual y detenerse si hay alteraciones sin explicar,
    escrituras concurrentes o dudas sobre el destino.
  - Inspeccionar con el código aprobado el plan de migraciones y sus
    dependencias antes de escribir. Se esperan `0013_metas_local` y
    después `0014_conjuntos_horarios` como únicas pendientes de
    `honda_operacion` si el original permanece en `0012`; si hay otras
    migraciones pendientes, una aplicación parcial, un plan distinto o
    datos incompatibles, detenerse y consultar antes de migrar.
  - Preparar una copia aislada fuera de Git, confirmar que Django apunta
    únicamente a esa copia y ensayar allí las migraciones previstas.
    Verificar la conservación de registros anteriores, el estado de los
    planes v0.4, la integridad y las relaciones, las nuevas estructuras
    para metas/historial y conjuntos horarios, y las consultas de Local y
    Recepción sin regresión. No ingresar metas, Base ni archivos operativos
    por suposición; si hacen falta valores de prueba, usarlos solo en otra
    base de ensayo identificada, nunca en el original ni atribuirlos a
    Alberto. Una prueba en copia no acredita la integración real.
  - Antes de cualquier migración del original y con autorización
    específica registrada, confirmar ausencia de escritores concurrentes,
    crear un respaldo consistente, protegido y recuperable fuera de Git;
    verificar integridad, apertura/restauración aislada, migraciones,
    conteos y SHA-256 del respaldo; conservarlo. Identificar sin ambigüedad
    el archivo al que apunta Django, volver a comparar plan y estado
    inmediatamente antes de ejecutar. Si no hay exclusividad o no se
    cumple una comprobación previa, detenerse sin escribir.
  - Aplicar al original exclusivamente las migraciones autorizadas que
    sigan pendientes, en orden. Después comprobar `migrate --check`,
    `manage.py check` (local y ensayo cuando corresponda), integridad,
    claves foráneas, migraciones efectivas, cuentas/permisos y persistencia
    de todos los datos y conteos previos; comprobar que las nuevas tablas
    y relaciones existen sin reinterpretar planes v0.4 ni atribuir horas
    a cierres anteriores. Registrar SHA-256 antes/después del original
    y del respaldo, sin suponer que la huella del original deba conservarse.
    Si las dos ya estaban aplicadas al llegar, verificar y documentar
    ese estado, sin repetir escrituras ni atribuirlas a T13.
- **No incluye:** editar código o migraciones, modificar specs o reglas,
  cargar XLSX/Base o parámetros reales, crear/activar cuentas, asignar
  contraseñas, cambiar permisos, iniciar sesión en el piloto, probar una
  serie horaria real, restaurar automáticamente un respaldo, ampliar
  Recepción/HUB, hacer merge o push. T07 conserva sus pendientes propios.
- **Depende de:** T10 y T11 revisadas `APROBADO` y en `main` (cumplido);
  T12 confirmada mergeada (sin acta independiente); aprobación explícita
  de este alcance y autorización específica de Daniel para escribir
  `0013`/`0014` en el piloto original (ambas confirmadas el 24-dic-2026
  en esta conversación). El ensayo
  conforme, el respaldo recuperable y la exclusividad son puertas
  obligatorias antes de la primera escritura. No depende del cierre de
  T07 ni autoriza sus operaciones.
- **Hecho cuando:** constan estado previo, plan y resultado conforme en
  copia; respaldo conservado, íntegro y recuperable; con autorización
  registrada, `0013` y `0014` figuran aplicadas en el original sin otras
  migraciones inesperadas; los controles posteriores pasan, permanecen
  los datos, cuentas, permisos y planes previos sin reinterpretación y no
  hubo cargas ni parámetros inventados. Si una comprobación falla o
  falta autorización, detenerse, preservar original y respaldo, informar
  estado exacto y mantener T13 abierta.
- **Evidencia requerida:** aprobación y autorización identificables;
  comandos, configuración/destino comprobado, plan de migración antes y
  después, resultados de ensayo en copia, controles de integridad y
  conteos comparados, ruta protegida/tamaño/huella y prueba de
  recuperación del respaldo, huellas del original antes y después,
  resultados de comprobaciones posteriores y límites de lo no
  verificado, sin credenciales ni datos personales. Revisión
  independiente antes de declarar T13 cerrada.

#### Lectura previa de T13 — 24-dic-2026; bloqueo antes de la ejecución

Tras la aprobación de Daniel, una lectura del original con Python `-B`,
SQLite `mode=ro&immutable=1` y `PRAGMA query_only=ON` constató `quick_check=ok`,
`foreign_key_check=0`, ninguna tabla de `PerfilLocal` ni `ConjuntoHorario` y
última migración `honda_operacion 0012`. No había archivos auxiliares
SQLite. El SHA-256 actual es
`aef99c190ed8a05175800046cc234231603c7722d8cd2f5e8de926e80cff6aaf`,
distinto del último documentado en T12
(`d89718f3379bcd6b2d64bbe44f76f537de62701f17d23fb0b6f557838d4b0350`).
El archivo mide 9.392.128 bytes y su modificación figura el
24-dic-2026 a las 19:24:14 (-05:00).

Frente al cierre de T07, constan 6 `ArchivoTablero` (antes 0), 12
`CargaTablero` (antes 0), 4 cierres (antes 2), 9 reportes de
productividad (antes 5), 7 cargas de productividad (antes 3) y 8 sesiones
(antes 9). `ParametroLocal` conserva cero filas. La lectura no establece
quién ni cómo hizo esos cambios, ni si las cargas son las esperadas.
**T13 queda bloqueada:** confirmar la procedencia y conservación de este
estado y reconciliarlo con las comprobaciones previas antes de entregar
la aplicación de migraciones a Codex. No se realizó copia, respaldo,
migración ni escritura en el piloto en esta lectura.

**Aclaración posterior de Daniel (24-dic-2026):** realizó algunas cargas
para probar la aplicación y no necesita conservar esas cargas de prueba.
Esto explica la presencia de cargas nuevas en general, pero no identifica
por sí solo cada diferencia de tablas y sesiones. No se pidió borrar
filas concretas ni se autorizó una limpieza; T13 continúa siendo una
migración sin eliminación de datos. Codex puede iniciar la comprobación
de solo lectura y el ensayo en copia, pero debe reconciliar el estado
real y detenerse antes de escribir si aparecen diferencias sin explicar.

#### Ejecución de T13 — 24-dic-2026

**Identificación y pausa.** `git status --porcelain` vacío en `main`
(`8019e9b`). `git diff --stat a76ae73 -- src` sin diferencias. Se comprobó
`git check-ignore -v`, `Path.resolve(strict=True)`, un único enlace,
inodo 47512353, diario SQLite `delete` y ausencia de auxiliares.
El único alias Django, `default` de `honda_operacion.settings`, usa
`django.db.backends.sqlite3`. Su ruta y `PRAGMA database_list` coincidieron
con `$HOME/DevProjects/Honda-Operacion/productividad_piloto.sqlite3`.

La primera lectura coincidió con «Lectura previa de T13» en tamaño,
modificación y SHA-256. `/bin/ps` y `/usr/sbin/lsof -nP` detectaron
`src/manage.py runserver 127.0.0.1:8000` con conexiones activas. A las
19:47:02 de Lima cambió la huella y se observó una sesión adicional
(8 a 9) y un nuevo `last_login`. Se detuvo la ejecución antes de escribir.
Daniel reconoció el ingreso, los cambios de acceso de los dos lectores y
las diferencias de sesiones, indicó conservar todo y autorizó detener
ese servidor y dejarlo apagado. Se comprobaron PID, filiación, inicio,
comando, directorio y escucha antes de enviar `SIGTERM` al proceso
servidor. Finalizaron ambos procesos. Se repitieron los controles de
procesos, descriptores del piloto y escucha en 8000, sin actividad.

**Reconciliación en lectura.** Se ejecutaron comprobaciones por entrada
estándar con `PYTHONPATH=src .venv/bin/python -B -u -` (Django 5.2.20,
SQLite 3.54.1), `mode=ro`, `PRAGMA query_only=ON` y transacciones de
lectura. Se compararon filas por clave con el respaldo previo a T07,
cuya huella coincidió con la registrada, y con las altas y permisos
documentados en T07. Se identificaron las dos altas y sus permisos
directos, el cambio de staff y los accesos confirmados. Frente al
respaldo, ocho sesiones coincidían, faltaba una antigua y había una nueva.
No se atribuye cada evento a una persona a partir de esos metadatos.

- Respecto a T07 se añadió un origen cuya huella y contenido coinciden
  con `Seguimiento 22-12-2026.xlsx`, una carga, 11 hojas, 11 vínculos y
  11 vigencias. Esta ingesta no equivale a una Base de TABLERO.
- Se identificaron dos cierres (21 y 22), cuatro reportes y seis archivos
  de TABLERO nuevos. Se cotejaron las diez huellas con los XLSX locales,
  las filas y valores SAP y las celdas de los otros crudos, respetando
  los nombres originales aunque cambie el nombre del archivo local.
  Los cuatro intentos de productividad coinciden por instante y corte
  con cuatro tandas de tres intentos de TABLERO. Las dos primeras son
  iniciales del 21 y 22. Las dos del 24 a las 12:13:54 y 12:14:42
  repiten el corte del 22 con las mismas versiones y archivos.
  Se conservaron los 12 intentos, incluidas las pruebas.
- `obtener_corte` reprodujo los controles diarios de T08. Antes de
  migrar, `contexto_recepcion` requería `honda_operacion_intentohorario`,
  tabla aún ausente en `0012`. Se usaron los controles diarios como
  referencia para verificar las consultas completas después de migrar.
  Al comparar las lecturas de Django y SQLite se verificó campo a campo
  que las diferencias de representación eran fechas y horas convertidas
  por Django. Las comparaciones posteriores usaron el mismo lector a
  ambos lados.

**Plan y ensayo.** Se inspeccionaron ambos archivos de migración,
`MigrationExecutor`, el historial y `call_command("migrate", "--plan")`.
El plan global y el dirigido a `0014_conjuntos_horarios` coincidieron.
Solo quedaban `0013_metas_local` desde `0012_parametro_factura` y después
`0014_conjuntos_horarios`, ambas hacia adelante, con la dependencia
de usuario satisfecha. No hubo conflictos ni otras pendientes.

Se crearon copias independientes en directorios 0700 de `/private/tmp`
con archivos 0600 y SHA-256 igual al original previo a migrar. El filtro
de `sqlite3.connect` solo admitió la URI de la copia de cada ensayo.
Se verificó el destino efectivo antes de migrar. En el primer ensayo
ambas migraciones pasaron. La comprobación posterior de consultas
intentó `BEGIN IMMEDIATE` con `query_only` y SQLite lo rechazó. Se
verificó la copia ya migrada en lectura con `DEFERRED` y se repitió el
procedimiento completo en una segunda copia, usando `DEFERRED` solo
para la verificación de lectura. Pasaron conservación, esquema, integridad,
relaciones, permisos, consultas y plantillas. La segunda copia migrada
midió 9.482.240 bytes, SHA-256
`669f24f8f8c0978d33baf33d1d8488704d0a1b6ff21e035327e9226c9e9d2c2f`.
Tras la comparación final se retiraron solo las dos copias temporales
de ensayo, identificadas por ruta y huella.

**Respaldo conservado fuera de Git.**
`$HOME/Honda-Operacion-respaldo-T13-20261224-r9_7lvbu/productividad_piloto_pre_0013.sqlite3`.
Tras comprobar exclusividad, se mantuvo una lectura SQLite durante
`shutil.copyfileobj` de `rb` a `xb`, con `fsync`, directorio 0700 y
archivo 0400. Se reabrió en lectura y se recuperó por
`sqlite3.Connection.backup` a `:memory:`. Original, respaldo y recuperación
coincidieron en esquema y filas con multiplicidad de las 26 tablas,
incluidas las 30 migraciones hasta `0012`. En los tres,
`PRAGMA integrity_check` dio `ok` y `PRAGMA foreign_key_check` cero filas.
La recuperación se comprobó de nuevo inmediatamente antes de migrar.

| Archivo y momento | Bytes | SHA-256 con `shasum -a 256` |
| --- | ---: | --- |
| Primera lectura, antes del ingreso confirmado | 9.392.128 | `aef99c190ed8a05175800046cc234231603c7722d8cd2f5e8de926e80cff6aaf` |
| Original estabilizado antes de migrar y respaldo antes y después | 9.392.128 | `cfc2784ab5907a6e027aef67e4e29221055b4f86bb4117f413a03d0e8e06d85c` |
| Original migrado y tras los controles | 9.482.240 | `89f0ce37ad59d60d4b5a05da7aeb7ade14e5757ab22233c1d55cf657bc95ed01` |

**Aplicación al original.** Se comprobó de nuevo Git limpio, la ausencia
de descriptores y de escucha en 8000 y la identidad del archivo. En una
única conexión Django limitada a la URI del piloto con `mode=rw` y
espera cero se usó `PRAGMA locking_mode=EXCLUSIVE` y `BEGIN EXCLUSIVE`
seguido de `COMMIT`. Bajo bloqueo se repitieron huella, integridad, filas,
permisos, destino y plan. Un segundo proceso obtuvo `SQLITE_BUSY` antes
y después de migrar. El autorizador SQLite impidió modificar las tablas
previas de aplicación y cuentas y limitó las altas en tablas previas
a los registros de migración y catálogos de Django.

Se ejecutó una vez en el piloto
`call_command("migrate", "honda_operacion", "0014_conjuntos_horarios", "--noinput", database="default")`.
El 24-dic-2026 a las 19:53:54 de Lima se aplicaron en orden
`0013_metas_local` y `0014_conjuntos_horarios`, ambas con resultado `OK`.

**Comprobación del original.** Bajo bloqueo y en una nueva lectura
independiente se verificaron las filas anteriores, las relaciones y
las consultas. La comparación directa con el respaldo conservó todas
las filas de negocio, cuentas, permisos asignados, sesiones e historial.
El esquema y las filas del original migrado coincidieron con el segundo
ensayo salvo los instantes de aplicación de las dos migraciones.

| Control | Antes | Después |
| --- | ---: | ---: |
| Tablas con `sqlite_sequence` / migraciones | 26 / 30 | 31 / 32 |
| Tipos de contenido / permisos de catálogo | 20 / 86 | 25 / 106 |
| Cuentas / activas / staff / superusuarios | 3 / 3 / 1 / 0 | 3 / 3 / 1 / 0 |
| Grupos / miembros / permisos de grupo / directos | 1 / 1 / 6 / 2 | 1 / 1 / 6 / 2 |
| Sesiones / entradas del admin | 9 / 0 | 9 / 0 |
| Orígenes / cargas / vínculos / hojas / vigencias / contratos | 3 / 6 / 61 / 31 / 31 / 10 | 3 / 6 / 61 / 31 / 31 / 10 |
| Archivos / cargas de movimientos | 3 / 3 | 3 / 3 |
| Cierres / reportes / activos / cargas de productividad | 4 / 9 / 8 / 7 | 4 / 9 / 8 / 7 |
| Archivos / intentos de TABLERO | 6 / 12 | 6 / 12 |
| Planes v0.4 / parámetros por factura | 0 / 0 | 0 / 0 |

Las únicas altas de catálogo son cinco tipos y sus 20 permisos estándar,
sin asignaciones. En `sqlite_sequence` avanzaron los contadores de esos
dos catálogos y migraciones y apareció el de conjuntos en cero.
Se verificaron las cinco tablas nuevas vacías, diez claves foráneas,
dos metas generadas y restricciones de perfil, excepción, hora, vigencia
y versión. Integridad `ok`, cero infracciones de claves foráneas.

En copia y original se ejecutaron `contexto_local`, `contexto_recepcion`
y `render_to_string` sin login. Local mostró el 22 con 950/770,
Base pendiente, cantidades sin asignar, sin meta ni proyecciones,
cierre sin hora y diez horas sin carga. El 21 mantuvo 1187/1123.
Los cortes 02 y 03 siguieron incompletos. Recepción del 22 conservó
12882, 8075, 4807, 489, 529 y 602, con 114 filas de planificación.

- `.venv/bin/python -B src/manage.py migrate --check` terminó con código
  0 y `migrate --plan` sin operaciones pendientes.
- `.venv/bin/python -B src/manage.py check` y
  `.venv/bin/python -B src/manage.py check --settings=honda_operacion.settings_ensayo`
  sin incidencias. `.venv/bin/python -B src/manage.py test honda_operacion`
  pasó **179/179** en base de pruebas. La lectura de MOVIMIENTOS de
  `AGENTS.md` dio 392, 1866 y 1773 filas.
- El servidor quedó apagado por indicación de Daniel. No se inició sesión
  ni se probó HTTP real, una carga operativa o una serie horaria real.
  Se conservó el piloto migrado sin restaurarlo. No se eliminaron cargas,
  se ingresaron parámetros ni se cambiaron cuentas. T07 sigue abierta.
  T13 espera revisión independiente.

#### Revisión independiente de T13 — 24-dic-2026

**Veredicto: `APROBADO` para la aplicación de `0013` y `0014` y conservación
de los datos previos.** `main` ya contenía el commit documental `029e24e`
al revisar: `git diff main...HEAD` estaba vacío, por lo que se contrastó
ese commit con su padre y el «Hecho cuando» de T13. Árbol limpio;
el commit solo añadió evidencia en este `tasks.md`. La aprobación y la
autorización de Daniel constan arriba; no se infieren autorizaciones para
cargas, borrados o cuentas.

- Revisión independiente en **solo lectura** de original y respaldo T13:
  SHA-256 `89f0ce37ad59d60d4b5a05da7aeb7ade14e5757ab22233c1d55cf657bc95ed01`
  y `cfc2784ab5907a6e027aef67e4e29221055b4f86bb4117f413a03d0e8e06d85c`,
  respectivamente, coincidentes con la evidencia de ejecución.
  `PRAGMA integrity_check` devolvió `ok` y `foreign_key_check` cero
  infracciones en ambos. El respaldo se recuperó en memoria y pasó
  ambos controles; su última migración era `0012_parametro_factura`.
- La comparación independiente de filas con multiplicidad confirmó
  igualdad de las **22 tablas anteriores de datos** (excluidos catálogos
  y `django_migrations`). En el original aparecen solo las dos migraciones
  nuevas de `honda_operacion`, `0013_metas_local` y
  `0014_conjuntos_horarios`; las cinco tablas nuevas están vacías.
  Migraciones totales 30→32, tipos de contenido 20→25 y permisos de
  catálogo 86→106. No se detectó pérdida ni cambio de datos anteriores.
- Reejecución: `.venv/bin/python -B src/manage.py test honda_operacion`
  **179/179**, ambos `manage.py check` sin incidencias y lectura de los
  tres MOVIMIENTOS **392/1866/1773** filas. Se usó clave de prueba en
  entorno para evitar escribir la clave local. La huella del piloto siguió
  igual después; estas pruebas usan base temporal y no sustituyen la
  comparación independiente del original.
- **Límites:** no se reprodujo retrospectivamente el bloqueo exclusivo
  durante la escritura, ni se hizo ingreso HTTP real, carga operativa o
  serie horaria real. El respaldo y los controles constan; la revisión
  no cierra T07 ni autoriza nuevas escrituras en el piloto.

## Incremento HUB diario v0.6 — tarea aprobada

### T14 — Archivar y resumir HUB diario

- [ ] **Habilitada para implementación.** Daniel aprobó expresamente
  `spec.md` v0.6 el 28-dic-2026; no autoriza cargar archivos ni
  aplicar migraciones en el piloto original. Una sesión, una tarea,
  rama `task/tablero-T14` desde `main` limpio.
- **Fuente:** `spec.md` §2.3, R16–R18, §6.3, §7.5, C09–C10 y D06–D08;
  `data/HUB-21.XLSX`, `HUB-22.XLSX`, libros `Seguimiento` de ambos
  días y ETL anterior `src/etl/jobs/despacho_3005.py`,
  `limpiar_transformar_datos` (comparación y límites en §7.5).
- **Alcance:** crear un formulario HUB separado que exige corte
  explícito y un XLSX con `Sheet1`, DT y líneas; validarlo antes de
  escribir. Guardar bytes y filas de origen con coordenadas y huellas,
  versiones por fecha, una activa e intentos aceptados, incluidos los
  repetidos. Exponer para el panel un resumen diario de la última
  versión activa: líneas actuales, fecha del corte y diferencia solo
  con el día calendario anterior confirmado, conservando negativos.
  Rechazar fecha ausente, encabezados o líneas inválidas y archivo
  idéntico asociado a otro corte sin confirmación; no inferir fecha
  del nombre. Usar protección `is_staff` para carga y consulta de
  resultados HUB en este primer alcance. Inspeccionar dependencias
  migratorias reales y probar toda migración nueva solo en SQLite
  temporal/copia; no migrar ni cargar el piloto sin autorización propia.
- **No incluye:** ETL previo de calendario, `FLGP`, truncamiento de
  pendientes, proyecciones horarias, clasificación de estados,
  normalización numérica de DT, HUB para lectores, cambios al cálculo
  de Recepción o Local, panel inicial (V04), cargas reales ni limpieza
  del piloto.
- **Depende de:** aprobación de v0.6 y T10/T11 en `main`
  (cumplidas). D06–D08 se resolvieron para el alcance mínimo:
  solo staff y diferencia respecto del día calendario anterior,
  con posibilidad de negativos; T14 no amplía permisos lectores.
  No depende de T07 para prueba en base temporal.
- **Hecho cuando:** `HUB-21.XLSX` da 24 DT, 8368 líneas y «sin corte
  anterior» si no se cargó el 20; con `HUB-22.XLSX`, 24 DT, 8366
  líneas y −2 si el 21 está aceptado; 02/03 dan 3962/3962 y 0
  solo con ambos cortes. Repetición no duplica totales e historial;
  corrección conserva versión antigua; DT de diez dígitos no se
  alteran para coincidir con los seis del libro. Sin fuente o
  encabezado válido no se publica cifra. Las pruebas de permisos,
  persistencia y regresión (Local/Recepción y suite) pasan en base
  temporal; el piloto original sigue intacto.
- **Evidencia requerida:** cotejo de huellas y 24 DT de ambos crudos,
  `ZLP_75!Tabla7/Tabla8` y `Hub!B2/B4/B5` del mismo corte,
  comparación de comportamiento con `limpiar_transformar_datos`,
  capturas de estados sin anterior/negativo y permisos, comandos,
  pruebas y huella del piloto antes/después si se consulta en
  solo lectura. No atribuir cifras horarias del Excel a este flujo.

## Reorientación operativa v0.7

### T15 — Consultar líneas pendientes de packing por corte en Local

- [x] **Cerrada el 29-dic-2026.** Implementada por Antigravity, revisada
  `APROBADO` por OpenCode e integrada en `main` local (`ffc93dd`).
- **Fuente:** `spec.md` §7.6 (recorte T15) y C14. Reutilizar `leer_crudo()`
  para los controles XLSX y `packing_vigente()` para el cálculo; consultar
  `ArchivoTablero` y `CargaTablero` sin alterar la política de `archivo_vigente()`.
  Comparar con `despacho_3001.py::limpiar_transformar_datos` para filtros y
  truncamiento por fila; la evidencia es de la transformación reutilizada,
  no de ejecutar el job legado ni de validar contra el PBIX.
- **Alcance:** en `/local/`, conservar las métricas actuales y añadir una
  tarjeta «Líneas pendientes de packing» y tabla de solo lectura por transporte
  para el corte consultado. Mostrar el archivo, la hoja y la fila de origen
  en el detalle y la fecha y hora de la carga que introdujo la versión diaria
  vigente en ese corte. No tomar la hora de un reenvío ni inferir extracción.
  Si falta el diario del corte, no usar otro día ni un conjunto horario.
- **Depende de:** spec y recorte aprobados (cumplidos), código existente en
  `main` y los tres XLSX disponibles en `data/`. No depende de T14, V04 ni de
  cerrar D09–D10. El paso Git previo es dejar los documentos aprobados en
  `main` limpio; no trasladar archivos SAP o bases a Git.
- **Hecho cuando:** `PACKING NUEVO-2.XLSX` da 57 filas y 544 líneas;
  `PACKING NUEVO-3.XLSX`, 47 y 867; `PACKING NUEVO-22.XLSX`, 45 y 579.
  El total de la tarjeta coincide con el detalle. Una nueva versión válida del
  mismo corte se refleja aplicando la vigencia existente; repetir el archivo
  vigente o uno histórico no altera la cifra ni la hora publicada. Sin archivo
  para el corte se ve «Sin datos»; con un cero calculado, `0`. Verificar que la
  consulta no escribe y conserva los permisos y resultados de Local/Recepción.
- **Fuera de alcance:** DAX o paridad con el PBIX, `PT/NG/OK`, fecha de entrega,
  ECharts, series horarias o históricas, HUB, cambios de ingesta, migraciones y
  cualquier acceso o escritura en el piloto original.
- **Evidencia (29-dic-2026):**
  - En `src/honda_operacion/tablero.py` se extrajo `carga_vigente(corte, tipo)`
    con la misma política existente de `archivo_vigente(corte, tipo)` (`Min("pk")`
    por `archivo_id`, ordenado por `-primera`). `archivo_vigente()` delega en
    `carga_vigente()` sin cambiar su contrato ni comportamiento. Se agregó
    `pendientes_packing_diario(corte)` reutilizando `packing_vigente()` y
    devolviendo `total`, `filas`, `archivo`, `registrada_en` (de la carga que
    introdujo la versión vigente en ese corte) y `detalle` por transporte.
  - `contexto_local()` expone `pendientes_packing` sin mezclar días, versiones
    ni conjuntos horarios (`ConjuntoHorario` / `CrudoHorario`) y sin cambiar
    la ingesta, las migraciones ni las métricas de Local o Recepción.
  - En `src/honda_operacion/templates/local.html` y `static/local.css` se
    añadió la tarjeta «Líneas pendientes de packing» y la tabla de solo lectura
    por transporte con archivo, hoja y fila de origen, y fecha/hora de carga de
    la versión vigente (no de un reenvío ni de extracción). Sin archivo diario
    vigente se muestra «Sin datos»; con cálculo cero en archivo válido se
    muestra `0`.
  - Se actualizaron tres aserciones previas de T12 en
    `src/honda_operacion/test_tablero.py` que prohibían `"PACKING NUEVO"` y
    `"PANA AUTOS SURQUILLO"` en `/local/`, manteniendo las de `"OT (Transporte)"`
    y `"Transportista"`. Se agregó `PendientesPackingT15Tests` (4 pruebas).
  - Verificación en Ubuntu/WSL con SQLite temporal en memoria y Django 5.2.20
    instalado fuera del repositorio (`/tmp/honda-t15-py`), con
    `DJANGO_SECRET_KEY=clave-prueba-t15`:
    - `python3 -B src/manage.py test honda_operacion.test_tablero.PendientesPackingT15Tests -v 2`
      — 4/4 OK (2.126s). Controles reales en `data/`: `PACKING NUEVO-2.XLSX`
      57 filas y 544 líneas; `PACKING NUEVO-3.XLSX` 47 filas y 867 líneas;
      `PACKING NUEVO-22.XLSX` 45 filas y 579 líneas. Total de la tarjeta y
      `<tfoot>` coinciden con el detalle; origen (`archivo`, `hoja`, `fila`) y
      hora de carga presentes; nueva versión actualiza la vista; reenvíos de
      versión vigente o histórica no cambian total ni hora; `Sin datos` frente
      a `0`; consulta sin escrituras; permisos y resultados de Local y
      Recepción conservados.
    - `python3 -B src/manage.py test honda_operacion` — 195/195 OK (128.410s).
    - `python3 -B src/manage.py check` — sin incidencias (0 silenced).
    - `python3 -B src/manage.py check --settings=honda_operacion.settings_ensayo`
      — sin incidencias (0 silenced).
  - **No verificado / límites:** no se abrió, migró ni modificó la base piloto
    real; no se verificó paridad DAX/PBIX, `PT/NG/OK`, ECharts, históricos ni
    HUB (fuera del recorte T15). No existía `.venv/` en WSL, por lo que se usó
    Django 5.2.20 en `/tmp/honda-t15-py`.

#### Cierre formal de T15 (29-dic-2026)

**Veredicto independiente: `APROBADO`.** OpenCode revisó `ffc93dd`
contra `4db48d4` y verificó el «Hecho cuando» y C14. Los controles con
`PACKING NUEVO-2.XLSX`, `PACKING NUEVO-3.XLSX` y `PACKING NUEVO-22.XLSX`
dieron 57/544, 47/867 y 45/579 (filas/líneas pendientes). Se comprobó que
tarjeta y detalle coinciden, que la consulta identifica el origen y la hora
de carga de la versión diaria vigente, y que una corrección válida cambia
la vista sin que un reenvío cambie el total ni la hora. Se verificaron la
distinción de cero y «Sin datos», la ausencia de escrituras en los datos
operativos y la conservación de los permisos y resultados existentes.

En Ubuntu/WSL con SQLite temporal se reejecutaron la clase
`honda_operacion.test_tablero.PendientesPackingT15Tests` (4/4) y la suite
`honda_operacion` (195/195). Pasaron `manage.py check` local y de ensayo,
los tres controles de MOVIMIENTOS (392, 1866 y 1773 filas) y
`git diff --check main...HEAD` en la rama revisada. Para el cierre se
confirmó que `main` local contiene `ffc93dd`.

El cierre no acredita despliegue, uso real ni paridad con Power BI. No se
abrió ni modificó el piloto. Fuera de fecha (D09) y la evolución intradía
con cortes comparables (D10) siguen pendientes; ECharts no formó parte de T15.

## Avance de Local por corte v0.8

### T16 — Visualizar acumulados y variación de picking y packing

- **Estado:** cerrada el 30-dic-2026 tras revisión independiente `APROBADO`
  de OpenCode e integración en `main` (`5383f01`, fast-forward desde
  `22e7a08`). Implementada por Codex el 30-dic-2026 en `task/tablero-T16`.
  Incidencia Git resuelta con autorización de Daniel (detalle abajo).
  Aprobación explícita de Daniel del 29-dic-2026; documentación integrada en
  `main` (`22e7a08`) y `git status --porcelain` vacío antes de crear la rama
  desde ese `main`. Verificación técnica de T16 completada en aislamiento,
  incluido navegador; validación operativa D10 pendiente.
- **Fuente:** `spec.md` §7.7 y C15. Reutilizar `reales_por_hora()`
  y la selección existente de conjuntos vigentes. El legado
  `produccion.py::limpiar_transformar_datos` no distingue cortes intradía.
- **Alcance:** añadir en `/local/` dos series de acumulados en ECharts (picking
  y packing), y en la tabla existente las variaciones firmadas con hora de
  referencia. Conservar metas, proyecciones, los cinco adjuntos por corte,
  los diez horarios de R13 y la tarjeta de T15. Django calcula las diferencias;
  ECharts se sirve localmente con versión fija y licencia y solo visualiza.
- **Hecho cuando:** los dos acumulados coinciden con la tabla; se distinguen
  cero y falta de carga y no se unen huecos; el zoom no cambia los KPI.
  Probar primer corte sin variación, comparaciones con y sin hueco, diferencias
  positivas y negativas, corrección del corte anterior y siguiente diferencia
  afectada, reenvío sin duplicación, cambio de día y cierre diario sin hora.
  Verificar en navegador con los estáticos locales y conservar permisos y
  resultados previos de Local y Recepción.
- **Evidencia:** registrar versión de ECharts, controles sintéticos, resultado
  de la prueba en navegador, suite Django y checks local y de ensayo en entorno
  aislado. Si no hay dos cortes SAP reales comparables, dejar explícitamente
  pendiente la validación operativa D10; no declarar paridad con Power BI.
- **Fuera de alcance:** fuera de fecha, series de pendientes, HUB, históricos,
  cambios de horarios, ingesta o permisos, migraciones y acceso al piloto.

#### Evidencia de implementación de T16 — 30-dic-2026

- `evolucion_local()` calcula la diferencia firmada y la hora de referencia
  respecto del último observado del mismo día; un hueco no cambia la referencia.
  `contexto_local()` reutiliza `reales_por_hora()` sin cambiar la selección de
  conjuntos vigentes ni las fórmulas MP de `3001`. El JSON del gráfico se obtiene
  de los mismos reales de la tabla: no suma fotografías, no introduce cierres
  diarios como puntos y conserva los diez horarios. Se mantienen metas,
  proyecciones, cinco adjuntos, tablas por colaborador y tarjeta/detalle de T15.
- `local.html`, `local.css` y `local-acumulados.js` añaden el gráfico y las dos
  columnas de variación, sin mover ni eliminar las secciones existentes.
  ECharts solo representa los datos de Django; `null` conserva el hueco,
  `connectNulls: false` impide unirlo y `dataZoom` solo modifica el gráfico.
  Primer observado y horas sin carga muestran `—`; diferencias positivas y
  cero llevan `+`, negativas conservan su signo, siempre con referencia real.
- **ECharts 6.0.0**: distribución fija, sin modificar, obtenida de
  [npm](https://registry.npmjs.org/echarts/-/echarts-6.0.0.tgz), correspondiente
  al [release oficial](https://github.com/apache/echarts/releases/tag/6.0.0).
  Incluidos en `static/vendor/echarts-6.0.0/`: `echarts.min.js`, `LICENSE`
  (Apache 2.0), `NOTICE` y `licenses/LICENSE-d3` referida por la licencia.
  SHA-256 del JS:
  `baa8dfe7e1d9336b98e8986ba7e20ea15e7cdbea1ef42a59d59478632fa45a1d`;
  del paquete descargado:
  `5776a250a33c375f794d796f661d7b88ca36ec5fb16dbff374dd25bf5a64b26b`.
  `require(...).version` comprobó `6.0.0`. Ambos scripts del gráfico son
  `/static/` locales; no hay CDN ni API nueva.
- **Antecedente:** se inspeccionó
  `docs/fase_1/proyecto_anterior/Proyecto_ETL_fuente/src/etl/jobs/produccion.py`,
  `limpiar_transformar_datos` (16–61). Su clave fecha/SAP/centro no contiene
  hora y no ofrece variación intradía. La comparación aprobada en §7.7 usa
  el real de cada corte contra la tabla existente; los controles siguientes
  verifican las diferencias sintéticas. No se ejecutó el job ni se importaron
  conexiones o credenciales del legado. Las diferencias ya aprobadas en
  §7.3/R11/R12 se conservan; no se modificó la spec.
- **Pruebas automáticas:** siete casos en
  `test_tablero_acumulados.AcumuladosT16Tests`, usando los XLSX deterministas
  de `xlsx_horario()` y el flujo de aceptación existente en base de pruebas:
  - C15: picking `120` a las 09:00, hueco a las 10:30 y `180` a las 11:30
    da `+60 desde las 09:00`; packing `80 → 110` da `+30`. Primer corte y
    huecos sin variación. A las 12:30 `150/100` muestra `−30/−10` desde
    las 11:30; repetir esos valores a las 13:30 muestra `+0`.
  - `0/0` observado a las 08:00 se serializa como cero, frente a `null` a
    las 09:00 sin carga. La comparación siguiente reconoce ese cero.
  - Corrección de 11:30 de `180/110` a `110/70`, entre `120/80` (09:00)
    y `200/120` (12:30): diferencias `−10/−10` y `+90/+50`.
    Corregir después 09:00 a `130/90` cambia la diferencia de 11:30 a
    `−20/−20`; la de 12:30 permanece `+90/+50`. Reenvíos de versión vigente
    e histórica conservan el gráfico: tres puntos vigentes, cinco versiones
    y siete intentos, sin reactivar la histórica.
  - Falta de adjunto y conjunto sin intento aceptado no generan punto ni
    referencia. Cambio de día reinicia la comparación. Cierre diario sin
    hora conserva KPI `429/570` y T15 `867`, con diez huecos por serie.
  - JSON y tabla concilian en ambos indicadores; consultas sin SQL de
    escritura. Staff y lector conservan acceso, anónimo redirige al login,
    usuario sin permiso recibe `403`, lector no carga y POST a Local da
    `405`. Recepción conserva exactamente su contexto anterior al añadir
    conjuntos horarios; la suite mantiene los controles reales previos.
  - Se adaptaron las expectativas HTML existentes de la tabla a las columnas
    nuevas. Los conteos de faltantes se limitan a las celdas para no contar la
    nota del gráfico. Las primeras ejecuciones detectaron esas expectativas
    antiguas; tras ajustarlas pasó la suite completa.
- **Navegador:** comprobado con el navegador integrado de Codex en
  `http://127.0.0.1:8016/local/`, login como lector exclusivamente sintético.
  Servidor Django con SQLite nueva `/private/tmp/honda-T16/navegador.sqlite3`,
  cookies propias y cinco XLSX sintéticos por conjunto; sin datos del piloto.
  A las 08:00 `0/0`, 09:00 `120/80`, 10:30 sin carga, 11:30 `180/110`,
  12:30 `150/100`. La tabla y JSON del DOM coincidieron; captura visual y
  paths SVG confirmaron dos tramos separados por el hueco para cada serie,
  con el cero dibujado en el eje. Se observaron `+60/+30 desde las 09:00`
  y `−30/−10 desde las 11:30`. La leyenda quedó sobre el gráfico, separada
  del zoom. Las peticiones locales de ECharts y del script propio dieron
  HTTP `200`; consola sin errores ni advertencias.
  Tras arrastrar el deslizador, cambió el intervalo visible y la comparación
  automática del texto del DOM dio `kpiSinCambios: true` y
  `tablaSinCambios: true`: reales `150/100`, metas `200/200` y avances
  `75,00 % / 50,00 %` intactos. Se conservaron las proyecciones y T15
  (tarjeta y detalle sintéticos de 45 líneas). Servidor de prueba detenido
  al finalizar; no se dejó un servicio sobre el piloto.
- **Comandos y resultados** (macOS, `.venv`, Python 3.14 y Django 5.2.20):
  se usó `/private/tmp/honda-T16/aislado.py`, que establece una clave de
  prueba, carga los settings solicitados y sustituye `settings.DATABASES`
  por SQLite en `/private/tmp/honda-T16/` antes de ejecutar
  `src/manage.py` con `runpy.run_path`. Ningún comando apunta al piloto;
  las pruebas crean y destruyen `file:memorydb_default?mode=memory&cache=shared`.

  ```bash
  PYTHONPATH=src .venv/bin/python -B /private/tmp/honda-T16/aislado.py test honda_operacion.test_tablero_acumulados.AcumuladosT16Tests -v 2
  # 7/7 OK (0.508 s)
  PYTHONPATH=src .venv/bin/python -B /private/tmp/honda-T16/aislado.py test honda_operacion
  # 202/202 OK (61.900 s), incluidos permisos y regresiones de Local/Recepción
  PYTHONPATH=src .venv/bin/python -B /private/tmp/honda-T16/aislado.py check
  PYTHONPATH=src .venv/bin/python -B /private/tmp/honda-T16/aislado.py check --settings=honda_operacion.settings_ensayo
  # Ambos sin incidencias (0 silenced)
  PYTHONPATH=src .venv/bin/python -B -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX
  # 392 / 1866 / 1773 filas; solo lectura
  node --check src/honda_operacion/static/local-acumulados.js
  git diff --check
  # Ambos código 0
  ```

- **Límites:** D10 queda explícitamente **pendiente**: no hay dos envíos SAP
  confirmados y comparables del mismo día con sus horas de extracción.
  El navegador y los casos sintéticos acreditan el comportamiento técnico,
  no la comparabilidad operativa ni paridad con Power BI. No se abrió,
  migró ni escribió el piloto original. Solo se aplicaron las migraciones
  existentes a SQLite efímera para preparar las pruebas; no se crearon ni
  modificaron migraciones. `spec.md`, `memory.md` y las otras tareas quedan
  sin cambios; entrega pendiente de revisión independiente, sin push ni merge.
- **Incidencia Git resuelta:** la sesión creó `task/tablero-T16` desde
  `main` limpio a las 10:39:20 (Lima). Antes del commit se detectó que HEAD
  estaba de nuevo en `main`; el reflog registra a las 10:40:33
  `checkout: moving from task/tablero-T16 to main`, operación no emitida por
  esta sesión. Ambas referencias seguían en `22e7a08`. Se conservaron los
  cambios de T16 sin staging ni commit y se detuvo la entrega por
  la instrucción del usuario «No hagas ... cambios de rama adicionales».
  Daniel autorizó explícitamente volver a `task/tablero-T16` y completar el
  commit local con rutas explícitas, sin push ni merge y con D10 pendiente.
  Se comprobó la conservación de los cambios de T16 y se restauró la rama
  autorizada. No hubo cambios de código después de la verificación técnica;
  D10 conserva su estado pendiente.

#### Cierre formal de T16 (30-dic-2026)

**Veredicto independiente: `APROBADO`.** OpenCode revisó la rama
`task/tablero-T16` (`5383f01`) contra `main` (`22e7a08`) y su «Hecho cuando»
frente a `spec.md` §7.7 y C15. Se revisó el diff completo de once archivos sin
modificarlo. Daniel confirmó el merge el 30-dic-2026; `main` y `origin/main`
quedaron en `5383f01` mediante fast-forward. Esta alineación documental no
modifica código, spec ni piloto.

La revisión comprobó que `evolucion_local()` calcula la variación firmada y la
hora de referencia contra el último corte observado del mismo día, que un
hueco no cambia la referencia y que el primer corte y las horas sin carga no
tienen variación. El gráfico toma los mismos reales de la tabla, conserva
`null` para distinguir la falta de carga de un cero observado, usa
`connectNulls: false` y un `dataZoom` que no filtra ni altera KPI. ECharts
6.0.0 se sirve desde los estáticos locales con su versión fija, licencia y
SHA-256 coincidente, sin CDN ni API nueva. Se conservan metas, proyecciones,
los cinco adjuntos por corte, los diez horarios de R13, la tarjeta y detalle
de T15, los permisos y los resultados de Local y Recepción. Las pruebas
cubren reenvíos sin duplicación, correcciones con recálculo de las diferencias
afectadas, cambio de día y cierre diario sin hora; no hay migraciones nuevas.

Se reejecutaron la clase `AcumuladosT16Tests` (7/7), la suite completa
`honda_operacion` (202/202), ambos `check`, `makemigrations --check --dry-run`,
los tres controles de MOVIMIENTOS (392, 1866 y 1773 filas), `node --check` del
script del gráfico y `git diff --check`: todos conformes. La prueba en
navegador con estáticos locales, huecos y zoom consta documentada en la
evidencia de implementación; no se reprodujo en la revisión independiente.

El cierre no acredita despliegue, uso real ni paridad con Power BI. No se
abrió ni modificó el piloto. **D10 sigue pendiente** por falta de dos cortes
SAP reales comparables del mismo día con sus horas de extracción; el
comportamiento técnico está verificado con datos sintéticos. D09 permanece
pendiente y fuera del alcance de T16.

## Rediseño de maqueta v0.9 — tareas propuestas (borrador)

Las tareas T17–T23 no están habilitadas. Cada una cita la sección de la
[maqueta](../../docs/maqueta/Maqueta-Honda-Desempeno-General.html) que
implementa y la verificación exigida; las cifras, archivos, operarios y fechas
de la maqueta son ejemplos y no se copian como datos.

### T17 — Pantalla de Local y detalle diario

- [ ] **Bloqueada:** requiere spec v0.9 aprobada, PANEL V05 y T12/T15/T16
  revisadas. Una sola tarea en `task/tablero-T17`.
- **Fuente:** `spec.md` §2.4, R19, C16, §7.8; maqueta, vista `local`,
  `Histórico del área` y `detail-local`.
- **Alcance:** presentar Local con estado, snapshot, botón de carga horaria e
  histórico del área; conservar evolución horaria ECharts/T15, variaciones,
  metas/proyecciones, tablas por colaborador y plan. Añadir detalle diario con
  tabla/gráfico de cortes reales y selección de día sin interpolar huecos.
- **Sección de la maqueta:** `Local` (cabecera, snapshot, botón actualizar,
  `Histórico del área`) y `detail-local`.
- **No incluye:** alterar fórmulas, crear modelos, metas por trabajador,
  detalle por transporte retirado, HUB/PBIX ni modo demo.
- **Hecho cuando:** con los cortes de control 21/22/02/03-12 los valores, metas,
  proyecciones, tablas/T15 y estados coinciden con las vistas actuales; el
  detalle diario muestra solo cortes reales y distingue ausencia de cero.
- **Verificación:** pruebas de vista con base temporal y fixtures de cortes
  completos/incompletos/sin Base; comparar contra los valores actuales;
  navegador contrastando con `local` y `detail-local` de la maqueta; suite y
  checks. No usar archivos ni cifras de ejemplo de la maqueta.

### T18 — Pantalla de Recepción y detalle diario

- [ ] **Bloqueada:** requiere spec v0.9 aprobada, PANEL V05 y T03 revisada.
  Una sola tarea en `task/tablero-T18`.
- **Fuente:** `spec.md` §2.4, R19, C16, §7.8; maqueta, vista `recepcion`,
  `Histórico del área` y `detail-recepcion`/`detail-local` según corresponda.
- **Alcance:** presentar Recepción con seis cifras aprobadas, completitud,
  `Base pendiente`, actualización diaria e histórico del área; conservar la
  tabla de planificación por factura y parámetros. Detalle diario real con
  estados sin publicar parciales.
- **Sección de la maqueta:** `Recepción` (snapshot, cifras, botón y
  `Histórico del área`) y detalle diario.
- **No incluye:** cambiar fórmulas de §6.2, nuevas reglas de reposición,
  parámetros por factura fuera de su tabla, HUB/PBIX ni datos de ejemplo.
- **Hecho cuando:** con los cortes de control 02/03-12 muestra 11531, 2464,
  9067, 383, 627 y 402; sin corte anterior muestra el estado; la planificación
  por factura conserva LC/LT/LP, estatus, proveedor, tipo y observaciones.
- **Verificación:** pruebas de vista y permisos en base temporal con casos
  completos/incompletos/sin corte anterior; contraste en navegador con
  `recepcion` y su detalle; suite y checks.

### T19 — Modal `Cargar Excel SAP`

- [ ] **Bloqueada:** requiere spec v0.9 aprobada y destino de la navegación
  (PANEL D13/D15). Una sola tarea en `task/tablero-T19`.
- **Fuente:** `spec.md` R20, C17, §7.8; maqueta, diálogo `Cargar Excel SAP`
  con pestañas `Local por hora` y `Recepción diaria`.
- **Alcance:** reutilizar `FormularioTablero` y `carga_tablero.py` para
  presentar el modal con pestañas, fecha, hora de extracción (solo Local, lista
  R13), los cinco crudos y `Base` opcional. Conservar validaciones, rechazo
  atómico, permisos `is_staff`, huellas, intentos y repetición.
- **Sección de la maqueta:** diálogo `Cargar Excel SAP`, pestañas Local por
  hora/Recepción diaria, campos de fecha, hora, archivos y Base.
- **No incluye:** aceptar cargas parciales, cambiar reglas de validación,
  integrar `/cargar/` de Productividad sin D15, ni cargar datos reales.
- **Hecho cuando:** ambos flujos funcionan con los mismos criterios actuales;
  faltantes/ilegibles se rechazan sin guardar; repetición y corrección
  conservan historial; usuarios no autorizados reciben 403 y GET no escribe.
- **Verificación:** pruebas de formulario/vista con base temporal para ambos
  modos, rechazos, permisos, CSRF, repetición y versión; navegador con el modal
  y contraste con la maqueta; suite y checks.

### T20 — Histórico de cortes y archivos de origen

- [ ] **Bloqueada:** requiere spec v0.9 aprobada y D11 resuelta sobre columnas,
  filtros y permisos. Una sola tarea en `task/tablero-T20`.
- **Fuente:** `spec.md` R21, C18; maqueta, `Histórico del área` y
  `Histórico → Cortes cargados`.
- **Alcance:** listar cortes reales con sus cargas/archivos de origen reales
  (`CargaTablero`, `ArchivoTablero`, conjuntos), detalle expandible y estado;
  conservar el enlace de consulta técnica. No usar nombres de archivo de la
  maqueta. La pestaña `Desempeño por operario` depende de PRODUCTIVIDAD P20.
- **Sección de la maqueta:** `Histórico`/`Histórico del área`, pestaña
  `Cortes cargados` y detalle de archivos de origen.
- **No incluye:** ranking por operario, nuevos modelos de histórico, filtros
  sin fuente aprobada ni alterar cargas.
- **Hecho cuando:** cada corte/carga real aparece una sola vez con fecha, hora
  cuando consta, estado y archivos reales; expandir muestra nombres/huellas;
  sin cargas se ve estado; permisos y paginación/filtros aprobados funcionan.
- **Verificación:** pruebas con cargas y repeticiones/correcciones en base
  temporal, permisos y ausencia de datos de ejemplo; navegador comparando la
  pestaña `Cortes cargados`; suite y checks.

### T21 — `Configuración → Metas del área`

- [ ] **Bloqueada:** requiere spec v0.9 aprobada y D12 resuelta. Una sola
  tarea en `task/tablero-T21`.
- **Fuente:** `spec.md` R22, C19; maqueta, `Configuración → Metas del área` y
  modal de edición.
- **Alcance:** editar solo Local con `PerfilLocal`, `ParametroLocal`,
  `CambioLocal` y `metas_local.py`: componentes `2W`/`4W`/`OLVA`, meta diaria,
  excepciones por fecha, proyecciones horarias e historial. POST con permiso y
  CSRF; estados sin meta; admin de Django permanece como respaldo.
- **Sección de la maqueta:** `Configuración` → pestaña `Metas del área`,
  tabla mensual de Local, componentes y modal de edición.
- **No incluye:** metas de Recepción/HUB, metas por trabajador, cálculo
  automático de proyecciones, migrar datos del piloto ni retirar admin.
- **Hecho cuando:** los valores y el historial coinciden con `metas_local.py`
  y con el admin; guardar una excepción solo cambia las horas necesarias;
  permiso/CSRF y errores no escriben.
- **Verificación:** pruebas de vista/POST con base temporal, comparación con
  `metas_local.py` y admin, permisos y casos sin meta; contraste en navegador
  con `Metas del área`; suite y checks.

### T22 — Pantalla HUB

- [ ] **Bloqueada:** requiere T14 implementada y revisada, spec v0.9 aprobada y
  decisión sobre el alcance de pantalla/permisos. Una sola tarea en
  `task/tablero-T22`.
- **Fuente:** `spec.md` §2.4, R19, C20; maqueta, vista `hub` (sin resumen
  diario ni detalle diario en el ejemplo).
- **Alcance:** presentar HUB con el estado y resumen diario real aprobado de
  v0.6 (una vez T14) o un estado explícito de pendiente; no publicar resumen
  ni detalle diario no aprobados.
- **Sección de la maqueta:** `HUB` y su estado «sin resumen diario disponible».
- **No incluye:** pendientes, porcentajes, SLA, serie horaria, ampliación de
  permisos ni cifras de ejemplo.
- **Hecho cuando:** sin T14/datos muestra estado y no inventa totales; con T14
  y datos autorizados muestra solo el resumen aprobado y sus permisos; lectores
  sin autorización no reciben cifras.
- **Verificación:** pruebas de vista con fixtures de T14, ausencia y permisos;
  contraste en navegador con `hub`; suite y checks.

### T23 — Resumen mensual de despacho PBIX

- [ ] **Bloqueada:** requiere D13 resuelta y fuente/reglas aprobadas. Una sola
  tarea en `task/tablero-T23`.
- **Fuente:** `spec.md` R23, C20; maqueta, `Resumen mensual de despacho` y
  `detail-prod`.
- **Alcance:** implementar las tres tarjetas mensuales, selector de mes y
  detalle diario solo cuando exista fuente y fórmula aprobadas; conservar
  procedencia, estados sin dato y validación contra controles reales.
- **Sección de la maqueta:** `overview` (`Local Lead`, `HUB Lead`, `Producción
  Local`) y `detail-prod`/detalle diario.
- **No incluye:** el modo demo, cifras/metas del ejemplo, leer PBIX en cliente
  ni publicar sin regla aprobada.
- **Hecho cuando:** los valores coinciden con los controles aprobados y se
  distingue cero de sin dato; sin fuente se muestra estado pendiente.
- **Verificación:** casos de control contra la fuente aprobada en base temporal,
  meses vacíos/errores y contraste en navegador con la maqueta; documentar
  límites de datos.
