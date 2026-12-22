# Especificación — TABLERO (MVP)

**ID:** TABLERO
**Versión:** 0.4 (MVP Local y Recepción; presentación según el ETL anterior)
**Estado:** aprobada
**Aprobación:** v0.4 aprobada explícitamente por Daniel el 21-dic-2026; formaliza
la clasificación MP de TABLERO en R11. La v0.3 fue aprobada explícitamente por
Daniel el 21-dic-2026 con tablero simplificado confirmado y verificación de
información durante el avance
de las tareas. La v0.2 había sido aprobada el 21-dic-2026 (recorte MVP: dos
tableros, cinco crudos, parámetros mensuales y fórmulas fijas). La v0.3
incorpora la instrucción textual de Daniel del 21-dic-2026 sobre presentación
de números.
**Última actualización:** 2026-12-21

> **Nota de alcance.** El MVP prioriza el resultado visible. No es un catálogo
> de KPI ni un motor de indicadores: son dos pantallas con fórmulas fijas sobre
> los crudos de SAP. Todo lo que exija reglas nuevas, histórico, consultas
> pesadas o integración automática queda en el backlog (§2.2).

## 1. Objetivo

Cargar los cinco crudos de un corte y ver `Local` y `Recepción` con los mismos
números que el jefe consulta hoy en las hojas del libro `Seguimiento`, sin
editar celdas ni mantener fórmulas en Excel. El usuario solo carga archivos y,
una vez al mes, los parámetros de planificación.

## 2. Alcance y exclusiones

### 2.1 Incluye

| Pieza | Alcance del MVP |
| --- | --- |
| Carga | Una pantalla con fecha de corte y cinco crudos: `3001`, `3005`, `PACKING NUEVO`, `PENDIENTES` y `RESUMEN EXPORTACION`. `Base` se carga una vez al mes o cuando cambie. |
| Local | Picking real 3001, packing real, plan mensual, `% avance`, listas de picking y packing por usuario y detalle por transporte de `PACKING NUEVO`. |
| Recepción | Plan del mes, avanzado, pendiente, creación del día, reposición, pendiente de reposición y tabla de planificación por factura. |
| Parámetros | Pantalla de administración Django para el plan mensual de Local y los parámetros por factura de Recepción (`LC`, tipo de transporte y observaciones). No se editan en cada carga. |
| Acceso | Login existente, permiso `ver_tablero` para consultar y personal (`is_staff`) para cargar y parametrizar. Dos accesos desde el inicio: `/local/` y `/recepcion/`. |
| Fuentes | Cada crudo se guarda con su archivo, hoja, fila, columna y huella SHA-256. El detalle por celda no se muestra en el MVP; alcanza para conciliar y repetir cargas sin duplicar. |

### 2.2 No incluye — backlog explícito

- Catálogo genérico de KPI (`DefinicionKpi`, `ValorKpi`), definiciones
  versionadas, fórmulas configurables y motor de cálculo genérico.
- Snapshots versionados por corte, comparación de versiones de definiciones y
  vista de historial de indicadores.
- Detalle visible hasta la celda, exportación a Excel, PDF, correo o API.
- Cálculo N+1/SLA, calendario operativo, feriados, proyección hora a hora,
  capacidad, efectividad, metas por trabajador, rankings y acumulado mensual.
- `LT22`, `MOVIMIENTOS`, `HUB`, reportes de áreas y el sexto reporte de SAP.
- Administración de vigencia de `Base`, códigos múltiples y correcciones
  históricas; en el MVP `Base` es una carga simple.
- Gráficos, alertas automáticas y extracción directa de SAP.

## 3. Acceso

| Actor | Puede | No puede |
| --- | --- | --- |
| Usuario con `ver_tablero` | Ver `/local/` y `/recepcion/` | Cargar archivos, editar parámetros o valores |
| Personal (`is_staff`) | Ver, cargar los crudos y administrar parámetros | Modificar crudos desde el tablero |
| Usuario sin sesión | — | Ver datos; se redirige al login |
| Usuario sin `ver_tablero` | — | Acceder a los tableros; recibe `403` |

## 4. Entradas y números de control

| Archivo | Hoja y contenido útil | Uso en el MVP |
| --- | --- | --- |
| `3001-*.xlsx`, `3005-*.XLSX` | `Sheet1`: usuario y actividades Recepción, Picking, Packing, Mantenimiento | Filas MP por centro; base de picking, packing y reposición de `ZLP70`. Las cargas de TABLERO se guardan en `CierreProductividad`/`ReporteProductividad` clasificadas según R11. Las lecturas posteriores del corte usan el reporte activo almacenado. |
| `PACKING NUEVO-*.XLSX` | `Sheet1`: transporte, usuario asignado, destino, cajas, repuestos, piezas, entregas, transportista, agencia, estado y `% Avance` | Packing real adicional y detalle por transporte. |
| `PENDIENTES-*.XLSX` | `Sheet1`: clase de transporte, centro, `Tmp.planif.sist.WM` | Pendiente de reposición: suma de `G` con clase `D = "E"`. |
| `RESUMEN EXPORTACION-*.XLSX` | `Sheet1`: factura, OC, fechas, proveedor, cantidades y líneas | Plan, avanzado, pendiente y tabla de planificación de Recepción. |
| `Base` (XLSX mensual, puede ser el `Seguimiento` del mes) | Hoja `Base`: `A:C` para código → persona y `H:I` para alias → persona real | Nombres reales en las listas por usuario. Sin `Base`, los totales siguen visibles con aviso. |
| Parámetros (admin) | Plan mensual de Local y valores por factura de Recepción | Se cargan una vez; no vienen en los crudos. |

**Números de control del corte 03-12-2026** (contra
`data/Seguimiento 03-12-2026.xlsx`; se validan en T01):

| Indicador | Valor |
| --- | --- |
| Local · picking real 3001 | 429 |
| Local · packing real | 570 |
| Recepción · plan del mes | 11531 |
| Recepción · avanzado | 2464 |
| Recepción · pendiente | 9067 |
| Recepción · creación (contra 02-12) | 383 |
| Recepción · reposición | 627 |
| Recepción · pendiente de reposición | 402 |

## 5. Reglas del MVP

| ID | Regla | Fuente |
| --- | --- | --- |
| R01 | Un corte se muestra completo solo cuando están los cinco crudos. Si falta uno, se muestra «carga incompleta» y la lista de faltantes; no se publican totales parciales. | Panel/INGESTA; decisión MVP |
| R02 | Las fórmulas fijas de §6 viven en Python. No se crea catálogo de KPI ni fórmula configurable. | Recorte MVP aprobado |
| R03 | El plan de Local y los parámetros por factura de Recepción se administran aparte; cambiar un parámetro cambia la vista sin modificar ni volver a cargar los crudos. | Recorte MVP; 012 |
| R04 | Repetir un archivo con el mismo SHA-256 no duplica filas ni cambia totales. Una versión corregida del mismo corte y tipo queda como versión vigente y conserva el intento anterior en el historial. | Reglas de datos; PRODUCTIVIDAD R07/R08 |
| R05 | Los faltantes se muestran como estado, nunca como cero: «sin plan» si no hay plan, «sin corte anterior» si no hay corte previo de exportación, «Base pendiente» si falta la maestra. | Reglas de datos; PANEL R03 |
| R06 | El tablero es de solo lectura. Sin sesión se pide login; sin `ver_tablero` se rechaza; solo `is_staff` carga archivos o edita parámetros. | Seguridad de la aplicación |
| R07 | Códigos SAP, órdenes, facturas, centros y documentos se conservan como texto, con espacios exteriores y ceros iniciales. Las fechas seriales de XLSX se convierten solo para mostrar; no se inventan fechas faltantes. | Reglas de datos |
| R08 | Un error de lectura o de encabezado rechaza la carga completa e identifica archivo, hoja y celda cuando corresponda. No se guarda una carga parcial. | PRODUCTIVIDAD R11/R14 |
| R09 | El tablero muestra el último corte aceptado y, para Recepción, la creación se calcula contra el corte anterior más cercano que tenga `RESUMEN EXPORTACION`. No hay selector ni vista histórica en el MVP. | Recorte MVP |
| R10 | Ante duda sobre presentación de un número rige el comportamiento del ETL anterior citado en §7.3, salvo indicación textual contraria de Daniel. En `PACKING NUEVO` se conservan las filas que el ETL no descarta y `LINEASPENDIENTES` se trunca a entero por fila; las líneas avanzadas son `Total repuestos - LINEASPENDIENTES`. | Instrucción de Daniel del 21-dic-2026; §7.3 |
| R11 | **Clasificación MP de TABLERO.** En las cargas SAP de TABLERO (`3001` y `3005`), `SPT09567` se clasifica como Kits y se excluye del indicador MP en todo corte, incluidas fechas nuevas, hasta nueva confirmación explícita. Los códigos `SP` conservan la categoría Honda y los demás `SPT` la categoría MP. Las correcciones individuales de identidad se aplican solo al corte confirmado en `REGLAS_POR_CORTE` y no se trasladan por defecto. Esta regla es propia de TABLERO: no modifica PRODUCTIVIDAD ni cierra su D02. | Confirmación explícita de Daniel del 21-dic-2026 |

## 6. Cálculos fijos

### 6.1 Local

- **Picking real 3001:** suma de `picking` de las filas MP del reporte activo
  `3001` del corte.
- **Packing real:** suma de `packing` de las filas MP del reporte activo `3001`
  más las líneas avanzadas de las filas vigentes de `PACKING NUEVO` que el ETL
  no descarta: se excluyen solo las filas sin fecha de creación, las que tienen
  usuario de cierre vacío y `% Avance = 100`, y las que tienen usuario de cierre
  que empieza por `SP0`. Para cada fila se calcula `LINEASPENDIENTES` con la
  fórmula del ETL y se trunca a entero; `líneas avanzadas = Total repuestos -
  LINEASPENDIENTES` (R10). No se usa la hoja `ZLP_99` del libro.
- **Avance vs. plan:** `real / plan` si el plan mensual es mayor que cero; si
  no, se muestra «sin plan». El plan no se toma de los crudos.
- **Picking por usuario:** picking MP 3001 agrupado por la persona que resuelve
  `Base!A:C` para el código SAP. **Packing por usuario:** packing MP 3001 por
  `Base!A:C` más las líneas avanzadas de `PACKING NUEVO` (calculadas por fila
  según R10) agrupadas por el alias `Base!H:I` del campo
  `Nombre us. asig. DT`. Los códigos o alias sin una única persona van a «Sin
  asignar»; no se reparten.
- **Detalle por transporte:** filas vigentes de `PACKING NUEVO` con OT
  (`Transporte`), usuario asignado, fecha de creación, destino, fecha de cierre,
  `% Avance`, cajas, total de repuestos, piezas, entregas, transportista,
  agencia, estado global y `% Picking`.

### 6.2 Recepción

- **Plan del mes:** suma de `Cant. Lineas` (columna `H`) de
  `RESUMEN EXPORTACION` vigente.
- **Avanzado:** suma de `Lineas Ingresadas` (columna `I`).
- **Pendiente:** suma de `Ctd.Ln. Pendientes` (columna `J`).
- **Creación:** suma de `Lineas Ingresadas` del corte actual menos la del corte
  anterior más cercano con `RESUMEN EXPORTACION`. Sin corte anterior se muestra
  «sin corte anterior».
- **Reposición:** suma de `Recepcion` de las filas MP del reporte activo del
  corte, considerando ambos centros.
- **Pendiente de reposición:** suma de `Tmp.planif.sist.WM` (columna `G`) de
  `PENDIENTES` vigente donde `Clase de transporte` (columna `D`) sea `E`.
- **Tabla de planificación:** una fila por factura del `RESUMEN EXPORTACION`
  vigente. Muestra factura, OC, fechas de inicio y fin, proveedor, cantidades y
  líneas del crudo. Completa con los parámetros por factura: `LC`, tipo de
  transporte y observaciones. Si hay `LC`, `LT` es `Lineas Ingresadas` de esa
  factura y `LP = LC - LT`; el estatus sigue la regla observada del libro:
  `3` si `LP = 0`, `2` si `LT > 0`, `1` en otro caso. Sin `LC` se muestra
  «sin LC» y no se calcula `LP`.

## 7. Enfoque técnico

### 7.1 Módulos

| Módulo | Responsabilidad | No hace |
| --- | --- | --- |
| `src/honda_operacion/tablero.py` | Leer los crudos, aplicar validaciones y calcular las fórmulas fijas de §6. | Catálogo de KPI ni cálculo histórico. |
| `src/honda_operacion/carga_tablero.py` | Formulario y vista de carga de los cinco crudos y `Base`; permisos y hash. | Editar datos ya cargados. |
| `src/honda_operacion/management/commands/control_tablero.py` | Comprobar los números de control del corte 03-12 contra `Seguimiento`. | Formar parte del flujo diario. |
| `src/honda_operacion/models.py` | Cargas delgadas, parámetros y permiso `ver_tablero`. | Reglas de negocio en el modelo. |
| `src/honda_operacion/templates/local.html`, `recepcion.html` | Mostrar números, listas y tablas de solo lectura. | Editar valores o fórmulas. |
| Admin de Django | Editar plan mensual y parámetros por factura. | Sustituir la autorización de los tableros. |

### 7.2 Modelo mínimo y migración

| Modelo | Campos principales | Uso |
| --- | --- | --- |
| `ArchivoTablero` | `tipo`, `nombre`, `sha256` único, `filas` JSON con procedencia | Guardar `Base`, `PACKING NUEVO`, `PENDIENTES` y `RESUMEN EXPORTACION`. |
| `CargaTablero` | `archivo`, `corte`, `usuario`, `registrada_en`, `repetida` | Historial de intentos aceptados y repeticiones. |
| `ParametroLocal` | `periodo` único, `plan_picking`, `plan_packing` | Plan mensual de Local. |
| `ParametroFactura` | `periodo`, `factura`, `lc`, `tipo_transporte`, `observaciones`; único por período y factura | Planificación de Recepción. |

`3001` y `3005` se guardan con el flujo existente de `CierreProductividad` y
`ReporteProductividad`, clasificados según R11; no se duplican en las tablas
nuevas. Las lecturas posteriores del corte usan el reporte activo almacenado.
`Base!A:C` se lee con `productividad.leer_base`; para `Base!H:I` se extiende el
lector o se agrega
una función en `tablero.py` sin cambiar la salida actual de `leer_base`. Las
migraciones nuevas continúan desde la última aplicada (`0009`); no se
renumeran. Los modelos de KPI, snapshots, permisos adicionales y calendario
**no** se crean en este MVP.

### 7.3 Reutilización del ETL anterior

| Función del MVP | Antecedente | Diferencia en el MVP |
| --- | --- | --- |
| Lectura de `3001`/`3005` y suma de actividades | `src/etl/jobs/produccion.py`, `limpiar_transformar_datos` (líneas 16–61) | No inserta en Supabase ni usa credenciales. Toma las filas MP del reporte activo de PRODUCTIVIDAD y conserva el reporte ya aprobado; no recalcula `TOTAL` ni descarta filas por total cero. |
| Clasificación de personal y alias | `src/etl/jobs/usuarios.py`, `limpiar_transformar_datos` (líneas 17–60) | No crea cuentas ni lee CSV. Lee `Base!A:C` y `Base!H:I` del XLSX mensual; mantiene códigos y alias sin una única persona en «Sin asignar». |
| Filtro y líneas avanzadas de `PACKING NUEVO` | `src/etl/jobs/despacho_3001.py`, `limpiar_transformar_datos` (líneas 37–68, 137–141) | No escribe en PostgreSQL ni calcula calendario, N+1, `FLGP`, volumen ni fecha de entrega. Aplica el mismo filtro de filas y trunca `LINEASPENDIENTES` a entero por fila; las líneas avanzadas se obtienen como `Total repuestos - LINEASPENDIENTES`. Aprobado por Daniel el 21-dic-2026 en R10. |
| Pendientes de exportación | `src/etl/jobs/despacho_3005.py`, `limpiar_transformar_datos` (líneas 61–77) | No se usa como fuente de Recepción: `RESUMEN EXPORTACION` y `PENDIENTES` no tienen job directo en el ETL (`docs/fase_1/08_revision_codigo_anterior.md`). Solo se cita como antecedente del truncamiento entero cuando corresponda resolver una duda de presentación por R10. |

El código anterior está en
`docs/fase_1/proyecto_anterior/Proyecto_ETL_fuente/`. La revisión del paquete y
sus límites está en `docs/fase_1/08_revision_codigo_anterior.md`; no se copian
credenciales ni arquitectura.

### 7.4 Pruebas

- `.venv/bin/python src/manage.py test honda_operacion.test_tablero`:
  números de control del 03-12, caso 02-12 con filtro y truncamiento del ETL
  (packing 581), creación contra el 02-12, repetición por hash, archivo
  faltante, faltantes de plan/corte anterior/Base, permisos y estados.
- `.venv/bin/python src/manage.py test honda_operacion`: la suite existente
  sigue pasando.
- `.venv/bin/python src/manage.py check` y `check --settings=honda_operacion.settings_ensayo`.
- La comprobación de control se ejecuta antes de cerrar el MVP con los archivos
  reales; no es una pantalla ni una tarea periódica.

## 8. Criterios de aceptación

| ID | Criterio verificable | Reglas | Tarea |
| --- | --- | --- | --- |
| C01 | Con la fecha 03-12-2026 y los cinco crudos más `Base`, la carga queda completa y el tablero muestra los ocho números de control de §4. Repetir un archivo idéntico no duplica filas ni cambia los números; si falta un crudo, la carga se marca incompleta y no muestra totales parciales. El caso 02-12, con las filas retenidas por el ETL y el truncamiento por fila de R10, da packing 581; el libro muestra 572 porque su `ZLP_99` está incompleto. | R01, R04, R08, R10 | T01 |
| C02 | `/local/` del corte 03-12 muestra picking 429 y packing 570, el plan mensual del admin y su `% avance`, las listas por usuario con nombres de `Base` y el detalle de las 47 filas de `PACKING NUEVO`. Cambiar solo el plan recalcula el avance sin tocar los crudos. | R02, R03, R05 | T02 |
| C03 | `/recepcion/` del corte 03-12, con el 02 cargado, muestra plan 11531, avanzado 2464, pendiente 9067, creación 383, reposición 627 y pendiente de reposición 402, además de la tabla de planificación con `LC`, `LT`, `LP`, estatus, proveedor, tipo y observaciones. Sin corte anterior muestra «sin corte anterior». | R02, R03, R05, R09 | T03 |
| C04 | Sin sesión se pide login; sin `ver_tablero` se rechaza con `403`; solo `is_staff` carga o edita parámetros. Los tableros no ofrecen edición de valores y la suite completa sigue pasando. | R06 | T04 |

## 9. Dudas y decisiones

| ID | Pregunta | Efecto | Estado |
| --- | --- | --- | --- |
| D01 | En el corte 02-12, `PACKING NUEVO` crudo tiene 9 líneas avanzadas (suma 581 con el packing de 3001), mientras el libro `Seguimiento` muestra 572. ¿El indicador usa todas las filas del crudo o alguna fila se excluye por fecha/estado? | Afecta `packing real` del 02; el 03 no tiene diferencia. Se documenta al ejecutar la comprobación de control. | **Resuelta el 21-dic-2026 por R10:** el ETL no descarta ninguna de las 57 filas del 02-12 y trunca pendientes por fila; el MVP usa el crudo y da 581. El 572 del libro se explica porque `ZLP_99` solo tiene una fila con `R = 0`. |
| D02 | ¿Quién mantiene el plan mensual y los `LC`, tipo de transporte y observaciones por factura? | Alberto (`AlbertoMP-H`) mantiene ambos parámetros por la interfaz web, además de cargar los XLSX. Ricardo (`RicardoMP360`) y Anderson, dueño (`AndersonMP360`), solo consultan Local y Recepción, con cuentas individuales. La habilitación de cuentas queda en T07; la regla de acceso por `is_staff` y `ver_tablero` no cambia. | **Decisión operativa confirmada por Daniel el 22-dic-2026.** Cuentas y permisos aún no aplicados. |

## 10. Historial de cambios

| Fecha | Versión | Cambio | Autor |
| --- | --- | --- | --- |
| 2026-12-18 | 0.1 | Borrador inicial sobredimensionado: catálogo de KPI, snapshots versionados, N+1/SLA, tableros diario y mensual. | OpenCode |
| 2026-12-21 | 0.2 | Recorte aprobado al MVP: dos tableros, cinco crudos, parámetros mensuales, fórmulas fijas y backlog explícito. | OpenCode |
| 2026-12-21 | 0.3 | Incorpora R10 (presentación de números según el ETL anterior), resuelve D01 con evidencia de `despacho_3001.py` y deja la spec en borrador hasta aprobación. | OpenCode |
| 2026-12-21 | 0.3 | Aprobación explícita de Daniel; se confirma el tablero simplificado y se habilita T01. | Daniel / OpenCode |
| 2026-12-21 | 0.4 | Incorpora R11 para formalizar la clasificación MP de TABLERO en todo corte, aprobada explícitamente por Daniel el 21-dic-2026. | Daniel / Codex |
| 2026-12-22 | 0.4 | Registra la decisión operativa D02 y las cuentas previstas sin cambiar las reglas aprobadas de acceso; la provisión real queda pendiente. | Daniel / OpenCode |
