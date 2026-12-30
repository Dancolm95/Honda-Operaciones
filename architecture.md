# Arquitectura y evolución de Honda Operación

**Fecha:** 2026-12-30. **Estado:** referencia documental; las ampliaciones de
la reunión del 30-dic quedan como propuestas pendientes de validación operativa.
La autorización para documentarlas no aprueba reglas de negocio ni modifica
las specs aprobadas.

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
