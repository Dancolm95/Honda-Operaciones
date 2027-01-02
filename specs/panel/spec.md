# Especificación — PANEL

**ID:** PANEL
**Versión:** 0.4 (rediseño de inicio y navegación según maqueta — borrador)
**Estado:** **borrador; requiere aprobación explícita.** La v0.3 sigue siendo
la última versión aprobada (Daniel, 28-dic-2026) y se conserva como historial.
La v0.1 fue aprobada por Daniel el
10 de diciembre de 2026 para
el bloque funcional visible. La v0.2 fue aprobada explícitamente por Daniel el
17 de diciembre de 2026, incluidas las propuestas D05–D07: inicio «Estado de
fuentes» en `/`, textos legibles junto a los estados y fechas de los cortes
cargados. La v0.3 fue aprobada explícitamente para V03–V04: áreas Local,
Recepción y HUB con sus reglas de corte y acceso.
**Última actualización:** 2027-01-01

> **Alcance de la v0.4 (borrador).** Propone el shell, la navegación principal
> y el inicio conforme a la [maqueta](../../docs/maqueta/Maqueta-Honda-Desempeno-General.html),
> sin implementar código. La maqueta aporta estructura e interacción; sus
> cifras, operarios, fechas y el selector `Vista de maqueta` son ejemplos y no
> reglas. Las reglas aprobadas R01–R16 y C01–C12 se conservan como historial;
> al aprobarse la v0.4, R17–R20 y C13–C15 rigen la presentación nueva sin
> alterar cálculos, permisos ni datos de TABLERO/PRODUCTIVIDAD. Ver el
> [inventario](../inventario_rediseno_maqueta.md) y el
> [ADR 0003](../../docs/adr/0003-rediseno-maqueta.md).

## 1. Objetivo

La v0.2 aprobada convirtió el inicio posterior al ingreso en una vista
de **estado de fuentes**. La v0.3 da prioridad al último
resumen verificable de **Local, Recepción y HUB** por separado, y
mantener la trazabilidad y los demás enlaces en un segundo nivel.
El panel no reemplaza las pantallas de cada módulo ni define
fórmulas propias: consulta resultados de TABLERO aprobados.

La pantalla se mostrará en vivo al dueño en el laptop de Daniel. Debe entenderse
sin conocimientos de software y sin presentar como terminado lo que la matriz de
alineación marca como parcial o no cubierto.

## 2. Alcance y exclusiones

**Incluye:**

- Un resumen de datos cargados con cifras ya existentes en los modelos: cortes
  cargados del libro, hojas vigentes, último cierre de Productividad y archivos
  de movimientos.
- Una tabla de fuentes del libro de seguimiento, agrupada por módulo, con las
  10 hojas del último corte: `Base`, `ZLP_70`, `LT22`, `ZLP_99`, `LRF1`,
  `ZLP_75`, `ZLP_55`, `Local`, `Hub` y `Recepcion`.
- Estado real de cada hoja: en uso por Productividad, control de Movimientos,
  `por_confirmar` o «Sin cargar».
- Explicación en lenguaje llano de cada estado, sin cambiar el estado
  almacenado.
- Enlaces a la consulta del libro con el corte y la hoja seleccionados, a
  `/cierres/`, a `/movimientos/` y, con permiso, a las cargas existentes.
- Los siete módulos de V01 conservan su nombre y su enlace: Productividad,
  Libro de seguimiento, Movimientos, Pendientes, Packing, Exportación y Áreas,
  reorganizados en resumen, tabla de fuentes y bloques de módulo.
- Filtrado por permisos, estados vacíos, aviso por error de consulta y diseño
  reutilizado de `base.html` y `productividad.css`.

**Excluye:**

- Calcular indicadores, clasificar movimientos o conciliar totales.
- Mostrar totales de producción, metas, SLA, variaciones o avance horario.
- Crear datos de ejemplo, cifras estimadas o placeholders con números.
- Publicar `ZLP_75`, `ZLP_55`, `Local`, `Hub` o `Recepcion` como indicadores.
- Cambiar el estado `por_confirmar`, la carga, el archivo o las huellas.
- Sustituir las pantallas de cada módulo.
- Administrar usuarios, permisos o reglas.
- Avanzar las filas 2, 3, 4 o 5 de la matriz de alineación.

### 2.1 Inicio por áreas — v0.3 aprobada

La v0.2 anterior describe el estado histórico de la pantalla existente.
Daniel pidió que **Local, Recepción y HUB** ocupen primero el inicio, con
el dato comprobable del último corte cargado **por área**. Este cambio
supone sustituir la prioridad visual de R02 y la exclusión de indicadores
de R06/R12 **solo para las tres tarjetas nuevas**; los enlaces a
Libro, Productividad, Movimientos y fuentes no se pierden, pero pasan a
información secundaria. Su ubicación final y los lineamientos visuales
de MP quedan por confirmar con Alberto (D09).

- Local: fecha y, solo si existe conjunto completo, hora de extracción
  confirmada; meta, proyección y real de la última hora con datos,
  **sin interpolar**. Si solo hay cierre diario heredado, mostrar su
  fecha y real diario separadamente, con «sin carga horaria».
- Recepción: fecha del último corte diario **completo** y las seis
  cifras ya definidas en TABLERO §6.2; una carga posterior incompleta se
  señala, sin usar sus parciales ni hacerla pasar por el corte completo.
  Su botón «Actualizar Recepción» abre el formulario existente de carga
  **diaria sin hora**, en un modo de actualización completa que exige
  fecha explícita y los cinco crudos `3001`,
  `3005`, `PACKING NUEVO`, `PENDIENTES` y `RESUMEN EXPORTACION`.
  `Base` sigue siendo maestra aparte opcional. El formulario diario
  actual permite cargas parciales; ese comportamiento histórico se
  conserva para completar cortes por partes, pero el modo abierto
  desde el nuevo botón no acepta ni guarda una entrega incompleta.
  Sin los cinco no se publica un resumen nuevo. No convertir la carga
  diaria en horario.
- HUB: fecha, líneas actuales y «corte hoy» **solo** si hay fuente
  aceptada y reglas de TABLERO v0.6 aprobadas e implementadas; un
  negativo es legítimo. Sin corte anterior confirmado muestra
  «sin corte anterior». Su botón abre el formulario propio de HUB con
  fecha y un `HUB-*.XLSX`; antes de implementar ese formulario el panel
  no ofrece un botón que prometa una carga inexistente.
- Cada tarjeta separa fecha de corte de fecha de importación y no
  atribuye una hora de extracción si no está archivada. Sin fuente
  o sin autorización muestra un estado explícito, nunca un cero
  supuesto ni cifras de un XLSX no cargado. El inicio sigue siendo
  de solo lectura: los botones **enlazan** a formularios protegidos,
  no ejecutan escrituras por GET.

### 2.2 Rediseño de inicio y navegación — v0.4 propuesta

La [maqueta](../../docs/maqueta/Maqueta-Honda-Desempeno-General.html) se toma
como referencia de estructura, no de datos. El alcance propuesto es:

- **Shell y navegación:** cabecera con marca, identidad real, avatar, cierre
  de sesión y menú principal. Quien edita ve `Turno`, `Histórico` y
  `Configuración`; quien solo consulta ve `Histórico`. La marca o inicio vuelve
  a la pantalla inicial. No se incluye el selector `Vista de maqueta` ni se
  cambia el permiso efectivo desde el navegador. La correspondencia exacta de
  roles y permisos está en D11.
- **Inicio:** dos bloques en este orden. Primero `Resumen mensual de despacho`
  con `Local Lead`, `HUB Lead`, `Producción Local`, selector de mes y detalle
  gráfico cuando exista una fuente y una regla aprobadas; mientras no existan,
  se muestra un estado explícito de pendiente de definición y nunca las cifras,
  metas o ejemplos de la maqueta. Después `Último corte operativo` con tarjetas
  reales de Local y Recepción, sus estados y fechas, y el drill hacia el detalle
  diario; HUB conserva los estados y límites de R13–R16 y D06.
- **Acciones:** `Cargar SAP` abre el formulario protegido de carga de TABLERO
  (el modal se especifica en TABLERO T19). `Gestionar turno` solo se muestra
  cuando exista la pantalla y la regla aprobada de Turno; no se ofrece un botón
  que prometa una pantalla inexistente. Los accesos de solo lectura no ven
  acciones de edición.
- **Continuidad de funciones:** los bloques actuales de fuentes, tabla de hojas,
  resumen de datos cargados y accesos a Libro, Productividad y Movimientos se
  trasladan a un acceso secundario «Fuentes y accesos» (o a la pantalla que
  apruebe D11) antes de retirar la vista anterior. Ninguna ruta ni permiso
  existente desaparece por el rediseño.
- **Fuera de esta v0.4:** las fórmulas mensuales de PBIX, HUB diario, Turno,
  Histórico y Configuración, que se detallan en TABLERO y PRODUCTIVIDAD o
  quedan bloqueadas por sus decisiones. Las pruebas usan base temporal; no se
  autorizan escrituras en el piloto.

## 3. Actores y permisos

| Actor | Puede | No puede |
| --- | --- | --- |
| Usuario autenticado con al menos un permiso | Ver el panel y los bloques de sus módulos | Ver módulos sin permiso |
| Administrador local | Ver todas las tarjetas, fuentes y enlaces | Calcular indicadores |
| Usuario sin sesión | — | Acceder al panel |

Las tarjetas se filtran por `importar_cierre`, `activar_reporte`, `ver_ingesta`
y `ver_movimientos`, como en V01. La tabla de fuentes requiere `ver_ingesta` y
sus enlaces respetan el permiso de la consulta del libro. Si no hay ningún
permiso, se muestra «Acceso restringido».

## 4. Fuentes y trazabilidad

| Fuente | Qué aporta | Ubicación |
| --- | --- | --- |
| `CierreProductividad`, `ReporteProductividad` | Último corte, reportes activos y versiones | `models.py` |
| `CargaOrigen` | Cortes cargados y su fecha | INGESTA |
| `HojaVigente` | Hojas vigentes del último corte y sus nombres | INGESTA |
| `ArchivoMovimientos` | Archivos archivados y fecha de la última importación | `models.py` |
| `specs/ingesta/spec.md` R11 | Estado habilitado o `por_confirmar` de cada hoja | INGESTA |
| `specs/movimientos/spec.md` R10 | `LT22` como control de conteos, sin clasificar | MOVIMIENTOS |
| `specs/panel/spec.md` | Pantalla de destino y estados del panel | PANEL |

No se agregan modelos ni migraciones. El panel solo consulta y enlaza. La traza
corrige la referencia genérica de la v0.1: `panel.py` lee `CargaOrigen` y
`HojaVigente`, no `ArchivoOrigen` ni `HojaOrigen`.

## 5. Reglas y estados

| ID | Regla | Fuente |
| --- | --- | --- |
| R01 | El panel es el inicio posterior al ingreso y muestra solo datos reales. No usa cifras de ejemplo ni placeholders con números. | Decisión del 10-dic-2026 |
| R02 | El inicio se organiza en tres bloques: resumen de datos cargados, estado de las fuentes del libro agrupadas por módulo y bloques de Libro de seguimiento, Productividad y Movimientos. Conserva los nombres y enlaces de los siete módulos de V01. | Decisión del 10-dic-2026; ajuste del 17-dic-2026 |
| R03 | Los contadores salen de los modelos existentes. Si no hay datos, el bloque muestra «Sin cargar», no un cero inventado. | R01 |
| R04 | Los bloques y la tabla de fuentes se filtran por permiso. Sin permiso, no se muestra; sin sesión, se pide ingreso. | Acceso actual |
| R05 | Pendientes, Packing, Exportación y Áreas muestran `por_confirmar` en sus hojas y no publican totales. | INGESTA R11 |
| R06 | El panel no calcula indicadores, no clasifica y no reemplaza las pantallas de los módulos. | PRODUCTIVIDAD; MOVIMIENTOS |
| R07 | Los enlaces usan las rutas existentes o la consulta del libro con el corte y la hoja seleccionados. | INGESTA; MOVIMIENTOS |
| R08 | El panel reutiliza la identidad de `base.html` y `productividad.css`; mantiene el foco visible y el diseño actual. | P14 |
| R09 | La tabla de fuentes muestra las 10 hojas del último corte agrupadas por módulo: `Base` y `ZLP_70` como «En uso» por Productividad; `LT22` como «Control» de Movimientos; `LRF1`, `ZLP_99`, `ZLP_75`, `ZLP_55`, `Local`, `Hub` y `Recepcion` como `por_confirmar`. No afirma un procesamiento distinto al documentado en INGESTA R11 y MOVIMIENTOS R10. | [`../matriz_alineacion.md`](../matriz_alineacion.md), filas 1 y 6; specs vigentes |
| R10 | El resumen muestra los cortes cargados con sus fechas, tomadas de `CargaOrigen.corte`, sin deducirlas del nombre del archivo. Si no hay cortes, muestra «Sin cargar». | INGESTA R02; decisión del 17-dic-2026 |
| R11 | Junto al estado técnico se muestra una explicación breve: `por_confirmar` = «cargada, sin regla aprobada todavía»; «En uso» = «la usa Productividad»; «Control» = «control de conteos de Movimientos, sin clasificar»; «Sin cargar» = hoja ausente en el último corte. La etiqueta no modifica el estado almacenado. | Aclaración para el dueño; decisión del 17-dic-2026 |
| R12 | El panel no muestra totales de producción, indicadores, metas, SLA ni variaciones; solo conteos de datos archivados ya existentes (cortes, hojas, archivos y reportes activos) y fechas. | R06; matriz de alineación |
| R13 (v0.3) | Las tres áreas encabezan `/` con datos y fechas independientes por área; R02, R06 y R12 conservan su alcance histórico v0.2 pero **no** restringen estas tarjetas. No calcular ni publicar cifras HUB antes de implementar TABLERO v0.6. | Pedido de Daniel del 24-dic y aprobación del 28-dic-2026 |
| R14 (v0.3) | Local distingue última hora completa con extracción conocida de cierre diario sin hora; Recepción usa el último corte diario completo y señala uno posterior incompleto; HUB muestra solo la versión diaria aceptada. Fechas de extracción/corte e importación no se confunden ni se mezclan entre áreas. | Decisiones de Daniel sobre resumen diario y última carga; TABLERO R01, R05, R09, R13 |
| R15 (v0.3) | «Actualizar Recepción» solicita los cinco archivos de TABLERO en su formulario diario; «Actualizar HUB» solicita un XLSX y fecha en el formulario HUB **solo al existir ese flujo implementado**. Ambos enlaces se ofrecen solo a personal activo. El panel no cambia permisos, no escribe por GET ni acepta archivos directamente. | Confirmaciones de Daniel; TABLERO §3, R01 y v0.6 |
| R16 (v0.3) | Quien solo tiene `ver_tablero` conserva consulta de Local y Recepción; no se le muestran cifras HUB ni se le habilita su carga. El personal activo puede ver las tres áreas y cargar donde exista formulario. La ampliación a Ricardo y Anderson requiere otra decisión. | TABLERO D02 y D06; aprobación del 28-dic-2026 |
| R17 (v0.4, borrador) | El shell y la navegación siguen la estructura de la maqueta: marca e inicio, identidad real, avatar y cierre de sesión; menú `Turno`, `Histórico` y `Configuración` para edición y solo `Histórico` para consulta. No se reproduce el selector `Vista de maqueta` ni se confían permisos al cliente. La equivalencia de roles y permisos requiere D11. | Maqueta, cabecera y menú; decisión de Daniel del 2027-01-01 |
| R18 (v0.4, borrador) | El inicio presenta `Resumen mensual de despacho` y `Último corte operativo`. El bloque operativo usa solo cortes completos y estados reales de Local y Recepción, con sus fechas y enlaces/drill a detalle; conserva las reglas v0.3 de no interpolar, no publicar parciales y separar fechas. El bloque mensual solo publica cifras cuando exista fuente y regla aprobadas en TABLERO; hasta entonces muestra un estado pendiente explícito y no datos de ejemplo. | Maqueta, `overview`; PANEL v0.3 R13–R16; D12 |
| R19 (v0.4, borrador) | `Cargar SAP` abre el formulario protegido de TABLERO. `Gestionar turno` solo aparece cuando el flujo de Turno existe y está aprobado. Los botones son enlaces o formularios POST con permiso; GET no escribe y los lectores no ven acciones de edición. | Maqueta, `overview`; PANEL R15; AGENTS |
| R20 (v0.4, borrador) | Antes de retirar la vista anterior, los bloques de fuentes, tabla de hojas, resumen de datos y accesos a Libro, Productividad y Movimientos se conservan en el acceso secundario «Fuentes y accesos» o en el destino que apruebe D11. Cada función actual mantiene ruta, permiso y prueba de acceso; no se elimina ningún enlace sin reemplazo verificado. | [Inventario](../inventario_rediseno_maqueta.md) §5; AGENTS |

## 6. Datos y validaciones

- **Resumen del libro:** último corte, cantidad de cortes cargados y sus fechas,
  y cantidad de hojas vigentes del último corte. Si no hay cortes, «Sin cargar».
- **Resumen de Productividad:** último cierre y cantidad de reportes activos. Si
  no hay cierre, «Sin cargar».
- **Resumen de Movimientos:** cantidad de archivos archivados y fecha de la
  última importación. Si no hay archivos, «Sin cargar».
- **Tabla de fuentes:** 10 filas agrupadas por módulo en el orden Productividad
  (`Base`, `ZLP_70`), Movimientos (`LT22`), Pendientes (`LRF1`), Packing
  (`ZLP_99`), Exportación (`ZLP_75`, `ZLP_55`) y Áreas (`Local`, `Hub`,
  `Recepcion`). Cada fila muestra módulo, hoja, estado legible, explicación y
  enlace a `/ingesta/?corte=...&hoja=...` cuando la hoja está vigente en el
  último corte.
- **Hoja ausente en el último corte:** se muestra «Sin cargar» sin presentarla
  como disponible ni enlazarla como si tuviera datos.
- **Vacío:** si un módulo no tiene datos, muestra «Sin cargar» y un enlace a la
  carga solo si el usuario tiene permiso.
- **Error:** si una consulta falla, el bloque muestra un aviso; no inventa datos
  ni oculta el resto del panel.
- **Sin escrituras:** el panel solo ejecuta `SELECT`; no escribe en la base.

**v0.3:** no se promueve la hoja `Hub` archivada de INGESTA
a fuente numérica. Cada resumen procede del almacén de su área: Local
de los conjuntos horarios o cierre heredado; Recepción del corte
diario completo ya calculado por TABLERO; HUB del archivo HUB activo
solo tras T14. La ausencia de planes, Base o corte anterior se muestra
como tal; si un área falla, las otras conservan su estado.

## 7. Enfoque técnico

El panel extiende la vista de inicio actual (`urls.inicio` y `acceso.html`). No
crea una ruta nueva ni una aplicación nueva.

### 7.1 Módulos y responsabilidades

| Módulo | Responsabilidad | No hace |
| --- | --- | --- |
| `src/honda_operacion/panel.py` | Reunir resumen, cortes cargados, permisos, estado de las diez fuentes y enlaces. | Calcular indicadores ni clasificar. |
| `templates/acceso.html` | Renderizar el resumen, la tabla de fuentes y los bloques de módulo. | Mostrar totales no aprobados. |
| `static/productividad.css` | Estilos del resumen y de la tabla de fuentes; reutiliza `.etiqueta`, `.activa`, `.inactiva`, `.categoria` y `.excluida`. | Duplicar la identidad visual. |
| `test_panel.py` | Verificar permisos, estado de fuentes, enlaces, estados vacíos, errores y ausencia de escrituras. | — |

### 7.2 Modelo de datos y migraciones

No agrega modelos ni migraciones. Lee `CierreProductividad`,
`ReporteProductividad`, `CargaOrigen`, `HojaVigente` y `ArchivoMovimientos`.

### 7.3 Entradas, salidas y errores

| Entrada | Validación | Salida | Error |
| --- | --- | --- | --- |
| Sesión y permisos | Al menos un permiso | Bloques filtrados | `Acceso restringido` sin permisos |
| Datos de módulos | Consulta de conteos, cortes y último registro | Resumen con estado y enlace | «Sin cargar» o aviso, sin inventar |
| Hoja vigente | Nombre presente en `HojaVigente` del último corte | Fila con estado, explicación y enlace | «Sin cargar» si falta |
| Enlace a hoja | Consulta del libro y `ver_ingesta` | Hoja seleccionada | `403` sin permiso |
| Enlace a cierres | Permisos de Productividad | Consulta de cierres | `403` sin permiso |
| Enlace a movimientos | `ver_movimientos` | Consulta de movimientos | `403` sin permiso |

### 7.4 Reutilización del ETL anterior

No hay antecedente de un panel en el ETL anterior. Se reutiliza la vista de
acceso actual y la identidad visual de P14. No se copian credenciales ni datos.

### 7.5 Seguridad y permisos

- El panel exige sesión y filtra cada bloque por permiso.
- Los contadores no exponen filas completas ni datos personales.
- Los enlaces respetan los permisos de cada módulo.
- La tabla de fuentes no muestra valores de celdas ni indicadores; solo nombres
  de hoja, módulo, estado y enlace.
- No se muestran indicadores sin regla aprobada.

### 7.6 Estrategia de pruebas

| Nivel | Comando | Cobertura |
| --- | --- | --- |
| Panel | `.venv/bin/python src/manage.py test honda_operacion.test_panel` | Resumen, tabla de fuentes, permisos, enlaces, estados vacíos y errores. |
| Regresión | `.venv/bin/python src/manage.py test honda_operacion` | La suite completa sigue pasando. |
| Piloto | Lectura en modo solo lectura o copia temporal | Valores reales del piloto sin escribir en el original. |

La demostración en vivo se prepara sobre una copia del piloto o mediante
lectura controlada, para no dejar sesiones nuevas en el piloto original. Las
pruebas automáticas usan SQLite temporal.

### 7.7 Riesgos y decisiones abiertas

| Riesgo o decisión | Impacto | Estado |
| --- | --- | --- |
| D05: reemplazar las siete tarjetas actuales por la nueva organización en `/` | Cambia la plantilla y las pruebas de V01 | Confirmada el 17-dic-2026 |
| D06: textos legibles junto a `por_confirmar` | Claridad para el dueño | Confirmada el 17-dic-2026 |
| D07: mostrar todas las fechas de cortes cargados | Puede crecer si hay muchos cortes | Confirmada el 17-dic-2026 |
| Texto técnico confundido con indicador | El dueño puede leer cifras como resultado | R12; leyenda explícita |
| Hoja ausente o consulta fallida | El panel parece incompleto | «Sin cargar» o aviso |

### 7.8 Trazabilidad

| Criterio | Componente | Prueba o evidencia |
| --- | --- | --- |
| C01, C02, C06 | `panel.py`, `acceso.html` | `test_panel`; resumen, bloques y enlaces |
| C03 | `panel.py` | `test_panel`; permisos |
| C04, C07 | `panel.py`, `acceso.html` | `test_panel`; tabla de fuentes y estados |
| C05 | Plantilla, `productividad.css` | `test_panel`; sin indicadores y reutilización visual |
| C08, C09 | `test_panel`, evidencias | `test_panel`; ausencias, errores, solo lectura |
| C10, C11 (v0.3) | `panel.py`, `acceso.html` | `test_panel`; último corte completo por área, botón diario, permiso y ninguna escritura |
| C12 (v0.3) | `panel.py`, `acceso.html`; TABLERO T14 | `test_panel`; HUB diario, negativo, faltantes y acceso acotado |

### 7.9 Enfoque aprobado v0.3

`panel.contexto_panel` y `templates/acceso.html` presentan primero las
áreas autorizadas y dejan debajo la información de fuentes de v0.2.
Para Local y Recepción consultan las funciones actuales de
`tablero.py`, sin trasladar fórmulas a PANEL ni crear modelos nuevos.
Una primera tarea puede entregar Local/Recepción antes de T14. La
tarjeta HUB depende del servicio diario y carga separados de TABLERO
v0.6; PANEL solo consulta, muestra estados y enlaza al formulario ya
implementado. En ambos pasos contrastar permisos, corte completo,
ausencias, independencia de fechas y que GET no escriba. La carga
diaria de Recepción ya dispone del botón `diario=1` en
`carga_tablero.html`, pero su `FormularioTablero.clean` **no** exige
los cinco adjuntos: V03 debe añadir un modo de actualización completa
con validación del servidor (no solo instrucciones visuales), manteniendo
el modo diario parcial heredado. Buscar la última fecha **diaria** con
`obtener_corte(fecha)["estado"] == "carga completa"` entre fechas
diarias archivadas, sin tomar un conjunto horario como corte diario ni
extrapolar datos de días posteriores. Para Local, buscar
independientemente el conjunto horario completo más reciente y, si
no existe, el cierre diario heredado pertinente; no reutilizar
`contexto_ultimo_corte`, que consulta la última fecha global y podría
ocultar un último corte válido de un área. No publicar parciales.
Las pruebas de vistas y suite usan base temporal; no
autorizar escritura en piloto ni ingreso real solo por aprobar v0.3.

El ETL anterior no contiene un panel de inicio (`§7.4`); el cálculo
HUB se contrasta en TABLERO §7.5 con
`src/etl/jobs/despacho_3005.py`, `limpiar_transformar_datos`.
PANEL no replica esa función ni suma celdas del libro.

### 7.10 Enfoque propuesto v0.4 (borrador)

Reutilizar `mp360.html`, `base.html` y `productividad.css` como base del shell;
la marca, el menú y el avatar se alimentan de la sesión y de los permisos
efectivos. El inicio reutiliza `panel.py:resumen_local`, `resumen_diario`,
`resumen_productividad`, `resumen_libro`, `resumen_movimientos` y
`fuentes_libro`, y los servicios de lectura de `tablero.py`; PANEL no traslada
cálculos ni crea modelos. El bloque mensual no consulta archivos PBIX mientras
no exista un modelo/fuente aprobados. Las pruebas de vistas usan base temporal
y datos controlados; el navegador se contrasta con las secciones citadas de la
maqueta, sin copiar sus nombres, cifras ni el selector de rol. La
[maqueta](../../docs/maqueta/Maqueta-Honda-Desempeno-General.html) y el
[inventario](../inventario_rediseno_maqueta.md) fijan el alcance de cada
tarea.

## 8. Criterios de aceptación

| ID | Criterio verificable | Fuente | Tareas |
| --- | --- | --- | --- |
| C01 | Tras el ingreso se ven los siete módulos de V01 (Productividad, Libro de seguimiento, Movimientos, Pendientes, Packing, Exportación y Áreas), reorganizados en resumen, tabla de fuentes y bloques de módulo. | R02 | V02 |
| C02 | Cada bloque muestra un estado real o «Sin cargar» y enlaza a su pantalla u hoja. | R03, R07 | V02 |
| C03 | Sin sesión se pide ingreso; sin permiso, el bloque no se muestra. | R04 | V02 |
| C04 | Pendientes, Packing, Exportación y Áreas muestran `por_confirmar`, sin totales oficiales. | R05, R11 | V02 |
| C05 | El panel no calcula indicadores ni clasifica; reutiliza la identidad visual. | R06, R08, R12 | V02 |
| C06 | El resumen muestra las fechas de los cortes cargados (en el piloto: 02/12/2026 y 03/12/2026), el último corte (03/12/2026), 10 hojas vigentes, el último cierre y los archivos de movimientos. | R03, R10 | V02 |
| C07 | La tabla de fuentes muestra las 10 hojas agrupadas por módulo: `Base` y `ZLP_70` en uso por Productividad; `LT22` como control de Movimientos; `LRF1`, `ZLP_99`, `ZLP_75`, `ZLP_55`, `Local`, `Hub` y `Recepcion` como `por_confirmar`; cada hoja vigente enlaza a `/ingesta/` con corte y hoja. | R05, R07, R09 | V02 |
| C08 | Los estados llevan explicación legible; una hoja ausente muestra «Sin cargar»; un error de consulta muestra aviso sin ocultar el resto. | R03, R11 | V02 |
| C09 | No se crean modelos ni migraciones; el panel solo ejecuta `SELECT`; los enlaces de fuentes responden 200 con permiso y 403 sin permiso; la suite completa pasa. | — | V02 |
| C10 (v0.3) | Local y Recepción aparecen primero con la fecha de **sus** fuentes aceptadas; Local muestra meta/proyección/real solo para una hora completa confirmada y, sin ella, el cierre diario como diario y «sin carga horaria». Recepción usa únicamente un corte diario completo con sus seis cifras de TABLERO; si hay corte incompleto posterior lo advierte sin publicar parciales. | R13–R14; TABLERO R01, R05, R09, C03, C07–C08 | V03 |
| C11 (v0.3) | Solo personal activo ve «Actualizar Recepción», que abre el modo diario de carga completa y **rechaza sin escritura** un envío con cualquiera de los cinco crudos de R01 faltante. El modo parcial anterior sigue funcionando por separado. Los lectores no ven botones de carga. Se conservan enlaces secundarios del panel v0.2 y no hay escrituras por GET ni modelos nuevos. | R04, R13, R15 | V03 |
| C12 (v0.3) | Tras T14, el personal ve HUB con fecha, 8368 para el 21-12 y 8366 y −2 para el 22-12 si ambos cortes se aceptaron; sin día anterior muestra «sin corte anterior». «Actualizar HUB» abre la carga protegida con fecha y XLSX. Quien solo consulta Local/Recepción no recibe cifras HUB por la restricción D06. Un error de un área no oculta las demás. | R13–R16; TABLERO C09–C10 | V04 |
| C13 (v0.4, borrador) | El shell muestra marca, identidad real, avatar, cierre de sesión y la navegación que corresponde al rol aprobado; la marca vuelve al inicio. No existe el selector `Vista de maqueta`. Las rutas conservadas responden 200/403 según permiso y GET no escribe. | R17, R19; D11 | V05 |
| C14 (v0.4, borrador) | El inicio muestra el bloque operativo con el último corte completo real de Local y Recepción, sus fechas y estados, sin parciales ni cifras de ejemplo; las tarjetas abren detalle cuando existe y los botones de carga solo aparecen con permiso y destino real. El bloque mensual no inventa datos y muestra estado pendiente hasta aprobación. | R18–R19; PANEL C10–C12; D12 | V06, V07 |
| C15 (v0.4, borrador) | Fuentes, fechas, enlaces y accesos de v0.2/v0.3 siguen disponibles en «Fuentes y accesos» antes de retirar la vista anterior; no hay enlaces muertos ni funciones huérfanas. | R20; [inventario](../inventario_rediseno_maqueta.md) §5 | V05, V06, V08 |

## 9. Dudas abiertas

D01–D04 quedaron resueltas por los valores por defecto aplicados en V01 y se
conservan como historial:

| ID | Pregunta | Falta | Bloquea |
| --- | --- | --- | --- |
| D01 | ¿El orden de las tarjetas es el propuesto? | Aplicado en V01 | — |
| D02 | ¿«Áreas» agrupa `Local`, `Hub` y `Recepcion`? | Aplicado en V01 | — |
| D03 | ¿Permisos separados (`ver_ingesta`, `ver_movimientos`)? | Aplicado en V01 | — |
| D04 | ¿Tarjetas sin módulo enlazan a la hoja? | Aplicado en V01 | — |

Dudas de la v0.2:

| ID | Pregunta | Falta | Estado |
| --- | --- | --- | --- |
| D05 | ¿La vista «Estado de fuentes» reemplaza en `/` las siete tarjetas actuales, conservando nombres y enlaces, o se muestra como pantalla separada? Propuesta: reemplazar en `/`. | Confirmación de Daniel | **Confirmada el 17-dic-2026:** reemplaza en `/` las siete tarjetas actuales, conservando nombres y enlaces. |
| D06 | ¿Se muestran juntos el estado técnico `por_confirmar` y la explicación «cargada, sin regla aprobada todavía»? Propuesta: sí, con etiquetas y leyenda breve. | Confirmación de Daniel | **Confirmada el 17-dic-2026:** sí, estado técnico y explicación legible juntos. |
| D07 | ¿Se listan todas las fechas de cortes cargados o solo el último? Propuesta: último corte destacado y cantidad de cortes con sus fechas. | Confirmación de Daniel | **Confirmada el 17-dic-2026:** último corte destacado y cantidad de cortes con sus fechas. |
| D08 (v0.3) | ¿Reemplazar la prioridad «Estado de fuentes» por las tres áreas, sin quitar las consultas existentes? | Aprobación de spec v0.3 | **Aprobada explícitamente por Daniel el 28-dic-2026.** |
| D09 (v0.3) | ¿Dónde quedan las fuentes/otros módulos y qué lineamientos visuales MP se aplican? | Revisión con Alberto de jerarquía y recursos visuales; no usar identidad nueva inventada | **Diseño inicial aprobado con estilo actual y sin eliminar enlaces; ajustes visuales futuros pendientes de Alberto.** |
| D10 (v0.3) | ¿Cuándo ofrecer HUB a Ricardo y Anderson y qué detalle diario les corresponde? | Decisión TABLERO D06 y autorización de permisos | **Acceso inicial solo a personal autorizado, aprobado el 28-dic-2026; ampliación a lectores pendiente.** |
| D11 (v0.4) | ¿Qué permisos o condición definen editor y lector para la navegación nueva? ¿`is_staff` ve `Turno`/`Histórico`/`Configuración` y quien solo tiene `ver_tablero` ve únicamente `Histórico`, conservando o no Local/Recepción? ¿Dónde quedan «Fuentes y accesos» y las rutas técnicas? | Aprobación explícita de la spec y confirmación de permisos; no ampliar accesos por inferencia | **Bloquea V05–V07 y la ubicación de accesos.** |
| D12 (v0.4) | ¿Qué fuente, período, agregación y reglas tienen `Local Lead`, `HUB Lead`, `Producción Local`, el selector de mes y el detalle diario mensual de la maqueta? ¿Cómo se obtiene y valida `REPORTE HDP_V3.pbix` frente al PBIX real? | Contraste operativo y spec de TABLERO; no usar cifras ni metas del ejemplo (incluido el modo demo) | **Bloquea V07 y T23.** |
| D13 (v0.4) | ¿Qué ruta y contenido exacto tendrá «Fuentes y accesos» y qué enlaces muestra a cada rol: libro, movimientos, cierres, cargas técnicas y administración? | Aprobación de la spec y D11; inventario §3 y §5 | **Bloquea la ubicación definitiva del acceso secundario; no bloquea conservar las rutas actuales.** |
| D14 (v0.4) | ¿Qué evidencia mínima exige el retiro de cada plantilla, hoja de estilos o selector heredado: pruebas automáticas, contraste en navegador y revisión de enlaces? | Aprobación de la spec y AGENTS; inventario §5 | **Bloquea V08.** |
| D15 (v0.4) | ¿La carga de cierre de Productividad (`/cargar/`) y las consultas de cierres/versiones (`/cierres/`) quedan como acceso secundario o se integran después al modal `Cargar SAP`? | Decisión funcional conjunta PANEL–PRODUCTIVIDAD–TABLERO; conservar `/cargar/` mientras no se decida | **Bloquea solo su integración al modal; no su permanencia actual.** |

## 10. Historial de cambios

| Fecha | Versión | Cambio | Autor |
| --- | --- | --- | --- |
| 2026-12-10 | 0.1 | Borrador inicial: inicio con tarjetas para todos los módulos y etiquetas `por_confirmar`. | OpenCode |
| 2026-12-10 | 0.1 | Aprobación explícita de Daniel para el bloque funcional visible. | Daniel |
| 2026-12-17 | 0.2 | Borrador: inicio «Estado de fuentes» con resumen, tabla de las 10 fuentes por módulo, estados legibles y enlaces; mantiene permisos y la ausencia de indicadores. Pendiente de aprobación. | OpenCode |
| 2026-12-17 | 0.2 | Aprobación explícita de Daniel: inicio «Estado de fuentes», reemplazo en `/` de las siete tarjetas, estados legibles y fechas de los cortes cargados (D05–D07 confirmadas). | Daniel |
| 2026-12-24 | 0.3 (borrador) | Prioriza Local, Recepción y HUB por último dato aceptado de cada área; botón para carga diaria de cinco crudos de Recepción y, tras T14, carga de un XLSX HUB. Mantiene acceso existente y deja la identidad visual detallada para Alberto. Cambia R02/R06/R12 solo para tarjetas nuevas; requiere aprobación explícita. | Daniel / OpenCode |
| 2026-12-28 | 0.3 (aprobada) | Daniel aprueba expresamente ambas specs con HUB limitado a líneas y diferencia diaria calendario, visible solo para personal autorizado. V03 puede implementarse; V04 depende de V03 y T14 revisadas y mergeadas. La aprobación no autoriza escrituras en el piloto. | Daniel |
| 2027-01-01 | 0.4 (borrador) | Propone shell, navegación y inicio según la maqueta, con datos reales de Local/Recepción y bloque mensual PBIX pendiente de decisión. Conserva R01–R16 y C01–C12 como historial; añade R17–R20, C13–C15 y D11–D15. Requiere aprobación explícita. | OpenCode |
