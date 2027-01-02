# Inventario de rediseño — maqueta Honda Desempeño General

**Fecha:** 2027-01-01. **Estado:** documento de planificación; no es una spec
aprobada ni autoriza cambios de código, cargas ni migraciones.

Referencia visual: [`docs/maqueta/Maqueta-Honda-Desempeno-General.html`](../docs/maqueta/Maqueta-Honda-Desempeno-General.html),
667 líneas, SHA-256 `bb9a15c3bfaf659b0dae03a0f754799641350036a614c2e0d24bd0ba8006db25`.
La maqueta define navegación, jerarquía, layout e interacciones. Sus nombres,
operarios, cifras, fechas, reglas de ejemplo y el selector `Vista de maqueta`
son ilustrativos y **no** son datos reales ni reglas aprobadas. Este inventario
acompaña al [ADR 0003](../docs/adr/0003-rediseno-maqueta.md) y a los borradores
de [PANEL](panel/spec.md), [TABLERO](tablero/spec.md) y
[PRODUCTIVIDAD](productividad/spec.md).

## 1. Clasificación de pantallas y rutas actuales

Categorías: **Conservar**, **Mover o rediseñar**, **Retirar después de
reemplazar** y **Pendiente de decisión**. La categoría describe la pantalla o
ruta; la lógica reutilizable se detalla en §3. Nada se retira en esta etapa.

| Ruta(s) / plantilla | Qué hace hoy | Clasificación | Destino propuesto y condición |
| --- | --- | --- | --- |
| `/` · `acceso.html` · `panel.py:contexto_panel` | Inicio con último corte Local/Recepción/HUB, resumen de fuentes, tabla de hojas y accesos a módulos. | **Mover o rediseñar** | Pasa a ser la pantalla de inicio de la maqueta: `Resumen mensual de despacho` (cuando exista fuente/regla aprobada) y `Último corte operativo` con Local/Recepción reales, drill a detalle y botones de carga. Los bloques de fuentes y accesos de v0.2–v0.3 se conservan en un acceso secundario «Fuentes y accesos» antes de retirar la vista anterior. Tareas V05–V07. |
| `/local/` · `local.html` · `local.css` · `local-acumulados.js` | Local con indicadores, evolución horaria ECharts/tabla, variaciones, metas/proyecciones, tablas por colaborador, pendientes de packing T15 y plan mensual. | **Mover o rediseñar** | Pasa a la pantalla de área `Local` de la maqueta (snapshot ECharts, botón de carga horaria e `Histórico del área`) y al detalle diario. La evolución horaria, las tablas por colaborador, pendientes T15 y el plan deben tener destino visible o secundario antes de retirar el HTML anterior; no se eliminan cálculos. Tareas T17 y T19. |
| `/recepcion/` · `recepcion.html` | Recepción con seis cifras aprobadas, estado de completitud, `Base pendiente` y planificación por factura con parámetros. | **Mover o rediseñar** | Pasa a la pantalla de área `Recepción` de la maqueta (snapshot, cifras, botón de actualización diaria e `Histórico del área`) y al detalle diario. Conserva la tabla de planificación por factura como detalle. Tareas T18 y T19. |
| `/tablero/cargar/` · `carga_tablero.html` · `carga_tablero.py` | Formulario de cinco crudos para Local por hora o Recepción diaria; Base opcional; validación, historial y rechazo atómico. | **Mover o rediseñar** | Pasa al modal `Cargar Excel SAP` de la maqueta con pestañas `Local por hora` y `Recepción diaria`, fecha, hora, cinco archivos y Base opcional. Reutiliza el formulario y el backend existentes. Tarea T19. |
| `/cargar/` · `carga.html` · `carga.py` | Carga web del cierre de Productividad: fecha, Seguimiento, 3001, 3005 y extractos opcionales. | **Pendiente de decisión** | No tiene equivalente propio en la maqueta. Se conserva accesible y sin cambios hasta decidir si queda como acceso secundario de Productividad o se integra a `Cargar SAP`. Decisión D15; no se retira antes de esa respuesta. |
| `/ingesta/` · `consulta_ingesta.html` · `ingesta.css` | Consulta técnica del libro archivado, hojas, versiones, valores y búsqueda. | **Conservar** | Se conserva como consulta técnica y trazabilidad; su acceso queda en «Fuentes y accesos» (no desaparece). Puede adoptar el shell común sin cambiar su contenido. |
| `/ingesta/cargar/` · `ingesta.html` | Carga y vista previa del libro de Seguimiento. | **Conservar** | Se conserva como carga técnica de INGESTA, accesible desde «Fuentes y accesos». No forma parte del modal `Cargar SAP` hasta nueva decisión. |
| `/movimientos/`, `/movimientos/<id>/`, `/movimientos/<id>/filas/<n>/` · `movimientos.html`, `detalle_movimiento.html` | Consulta de archivos, filas y detalle de movimientos archivados. | **Conservar** | Se conserva como consulta técnica; su acceso queda en «Fuentes y accesos». No hay rediseño visual ni cambio de permisos en esta propuesta. |
| `/cierres/`, `/cierres/<id>/<centro>/versiones/` · `consulta.html`, `versiones.html`, `filas.html`, `cargas.html` | Consulta de cierres de Productividad, versiones activas/inactivas y activación confirmada. | **Conservar** | Se conserva como pantalla de conciliación y versiones de Productividad, accesible desde el acceso secundario. Su lugar exacto en la navegación queda en D15; no se sustituye por los ejemplos mensuales de la maqueta. |
| `/admin/` · `admin.py` | Administración Django de `ParametroLocal`, `ParametroFactura`, `PerfilLocal` y `CambioLocal`. | **Conservar** | Se mantiene como administración técnica mientras `Configuración → Metas del área` se implanta sobre los mismos modelos; no se elimina hasta que la nueva pantalla cubra las operaciones verificadas. Tarea T21. |
| `/ingresar/`, `/salir/` · `login.html`, `campo_acceso.html` | Ingreso y cierre de sesión. | **Conservar** | Se conserva la autenticación. El shell nuevo muestra identidad y cierre de sesión; no se implementa el selector `Vista de maqueta`. Tarea V05. |

## 2. Clasificación de componentes visuales y archivos de interfaz

| Componente / archivo | Uso actual | Clasificación | Destino |
| --- | --- | --- | --- |
| `templates/mp360.html` | Documento base, cabecera MP360, pie y bloque de contenido. | **Mover o rediseñar** | Base del shell nuevo: marca, navegación principal, identidad y cierre de sesión según maqueta, conservando recursos de marca y pie. Tarea V05. |
| `templates/base.html`, `base_consulta.html` | Envoltorios de contenido y hoja `productividad.css`. | **Mover o rediseñar** | Se adaptan al shell y a las hojas de estilo de las pantallas nuevas; se conservan para pantallas técnicas mientras sigan activas. |
| `static/app.css`, `productividad.css` | Identidad, cabecera, tablas, tarjetas, formularios, botones, foco y responsive. | **Mover o rediseñar** | Se reutilizan tokens, foco, tablas y formularios en las pantallas nuevas; los selectores exclusivos de pantallas retiradas se podrán retirar solo en V08. |
| `static/local.css` | Estilos de Local. | **Retirar después de reemplazar** | Solo tras verificar el reemplazo de `/local/` y conservar el comportamiento en la pantalla nueva. V08. |
| `static/ingesta.css` | Estilos de consulta del libro. | **Conservar** | Permanece con `/ingesta/`. |
| `static/local-acumulados.js` | Render ECharts de acumulados y zoom/leyenda de Local. | **Mover o rediseñar** | Se reutiliza la lógica de visualización ECharts en el gráfico de Local y el detalle diario, sin mover cálculos al navegador. |
| `static/vendor/echarts-6.0.0/` | ECharts local con licencia. | **Conservar** | Se reutiliza sin CDN ni versión nueva. |
| `acceso.html`, `local.html`, `recepcion.html`, `carga_tablero.html` | Vistas HTML anteriores. | **Retirar después de reemplazar** | Solo cuando sus tareas de reemplazo estén revisadas y no queden enlaces ni funciones huérfanas. V08. |
| `carga.html`, `ingesta.html`, `consulta_ingesta.html`, `movimientos.html`, `detalle_movimiento.html`, `consulta.html`, `versiones.html`, `filas.html`, `cargas.html`, `login.html`, `campo_acceso.html` | Pantallas técnicas, Productividad y acceso. | **Conservar** | Siguen activas; si se cambia su navegación, se hace en la tarea de acceso secundario sin alterar su contenido funcional. |
| `templates/acceso.html` (bloques `resumen`, `fuentes`, `módulos`) | Resumen y accesos v0.2/v0.3. | **Retirar después de reemplazar** | Se sustituyen únicamente después de que «Fuentes y accesos» y el inicio nuevo conserven todas las consultas y permisos. V06/V08. |

## 3. Lógica, datos y permisos reutilizables

### 3.1 Modelos y almacenes existentes

| Ámbito | Modelos / archivos | Uso previsto en el rediseño |
| --- | --- | --- |
| Productividad | `CierreProductividad`, `ReporteProductividad`, `CargaProductividad` (`models.py`); `productividad.py` | Conservar conciliación, versiones, historial y cargas; alimentar accesos secundarios de Productividad. No reemplazar por cifras de la maqueta. |
| Libro de seguimiento | `ArchivoOrigen`, `CargaOrigen`, `ContratoHoja`, `HojaOrigen`, `HojaVigente` (`models.py`); `ingesta.py` | Conservar trazabilidad, huellas, vigencias y consulta técnica. |
| Movimientos | `ArchivoMovimientos`, `CargaMovimientos`; `movimientos.py` | Conservar consulta, archivos, detalle y permisos. |
| Local, Recepción y crudos | `ArchivoTablero`, `CargaTablero`, `ConjuntoHorario`, `CrudoHorario`, `IntentoHorario`; `tablero.py` | Reutilizar cortes, fuentes, validaciones, reparto, metas, gráficos y estados. `CargaTablero` y `ArchivoTablero` permiten listar cortes y archivos de origen reales. |
| Parámetros y metas | `ParametroLocal`, `ParametroFactura`, `PerfilLocal`, `CambioLocal`; `metas_local.py`; `admin.py` | Reutilizar el perfil mensual, componentes `2W`/`4W`/`OLVA`, excepciones por fecha, proyecciones horarias, historial y parámetros por factura en `Configuración → Metas del área`. |
| Operarios, turno e histórico por operario | **No existen modelos ni reglas aprobadas** | Requieren decisión y spec aprobada antes de crear modelos/migraciones: identidad de operario, vinculación laboral, códigos SAP con vigencia, asignaciones de turno, justificaciones/bitácora y métricas por operario. La maqueta es solo un ejemplo. |
| HUB diario | **No existe aún el flujo de carga/entrega T14 implementado** | La pantalla HUB y `HUB Lead` quedan bloqueadas hasta T14 y decisión de datos; no publicar cifras de ejemplo. |
| Resumen mensual PBIX | **No existe fuente, modelo ni regla aprobada en Django** | `Local Lead`, `HUB Lead`, `Producción Local`, sus períodos, metas y detalle diario quedan bloqueados por PANEL D12 y TABLERO D13; `REPORTE HDP_V3.pbix` es referencia de la maqueta, no fuente aprobada. |

### 3.2 Cargas SAP y validaciones reutilizables

| Flujo | Implementación existente | Destino |
| --- | --- | --- |
| Cierre de Productividad | `carga.py:CargaCierre`, `cargar`, comando `guardar_cierre`, validaciones de XLSX/huellas | Se conserva accesible; su integración o no al modal `Cargar SAP` queda en D15. |
| Tablero Local por hora / Recepción diaria | `carga_tablero.py:FormularioTablero`, `cargar_tablero`, `recepcion_completa`, `importar`, `registrar_conjunto`, `libro`, `validar_libro` | Alimenta el modal `Cargar Excel SAP` con las dos pestañas, fecha, hora, cinco archivos y Base opcional. No se cambian validaciones ni reglas de rechazo. |
| Libro de seguimiento | `carga_ingesta.py:CargaLibro`, `cargar_ingesta`, `ingesta.archivar_libro` | Se conserva como carga técnica de INGESTA. |
| Movimientos | `movimientos.py`, comando/lectura y `ArchivoMovimientos` | Se conserva fuera del rediseño visual. |

### 3.3 Cálculos reutilizables (no mover a plantillas ni JavaScript)

| Función | Archivo | Reutilización propuesta |
| --- | --- | --- |
| `leer_reporte_sap`, `conciliar_totales_reporte`, `clasificar_filas`, `resolver_asignacion_base`, `resumir_productividad`, `asignar_personas` | `productividad.py` | Base de conciliación y atribución para Productividad y para la futura lectura de operarios; no altera reglas aprobadas. |
| `leer_crudo`, `leer_sap`, `asignar_sap`, `maestras`, `packing_vigente`, `reparto_local`, `calcular` | `tablero.py` | Cálculos de Local/Recepción y de pendientes de packing; reutilizados por inicio, pantallas de área, detalle e histórico. |
| `obtener_corte`, `leer_corte_diario`, `conjuntos_vigentes`, `reales_por_hora`, `resultado_local`, `resultado_local_diario`, `resultado_horario`, `evolucion_local` | `tablero.py` | Alimentan snapshots, detalle diario, series y estados vacíos sin cifras inventadas. |
| `contexto_local`, `contexto_recepcion`, `planificar_factura`, `pendientes_packing_diario`, `ultimo_corte`, `contexto_ultimo_corte` | `tablero.py` | Se conservan y adaptan como servicios de contexto para las pantallas nuevas. |
| `parametros_del_dia`, `valor_aplicable`, `guardar_perfil` | `metas_local.py` | Alimentan la pantalla `Configuración → Metas del área` y el historial `CambioLocal`. |
| `contexto_panel`, `resumen_local`, `resumen_diario`, `resumen_libro`, `resumen_productividad`, `resumen_movimientos`, `fuentes_libro` | `panel.py` | Se reutilizan para el inicio y el acceso «Fuentes y accesos»; no se calculan KPI nuevos en PANEL. |
| `hora_excel`, `fecha_excel`, `mostrar_fecha`, formatos de celdas | `consulta_ingesta.py` | Se conservan para la consulta del libro. |
| `resumen_archivo`, `filas_para_consulta` | `consulta_movimientos.py` | Se conservan para Movimientos. |

### 3.4 Historial y trazabilidad

- **Productividad:** `ReporteProductividad` conserva versiones activa/inactiva y
  `CargaProductividad` los intentos; `consulta.py` y `versiones.html` exponen
  historial y activación.
- **INGESTA:** `CargaOrigen`, `HojaOrigen` y `HojaVigente` conservan huellas,
  versiones y hojas por corte; `CargaOrigen` aporta fechas de cortes cargados.
- **TABLERO:** `CargaTablero`, `ConjuntoHorario`, `IntentoHorario` y
  `ArchivoTablero` conservan intentos, repeticiones, archivos y huellas. El
  modal de carga y el histórico de cortes deben mostrar solo archivos reales
  asociados, sin copiar los nombres de ejemplo de la maqueta.
- **Parámetros:** `CambioLocal` registra autor, momento, antes y después de
  metas/proyecciones; la nueva pantalla de metas debe consultarlo.
- **Brecha:** no existe historial persistente de operarios/códigos válidos,
  asignaciones de turno, justificaciones ni bitácora. No se simula con datos de
  la maqueta; se propone en PRODUCTIVIDAD v0.5 borrador.

### 3.5 Permisos y sesión

- `acceso.py:permisos_productividad`, `ejecutar_operacion`; permisos
  `importar_cierre`, `activar_reporte`, `ver_movimientos`, `archivar_libro`,
  `ver_ingesta`, `ver_tablero`; `is_staff` para cargas/parámetros de TABLERO y
  `exigir_acceso_tablero` en `consulta_tablero.py`.
- La sesión real define la identidad y el avatar; **no** se copia el selector
  `previewRole` de la maqueta ni se confía en el cliente para ocultar acciones:
  cada escritura seguirá siendo POST con CSRF, permiso y validación del
  servidor.
- El reparto entre editor y lector de la navegación nueva, y el acceso de
  lectores a `Histórico`, queda en la decisión D11 de PANEL. Hasta entonces no
  se amplían ni restringen permisos.

## 4. Mapa de secciones de la maqueta y estado de decisión

| Sección / interacción de la maqueta | Qué muestra | Dato/reutilización | Estado propuesto |
| --- | --- | --- | --- |
| Cabecera, marca, `Vista de maqueta` y menú (`Turno`, `Histórico`, `Configuración`; lector solo `Histórico`) | Shell, identidad y navegación. | Sesión real y permisos; el selector de rol es solo demostración. | Borrador PANEL v0.4, V05; D11 por aprobar. |
| `Resumen mensual de despacho` (`Local Lead`, `HUB Lead`, `Producción Local`, selector de mes, fuente PBIX) | Tres tarjetas con porcentajes y mini gráficos; ejemplo `REPORTE HDP_V3.pbix`. | Sin fuente/modelo/fórmula aprobados; no usar los números ni el ejemplo con metas de 1.700. | Bloqueado por decisión; V07/T23 futuros. |
| `Último corte operativo` (tarjetas Local y Recepción, botones `Cargar SAP` y `Gestionar turno`, drill a detalle) | Snapshot y cifras reales del último corte aceptado. | Reutiliza `panel.py` y `tablero.py`; HUB/turno dependen de T14/Turno. | V06; T17–T19. |
| Detalle diario (`detail-local`, `detail-hub`, `detail-prod`) | Gráfico diario, tabla, selección de día. `prod` incluye modo demo. | Local/Recepción pueden usar cortes reales; HUB y PBIX bloqueados; el modo demo no se implementa. | T17/T18 y bloqueo por T14, PANEL D12 y TABLERO D13. |
| Pantallas de área `Local` y `Recepción` con `Histórico del área` | Snapshot, botón de carga y tabla de cortes con archivos de origen expandibles. | Reutiliza `contexto_local`/`contexto_recepcion`, `CargaTablero`, `ArchivoTablero`; conserva cálculos aprobados. | T17/T18; T20 para histórico. |
| Pantalla `HUB` | «Sin resumen diario disponible»; no hay detalle diario. | Depende de TABLERO T14 y decisiones de permiso. | Bloqueada; T22. |
| Modal `Cargar Excel SAP` (`Local por hora` / `Recepción diaria`) | Fecha, hora para Local, cinco archivos y Base opcional. | Reutiliza `FormularioTablero` y `carga_tablero.py`; conserva validación completa. | T19. |
| `Gestionar turno` (tarjetas Local, tabla por operario/actividad, filtros, modales de meta/ajuste/justificación, bitácora) | Asignación y avance del turno; texto explícito de simulación y operario/actividades de ejemplo. | No hay modelos/reglas aprobadas de operarios ni turno; `reparto_local` solo cubre una parte de Local. | Bloqueada; PRODUCTIVIDAD v0.5, P18/P19 y decisiones D10, D11 y D13. |
| `Histórico → Cortes cargados` | Cortes por área, extracción, detalle y archivos de origen expandibles. | Reutiliza cortes, cargas y archivos reales de TABLERO; nombres de la maqueta son referencia. | T20. |
| `Histórico → Desempeño por operario` | Filtros, Top 3, KPI, ranking y detalle diario; texto de datos de ejemplo. | Requiere turno/operarios persistidos y reglas de agregación/ranking aprobadas. | Bloqueada; P20 y PRODUCTIVIDAD D12/D13. |
| `Configuración → Operarios` | Lista activa/inactiva por fecha, códigos SAP vigentes, ficha, altas, códigos, cierres, bajas y reactivación; datos ficticios. | No hay modelos ni reglas aprobadas; relación con `Base`/`Seguimiento` pendiente. | Bloqueada; P18 y D10. |
| `Configuración → Metas del área` | Metas Local por mes o fecha, `2W`/`4W`/`OLVA`, proyecciones por hora y modal de edición. | Reutiliza `PerfilLocal`, `ParametroLocal`, `CambioLocal`, `metas_local.py`; `admin.py` como respaldo. | T21; solo Local; Recepción/HUB pendientes. |
| Pie, diálogo y estilos de la maqueta | Shell y presentación. | `previewRole`, datos y cambios en memoria son solo de la demo; no se trasladan a producción. | V05 y tareas de pantalla. |

## 5. Destino de cada función antes de retirar la interfaz anterior

| Función actual | Destino que la conserva | Condición de retiro de la vista anterior |
| --- | --- | --- |
| Estado de fuentes, resumen de cortes y enlaces a módulos desde `/` | Inicio nuevo + acceso «Fuentes y accesos» (reutiliza `panel.py`). | V05–V06 verificadas y enlaces respondiendo 200/403 según permiso. |
| Local: totales, meta, proyección, evolución horaria, variaciones, tablas por colaborador, pendientes T15 y plan | Pantalla `Local`, detalle diario e histórico; conservar las reglas aprobadas R12, R15, §7.7 y T15. | T17 revisada; comparación de cifras y estados; enlaces/consultas preservados. |
| Recepción: seis cifras, estado, `Base pendiente` y planificación por factura | Pantalla `Recepción`, detalle diario e histórico; T18. | T18 revisada; cifras y tabla de facturas preservadas. |
| Carga de cinco crudos Local/Recepción y Base diaria | Modal `Cargar SAP` reutilizando `carga_tablero.py`; T19. | T19 revisada; pruebas de rechazo/carga completa y permisos. |
| Carga de cierre de Productividad | Ruta `/cargar/` conservada; D15 decide si se integra o queda secundaria. | No se retira mientras D15 no esté aprobada y exista reemplazo verificado. |
| Consulta/carga del libro, Movimientos y cierres/versiones | Rutas actuales conservadas y enlazadas desde «Fuentes y accesos». | V05–V06 verifican accesos; solo se retira el bloque visual viejo, no las rutas. |
| Administración de parámetros | `admin.py` + nueva `Configuración → Metas del área`. | T21 verificada con los mismos modelos e historial; admin puede permanecer. |
| Login y cierre de sesión | Rutas actuales; shell nuevo con identidad real. | V05 verificada; no se toca autenticación. |

## 6. Orden propuesto de ejecución (borrador, sin implementar)

1. **Inicio y navegación:** PANEL V05 (shell y navegación), V06 (inicio
   operativo real) y V07 (resumen PBIX bloqueado hasta decisión).
2. **Turno, Histórico y Configuración:** PRODUCTIVIDAD P18 (Operarios), P19
   (Turno), P20 (Desempeño por operario), P21 (accesos de Productividad);
   TABLERO T17 (Local), T18 (Recepción), T19 (Cargar SAP), T20 (Histórico de
   cortes), T21 (Metas), T22/T23 (HUB/PBIX bloqueados cuando corresponda).
3. **Retiro verificado:** PANEL V08, solo después de que cada reemplazo esté
   revisado y las funciones y enlaces conservados tengan prueba; sin borrar
   lógica o rutas que sigan siendo necesarias.
