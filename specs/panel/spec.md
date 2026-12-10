# Especificación — PANEL

**ID:** PANEL
**Versión:** 0.1
**Estado:** aprobada
**Aprobación:** aprobada por Daniel el 10 de diciembre de 2026 para el bloque
funcional visible. Define el inicio con tarjetas para todos los módulos; no
calcula indicadores ni crea datos.
**Última actualización:** 2026-12-10

## 1. Objetivo

Convertir el inicio posterior al ingreso en un panel con tarjetas para todos los
módulos, con datos reales, estado de carga, enlaces y etiquetas de
`por_confirmar`. El panel no reemplaza las pantallas de cada módulo ni produce
indicadores.

## 2. Alcance y exclusiones

**Incluye:**

- Tarjetas para PRODUCTIVIDAD, Libro de seguimiento, MOVIMIENTOS, Pendientes,
  Packing, Exportación y Áreas.
- Estado real de cada módulo: último corte, archivos, hojas o «sin cargar».
- Enlaces a la pantalla existente o a la hoja correspondiente del libro.
- Etiqueta `por_confirmar` en las hojas o módulos sin regla aprobada.
- Filtrado por permisos y estado vacío cuando no hay datos.
- Reutilización de la identidad visual y del encabezado y pie actuales.

**Excluye:**

- Calcular indicadores, clasificar movimientos o conciliar totales.
- Crear datos de ejemplo o mostrar cifras estimadas.
- Sustituir las pantallas de cada módulo.
- Administrar usuarios, permisos o reglas.
- Publicar `ZLP_75`, `ZLP_55`, `Local`, `Hub` o `Recepcion` como indicadores.

## 3. Actores y permisos

| Actor | Puede | No puede |
| --- | --- | --- |
| Usuario autenticado con al menos un permiso | Ver el panel y las tarjetas de sus módulos | Ver módulos sin permiso |
| Administrador local | Ver todas las tarjetas y enlaces | Calcular indicadores |
| Usuario sin sesión | — | Acceder al panel |

Las tarjetas se filtran por `importar_cierre`, `activar_reporte`, `ver_ingesta`
y `ver_movimientos`. Si no hay ningún permiso, se muestra «Acceso restringido».

## 4. Fuentes y trazabilidad

| Fuente | Qué aporta | Ubicación |
| --- | --- | --- |
| `CierreProductividad`, `ReporteProductividad` | Último corte, reportes activos y versiones | `models.py` |
| `ArchivoOrigen`, `HojaOrigen` | Último libro, hojas y estados | INGESTA |
| `ArchivoMovimientos` | Archivos archivados y fecha de importación | `models.py` |
| Hojas `LRF1`, `ZLP_99`, `ZLP_75`, `ZLP_55`, `Local`, `Hub`, `Recepcion` | Enlaces y estados | INGESTA |
| `specs/ingesta/spec.md`, `specs/movimientos/spec.md` | Pantallas de destino | `specs/` |

No se agregan modelos ni migraciones. El panel solo consulta y enlaza.

## 5. Reglas y estados

| ID | Regla | Fuente |
| --- | --- | --- |
| R01 | El panel es el inicio posterior al ingreso y muestra solo datos reales. No usa cifras de ejemplo ni placeholders con números. | Decisión del 10-dic-2026 |
| R02 | Tarjetas: Productividad, Libro de seguimiento, Movimientos, Pendientes, Packing, Exportación y Áreas. | Decisión del 10-dic-2026 |
| R03 | Los contadores salen de los modelos existentes. Si no hay datos, la tarjeta muestra «Sin cargar», no un cero inventado. | R01 |
| R04 | Las tarjetas se filtran por permiso. Sin permiso, no se muestra la tarjeta; sin sesión, se pide ingreso. | Acceso actual |
| R05 | Pendientes, Packing, Exportación y Áreas enlazan a su hoja del libro y muestran `por_confirmar`; no publican totales. | INGESTA R11 |
| R06 | El panel no calcula indicadores, no clasifica y no reemplaza las pantallas de los módulos. | PRODUCTIVIDAD; MOVIMIENTOS |
| R07 | Los enlaces usan las rutas existentes o la consulta del libro con la hoja seleccionada. | INGESTA; MOVIMIENTOS |
| R08 | El panel reutiliza la identidad de `base.html` y `productividad.css`; mantiene el foco visible y el diseño actual. | P14 |

## 6. Datos y validaciones

- **Productividad:** último cierre, cantidad de reportes activos y enlace a
  `/cierres/`. Si no hay cierre, «Sin cargar».
- **Libro:** último corte, cantidad de hojas y enlace a la consulta del libro.
- **Movimientos:** cantidad de archivos archivados, última importación y enlace
  a la consulta de movimientos.
- **Pendientes y Packing:** enlace a `LRF1` y `ZLP_99` con `por_confirmar`.
- **Exportación:** enlace a `ZLP_75` y `ZLP_55` con `por_confirmar`.
- **Áreas:** enlace a `Local`, `Hub` y `Recepcion` con `por_confirmar`.
- **Vacío:** si un módulo no tiene datos, la tarjeta muestra «Sin cargar» y un
  enlace a la carga solo si el usuario tiene permiso.
- **Error:** si una consulta falla, la tarjeta muestra un aviso; no inventa
  datos ni oculta el resto del panel.

## 7. Enfoque técnico

El panel extiende la vista de inicio actual (`urls.inicio` y `acceso.html`). No
crea una ruta nueva ni una aplicación nueva.

### 7.1 Módulos y responsabilidades

| Módulo | Responsabilidad | No hace |
| --- | --- | --- |
| `src/honda_operacion/panel.py` | Reunir contadores, permisos y enlaces de cada tarjeta. | Calcular indicadores ni clasificar. |
| `templates/panel.html` o `acceso.html` | Renderizar las tarjetas, estados y enlaces. | Mostrar totales no aprobados. |
| `static/panel.css` o `productividad.css` | Estilos de tarjetas y estados. | Duplicar la identidad visual. |
| `test_panel.py` | Verificar permisos, datos, enlaces y estados vacíos. | — |

### 7.2 Modelo de datos y migraciones

No agrega modelos ni migraciones. Lee `CierreProductividad`,
`ReporteProductividad`, `ArchivoOrigen`, `HojaOrigen` y `ArchivoMovimientos`.

### 7.3 Entradas, salidas y errores

| Entrada | Validación | Salida | Error |
| --- | --- | --- | --- |
| Sesión y permisos | Al menos un permiso | Tarjetas filtradas | `Acceso restringido` sin permisos |
| Datos de módulos | Consulta de conteos y último registro | Tarjetas con estado y enlace | «Sin cargar» o aviso, sin inventar |
| Enlace a hoja | Consulta del libro y `ver_ingesta` | Hoja seleccionada | `403` sin permiso |
| Enlace a movimientos | `ver_movimientos` | Consulta de movimientos | `403` sin permiso |

### 7.4 Reutilización del ETL anterior

No hay antecedente de un panel en el ETL anterior. Se reutiliza la vista de
acceso actual y la identidad visual de P14. No se copian credenciales ni datos.

### 7.5 Seguridad y permisos

- El panel exige sesión y filtra cada tarjeta por permiso.
- Los contadores no exponen filas completas ni datos personales.
- Los enlaces respetan los permisos de cada módulo.
- No se muestran indicadores sin regla aprobada.

### 7.6 Estrategia de pruebas

| Nivel | Comando | Cobertura |
| --- | --- | --- |
| Panel | `.venv/bin/python src/manage.py test honda_operacion.test_panel` | Tarjetas, permisos, enlaces y estados vacíos. |
| Regresión | `.venv/bin/python src/manage.py test honda_operacion` | La suite completa sigue pasando. |

### 7.7 Riesgos y decisiones abiertas

| Riesgo o decisión | Impacto | Estado |
| --- | --- | --- |
| Permiso único temporal | Tarjetas visibles para el administrador | D03 abierta |
| Datos vacíos al inicio | Panel incompleto | «Sin cargar» |
| Enlaces a hojas no validadas | Confusión con indicadores | R05 |
| Módulos sin pantalla propia | Tarjetas a la consulta del libro | R02 |

### 7.8 Trazabilidad

| Criterio | Componente | Prueba o evidencia |
| --- | --- | --- |
| C01, C02 | `panel.py` | `test_panel`; tarjetas y enlaces |
| C03 | `panel.py` | `test_panel`; permisos |
| C04 | Plantilla | `test_panel`; etiquetas |
| C05 | Plantilla | `test_panel`; estados vacíos |

## 8. Criterios de aceptación

| ID | Criterio verificable | Fuente | Tareas |
| --- | --- | --- | --- |
| C01 | Tras el ingreso se ven las tarjetas de PRODUCTIVIDAD, Libro, Movimientos, Pendientes, Packing, Exportación y Áreas. | R02 | V01 |
| C02 | Cada tarjeta muestra un estado real o «Sin cargar» y enlaza a su pantalla u hoja. | R03, R07 | V01 |
| C03 | Sin sesión se pide ingreso; sin permiso, la tarjeta no se muestra. | R04 | V01 |
| C04 | Pendientes, Packing, Exportación y Áreas muestran `por_confirmar`, sin totales oficiales. | R05 | V01 |
| C05 | El panel no calcula indicadores ni clasifica; reutiliza la identidad visual. | R06, R08 | V01 |

## 9. Dudas abiertas

| ID | Pregunta | Falta | Bloquea |
| --- | --- | --- | --- |
| D01 | ¿El orden de las tarjetas es el propuesto? | Confirmación de Daniel | V01 |
| D02 | ¿«Áreas» agrupa `Local`, `Hub` y `Recepcion` en una sola tarjeta o son tres? | Decisión de Daniel | V01 |
| D03 | ¿Los permisos de consulta se separan ahora (`ver_ingesta`, `ver_movimientos`) o el administrador ve todo? | Decisión de Daniel | V01 |
| D04 | ¿Las tarjetas sin módulo muestran «en preparación» o se ocultan? | Decisión de Daniel | V01 |

Mientras Daniel no indique otra cosa, V01 aplica estos valores por defecto: orden
Productividad, Libro, Movimientos, Pendientes, Packing, Exportación y Áreas; una
sola tarjeta «Áreas» con enlaces a `Local`, `Hub` y `Recepcion`; el administrador
ve todas las tarjetas; las tarjetas sin módulo enlazan a la hoja del libro y
muestran `por_confirmar`.

## 10. Historial de cambios

| Fecha | Versión | Cambio | Autor |
| --- | --- | --- | --- |
| 2026-12-10 | 0.1 | Borrador inicial: inicio con tarjetas para todos los módulos y etiquetas `por_confirmar`. | OpenCode |
| 2026-12-10 | 0.1 | Aprobación explícita de Daniel para el bloque funcional visible. | Daniel |
