# Especificación — PANEL

**ID:** PANEL
**Versión:** 0.2 (Estado de fuentes)
**Estado:** aprobada
**Aprobación:** la v0.1 fue aprobada por Daniel el 10 de diciembre de 2026 para
el bloque funcional visible. La v0.2 fue aprobada explícitamente por Daniel el
17 de diciembre de 2026, incluidas las propuestas D05–D07: inicio «Estado de
fuentes» en `/`, textos legibles junto a los estados y fechas de los cortes
cargados.
**Última actualización:** 2026-12-17

## 1. Objetivo

Convertir el inicio posterior al ingreso en una vista clara de **estado de
fuentes**: qué información está cargada, qué módulos ya la usan, qué está por
confirmar y dónde se consulta. El panel no reemplaza las pantallas de cada
módulo ni produce indicadores.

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

## 10. Historial de cambios

| Fecha | Versión | Cambio | Autor |
| --- | --- | --- | --- |
| 2026-12-10 | 0.1 | Borrador inicial: inicio con tarjetas para todos los módulos y etiquetas `por_confirmar`. | OpenCode |
| 2026-12-10 | 0.1 | Aprobación explícita de Daniel para el bloque funcional visible. | Daniel |
| 2026-12-17 | 0.2 | Borrador: inicio «Estado de fuentes» con resumen, tabla de las 10 fuentes por módulo, estados legibles y enlaces; mantiene permisos y la ausencia de indicadores. Pendiente de aprobación. | OpenCode |
| 2026-12-17 | 0.2 | Aprobación explícita de Daniel: inicio «Estado de fuentes», reemplazo en `/` de las siete tarjetas, estados legibles y fechas de los cortes cargados (D05–D07 confirmadas). | Daniel |
