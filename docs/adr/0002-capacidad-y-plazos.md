# ADR 0002 — Capacidad operativa y cumplimiento de plazos

**Estado:** Propuesta. **Fecha:** 2026-12-30.
La aprobación de esta actualización documental no acepta fórmulas ni umbrales
para implementación y mantiene abiertas las dudas de este ADR.

## Contexto y contraste

El [diagnóstico anterior][anterior], §1 y §4, menciona plazos de Recepción de
2–3 días y la sustitución de la antigua regla de despacho por N+1. No especifica
capacidades de 540/650 ni un indicador de producción independiente del plazo.
La nueva reunión diferencia expresamente capacidad y cumplimiento N+1.
*Fuente: reunión 2026-12-30, [T30], líneas 1781–1833; diagnóstico anterior
§1 y §4, sin fecha consignada.*

[TABLERO](../../specs/tablero/spec.md), R14 y §6.1, conserva metas manuales de
Local por componentes `2W`, `4W` y `OLVA`. Su §7.6 deja capacidad contractual
1700 y 95 % fuera del primer incremento. Las cifras de la reunión no sustituyen
estas metas ni resuelven D09 sobre fuera de fecha.

## Actualizaciones propuestas

| Ámbito | Cambio reportado y límite | Trazabilidad |
| --- | --- | --- |
| Capacidad Local | La explicación pasa de 1200 a 1700 líneas por aumento de personal. Es una actualización del valor usado en el ejemplo/visual comentado; el ETL ya contiene 1700. Falta fecha de vigencia y no se reescribe el histórico. | Fuente: reunión 2026-12-30, [T30], líneas 1721–1785; contraste técnico leído el 2026-12-30: `indicador_produccion.py`, línea 59. |
| Capacidad Recepción | La llamada corrige 550 a 540 para creación; reposición se sitúa en 650 líneas diarias. Son capacidades reportadas pendientes de contrato de cálculo y vigencia. | Fuente: reunión 2026-12-30, [T30], líneas 683–689, 823–851 y 1843–1857. |
| Plazo Local | Se reitera N+1, ya expresado en el diagnóstico anterior; no es un nuevo plazo confirmado con calendario. Vigencia, hora de corte, feriados y tratamiento de cierres tardíos siguen abiertos. | Fuente: reunión 2026-12-30, [T30], líneas 811–817 y 1813–1833; diagnóstico anterior §4. |

## Agregados propuestos

| Regla propuesta | Alcance y límite | Trazabilidad |
| --- | --- | --- |
| Capacidad y plazo independientes | Evaluar por separado producción frente a capacidad y entrega dentro de fecha. Cumplir capacidad no implica cumplir N+1, ni elimina el pendiente. | Fuente: reunión 2026-12-30, [T30], líneas 1789–1833 y 1931–1945. |
| Resumen diario de producción | Explicar apertura, carga creada, trabajo cerrado y saldo diario/final. La reunión remite al ETL para estos agregados; no demuestra una implementación nueva en Django. | Fuente: reunión 2026-12-30, [T30], líneas 1583–1651; contraste técnico leído el 2026-12-30: `indicador_produccion.py`, líneas 35–64. |
| Trabajo con carga superior a capacidad | La explicación considera suficiente alcanzar 1700 en Local aunque la apertura sea mayor. La evaluación con poca carga, los operadores y la carga añadida durante el día requieren definición antes de formular el indicador. | Fuente: reunión 2026-12-30, [T30], líneas 1653–1693 y 1767–1811. |
| Dependencia de reposición respecto de creación | Se propone estimar líneas de reposición desde creación con un factor cercano a 1,2 porque las líneas se generan durante el proceso. No se aprueba una fórmula ni un redondeo. | Fuente: reunión 2026-12-30, [T30], líneas 1843–1895 y 1953–1975. |
| Objetivo de Recepción | Se menciona superar el 95 %, sin identificar numerador, denominador o período del indicador. No se convierte en un umbral ejecutable. | Fuente: reunión 2026-12-30, [T30], líneas 441–449. |

## Contraste con el ETL anterior

El equivalente localizado es
[`src/etl/jobs/indicador_produccion.py`][etl], funciones `cargar_datos` y
`limpiar_transformar_datos`. La lectura estática del 2026-12-30 muestra:

- `cargar_datos`, líneas 18–26, consulta `tbl_despacho_3001` para usuario de
  embalaje `SPT%` o nulo. Ese universo no se equipara sin validación a los
  reales MP `3001` de TABLERO.
- `limpiar_transformar_datos`, líneas 35–64, agrupa `total_repuestos` por
  cierre y creación, acumula saldos y obtiene apertura del saldo anterior.
  Son DataFrames intermedios, aunque la reunión los llama vistas.
- La línea 59 calcula `trabajado_fecha > 1700 OR apertura < 1700`.

La última expresión difiere de «llegar a 1700» y puede dar conforme con poca
apertura aunque el trabajo sea insuficiente. Por ejemplo, con apertura 4000 y
trabajo 1700 da `0`, mientras la explicación considera ese caso dentro de
capacidad. Esta comparación es una evaluación directa de la expresión, sin
ejecutar el ETL ni verificar un corte SAP/PBIX. *Fuente: reunión 2026-12-30,
[T30], líneas 1789–1811; contraste técnico leído el 2026-12-30: [ETL][etl],
línea 59.* No hay una diferencia de implementación aprobada por este ADR.

## Contradicciones y dudas abiertas

| Pregunta | Evidencia necesaria | Origen de la duda |
| --- | --- | --- |
| ¿Cómo cuentan apertura, carga del día y trabajo con carga baja, alta o exactamente 1700? | Casos de control del mismo corte SAP/PBIX, con umbral, unidad, universo y operadores aceptados. | Fuente: reunión 2026-12-30, [T30], líneas 1653–1693 y 1767–1811; ETL, línea 59. |
| ¿Desde cuándo rigen 1700 y 540/650, y qué variaciones por dotación o fecha existen? | Confirmación operativa con fechas de vigencia. | Fuente: reunión 2026-12-30, [T30], líneas 847–851 y 1781–1785. |
| ¿El factor es 1,2 o la razón exacta 650/540? ¿Cómo se obtiene un entero y se aplica el límite? | Fórmula y controles para carga inferior, igual y superior a capacidad. `540 × 1,2 = 648`, mientras `650/540 ≈ 1,2037`. | Fuente: reunión 2026-12-30, [T30], líneas 1863–1917. |
| ¿Qué significa «si llegas a 150» en el ejemplo de 700 líneas de creación? | Aclaración de Operaciones; no corregir la transcripción a 650 por suposición. | Fuente: reunión 2026-12-30, [T30], líneas 1919–1927. |
| ¿Qué mide el 95 % y el umbral es estricto o inclusivo? | Nombre del indicador, fórmula, período, exclusiones y resultado esperado. | Fuente: reunión 2026-12-30, [T30], líneas 441–449. |
| ¿HUB tiene N+4 o N+5 y cómo se cuenta el plazo Local N+1? | Regla por circuito, vigencia, calendario, corte y casos de cierre tardío. | Fuente: reunión 2026-12-30, [T30], líneas 811–817 y 1813–1833. |
| ¿Recepción conserva el SLA genérico de 2–3 días o se evalúa contra fechas planificadas por pedido? | Calendario aceptado y ejemplos con distinto volumen y llegadas no previstas. | Fuente: reunión 2026-12-30, [T30], líneas 779–851; contraste: diagnóstico anterior §1. |
| ¿El saldo inicial del mes puede ser cero si existe arrastre? | Cierre del mes anterior y saldo de apertura confirmado. | Fuente: reunión 2026-12-30, [T30], líneas 1641–1643; contraste: ETL, líneas 55–57. |

El calendario y los hitos de Recepción se vinculan con
[ADR 0001](0001-seguimiento-recepcion.md). Ninguna duda se considera resuelta
por la existencia de estos documentos; las reglas futuras requieren el flujo
de specs y aprobación de AGENTS.md.

[T30]: <../fase_1/fuentes/ExplicacionHondaOperacion-2026-12-30 13-06-00.txt>
[anterior]: ../fase_1/fuentes/diagnostico_reunion_operaciones.docx
[etl]: ../fase_1/proyecto_anterior/Proyecto_ETL_fuente/src/etl/jobs/indicador_produccion.py
