# Especificación — TABLERO (dashboard operativo)

**ID:** TABLERO
**Versión:** 0.9 (pantallas de área e histórico según maqueta — borrador)
**Estado:** **borrador; requiere aprobación explícita.** La v0.8 sigue siendo
la última versión aprobada (Daniel, 29-dic-2026) para T16 y se conserva como
historial. Se conservan las aprobaciones y el estado de las tareas anteriores.
La validación operativa con cortes SAP reales (D10) sigue pendiente.
La v0.9 propone únicamente la presentación de Local, Recepción y HUB, el
modal de carga, el histórico de cortes y la pantalla de metas conforme a la
[maqueta](../../docs/maqueta/Maqueta-Honda-Desempeno-General.html), sin
cambiar cálculos aprobados ni implementar código. Ver el
[inventario](../inventario_rediseno_maqueta.md) y el
[ADR 0003](../../docs/adr/0003-rediseno-maqueta.md).
**Aprobación anterior:** v0.7 **aprobada explícitamente por Daniel el 29-dic-2026**, incluido el
recorte de la primera entrega a pendientes de packing por corte (T15).
D09–D10 siguen abiertas para la paridad y la evolución intradía.
**Aprobación anterior:** v0.6 **aprobada explícitamente por Daniel el 28-dic-2026** para
HUB limitado a líneas y diferencia respecto del día calendario anterior,
visible inicialmente solo para personal autorizado. La v0.5 de Local fue
**aprobada explícitamente por Daniel el
23-dic-2026** tras cerrar
D03–D05: cinco crudos por hora, Base del día, meta por componentes y
proyecciones manuales con excepciones e historial. La aprobación de la
v0.5 no autoriza escrituras en el piloto ni sustituye las dependencias,
la implementación individual o la revisión de cada tarea T08–T12.
T01–T07 corresponden al MVP v0.4 y conservan su evidencia histórica.
**Aprobaciones previas:** v0.4 aprobada explícitamente por Daniel el 21-dic-2026; formaliza
la clasificación MP de TABLERO en R11. La v0.3 fue aprobada explícitamente por
Daniel el 21-dic-2026 con tablero simplificado confirmado y verificación de
información durante el avance
de las tareas. La v0.2 había sido aprobada el 21-dic-2026 (recorte MVP: dos
tableros, cinco crudos, parámetros mensuales y fórmulas fijas). La v0.3
incorpora la instrucción textual de Daniel del 21-dic-2026 sobre presentación
de números.
**Última actualización:** 2027-01-01

> **Nota de alcance hasta v0.6.** El MVP prioriza el resultado visible. No es un catálogo
> de KPI ni un motor de indicadores: son dos pantallas con fórmulas fijas sobre
> los crudos de SAP. El histórico horario operativo de Local se plantea
> como un incremento acotado, no como motor genérico de KPI. El incremento
> v0.5 solo planifica Local. La pantalla inicial de Recepción ya existe,
> pero su conciliación ampliada contra `Seguimiento` se especificará después;
> HUB aún no tiene pantalla propia del tablero: v0.6 define su primer
> resumen diario para el inicio. Los tres
> módulos son objetivo por etapas, sin copiar celdas contradictorias del libro
> como si fueran reglas confirmadas.

## 1. Objetivo

**v0.7:** reemplazar por etapas el reporte Power BI con indicadores
web propios, sin integrarlo en la aplicación. Priorizar las preguntas del
turno: qué queda pendiente y qué está fuera de fecha en Despacho Local y HUB,
y cuánto queda pendiente del día en Recepción (reunión del 28-dic-2026,
transcripción, líneas 515–555). Mantener la ingesta y las consultas existentes
como soporte del dashboard.

**Hasta v0.6:** cargar los crudos y consultar `Local` y `Recepción` con reglas contrastables
contra el libro `Seguimiento`, sin mantener fórmulas en Excel. En v0.5
Alberto elige fecha y hora al cargar un conjunto, define la meta diaria
y las proyecciones horarias para el mes y registra excepciones cuando cambie
la capacidad. Recepción conserva el alcance del MVP aprobado. La v0.6
define únicamente un resumen **diario** y carga propia de HUB,
sin convertir el libro en fuente de una serie horaria.

## 2. Alcance y exclusiones

### 2.1 Incluye

| Pieza | Alcance |
| --- | --- |
| Carga | El MVP recibe fecha y cinco crudos: `3001`, `3005`, `PACKING NUEVO`, `PENDIENTES` y `RESUMEN EXPORTACION`; `Base` se carga una vez al mes o cuando cambie. v0.5 exige **los cinco crudos por cada hora** y elegir la hora de extracción entre 08:00, 09:00, 10:30, 11:30, 12:30, 13:30, 15:30, 17:30, 18:00 y 20:00 para conservar cada fotografía real de Local, sin sumar archivos de horas distintas. La Base diaria se vincula por separado. |
| Local v0.5 | Picking y packing reales MP de `3001`, sin sumar `PACKING NUEVO`; meta diaria definida para el mes, proyección horaria manual mensual con excepción por fecha, reales observados en cargas con hora, y dos tablas de colaborador/líneas. Pantalla compacta sin tabla de detalle por transporte. |
| Recepción | Plan del mes, avanzado, pendiente, creación del día, reposición, pendiente de reposición y tabla de planificación por factura. |
| Parámetros | Pantalla de administración Django: Alberto ingresa para cada indicador los componentes `2W`, `4W` y `OLVA` de la meta diaria (total = suma) y proyecciones horarias manuales; puede cambiar solo las horas necesarias para una fecha y consultar los valores anteriores. Los parámetros por factura de Recepción (`LC`, tipo de transporte y observaciones) conservan su funcionamiento v0.4. |
| Acceso | Login existente, permiso `ver_tablero` para consultar y personal (`is_staff`) para cargar y parametrizar. Dos accesos desde el inicio: `/local/` y `/recepcion/`. |
| Fuentes | Cada crudo se guarda con su archivo, hoja, fila, columna y huella SHA-256. El detalle por celda no se muestra en el MVP; alcanza para conciliar y repetir cargas sin duplicar. |

### 2.2 No incluye — backlog explícito

Esta lista describe el alcance aprobado de v0.5. La v0.6 aprobada
levanta únicamente la exclusión de un **resumen diario acotado de HUB**
según §2.3, sin aprobar las demás piezas del backlog.

- Catálogo genérico de KPI (`DefinicionKpi`, `ValorKpi`), definiciones
  versionadas, fórmulas configurables y motor de cálculo genérico.
- Snapshots genéricos de KPI y comparación de definiciones; v0.5 solo propone
  fotografías operativas de los crudos recibidos por fecha y hora para Local.
- Detalle visible hasta la celda, exportación a Excel, PDF, correo o API.
- Cálculo N+1/SLA, calendario operativo, feriados, **cálculo automático**
  de proyecciones, capacidad, efectividad, metas por trabajador y acumulado
  mensual. Las dos tablas por colaborador de Local no son metas individuales.
- `LT22`, `MOVIMIENTOS`, `HUB`, reportes de áreas y el sexto reporte de SAP.
  Recepción no se rediseña en este incremento.
- Administración avanzada de períodos de vigencia de `Base`, códigos
  múltiples y correcciones históricas. v0.5 sí vincula una `Base`
  aceptada a **cada día de su Seguimiento**, sin inferir maestra
  para días sin carga.
- Gráficos adicionales, alertas automáticas y extracción directa de SAP.

### 2.3 HUB diario — alcance aprobado de v0.6

- Alberto adjunta **un `HUB-*.XLSX` y la fecha del corte elegida
  explícitamente**. El archivo no prueba por sí solo la fecha ni la hora de
  extracción. No se mezcla con el conjunto de cinco crudos de Local/Recepción.
- Archivar el XLSX original, su huella, hoja, fila, columna y valores de origen
  de cada DT; conservar los diez dígitos y ceros iniciales del crudo. Guardar
  cada intento aceptado. Repetir el mismo archivo/corte no duplica cantidades;
  una corrección aceptada deja activa la nueva versión y conserva la anterior;
  reenviar una versión histórica registra el intento pero no reactiva
  silenciosamente esa versión. Un archivo ya asociado a otro corte no
  se reasigna por su
  nombre; se detiene para confirmar fecha y procedencia.
- Publicar **solo** el total diario de líneas `# de Líneas` de la versión
  activa y «corte hoy» como diferencia con el corte del **día anterior
  confirmado** de HUB, si existe. La diferencia puede ser negativa: no se
  fuerza a cero. Si no hay archivo anterior de ese día, mostrar
  «sin corte anterior», sin usar el corte disponible más antiguo como si
  fuera el día anterior. No derivar una hora ni avances horarios del XLSX.
- Las demás cifras de `Hub` (`Pendiente Picking/Packing`, porcentajes,
  proyecciones, plan real, clientes pendientes, tiempos, estados y SLA) quedan
  **fuera** de este primer alcance: sus fórmulas o equivalencia operativa no
  están aprobadas. La hoja `Hub` archivada sigue consultable como origen,
  no como indicador publicado.
- El permiso de carga reutiliza `is_staff`. No se amplía el acceso de los
  lectores Ricardo y Anderson, confirmado para Local y Recepción en D02,
  hasta decidir explícitamente quién puede ver HUB; ver D06.

### 2.4 Pantallas de área e histórico — v0.9 propuesta

La maqueta fija estructura, jerarquía e interacciones; sus cifras, archivos,
operarios, fechas y estados son ejemplos y no reglas. La propuesta:

- **Local:** pantalla de área con estado, snapshot y botón de carga horaria
  según maqueta (`local`, `cargar/actualizar`), conservando los indicadores
  aprobados de §6.1, la evolución horaria de §7.7, las tablas por colaborador,
  pendientes T15 y metas/proyecciones. No se pierde ningún cálculo al
  rediseñar; el detalle diario muestra lo que exista de forma verificable.
- **Recepción:** pantalla de área con snapshot, seis cifras aprobadas, estado
  de completitud, `Base pendiente` y actualización diaria, conservando la tabla
  de planificación por factura y parámetros de §6.2.
- **HUB:** pantalla con el estado y el resumen diario aprobado de v0.6 solo
  cuando T14 esté implementado y revisado; sin resumen diario y sin detalle
  diario mientras no existan datos y reglas. No se publican cifras de ejemplo.
- **Cargar SAP:** el formulario existente de `carga_tablero.py` se presenta en
  el modal `Cargar Excel SAP` con pestañas `Local por hora` y `Recepción
  diaria`, fecha, hora de extracción, cinco archivos y `Base` opcional,
  conservando validación, rechazo atómico, huellas, permisos e historial.
- **Detalle diario:** gráfico/tabla de los cortes reales de Local y Recepción
  con selección de día; HUB y el detalle mensual PBIX quedan bloqueados por
  T14 y D13. El modo demo de la maqueta no se implementa.
- **Histórico → Cortes cargados:** tabla de cortes y archivos de origen reales
  de `CargaTablero`/`ArchivoTablero`, con detalle expandible y filtros
  aprobados; no se inventan nombres de archivo ni cortes. El desempeño por
  operario pertenece a PRODUCTIVIDAD v0.5.
- **Configuración → Metas del área:** edición de metas y proyecciones de Local
  reutilizando `PerfilLocal`, `ParametroLocal`, `CambioLocal` y
  `metas_local.py`, con historial y estados sin meta; `admin.py` se conserva
  como respaldo. Recepción/HUB y metas por trabajador quedan pendientes de
  decisión.
- **Continuidad:** las rutas `/local/`, `/recepcion/`, `/tablero/cargar/` y la
  administración actuales conservan sus funciones hasta que la pantalla nueva
  las reemplace con prueba de no regresión; los cálculos no se trasladan a
  plantillas ni JavaScript.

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
| `PACKING NUEVO-*.XLSX` | `Sheet1`: transporte, usuario asignado, destino, cajas, repuestos, piezas, entregas, transportista, agencia, estado y `% Avance` | Obligatorio en cada conjunto horario junto con los otros cuatro crudos; archivo e historial conservados para extensiones futuras. En v0.5 no suma al packing real de Local ni se muestra su detalle en esa pantalla. |
| `PENDIENTES-*.XLSX` | `Sheet1`: clase de transporte, centro, `Tmp.planif.sist.WM` | Pendiente de reposición: suma de `G` con clase `D = "E"`. |
| `RESUMEN EXPORTACION-*.XLSX` | `Sheet1`: factura, OC, fechas, proveedor, cantidades y líneas | Plan, avanzado, pendiente y tabla de planificación de Recepción. |
| `Base` (XLSX del `Seguimiento` del día) | Hoja `Base`: `A:C` para código → persona y `H:I` para alias → persona real | La maestra de cada libro corresponde a **ese día**, confirmado por Daniel; v0.5 debe conservar esa vinculación por fecha, no reutilizar sin verificar la última `Base` mensual. Sin maestra aceptada del día, los totales siguen visibles con aviso, sin atribución inventada. |
| Parámetros (admin) | Plan mensual anterior de Local; v0.5 propone componentes `2W`, `4W`, `OLVA` para la meta diaria de picking y packing, proyecciones horarias manuales, correcciones puntuales por fecha e historial consultable; valores por factura de Recepción | No vienen en los crudos; los registros existentes no se reinterpretan automáticamente. |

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

**Control adicional de Local, 21-12-2026:** `data/Seguimiento 21-12-2026.xlsx`,
hoja `Local`, contiene picking real `B7 = 1187`,
packing real `B8 = 1123` y meta diaria `B5 = C5 = 1243` (confirmada
por Alberto el 23-dic-2026). En el piloto, el reporte MP `3001` suma
1187 picking y 1123 packing. `PACKING NUEVO4.XLSX` tiene 72 filas,
pero solo tres aportan líneas avanzadas por R10: filas 2, 3 y 4 aportan
21, 14 y 5 respectivamente; su suma 40 explica el packing 1163 de v0.4.
El libro `ZLP_99!R:R` suma cero. Esos 40 **no** se suman al packing de
Local en la regla nueva para ningún corte; el archivo se conserva.
En 02-12 el packing nuevo sería 572 (v0.4: 581); en 03-12 sigue en 570.
No se reescriben los totales ya publicados ni se borra el origen.

En el libro del 21 la hoja `Base` tiene códigos y nombres, pero el piloto
no registra una carga `Base`; «Sin asignar» es el estado correcto hasta
que se acepte la maestra correspondiente. Las tablas `Local!E17:F28`
(picking) y `Local!E48:F69` (packing) suman 1187 y 1123. La tabla
`Local!F:N` contiene horas, proyecciones ingresadas manualmente por
Alberto y valores de «real» del libro; no se da por demostrado que cada
valor horario provenga de un crudo archivado.

**Control del 22-12-2026 (nuevo archivo, revisión solo lectura):** los
cinco crudos `3001-22.xlsx`, `3005-22.XLSX`,
`PACKING NUEVO-22.XLSX`, `PENDIENTES-22.XLSX` y
`RESUMEN EXPORTACION-22.XLSX` pasan la lectura del tablero. El
`3001` contiene 33 filas, de ellas 25 MP: picking **950** y packing
**770**, iguales a `Local!B7:B8` de
`data/Seguimiento 22-12-2026.xlsx`. La regla v0.4 añadiría
**46** líneas avanzadas de `PACKING NUEVO` (filas 2 y 3: 45+1)
y mostraría 816; R12 deja el indicador en 770. El libro
calcula `Local!B5=C5=864` como suma de las categorías
`2W=559`, `4W=137` y `OLVA=168`, frente a 1243 el 21.
Las proyecciones `Local!G2:G11` y `K2:K11` no cambian entre
ambos días, aunque sí cambia la meta. Daniel aclaró que **Alberto
las dejó iguales por descuido**: había seis trabajadores menos el 22,
y él modifica manualmente tanto la meta como las proyecciones
cuando cambia la dotación. No hay fórmula aprobada para calcularlas
automáticamente ni se toman las proyecciones repetidas del libro
como valores correctos del día. El valor horario `Local!H11=L11=864` coincide con
la meta del 22, **no** con los reales 950/770 del crudo;
no se interpretará esa fila como un corte SAP real.

**Discrepancia por colaborador del 22:** la tabla de picking
`Local!E18:F27` suma **693** (`F28`), **257 menos** que el
total MP `3001` (950). La tabla de packing `E49:F61` suma
770 y sí concilia. Con la `Base` del propio libro del 22,
`3001` asigna 49 líneas de picking a Cabrera (ausente de
la tabla) y muestra diferencias para Castañeda (170 frente
a 131), Inaga (122 frente a 84), Negrette (119 frente
a 102), Paez (90 frente a 6), Rosales (152 frente a 149)
y Villate (33 frente a 6); las diferencias suman 257.
No se altera el total de 950 ni se ajusta la atribución
para que coincida artificialmente con una tabla posiblemente
desactualizada. Además `Base!A:C` cambia la asignación de
`SPT09701` de **BAZAN URRUTIA ANDRES** el 21 a
**VILLATE VILLALOBOS JULLIET MARICELL** el 22; se requiere
maestra vigente del corte, no reutilización ciega de una
`Base` mensual. Ni el libro ni los crudos nuevos prueban
una serie histórica de extractos SAP por hora.

## 5. Reglas del MVP

| ID | Regla | Fuente |
| --- | --- | --- |
| R01 | Un conjunto de v0.4 o de **cada hora de v0.5** solo está completo con los cinco crudos `3001`, `3005`, `PACKING NUEVO`, `PENDIENTES` y `RESUMEN EXPORTACION`. Si falta uno, se muestra «carga incompleta» y la lista de faltantes; no se publican totales parciales. `PACKING NUEVO` sigue siendo obligatorio aunque no sume al indicador Local. `Base` del día es una maestra aparte: sin ella no se inventan atribuciones. | Panel/INGESTA; decisión MVP; Daniel confirma los cinco archivos por hora para extensiones futuras |
| R02 | Las fórmulas fijas de §6 viven en Python. No se crea catálogo de KPI ni fórmula configurable. | Recorte MVP aprobado |
| R03 | El plan de Local y los parámetros por factura de Recepción se administran aparte; cambiar un parámetro cambia la vista sin modificar ni volver a cargar los crudos. | Recorte MVP; 012 |
| R04 | Repetir un archivo con el mismo SHA-256 no duplica filas ni cambia totales. Una versión corregida del mismo corte y tipo queda como versión vigente y conserva el intento anterior en el historial. | Reglas de datos; PRODUCTIVIDAD R07/R08 |
| R05 | Los faltantes se muestran como estado, nunca como cero: «sin plan» si no hay plan, «sin corte anterior» si no hay corte previo de exportación, «Base pendiente» si falta la maestra. | Reglas de datos; PANEL R03 |
| R06 | El tablero es de solo lectura. Sin sesión se pide login; sin `ver_tablero` se rechaza; solo `is_staff` carga archivos o edita parámetros. | Seguridad de la aplicación |
| R07 | Códigos SAP, órdenes, facturas, centros y documentos se conservan como texto, con espacios exteriores y ceros iniciales. Las fechas seriales de XLSX se convierten solo para mostrar; no se inventan fechas faltantes. | Reglas de datos |
| R08 | Un error de lectura o de encabezado rechaza la carga completa e identifica archivo, hoja y celda cuando corresponda. No se guarda una carga parcial. | PRODUCTIVIDAD R11/R14 |
| R09 | En el MVP el tablero muestra el último corte aceptado y, para Recepción, la creación se calcula contra el corte anterior más cercano que tenga `RESUMEN EXPORTACION`. v0.5 propone una serie por hora **solo para Local**, sin alterar la referencia de Recepción. | Recorte MVP; extensión v0.5 |
| R10 | Regla histórica de v0.4: ante duda de presentación regía el ETL anterior; las líneas avanzadas de `PACKING NUEVO` se obtenían por truncamiento por fila y se sumaban al packing de Local. **Para el indicador v0.5 la sustituye R12; no cambia ni elimina el origen o los resultados históricos aceptados bajo v0.4.** | Instrucción de Daniel del 21-dic-2026; cambio posterior R12 |
| R11 | **Clasificación MP de TABLERO.** En las cargas SAP de TABLERO (`3001` y `3005`), `SPT09567` se clasifica como Kits y se excluye del indicador MP en todo corte, incluidas fechas nuevas, hasta nueva confirmación explícita. Los códigos `SP` conservan la categoría Honda y los demás `SPT` la categoría MP. Las correcciones individuales de identidad se aplican solo al corte confirmado en `REGLAS_POR_CORTE` y no se trasladan por defecto. Esta regla es propia de TABLERO: no modifica PRODUCTIVIDAD ni cierra su D02. | Confirmación explícita de Daniel del 21-dic-2026 |
| R12 | **Packing de Local v0.5, todo corte:** exclusivamente suma de `packing` de las filas MP del `3001` activo. `PACKING NUEVO` conserva origen y trazabilidad, pero no se suma al total ni al reparto por colaborador y su detalle no ocupa la pantalla Local. No se modifica el cálculo de Recepción ni PRODUCTIVIDAD. | Confirmación explícita de Daniel el 23-dic-2026 tras contraste del cierre 21-12 |
| R13 | Cada carga operativa horaria se identifica por fecha y hora de extracción elegidas por Alberto antes de subir **los cinco crudos de R01**; el desplegable ofrece **08:00, 09:00, 10:30, 11:30, 12:30, 13:30, 15:30, 17:30, 18:00 y 20:00** (incluye `Local!F2=20:00`). Registra quién cargó, cuándo, archivos y huellas. Una corrección conserva versiones anteriores y una repetición no duplica números. El real por hora proviene solo del conjunto aceptado completo de esa hora; no se interpolan horas faltantes ni se atribuye la hora de subida como extracción. | Horas y cinco crudos por hora confirmados por Daniel; v0.5 aprobada el 23-dic-2026 |
| R14 | Alberto ingresa manualmente para picking y packing los componentes **`2W`, `4W` y `OLVA`**; la meta diaria de cada indicador es la suma de sus tres componentes (no una fórmula de capacidad o dotación). Mantiene un perfil mensual y proyecciones manuales para las horas de R13. Si cambia la dotación, puede corregir para una fecha los componentes y **solo las proyecciones de las horas que necesite**; las demás horas heredan el perfil mensual y los demás días no cambian. La app conserva historial consultable de valores anteriores, usuario y momento de cambio, sin borrar las versiones previas; no calcula automáticamente componentes ni proyecciones ni presupone que una meta cambie las proyecciones. Sin datos confirmados muestra «sin meta» o «sin proyección», no cero. El 22 había seis trabajadores menos, la meta fue 864 y las proyecciones del libro quedaron sin corregir por descuido, no por regla. | Confirmaciones de Daniel sobre componentes, horas, corrección puntual e historial; v0.5 aprobada el 23-dic-2026 |
| R15 | Las tablas de Local agrupan los reales MP de `3001` por colaborador resuelto con `Base!A:C` del **libro de ese día**, para picking y packing por separado; la maestra diaria fue confirmada por Daniel. Una asignación inexistente o ambigua permanece «Sin asignar», con su cantidad; no se inventa una persona. `SPT09701` cambia de persona entre el 21 y el 22. Si la tabla del libro difiere del crudo (picking del 22: 693 frente a 950), se conserva el total y la atribución verificable, se documenta la discrepancia y no se fuerza una conciliación ni se presupone la causa. No se carga `Base` en el piloto sin autorización. | Confirmación de Daniel y libros `Seguimiento` del 21 y 22-12; reglas de datos |
| R16 (v0.6) | El total diario de HUB es la suma decimal de `# de Líneas` (`HUB-*.XLSX`, `Sheet1!E`) de las filas válidas de la versión activa, sin convertir DT a número ni tomar la cifra cacheada del libro como origen. Fecha del corte elegida por Alberto; sin archivo aceptado se muestra «sin carga». | Contraste `ZLP_75`/`Hub` del 21 y 22-12; aprobado el 28-dic-2026 |
| R17 (v0.6) | «Corte hoy» = total del corte actual − total del día calendario anterior confirmado de HUB. La diferencia negativa se muestra tal cual; si falta el corte anterior no se publica diferencia. Los crudos diarios no se convierten en serie horaria. | `Hub!B2`, `B4`, `B5` del 22-12; negativo y ventana calendario aprobados el 28-dic-2026 |
| R18 (v0.6) | Cada archivo HUB aceptado conserva bytes, procedencia y huella; reenvíos conservan intentos sin duplicar resultados ni reactivar una versión histórica. Una corrección del mismo corte conserva la versión anterior y deja una sola vigente por fecha. Fecha, archivo, usuario y hora de importación se registran por separado de una hora de extracción no comprobada. | Reglas de datos de `AGENTS.md`; aprobado el 28-dic-2026 |
| R19 (v0.9, borrador) | Las pantallas de área Local, Recepción y HUB siguen la estructura, estados y acciones de la maqueta, sin publicar cifras, archivos ni fechas de ejemplo. Local y Recepción conservan íntegros los cálculos y estados de §6; HUB no muestra resumen ni detalle diario mientras T14 no esté implementado y revisado. El detalle diario solo usa cortes reales y distingue ausencia de cero. | Maqueta, vistas `local`, `recepcion`, `hub` y `detail`; D11–D12 |
| R20 (v0.9, borrador) | El modal `Cargar Excel SAP` reutiliza `carga_tablero.py` con pestañas `Local por hora` y `Recepción diaria`, fecha, hora de extracción, cinco crudos y `Base` opcional. Conserva validación completa, rechazo atómico, permisos `is_staff`, huellas, intentos y repetición; GET no carga y los lectores no editan. | Maqueta, diálogo `Cargar Excel SAP`; R01, R06, R08, R13 |
| R21 (v0.9, borrador) | `Histórico del área` y `Histórico → Cortes cargados` listan únicamente cortes, cargas y archivos reales aceptados (`CargaTablero`, `ArchivoTablero`, conjuntos), con fecha, hora cuando conste, estado y detalle expandible. Los filtros y columnas que no tengan fuente aprobada se omiten o muestran estado; no se copian los nombres de archivo de la maqueta. | Maqueta, `Histórico del área` y pestaña `Cortes cargados`; D11 |
| R22 (v0.9, borrador) | `Configuración → Metas del área` edita solo los parámetros de Local reutilizando `PerfilLocal`, `ParametroLocal`, `CambioLocal` y `metas_local.py`, con componentes `2W`/`4W`/`OLVA`, excepciones por fecha, proyecciones horarias, estados sin meta y historial. No calcula metas automáticamente; `admin.py` se conserva hasta verificar la nueva pantalla. | Maqueta, `Metas del área`; R03, R05, R14; D12 |
| R23 (v0.9, borrador) | El `Resumen mensual de despacho` y el detalle diario mensual (`Local Lead`, `HUB Lead`, `Producción Local`) no se implementan hasta que exista fuente, fórmula y validación aprobadas. Mientras tanto muestran estado pendiente explícito y nunca los ejemplos, metas, períodos ni el modo demo de la maqueta. | Maqueta, `overview` y `detail-prod`; D13 |

## 6. Cálculos fijos

### 6.1 Local

- **Picking real 3001:** suma de `picking` de las filas MP del reporte activo
  `3001` del corte.
- **Packing real v0.5:** suma de `packing` de las filas MP del reporte activo
  `3001`, sin añadir líneas de `PACKING NUEVO` (R12). Las filas y huellas de
  ese archivo no se eliminan; `ZLP_99` del libro solo es control externo.
- **Avance vs. meta diaria:** `real / meta` cuando la suma de `2W + 4W +
  OLVA` del día es mayor que cero; en otro caso «sin meta». Para un día
  rigen sus componentes confirmados o, en su ausencia, el perfil mensual
  definido por Alberto. La meta no se infiere de `3001` ni del libro de
  `Seguimiento`. No se impone que picking y packing tengan la misma meta.
- **Picking y packing por colaborador:** respectivos reales MP `3001`
  agrupados con `Base!A:C` de ese corte; faltantes y ambigüedades van a
  «Sin asignar», sin reparto supuesto. Se muestran los totales de todos
  los colaboradores resueltos; ordenar por cantidad descendente y
  desempatar por nombre, dejando «Sin asignar» visible como fila aparte.
- **Evolución horaria:** cada hora efectivamente cargada muestra reales MP
  `3001`, proyecciones manuales y meta diaria aplicable; no se acumulan
  instantáneas entre sí. El detalle por transporte no se presenta en
  `/local/` en v0.5.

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

### 6.3 HUB diario (v0.6)

`Seguimiento 21-12-2026.xlsx`, `ZLP_75!Tabla8`, suma **8368** líneas;
`HUB-21.XLSX` tiene 24 DT y suma **8368** en `Sheet1!E`. En el libro del
22, `ZLP_75!Tabla7` (día anterior) vuelve a sumar **8368** y
`Tabla8` (actual) suma **8366**, igual que `HUB-22.XLSX` (24 DT).
`Hub!B2` suma `Tabla7['# de Líneas']`, `Hub!B4` suma `Tabla8` y
`Hub!B5=B4-B2`: **8366 − 8368 = −2** el 22-12. Los dos XLSX son archivos
distintos (SHA-256 del 21:
`09a52e83081f77fc74ca998466875b7d38bfca2d40276c89ad5a27c23afabc8a`;
del 22:
`6908efe557274bb87a7e1a36713c6220428f89ad43ec0308dd51e7ae4fc54940`).
El emparejamiento de los 24 DT de cada corte con el libro coincide **solo
como diagnóstico numérico**: en `ZLP_75` se ven seis dígitos y en el crudo
diez. Hay diferencias en porcentajes/estados y otras columnas; no se
aprueba una equivalencia literal de filas ni se modifica el DT original.
El 02 carece de crudo confirmado del día anterior; el 03 tiene los
crudos 02 y 03, ambos con 3962 líneas y diferencia diaria 0.
La frase «día anterior» fuera de días calendario consecutivos requiere
confirmación operativa (D07); no se suplanta con cualquier corte previo.

## 7. Enfoque técnico

### 7.1 Módulos

| Módulo | Responsabilidad | No hace |
| --- | --- | --- |
| `src/honda_operacion/tablero.py` | Leer los crudos, aplicar validaciones y calcular las fórmulas fijas de §6. | Catálogo de KPI ni histórico genérico. |
| `src/honda_operacion/carga_tablero.py` | Formulario y vista de carga de los cinco crudos y `Base`; permisos y hash. | Editar datos ya cargados. |
| `src/honda_operacion/management/commands/control_tablero.py` | Comprobar los números de control del corte 03-12 contra `Seguimiento`. | Formar parte del flujo diario. |
| `src/honda_operacion/models.py` | Cargas delgadas, parámetros y permiso `ver_tablero`. | Reglas de negocio en el modelo. |
| `src/honda_operacion/templates/local.html`, `recepcion.html` | Mostrar números, listas y tablas de solo lectura. | Editar valores o fórmulas. |
| Admin de Django | Editar plan mensual y parámetros por factura. | Sustituir la autorización de los tableros. |

En v0.5 se ampliarían solo `tablero.py`, `carga_tablero.py`, modelos,
admin y `local.html` para Local: los reales no suman `PACKING NUEVO`,
las cargas pueden referir fecha y hora de extracción, y las metas y
proyecciones tienen perfil mensual y excepciones por fecha. La vista y
fórmulas de Recepción no se rediseñan; los accesos existentes se conservan.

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
**no** se crean en el MVP v0.4.

**Extensión técnica definida en v0.5 (implementada por T09–T12; se conserva
la formulación original del enfoque).** Guardar cada
conjunto horario aceptado como una unidad identificada por fecha, hora,
usuario e intentos, con referencias a las versiones de los cinco archivos
y los reportes SAP correspondientes. Conservar la versión anterior
cuando se corrija una hora, sin que una carga posterior reescriba otra
hora ni duplique el origen; el corte v0.4 sin hora de extracción queda
**sin hora confirmada**, no se le asigna una por suposición. La Base
continúa siendo maestra aparte. La compatibilidad con
`CierreProductividad` (un cierre por fecha) y `ReporteProductividad`
activo por centro requiere una estrategia de versionado por hora en T11;
no basta con añadir un campo al historial de intentos ni con usar la
hora `registrada_en`. Vincular la `Base` aceptada explícitamente al
día de su `Seguimiento`: no reutilizar silenciosamente la última
maestra mensual si no corresponde al corte. Para los parámetros,
guardar por separado componentes `2W`, `4W` y `OLVA` de picking y
packing, sus totales derivados, dos proyecciones por hora y excepciones
por fecha **solo para horas modificadas**. Guardar versiones previas
consultables de los valores mensuales y excepcionales, autor y fecha/hora
de edición, sin inferir metas a partir de cargas. El significado
previo de `ParametroLocal` no se reinterpreta silenciosamente en una
migración: comprobar primero los registros reales.

### 7.3 Reutilización del ETL anterior

| Función del MVP | Antecedente | Diferencia en el MVP |
| --- | --- | --- |
| Lectura de `3001`/`3005` y suma de actividades | `src/etl/jobs/produccion.py`, `limpiar_transformar_datos` (líneas 16–61) | No inserta en Supabase ni usa credenciales. Toma las filas MP del reporte activo de PRODUCTIVIDAD y conserva el reporte ya aprobado; no recalcula `TOTAL` ni descarta filas por total cero. |
| Clasificación de personal y alias | `src/etl/jobs/usuarios.py`, `limpiar_transformar_datos` (líneas 17–60) | No crea cuentas ni lee CSV. El MVP leía `Base!A:C` y `Base!H:I` del XLSX disponible; v0.5 vincula la `Base` del `Seguimiento` a su día y no reatribuye `SPT09701` de otro corte. Códigos y alias sin una única persona siguen «Sin asignar». |
| Filtro y líneas avanzadas de `PACKING NUEVO` | `src/etl/jobs/despacho_3001.py`, `limpiar_transformar_datos` (líneas 37–68, 137–141) | El MVP v0.4 aplicaba el filtro y truncamiento del ETL para sumar al packing. **Diferencia v0.5 decidida por Daniel el 23-dic-2026:** no sumar esas líneas al indicador ni al reparto de Local en ningún corte. No se borran archivos, intentos ni huellas; el 21-12 el ETL conserva 72 filas y solo tres aportaban 21+14+5, omitidas del indicador v0.5. |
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

**v0.5:** comparar `Seguimiento 02-12-2026.xlsx` (packing SAP 572),
`03-12-2026.xlsx` (570), `21-12-2026.xlsx` (`Local!B7=1187`,
`B8=1123`, meta `B5=C5=1243`) y `22-12-2026.xlsx`
(`B7=950`, `B8=770`, meta `B5=C5=864`). Verificar que no se añaden
las 9 líneas de `PACKING NUEVO` del 02, las 40 del 21 ni las 46
del 22; que el crudo se
conserva y que Recepción, repetición por hash y las cargas heredadas
no cambian de manera retroactiva. Con la `Base` del 21 aceptada para
ese corte, contrastar las dos tablas por colaborador con el libro,
con «Sin asignar» ante ambigüedad. Para el 22, verificar la
diferencia de 257 líneas en la tabla de picking del libro sin
falsificar el reparto SAP; con `Base` del 22, confirmar la
reasignación de `SPT09701`. Sin `Base`, no inventar nombres.
Para cada hora probar carga completa, repetición, corrección, hora
faltante, perfil mensual y excepción de fecha, sin hora falsa para
el cierre 21 heredado. No existen en `data/` conjuntos intermedios
reales del 21: las pruebas horarias de múltiples cargas usarán
fixtures controladas y **no** demostrarán una secuencia histórica real.

### 7.5 Enfoque aprobado para HUB diario v0.6

Mantener separado el flujo de cinco crudos existente. Un formulario HUB
para personal activo (`is_staff`) recibe fecha explícita y un XLSX
`Sheet1` con encabezados `# DT` y `# de Líneas`; usa la validación y
lectura XLSX existentes. Una carga aceptada archiva bytes originales y
filas con coordenadas, usuario, fecha de importación y SHA-256, con
versiones por corte e intentos repetidos. La selección diaria consulta
solo la versión vigente de HUB; no modifica `ArchivoTablero`, los
conjuntos horarios ni los reportes SAP previos. Un modelo pequeño para
archivo y otro para carga/versiones puede añadirse tras `0014`; primero
inspeccionar el estado real de migraciones, sin escribir en el piloto
sin autorización específica. El servicio diario devuelve fecha del
corte, total de líneas y diferencia con el día anterior confirmado,
o estados explícitos de faltante/error. No usar `Hub!G:J` para inventar
una serie de crudos horarios.

**Comparación con el ETL previo.** En
`docs/fase_1/proyecto_anterior/Proyecto_ETL_fuente/src/etl/jobs/despacho_3005.py`,
`limpiar_transformar_datos` (líneas 22–127) calcula pendientes de
picking/packing truncando por fila a entero (61–77) y aplica calendario,
fecha de entrega y `FLGP` (81–117). En cambio, `Hub!B2/B4/B5` del Excel
solo suma las líneas de `ZLP_75!Tabla7/Tabla8` y resta acumulados.
Con los mismos casos 21/22, el alcance v0.6 reproduce 8368/8366 y −2,
sin reutilizar los pendientes, calendarios ni la sustitución mensual
del ETL. Daniel confirmó las diferencias negativas y aprobó el
alcance completo de esta sección el 28-dic-2026. `HUB-21` y
`HUB-22` no prueban equivalencia literal
de DT ni de las columnas de avance. No copiar arquitectura ni
credenciales del ETL.

### 7.6 Reorientación operativa y gráficos (v0.7)

**Alcance operativo de Despacho Local.** Tarjetas de pendientes y fuera de fecha,
filtros acordados con Operaciones y tabla de detalle que permita explicar los
totales. Añadir un gráfico de evolución intradía si existen cortes comparables.
Mostrar la unidad de cada indicador, el corte consultado y la fecha y hora de
la última carga válida que lo alimenta. Distinguir la hora de extracción de
la de carga; si la extracción se desconoce, no inferirla.

**Presentación: Apache ECharts.** Servir una versión fija desde los estáticos
de Django, sin CDN, Power BI embebido, frontend separado ni API nueva para este
incremento. Django selecciona las versiones vigentes, aplica los filtros y
calcula los indicadores; ECharts solo representa la serie resultante. Un punto
sin carga queda como hueco; un cero observado se muestra como cero. El zoom
es visual y no cambia el total del período filtrado. Mantener la tabla HTML
como respaldo del gráfico.

**Fuentes y paridad.** Contrastar `PENDIENTES LOCAL` y el visual de fuera de
fecha usado durante el turno, sobre uno o dos cortes con el mismo XLSX, filtros
y resultado del PBIX. No inferir la unidad por el título: un visual Local
rotulado «Líneas Pendientes» cuenta transportes. Comparar, sobre estos mismos
casos, `despacho_3001.py::limpiar_transformar_datos` y
`lt3001.py::calcular_fecha_entrega` del [ETL anterior](../../docs/fase_1/proyecto_anterior/Proyecto_ETL_fuente/src/etl/),
sin adoptar automáticamente `FLGP`, calendarios ni truncamientos.
Documentar las diferencias y obtener su validación antes de implementar.

**Vigencia e históricos.** Reutilizar el versionado existente cuando cubra el
ámbito de la fuente confirmada. Para datos acumulativos, mostrar la versión
válida del corte sin sumar fotos del mismo día; no reemplazar el dato publicado
ante repetición, rechazo o llegada tardía de un corte anterior. ECharts también
servirá las series mensuales y anuales, en incrementos posteriores y solo con la
regla de agregación de cada indicador validada contra el PBIX. No sumar saldos
pendientes ni fotos intradía como si fueran producción.

**Límites y orden.** Conservar picking y packing de Local y la vista de Recepción
sin cambiar sus fórmulas. Extender a HUB y Recepción tras confirmar sus propios
indicadores. T14 conserva su alcance aprobado en v0.6, pero no es dependencia de
este incremento: su total diario y su variación no miden pendientes ni vencidos.
Ranking, acumulados gerenciales, seguridad, reclamos y la regla contractual de
capacidad (1700 y 95 %) quedan fuera del primer incremento. La implementación
se entregará a Antigravity, una tarea a la vez. No se autorizan escrituras en el piloto.

#### Primera entrega acotada: pendientes de packing (T15)

Daniel aprobó adelantar una consulta de solo lectura de **Líneas pendientes
de packing** sin esperar la confirmación de D09–D10. Para la primera entrega
se consulta solo el `PACKING NUEVO` diario vigente del corte consultado, según
la selección existente de `archivo_vigente()`; no se mezclan cortes, versiones,
conjuntos horarios ni `3001`. La tarjeta muestra la suma de `LINEASPENDIENTES`
y la tabla muestra el detalle por transporte (una fila por registro retenido,
con referencia al archivo, hoja y fila de origen). La fecha operativa proviene
del corte y la hora de carga de `CargaTablero.registrada_en` del evento que
introdujo la versión vigente en ese corte, no de un reenvío ni de la extracción.
Si no hay archivo diario vigente para el corte, mostrar «Sin datos»; un cero
calculado con un archivo válido se muestra como cero.

Reutilizar `packing_vigente()` de `tablero.py`, que aplica los filtros de
registros y el truncamiento por fila del ETL anterior
`despacho_3001.py::limpiar_transformar_datos` para las entradas de control.
No adoptar el cálculo de fecha de entrega, `FLGP` ni el mecanismo de recarga
del ETL. Esta suma no equivale a las tarjetas `PT` o `NG` del PBIX: queda
fuera de T15 publicar fuera de fecha, afirmar paridad, incorporar ECharts o
modificar la ingesta, los permisos o las fórmulas vigentes. C11–C13 describen
el alcance más amplio; T15 se acepta exclusivamente con C14.

### 7.7 Avance de picking y packing por corte (v0.8)

**Alcance.** Añadir a `/local/` un gráfico ECharts del picking y packing
reales acumulados según cada corte SAP del día consultado. Mantener la tabla
actual de reales, metas y proyecciones, y añadir a cada actividad la variación
firmada respecto de la carga válida anterior del mismo día, indicando la hora
de referencia. Se mantienen los cinco Excel por corte y los diez horarios
fijos de R13. Las horas identifican cortes, no intervalos uniformes de 60 minutos.

**Enfoque técnico.** Django reutiliza `reales_por_hora()` y la selección de
conjuntos vigentes del día; no cambia la clasificación MP ni las fórmulas
de picking y packing de `3001`. Calcula la variación como el valor actual menos
el anterior observado. El primer corte válido y las horas sin carga no tienen
variación; si falta una hora intermedia, la siguiente comparación indica la hora
real de referencia y no atribuye toda la diferencia a una sola hora. Un valor
negativo es una variación observada, no una causa ni una medida de retrabajo.
No sumar los acumulados ni usar un cierre diario sin hora como punto horario.

ECharts presenta los mismos datos que la tabla. Servir una versión fija con
su licencia desde los estáticos de Django, sin CDN ni API nueva. Diferenciar
`0` de una hora sin carga y dejar huecos sin unir; el zoom no modifica los
indicadores. Un reenvío no duplica puntos. Una corrección utiliza la nueva
versión vigente y recalcula las diferencias afectadas.

**Límite de la validación.** El legado `produccion.py::limpiar_transformar_datos`
usa una clave por fecha, usuario y centro, sin hora; no es una fuente de
variaciones intradía. Comparar los acumulados de un mismo corte con la tabla
existente y probar diferencias con casos sintéticos. La comprobación con dos
envíos SAP comparables del mismo día, sus horas de extracción y los `3001`
correspondientes sigue pendiente (D10). Las pruebas sintéticas acreditan el
comportamiento técnico, no la comparabilidad de las extracciones reales ni
paridad con el PBIX. Fuera de fecha se pospone (D09); T15 queda intacta.

### 7.8 Rediseño de pantallas e histórico v0.9 (borrador)

**Enfoque.** Las pantallas nuevas reutilizan los servicios existentes de
`tablero.py`, `carga_tablero.py`, `metas_local.py` y `panel.py`; no crean
modelos, no trasladan cálculos a plantillas/JavaScript y no cambian las
fórmulas de §6. `local.html` y `recepcion.html` evitan duplicar lógica:
primero se extraen contextos/componentes reutilizables y luego se cambia la
presentación. El gráfico de Local y el detalle diario reutilizan ECharts 6.0.0
local y la serialización ya probada en T16.

**Carga.** El modal de `Cargar SAP` reutiliza `FormularioTablero` y las
validaciones de `carga_tablero.py`; la pestaña Local pide hora de extracción de
la lista de R13 y la de Recepción no; los cinco crudos y `Base` son los
mismos. No se aceptan cargas parciales nuevas ni se escribe por GET.

**Histórico.** Los cortes y archivos se obtienen de `CargaTablero`,
`ArchivoTablero` y los conjuntos existentes; no se diseña un almacén paralelo.
El detalle expandible muestra los nombres y huellas reales y los intentos
aceptados. El desempeño por operario se especifica en PRODUCTIVIDAD v0.5.

**Metas.** La pantalla `Configuración → Metas del área` llama a las mismas
funciones de `metas_local.py` que el admin; los POST exigen permiso y CSRF y
registran `CambioLocal`. Antes de retirar el admin se prueban historial,
excepciones por fecha y estados sin meta.

**Comparación con el ETL anterior.** No se identificó una interfaz o pantalla
equivalente en `docs/fase_1/proyecto_anterior/Proyecto_ETL_fuente/`; los
antecedentes de cálculo siguen siendo los de §7.3 y §6 y no se copian
credenciales ni arquitectura. La maqueta HTML no aporta reglas de negocio.

**Límite.** Las pruebas automáticas usan base temporal y fixtures; la
verificación visual compara con las secciones de la maqueta, no con sus
cifras. HUB, PBIX y Turno permanecen bloqueados por sus decisiones.

## 8. Criterios de aceptación

Los C01–C04 documentan la **aceptación histórica del MVP v0.4** y
no se reescriben para ocultar sus resultados originales. En v0.5
R12 y C05 sustituyen **solo para el nuevo indicador de Local** el
packing 581 que v0.4 aceptó para el 02-12.

| ID | Criterio verificable | Reglas | Tarea |
| --- | --- | --- | --- |
| C01 | Con la fecha 03-12-2026 y los cinco crudos más `Base`, la carga queda completa y el tablero muestra los ocho números de control de §4. Repetir un archivo idéntico no duplica filas ni cambia los números; si falta un crudo, la carga se marca incompleta y no muestra totales parciales. El caso 02-12, con las filas retenidas por el ETL y el truncamiento por fila de R10, da packing 581; el libro muestra 572 porque su `ZLP_99` está incompleto. | R01, R04, R08, R10 | T01 |
| C02 | `/local/` del corte 03-12 muestra picking 429 y packing 570, el plan mensual del admin y su `% avance`, las listas por usuario con nombres de `Base` y el detalle de las 47 filas de `PACKING NUEVO`. Cambiar solo el plan recalcula el avance sin tocar los crudos. | R02, R03, R05 | T02 |
| C03 | `/recepcion/` del corte 03-12, con el 02 cargado, muestra plan 11531, avanzado 2464, pendiente 9067, creación 383, reposición 627 y pendiente de reposición 402, además de la tabla de planificación con `LC`, `LT`, `LP`, estatus, proveedor, tipo y observaciones. Sin corte anterior muestra «sin corte anterior». | R02, R03, R05, R09 | T03 |
| C04 | Sin sesión se pide login; sin `ver_tablero` se rechaza con `403`; solo `is_staff` carga o edita parámetros. Los tableros no ofrecen edición de valores y la suite completa sigue pasando. | R06 | T04 |
| C05 (v0.5) | Local muestra picking 1187 y packing real **1123** para el 21-12, **950/770** para el 22-12; el 02-12 muestra packing **572** y el 03-12 **570**. `PACKING NUEVO` no se suma; su tabla de transporte deja de aparecer en Local al cerrar T12, pero sus archivos y huellas se conservan. No cambian Recepción ni la clasificación MP. | R10, R12 | T08, T12 |
| C06 (v0.5) | Con la `Base` confirmada para **cada día**, las tablas de picking y packing por colaborador del 21-12 concilian con `Local!E17:F28` y `E48:F69` (sumas 1187 y 1123). Con la `Base` del 22-12, las tablas suman **950/770**; se registra que el libro muestra **693/770** en sus tablas, sin forzar 950 a 693 ni atribuir `SPT09701` a la persona del 21. Sin maestra diaria o con asignación ambigua se muestra «Sin asignar». No se infiere la causa del 693. | R05, R07, R15 | T09 |
| C07 (v0.5) | Alberto ingresa `2W`, `4W` y `OLVA` de picking y packing; cada meta diaria se obtiene sumando sus tres componentes. Puede editar sin recargar SAP el perfil mensual y corregir para una fecha únicamente las horas necesarias, dejando las demás heredadas del mes; el historial permite consultar valores previos, quién y cuándo los cambió. La pantalla distingue proyección, meta y real observado, y muestra estados si falta alguno, sin tomar metas de crudos ni calcular proyecciones. | R03, R05, R14 | T10, T12 |
| C08 (v0.5) | Alberto selecciona fecha y una de las diez horas de R13 y sube **los cinco crudos**, incluido `PACKING NUEVO`, para completar cada conjunto. Sin cualquiera de ellos no se publica real horario. Las versiones se conservan por hora, las repeticiones no duplican y el real proviene únicamente del conjunto completo y activo. No se extrapolan horas faltantes ni se atribuye hora a cierres heredados. Local presenta las horas y las dos tablas sin detalle extenso; Recepción y permisos anteriores siguen operando. | R01, R04, R06, R09, R13, R15 | T11, T12 |
| C09 (v0.6) | Con fecha elegida y `HUB-21.XLSX`, el total diario es 8368; con `HUB-22.XLSX`, 8366 y «corte hoy» −2 si el 21 es la versión previa confirmada. Sin el archivo del día anterior, el total actual permanece visible y la diferencia indica «sin corte anterior». La repetición no cambia resultados y la corrección conserva versiones e intentos. | R16–R18 | T14 |
| C10 (v0.6) | El XLSX original y los DT de diez dígitos se conservan; la comparación numérica con `ZLP_75` de seis dígitos se documenta solo como control, no modifica códigos. Solo personal autorizado carga HUB; no se alteran Recepción, Local, permisos lectores ni datos previos. Sin crudo no hay total ni cifras horarias ficticias. | R06–R08, R16–R18 | T14 |
| C11 (v0.7) | Con los mismos cortes y filtros aprobados del PBIX, los valores de pendientes y fuera de fecha coinciden con los controles; las tarjetas y el detalle indican su unidad y permiten rastrear el resultado al origen. | §7.6 | Por definir |
| C12 (v0.7) | ECharts se carga desde los estáticos locales. Para los mismos filtros, gráfico y tabla muestran los mismos datos; se distingue cero de ausencia de carga, sin unir huecos, y el zoom no cambia los KPI. Sin cortes comparables no se inventa una serie. | §7.6 | Por definir |
| C13 (v0.7) | La vista identifica el corte y la fecha y hora de la última carga válida que alimenta el indicador. Para una fuente acumulativa confirmada, `350 → 800 → 1250` publica `1250`; una repetición, rechazo o llegada tardía no altera el valor vigente. Las vistas y permisos existentes siguen funcionando. | §7.6 | Por definir |
| C14 (v0.7) | Para `PACKING NUEVO-2`, `-3` y `-22`, la tarjeta y el detalle concilian respectivamente en 544, 867 y 579 líneas pendientes (57, 47 y 45 filas). Solo se consulta la versión diaria vigente del corte, con origen y hora de carga verificables; una repetición no cambia cifras ni esa hora. Se distingue cero de «Sin datos» y se conservan permisos, picking/packing actuales y Recepción. | §7.6, recorte T15 | T15 |
| C15 (v0.8) | ECharts local y la tabla coinciden en los acumulados vigentes de picking y packing. El gráfico distingue cero de una hora sin carga y el zoom no cambia los KPI. En un caso sintético, 120 a las 09:00, sin carga a las 10:30 y 180 a las 11:30 muestran un hueco y «+60 desde las 09:00». El primer punto no tiene variación; una disminución se muestra con signo negativo. Reenvíos, correcciones, cambio de día y cierres sin hora respetan §7.7. | §7.7 | T16 |
| C16 (v0.9, borrador) | Las pantallas `Local` y `Recepción` muestran los mismos valores, metas, proyecciones, estados y tablas aprobadas que las vistas actuales para los cortes de control 21/22/02/03-12; no se pierde evolución horaria, T15, tablas por colaborador ni planificación por factura. Sin fuente se ve estado, no cero inventado. | R19; §6.1–§6.2 | T17, T18 |
| C17 (v0.9, borrador) | El modal `Cargar SAP` ofrece las dos pestañas, fecha, hora, cinco crudos y `Base` opcional, rechaza faltantes/ilegibles sin guardar y conserva repetición, versión e historial; solo `is_staff` carga y GET no escribe. | R20; R01, R08, R13 | T19 |
| C18 (v0.9, borrador) | `Histórico` de área y `Cortes cargados` listan solo cargas/archivos reales de la base, expanden los archivos de cada corte y muestran fecha/hora/estado sin archivos de ejemplo; filtros sin fuente aprobada no aparecen o indican pendiente. | R21; D11 | T20 |
| C19 (v0.9, borrador) | `Configuración → Metas del área` reproduce los componentes, meta diaria, excepciones y proyecciones de Local iguales al admin y a `metas_local.py`; guarda por POST con permiso, registra historial y conserva estados sin meta. No edita Recepción, HUB ni metas por trabajador. | R22; R14 | T21 |
| C20 (v0.9, borrador) | HUB no muestra resumen ni detalle diario hasta T14 y decisión de datos; el bloque mensual PBIX y su detalle muestran estado pendiente sin cifras, metas ni modo demo de la maqueta. | R19, R23; D12, D13 | T22, T23 |

## 9. Dudas y decisiones

| ID | Pregunta | Efecto | Estado |
| --- | --- | --- | --- |
| D01 | En el corte 02-12, `PACKING NUEVO` crudo tiene 9 líneas avanzadas (suma 581 con el packing de 3001), mientras el libro `Seguimiento` muestra 572. ¿El indicador usa todas las filas del crudo o alguna fila se excluye por fecha/estado? | Afecta `packing real` del 02; el 03 no tiene diferencia. Se documenta al ejecutar la comprobación de control. | **Resuelta el 21-dic-2026 por R10:** el ETL no descarta ninguna de las 57 filas del 02-12 y trunca pendientes por fila; el MVP usa el crudo y da 581. El 572 del libro se explica porque `ZLP_99` solo tiene una fila con `R = 0`. |
| D02 | ¿Quién mantiene el plan mensual y los `LC`, tipo de transporte y observaciones por factura? | Alberto (`AlbertoMP-H`) mantiene ambos parámetros por la interfaz web, además de cargar los XLSX. Ricardo (`RicardoMP360`) y Anderson, dueño (`AndersonMP360`), solo consultan Local y Recepción, con cuentas individuales. La habilitación de cuentas queda en T07; la regla de acceso por `is_staff` y `ver_tablero` no cambia. | **Decisión operativa confirmada por Daniel el 22-dic-2026.** Cuentas y permisos aplicados en T07; faltan activación segura de lectores, ingreso real y revisión. |
| D03 (v0.5) | **Confirmado:** el desplegable incluye 08:00, 09:00, 10:30, 11:30, 12:30, 13:30, 15:30, 17:30, 18:00 y 20:00; `Local!F2` corresponde a 20:00. Alberto debe subir **los cinco crudos por hora**, incluido `PACKING NUEVO` aunque no sume a Local, para habilitar extensiones posteriores. | Define completitud de T11; no se inventa hora para cierres heredados ni se omite un archivo. | **Resuelta por Daniel; v0.5 aprobada el 23-dic-2026. T11 pendiente de implementación y revisión.** |
| D04 (v0.5) | **Confirmado:** la `Base` de cada `Seguimiento` corresponde a ese día, no a todo el mes; el picking real del 22 es 950 de `ZLP_70`/`3001`. **Discrepancia observada, causa sin confirmar:** `Local!F28=693` en la tabla de picking del libro. | La maestra determina atribución y cambia `SPT09701` entre el 21 y el 22. T09 conserva el total y la atribución del SAP + `Base` del día, documenta el 693 como discrepancia, sin presumir su causa ni impedir la planificación. | **Regla operativa resuelta por Daniel; causa del 693 no se inventa ni bloquea T09.** No se escribe `Base` en el piloto sin autorización. |
| D05 (v0.5) | **Confirmado:** Alberto ingresa `2W`, `4W` y `OLVA` (total = suma), modifica manualmente meta y proyecciones si cambia la dotación; la excepción de fecha corrige **solo las horas necesarias**, el resto hereda el mes. Es útil consultar los valores anteriores, con responsable y momento del cambio. El 22 había seis trabajadores menos y las proyecciones iguales del Excel fueron un descuido. | Contrato de T10: componentes por indicador, perfil mensual, excepciones puntuales e historial consultable; sin fórmula automática de capacidad. | **Resuelta por Daniel; v0.5 aprobada el 23-dic-2026. T10 requiere inspección de parámetros existentes antes de migrar.** |
| D06 (v0.6) | ¿Quién puede consultar el nuevo resumen HUB: solo Alberto o también Ricardo y Anderson? | D02 autorizó a los lectores solo Local y Recepción; no ampliar permisos por inferencia. | **Resuelta para v0.6 el 28-dic-2026:** solo personal autorizado (`is_staff`); ampliación a lectores pendiente de otra decisión. |
| D07 (v0.6) | ¿«Día anterior» es el calendario inmediatamente anterior, el último día operativo o el último corte disponible? | El 21 y 22 son días consecutivos; no prueban fines de semana ni ausencia de cortes. | **Resuelta para v0.6 el 28-dic-2026:** únicamente fecha calendario anterior confirmada; ampliar la ventana requiere otra decisión. |
| D08 (v0.6) | ¿Las líneas E y su diferencia son el primer resumen HUB suficiente hasta la reunión con Alberto? | R16–R18 no publican pendientes, packing completado ni proyecciones del libro. | **Resuelta por aprobación explícita de Daniel el 28-dic-2026:** sí, ese es el alcance mínimo de T14. |
| D09 (v0.7) | ¿Qué visual exacto, unidad, filtros, fecha de referencia y regla de vencimiento representan cada indicador operativo de Local? | Define qué se cuenta, cómo se clasifica y qué se acepta contra el PBIX. | **Abierta y pospuesta:** no bloquea el avance de picking y packing de T16. |
| D10 (v0.7) | ¿Qué ventana y momento de extracción cubre cada fuente? ¿Hay cortes intradía comparables de Local? | Condiciona la validación operativa del gráfico, no la prueba técnica en aislamiento propuesta para T16. | **Parcialmente aclarada:** Daniel confirmó los cinco Excel por envío y mantener las diez horas fijas. Faltan dos cortes SAP comparables del mismo día para verificar ventana, hora y acumulados. |

| D11 (v0.9) | ¿Qué columnas, filtros, agrupaciones y permisos tiene el histórico de cortes y archivos de origen, y cómo se corresponde con `/local/`, `/recepcion/` y `/tablero/cargar/`? | Maqueta, `Histórico del área` y `Cortes cargados`; PANEL D11 | **Bloquea T20 y la navegación asociada.** |
| D12 (v0.9) | ¿La pantalla `Metas del área` sustituye gradualmente al admin o convive con él? ¿Qué permisos de edición (solo `is_staff`/Alberto), qué verificaciones y qué alcance por área se aprueban? | Maqueta, `Configuración → Metas del área`; `metas_local.py` | **Bloquea T21; Local tiene datos reutilizables, Recepción/HUB no.** |
| D13 (v0.9) | ¿Qué fuente, modelo y regla de período/agregación/detalle diario corresponden al `Resumen mensual de despacho` (`Local Lead`, `HUB Lead`, `Producción Local`) y al `REPORTE HDP_V3.pbix`? | Maqueta, `overview` y `detail-prod`; PANEL D12 | **Bloquea T23; no usar cifras del ejemplo.** |

Los estados de D03–D05 reflejan el momento de aprobación de v0.5;
T10 y T11 se implementaron después. D06–D08 corresponden solo al
incremento aprobado v0.6. D11–D13 corresponden al borrador v0.9.

## 10. Historial de cambios

| Fecha | Versión | Cambio | Autor |
| --- | --- | --- | --- |
| 2026-12-18 | 0.1 | Borrador inicial sobredimensionado: catálogo de KPI, snapshots versionados, N+1/SLA, tableros diario y mensual. | OpenCode |
| 2026-12-21 | 0.2 | Recorte aprobado al MVP: dos tableros, cinco crudos, parámetros mensuales, fórmulas fijas y backlog explícito. | OpenCode |
| 2026-12-21 | 0.3 | Incorpora R10 (presentación de números según el ETL anterior), resuelve D01 con evidencia de `despacho_3001.py` y deja la spec en borrador hasta aprobación. | OpenCode |
| 2026-12-21 | 0.3 | Aprobación explícita de Daniel; se confirma el tablero simplificado y se habilita T01. | Daniel / OpenCode |
| 2026-12-21 | 0.4 | Incorpora R11 para formalizar la clasificación MP de TABLERO en todo corte, aprobada explícitamente por Daniel el 21-dic-2026. | Daniel / Codex |
| 2026-12-22 | 0.4 | Registra la decisión operativa D02 y las cuentas previstas sin cambiar las reglas aprobadas de acceso; la provisión real queda pendiente. | Daniel / OpenCode |
| 2026-12-23 | 0.5 (borrador) | Planifica solo Local: R12 sustituye la suma de `PACKING NUEVO` en todo corte por decisión explícita de Daniel; R13–R15 proponen cortes horarios, meta diaria y proyecciones manuales y tablas por colaborador. C05–C08 y D03–D05 quedan pendientes de aprobación/decisión. Recepción y HUB se abordarán después. | Daniel / OpenCode |
| 2026-12-23 | 0.5 (borrador) | Contrasta el nuevo libro y los cinco crudos del 22: picking 950, packing SAP 770 frente a 816 con suma antigua, meta 864 con proyecciones mensuales iguales, picking por colaborador del libro 693 y reasignación de `SPT09701` en Base. Registra discrepancias sin aprobar reglas nuevas ni alterar datos. | Daniel / OpenCode |
| 2026-12-23 | 0.5 (borrador) | Daniel aclara que el 22 había seis trabajadores menos y las proyecciones iguales son un descuido; Alberto cambia manualmente meta y proyecciones, sin regla automática. D05 queda parcialmente resuelta. | Daniel / OpenCode |
| 2026-12-23 | 0.5 (borrador) | Daniel confirma diez horas de extracción, componentes `2W`/`4W`/`OLVA`, `Base` del día, corrección solo de horas necesarias e historial de parámetros. D04 y D05 quedan resueltas para planificación; D03 sigue abierta solo por completitud de crudos horarios. | Daniel / OpenCode |
| 2026-12-23 | 0.5 (borrador) | Daniel confirma que cada corte horario requiere los cinco crudos, incluido `PACKING NUEVO` para futuras extensiones. D03 queda resuelta; el incremento actual sigue centrado en Local. Recepción existente y HUB futuro se contrastarán con `Seguimiento` en etapas propias. | Daniel / OpenCode |
| 2026-12-23 | 0.5 | Daniel aprueba explícitamente el borrador de Local y recuerda que Codex implementa una tarea por sesión. T08 queda como siguiente tarea; la aprobación documental no habilita escrituras en el piloto. | Daniel / OpenCode |
| 2026-12-24 | 0.6 (borrador) | Propone primer resumen HUB diario: carga propia del XLSX con fecha explícita, líneas actuales y diferencia contra el día anterior confirmado, incluidos negativos. Compara `HUB-21/22` con `ZLP_75` y el ETL anterior; pendientes, porcentajes y acceso lector no se presumen. Sin aprobación ni autorización para escribir en el piloto. | Daniel / OpenCode |
| 2026-12-28 | 0.6 (aprobada) | Daniel aprueba expresamente el resumen mínimo de HUB: líneas y diferencia negativa permitida respecto del día calendario anterior confirmado; solo personal autorizado inicialmente. T14 puede implementarse en rama propia. Sin autorización para cargar archivos ni aplicar migraciones al piloto. | Daniel |
| 2026-12-29 | 0.7 (borrador) | Reorienta TABLERO al reemplazo por etapas de Power BI. Prioriza pendientes y fuera de fecha de Despacho Local e incorpora Apache ECharts por decisión de Daniel. Conserva el alcance previo mientras se revisa el borrador. | Daniel / OpenCode |
| 2026-12-29 | 0.7 (aprobada) | Daniel aprueba explícitamente la reorientación y el enfoque de visualización. D09–D10 siguen abiertas; la primera tarea de Antigravity requiere los controles de Local correspondientes. | Daniel / OpenCode |
| 2026-12-29 | 0.7 (recorte aprobado) | Daniel aprueba adelantar la consulta de líneas pendientes de packing por corte con la lógica existente. T15 no implementa vencimiento, gráfico intradía ni paridad con el PBIX. | Daniel / OpenCode |
| 2026-12-29 | 0.8 (borrador) | Propone ECharts para picking y packing acumulados y variación entre cortes; mantiene cinco Excel, horas fijas y la ingesta vigente. Fuera de fecha queda para después. T16 no está habilitada hasta la aprobación. | Daniel / OpenCode |
| 2026-12-29 | 0.8 (aprobada) | Daniel aprueba explícitamente el alcance de T16 y C15. Antigravity implementará tras integrar los documentos en `main` limpio. D10 sigue pendiente para la validación operativa. | Daniel / OpenCode |
| 2027-01-01 | 0.9 (borrador) | Propone pantallas de área, modal de carga, histórico de cortes y metas según la maqueta, reutilizando cálculos y modelos existentes. Añade R19–R23, C16–C20 y D11–D13; mantiene aprobadas las reglas anteriores y bloquea HUB/PBIX hasta sus decisiones. | OpenCode |
