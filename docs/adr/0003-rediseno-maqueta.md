# ADR 0003 — Rediseño de interfaz según la maqueta Honda Desempeño General

**Estado:** Propuesta. **Fecha:** 2027-01-01.
La existencia de este documento no aprueba reglas de negocio, no autoriza
código, migraciones, cargas ni retiros de interfaz y no modifica las specs
aprobadas. Las propuestas viven en los borradores de PANEL v0.4, TABLERO v0.9 y
PRODUCTIVIDAD v0.5.

## Contexto y decisión registrada

La [maqueta Honda Desempeño General][maqueta] (`667` líneas, SHA-256
`bb9a15c3bfaf659b0dae03a0f754799641350036a614c2e0d24bd0ba8006db25`) define
navegación, jerarquía, layout e interacciones de una interfaz única: cabecera
con marca e identidad, menú `Turno`/`Histórico`/`Configuración` (lector solo
`Histórico`), inicio con `Resumen mensual de despacho` y `Último corte
operativo`, pantallas de área, detalle diario, modal `Cargar Excel SAP`,
histórico de cortes y desempeño por operario, y configuración de operarios y
metas del área.

El 2027-01-01 Daniel pidió preparar, sin implementar, un rediseño que
acerque la aplicación a esa maqueta, conservando la lógica y la trazabilidad
ya aprobadas y separando el orden de trabajo en: primero inicio y navegación;
después Turno, Histórico y Configuración; finalmente el retiro verificado de
los componentes visuales que queden sin uso. También pidió que la maqueta se
versione en Git y que las nuevas versiones de spec permanezcan en borrador
hasta su aprobación explícita.

**Límite de los datos de la maqueta.** Sus cifras, nombres de operarios,
códigos SAP ficticios, fechas, asignaciones de turno, rankings, archivos
(`HUB-*.XLSX`, `3001`, etc.) y el selector `Vista de maqueta` son ejemplos
ilustrativos. No son datos reales ni reglas aprobadas. Tampoco lo son las
referencias a `REPORTE HDP_V3.pbix` o a metas del ejemplo.

## Decisión propuesta

1. Adoptar la estructura y navegación de la maqueta como referencia del
   rediseño progresivo, con las reglas de negocio, permisos efectivos y
   trazabilidad de la aplicación actual como contrato vigente.
2. Clasificar cada pantalla, ruta y componente actual en **conservar**,
   **mover o rediseñar**, **retirar después de reemplazar** o **pendiente de
   decisión**, según el [inventario][inventario].
3. Reutilizar los servicios, modelos y cálculos existentes (detalle en el
   inventario §3); no crear un segundo almacén ni mover cálculos a plantillas
   o JavaScript.
4. Mantener toda pantalla o módulo cuya fuente, fórmula o permiso no esté
   aprobado en estado explícito de pendiente, sin publicar cifras, nombres ni
   fechas de ejemplo.
5. No implementar nada hasta que la spec correspondiente sea aprobada
   explícitamente; cada tarea se ejecuta una por sesión según `AGENTS.md`.

## Estrategia de poda

- **No se retira nada al rediseñar.** Primero se construye y verifica el
  reemplazo; la vista anterior permanece accesible hasta que todas sus
  funciones tengan destino probado.
- **Funciones conservadas:** consultas técnicas del libro (INGESTA),
  Movimientos, cierres/versiones de Productividad, login/logout, administración
  de Django y todos los cálculos existentes. Se enlazan desde el acceso
  secundario «Fuentes y accesos» o el destino que se apruebe, sin perder ruta,
  permiso ni prueba.
- **Retiro diferido:** `acceso.html` anterior, `local.html`/`local.css`,
  `recepcion.html`, `carga_tablero.html` y selectores/estilos exclusivos se
  retiran únicamente en PANEL V08, después de revisar las tareas de reemplazo
  y con evidencia de suite, ambos `check`, enlaces y navegación. Rutas,
  modelos y permisos no se borran por ser «viejos».
- **Pendiente de decisión:** la ubicación de `/cargar/` y `/cierres/` en el
  nuevo acceso (PANEL D15), la sustitución gradual del admin de metas
  (TABLERO D12), el alcance de HUB (TABLERO T22/T14 y permisos) y de los KPIs mensuales
  PBIX (PANEL D12/TABLERO D13), y los modelos/reglas de Operarios, Turno y
  Desempeño por operario (PRODUCTIVIDAD D10–D13).
- **Criterio de retiro:** ninguna función actual queda huérfana; si no tiene
  destino verificado, no se retira la superficie que la contiene. La vista
  anterior puede convivir temporalmente.

## Lógica reutilizada y brechas

| Ámbito | Se reutiliza | Brecha / decisión |
| --- | --- | --- |
| Inicio | `panel.py` (`contexto_panel`, `resumen_local`, `resumen_diario`, `resumen_libro`, `resumen_productividad`, `resumen_movimientos`, `fuentes_libro`), `tablero.py` | Roles y permisos del menú (PANEL D11); KPIs mensuales PBIX sin fuente/modelo (D12) |
| Local/Recepción | `tablero.py` (lecturas, `reparto_local`, `calcular`, `reales_por_hora`, `evolucion_local`, contextos), `metas_local.py` | Mantener cálculos y estados; HUB diario depende de T14; detalle mensual PBIX bloqueado |
| Carga SAP | `carga_tablero.py` (`FormularioTablero`, validaciones, huellas, historial), modelos `ArchivoTablero`/`CargaTablero` | Presentación en modal; no cambiar validaciones ni escribir en GET |
| Metas | `PerfilLocal`, `ParametroLocal`, `CambioLocal`, `metas_local.py`, admin | Pantalla nueva solo Local; permisos y convivencia con el admin (TABLERO D12) |
| Histórico | `CargaTablero`, `ArchivoTablero`, conjuntos y cargas existentes | Columnas/filtros/permisos (TABLERO D11); desempeño por operario requiere reglas nuevas |
| Productividad | `productividad.py`, `CierreProductividad`, `ReporteProductividad`, `CargaProductividad`, `consulta.py`, permisos de `acceso.py` | Carga `/cargar/` y consultas conservadas; integración con el modal queda en D15 |
| Operarios / Turno / Desempeño | No existen modelos ni reglas aprobadas | PRODUCTIVIDAD D10–D13; la maqueta es solo un prototipo en memoria |

Referencias del inventario: [`specs/inventario_rediseno_maqueta.md`][inventario].
El rediseño también deberá coordinarse con las propuestas de los ADR 0001 y
0002 (seguimiento de Recepción, capacidad y plazos), que siguen en **Propuesta**
y no se aprueban aquí.

## Consecuencias

**Positivas:** una navegación coherente con la vista de negocio de la maqueta;
reutilización de la lógica y la trazabilidad ya verificadas; tareas pequeñas y
revisables; menos riesgo de perder funciones al cambiar la interfaz; la
maqueta queda versionada como referencia congelada por su SHA-256.

**Costes y riesgos:** convivencia temporal de vistas antiguas y nuevas;
necesidad de pruebas de no regresión de cifras, permisos y estados; doble
trabajo si se rediseña antes de que existan datos/modelos aprobados para Turno,
Operarios, HUB o PBIX; riesgo de que los ejemplos de la maqueta se filtren como
si fueran datos reales; la decisión de roles/permisos puede cambiar accesos de
lectores y requiere aprobación explícita; el retiro de estilos/plantillas exige
búsqueda de referencias y evidencia en navegador.

**Mitigación:** estados explícitos de pendiente en lugar de ceros o ejemplos;
pruebas en base temporal; mantener las rutas actuales hasta el reemplazo
verificado; revisar cada tarea con OpenCode y aprobar cada spec antes de
implementar.

## Dudas abiertas

- PANEL D11: definición de editor/lector y permisos de la navegación nueva,
  incluido si `ver_tablero` conserva Local/Recepción y qué ve en `Histórico`.
- PANEL D12 / TABLERO D13: fuente, período, agregación y validación de los KPIs
  mensuales `Local Lead`, `HUB Lead`, `Producción Local` y del detalle diario.
- PANEL D13/D14/D15: contenido/ruta de «Fuentes y accesos», evidencia mínima
  para retirar componentes y destino de `/cargar/` y `/cierres/`.
- TABLERO D11/D12: alcance del histórico de cortes (D11); convivencia de la
  pantalla de metas con el admin y permisos de edición (D12).
- PRODUCTIVIDAD D10–D13: identidad, altas/bajas y códigos SAP vigentes;
  reglas, persistencia y bitácora de Turno; agregación/privacidad de Desempeño
  por operario; retención, correcciones históricas y relación con `Base`.
- T14/TABLERO y V04: si HUB tendrá pantalla propia con datos reales y con qué
  alcance de permisos.

## Referencias

- [`docs/maqueta/Maqueta-Honda-Desempeno-General.html`][maqueta]
- [`specs/inventario_rediseno_maqueta.md`][inventario]
- Borradores: [PANEL v0.4](../../specs/panel/spec.md), [TABLERO v0.9](../../specs/tablero/spec.md),
  [PRODUCTIVIDAD v0.5](../../specs/productividad/spec.md) y sus `tasks.md`
- [ARQUITECTURA](../../architecture.md), [memoria](../../memory.md), [AGENTS](../../AGENTS.md)
- [ADR 0001](0001-seguimiento-recepcion.md) y [ADR 0002](0002-capacidad-y-plazos.md)

[maqueta]: ../maqueta/Maqueta-Honda-Desempeno-General.html
[inventario]: ../../specs/inventario_rediseno_maqueta.md
