# Arquitectura y evolución de Honda Operación

**Fecha:** 2027-01-01. **Estado:** referencia documental; las ampliaciones de
la reunión del 30-dic y el rediseño de interfaz según la maqueta quedan como
propuestas pendientes de validación y aprobación explícita. La autorización
para documentarlas no aprueba reglas de negocio, no modifica las specs
aprobadas y no autoriza código, migraciones ni retiro de componentes.

## Referencias vigentes

El proyecto usa Django para cargar, conservar y consultar reportes SAP y el
libro de seguimiento. Las responsabilidades, contratos y verificaciones se
mantienen en las fuentes existentes:

| Ámbito | Referencia |
| --- | --- |
| Reglas de trabajo y datos | [AGENTS.md](AGENTS.md), «Fuentes de verdad» y «Reglas de datos» |
| Orígenes y versiones del libro | [INGESTA](specs/ingesta/spec.md), §7 |
| Conciliación y atribución de productividad | [PRODUCTIVIDAD](specs/productividad/spec.md), §7 |
| Extractos de movimientos | [MOVIMIENTOS](specs/movimientos/spec.md), §7 |
| Inicio por áreas | [PANEL v0.3](specs/panel/spec.md), §2.1 y §7.9 |
| Cálculos y gráficos del tablero | [TABLERO v0.8](specs/tablero/spec.md), §6 y §7; ECharts local según §7.6–7.7 |

Estas referencias describen el contrato aprobado. El estado verificado de las
entregas está en sus `tasks.md` y en [memory.md](memory.md).

Para el rediseño de interfaz, la referencia visual versionada es
[`docs/maqueta/Maqueta-Honda-Desempeno-General.html`](docs/maqueta/Maqueta-Honda-Desempeno-General.html),
el inventario de pantallas y lógica reutilizable es
[`specs/inventario_rediseno_maqueta.md`](specs/inventario_rediseno_maqueta.md)
y la decisión propuesta está en el [ADR 0003](docs/adr/0003-rediseno-maqueta.md).

## Mapa actual de la aplicación

| Superficie / ruta | Implementación actual | Papel en el sistema |
| --- | --- | --- |
| `/` | `views` de inicio/`panel.py`, `templates/acceso.html`, `productividad.css` | Inicio por áreas Local/Recepción/HUB con estados, fuentes y accesos a módulos (PANEL v0.3). |
| `/local/` | `consulta_tablero.py`, `templates/local.html`, `local.css`, `local-acumulados.js`, `tablero.py` | Tablero Local: indicadores, evolución horaria ECharts/T15/T16, metas/proyecciones, tablas por colaborador y plan. |
| `/recepcion/` | `consulta_tablero.py`, `templates/recepcion.html`, `tablero.py` | Tablero Recepción: seis cifras, completitud, `Base pendiente` y planificación por factura. |
| `/tablero/cargar/` | `carga_tablero.py`, `templates/carga_tablero.html` | Formulario protegido de cinco crudos y `Base` opcional para Local por hora o Recepción diaria. |
| `/cargar/` | `carga.py`, `templates/carga.html` | Carga web del cierre de Productividad (Seguimiento, 3001, 3005). |
| `/ingesta/`, `/ingesta/cargar/` | `consulta_ingesta.py`, `carga_ingesta.py`, `ingesta.py`, plantillas y `ingesta.css` | Consulta y carga técnica del libro de Seguimiento. |
| `/movimientos/` y detalle | `consulta_movimientos.py`, `movimientos.py`, plantillas | Consulta de archivos, filas y detalle de movimientos. |
| `/cierres/`, `/cierres/<id>/<centro>/versiones/` | `consulta.py`, plantillas `consulta.html`, `versiones.html`, `filas.html`, `cargas.html` | Conciliación de Productividad, procedencia e historial/activación de versiones. |
| `/admin/` | `admin.py` | Administración de `ParametroLocal`, `ParametroFactura`, `PerfilLocal` y `CambioLocal`. |
| `/ingresar/`, `/salir/` | `LoginView`/`LogoutView`, `login.html`, `campo_acceso.html` | Autenticación de sesión. |

**Datos y lógica compartida:** `models.py` conserva cierres/reportes/cargas de
Productividad, libro archivado (INGESTA), movimientos, archivos/cargas/conjuntos
horarios del tablero y parámetros/metas. `productividad.py`, `tablero.py`,
`metas_local.py`, `ingesta.py`, `movimientos.py`, `panel.py` y `acceso.py`
concentran lectura, validaciones, cálculos, historial y permisos reutilizables
según el inventario §3. Los estáticos locales incluyen ECharts 6.0.0 con
licencia.

## Mapa propuesto del rediseño (borrador)

La maqueta define la presentación; el contenido y los permisos se detallan en
los borradores [PANEL v0.4](specs/panel/spec.md),
[TABLERO v0.9](specs/tablero/spec.md) y
[PRODUCTIVIDAD v0.5](specs/productividad/spec.md). Nada de este mapa está
aprobado para implementación.

| Sección / superficie propuesta | Origen visual en la maqueta | Reutiliza / depende de |
| --- | --- | --- |
| Shell común (cabecera, identidad, avatar, cierre de sesión, menú por rol) | Cabecera, menú `Turno`/`Histórico`/`Configuración` y variante lector | `mp360.html`/`base.html`, sesión real y permisos de `acceso.py`; PANEL V05, D11. No reproduce `Vista de maqueta`. |
| Inicio `/` | `Resumen mensual de despacho` + `Último corte operativo` | `panel.py` y `tablero.py` para Local/Recepción reales; bloque PBIX bloqueado por D12; HUB según R13–R16/T14; PANEL V06–V07. |
| Pantallas de área Local y Recepción | `Local`, `Recepción`, `Histórico del área`, botón de carga | `contexto_local`/`contexto_recepcion`, `tablero.py`, `local-acumulados.js`, ECharts local; TABLERO T17–T18. |
| Detalle diario | `detail-local`/área y detalle mensual | Cortes reales de Local/Recepción; detalle HUB/PBIX bloqueado por T14/D13; sin modo demo. |
| Modal `Cargar Excel SAP` | Diálogo con `Local por hora` / `Recepción diaria` | `FormularioTablero` y `carga_tablero.py`; conserva validación, huellas, permisos e historial; TABLERO T19. |
| `Turno` / `Gestionar turno` | Tarjetas, tabla por operario/actividad, modales y bitácora | Requiere modelos y reglas aprobadas (PRODUCTIVIDAD P19, D11/D13); sin simulación. |
| `Histórico` / `Histórico del área` | `Cortes cargados` con archivos de origen expandibles | `CargaTablero`, `ArchivoTablero`, conjuntos reales; TABLERO T20/D11. |
| `Histórico → Desempeño por operario` | Filtros, Top 3, KPI, ranking y detalle diario | Requiere atribución/reglas aprobadas (PRODUCTIVIDAD P20, D12/D13). |
| `Configuración → Operarios` | Lista por fecha, códigos SAP vigentes, ficha y modales | Requiere modelos y reglas aprobadas (PRODUCTIVIDAD P18, D10/D13). |
| `Configuración → Metas del área` | Metas Local, componentes `2W`/`4W`/`OLVA`, proyecciones y modal | `PerfilLocal`, `ParametroLocal`, `CambioLocal`, `metas_local.py`, admin como respaldo; TABLERO T21/D12. |
| Pantalla HUB | `HUB` sin resumen diario en el ejemplo | Depende de T14 y decisión de pantalla/permisos; TABLERO T22. |
| Acceso secundario «Fuentes y accesos» | No tiene pantalla propia en la maqueta | Conserva enlaces a INGESTA, Movimientos, Productividad (`/cargar/`, `/cierres/`), admin y login; PANEL V05–V06, D13/D15, PRODUCTIVIDAD P21. |
| Retiro de vistas anteriores | Reemplazo por las superficies nuevas | Solo tras revisión de reemplazos y destinos verificados; PANEL V08, D14. |

**Brechas explícitas:** no existen modelos/reglas aprobadas de Operarios,
Turno ni Desempeño por operario; T14 (HUB diario) no está implementado; los
KPIs mensuales PBIX no tienen fuente/modelo/fórmula aprobados; `/cargar/` y
`/cierres/` no tienen ubicación definitiva en la navegación nueva. Hasta
resolverlas se muestran estados pendientes y no datos de la maqueta.

## Fuentes comparadas

- **T30:** [transcripción de la reunión 2026-12-30][T30], archivo
  `ExplicacionHondaOperacion-2026-12-30 13-06-00.txt`, 1995 líneas
  (la última no tiene salto final).
  SHA-256: `79f2c9ee39f60190abc30d0c3d7bc34ee717c970dadefacb7188283991b18db1`.
- **Diagnóstico anterior:** [diagnostico_reunion_operaciones.docx][anterior],
  sin fecha de reunión consignada en su contenido; se citan sus secciones.
- **Contraste técnico:** [revisión del ETL anterior](docs/fase_1/08_revision_codigo_anterior.md)
  y `indicador_produccion.py`, sin ejecutar el ETL ni acceder a bases.

Las líneas citadas son las del TXT original, incluidos blancos y repeticiones.
Las conversaciones personales y logísticas no aportan requisitos.

## Deltas propuestos: fuentes y flujos

| Tipo | Cambio y límite | Trazabilidad |
| --- | --- | --- |
| Actualiza la interpretación del diagnóstico anterior | T30 identifica ZLP55 con Recepción y ZLP75 con HUB; el diagnóstico anterior §2 llamaba a ZLP55 «Resumen de Exportación». Es una discrepancia de identificación por validar, sin renombrar archivos ni reclasificar fuentes aprobadas. | Fuente: reunión 2026-12-30, [T30], líneas 497–537 y 575–587; diagnóstico anterior §2. |
| Agrega seguimiento mensual de Recepción | Se propone relacionar pedidos de ZLP55 con un registro mensual de inicio, fin y avance diario. La clave pedido/factura/OC y las fechas reales frente a planificadas quedan abiertas en [ADR 0001](docs/adr/0001-seguimiento-recepcion.md). | Fuente: reunión 2026-12-30, [T30], líneas 591–651 y 779–845. |
| Precisa dos mediciones de Recepción | La reunión distingue creación y reposición y pide conciliar esta última con el reporte diario ZLP70. Esto no sustituye la fórmula aprobada de TABLERO §6.2 ni acredita la fecha de extracción de un archivo. | Fuente: reunión 2026-12-30, [T30], líneas 651–709. |
| Agrega separación entre capacidad y plazo | La producción suficiente para la capacidad operativa y el cumplimiento de la fecha de entrega son indicadores independientes, aunque compartan base. Capacidades, comparadores y plazos se registran como propuestas en [ADR 0002](docs/adr/0002-capacidad-y-plazos.md). | Fuente: reunión 2026-12-30, [T30], líneas 1781–1833 y 1931–1945. |

La reunión describe avance de Recepción por diferencia con el día anterior
(fuente: reunión 2026-12-30, [T30], líneas 543–573). El contrato aprobado de
TABLERO R09 y §6.2 usa el corte anterior más cercano con `RESUMEN EXPORTACION`.
Queda abierta la elección de referencia cuando falta el día anterior; esta
actualización documental conserva el contrato aprobado.

## Deltas propuestos: presentación

| Tipo | Cambio y límite | Trazabilidad |
| --- | --- | --- |
| Amplía la presentación por áreas | Una tarjeta con gráfico para Local, HUB y Recepción, ampliable al consultar el detalle. PANEL ya prioriza esas tres áreas; lo nuevo es esta interacción gráfica, no la existencia de las tarjetas. | Fuente: reunión 2026-12-30, [T30], líneas 379–409; contraste: PANEL v0.3 §2.1. |
| Agrega resumen mensual superior | Mostrar arriba el resumen mensual con lead time Local, lead time HUB y producción Local, incorporando Recepción. La agregación y los criterios de cada KPI aún requieren validación; TABLERO §7.6 ya contempla series futuras, sin aprobar estas fórmulas. | Fuente: reunión 2026-12-30, [T30], líneas 411–465. |

Las dudas de fuentes y planificación se detallan en ADR 0001; las de capacidad,
factor de conversión, objetivo del 95 % y plazos en ADR 0002. Ambos conservan
estado **Propuesta**. No se declara implementada ninguna de estas ampliaciones.

[T30]: <docs/fase_1/fuentes/ExplicacionHondaOperacion-2026-12-30 13-06-00.txt>
[anterior]: docs/fase_1/fuentes/diagnostico_reunion_operaciones.docx
