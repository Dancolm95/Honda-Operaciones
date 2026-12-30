# ADR 0001 — Seguimiento mensual de Recepción

**Estado:** Propuesta. **Fecha:** 2026-12-30.
La aprobación de esta actualización documental no constituye aceptación de la
decisión ni cambia las specs aprobadas.

## Contexto y contraste

El [diagnóstico anterior][anterior], §2, describe ZLP55 como resumen de
Exportación por códigos del plan mensual. La nueva reunión lo identifica como
reporte de Recepción y explica que su descarga no permite conocer de manera
fiable creación o llegada física del pedido. Es información reportada, sin
verificación adicional en SAP. *Fuente: reunión 2026-12-30, [T30], líneas
531–587; diagnóstico anterior §2, sin fecha consignada.*

[TABLERO](../../specs/tablero/spec.md), R09 y §6.2, ya contempla Recepción:
plan, avanzado y pendiente desde `RESUMEN EXPORTACION`, creación por diferencia
contra el corte anterior más cercano, reposición MP de ambos centros y una
tabla por factura con parámetros `LC`, tipo y observaciones. Por tanto, el
seguimiento propuesto amplía ese alcance; no parte de una ausencia total de
planificación ni demuestra que pedido, factura y OC sean equivalentes.

## Actualizaciones propuestas

| Cambio | Alcance propuesto | Trazabilidad |
| --- | --- | --- |
| Identificación de ZLP55 | Documentar su uso reportado en Recepción frente a la etiqueta de Exportación del diagnóstico. La equivalencia exacta con `RESUMEN EXPORTACION` y sus variantes queda pendiente. | Fuente: reunión 2026-12-30, [T30], líneas 531–587; diagnóstico anterior §2. |
| Procedencia del calendario | Registrar que Alberto dice recibir de Alisson un calendario mensual con fechas por pedido y ajustes según llegadas. La distribución diaria se discute con Alberto; la responsabilidad final de cada fecha y ajuste sigue abierta. | Fuente: reunión 2026-12-30, [T30], líneas 779–807 y 835–845. |
| Referencia de avance | La explicación utiliza diferencia contra el día anterior. Validar su correspondencia con R09 antes de cambiar la referencia aprobada al corte anterior más cercano. | Fuente: reunión 2026-12-30, [T30], líneas 543–573; contraste: TABLERO R09 y §6.2. |

## Agregados propuestos

| Regla propuesta | Alcance y límite | Trazabilidad |
| --- | --- | --- |
| Registro mensual por pedido | Relacionar un registro de seguimiento con ZLP55 mediante un identificador de pedido validado. No se define todavía una clave física ni se sustituye la tabla vigente por factura. | Fuente: reunión 2026-12-30, [T30], líneas 591–611. |
| Hitos y avance | Registrar inicio, fin, estado y avance diario por pedido. Distinguir fechas planificadas de reales queda sujeto a validar qué representa cada campo; no completar fechas ausentes por inferencia. | Fuente: reunión 2026-12-30, [T30], líneas 575–587 y 619–651; invariante de faltantes: AGENTS.md, «Reglas de datos». |
| Control diario de reposición | Contrastar la reposición con ZLP70 del día y conservar la fecha operativa explícita. La reunión observa que la fecha no está visible en el extracto revisado; no acredita por sí sola una fecha para los archivos existentes. | Fuente: reunión 2026-12-30, [T30], líneas 651–685. |
| Revisión del plan | Contemplar ajustes por cambios de llegada y pedidos aéreos no previstos. La mecánica de reparto y aprobación de cambios queda por definir. | Fuente: reunión 2026-12-30, [T30], líneas 799–807 y 835–845. |

## Contradicciones y dudas abiertas

| Pregunta | Evidencia necesaria | Origen de la duda |
| --- | --- | --- |
| ¿Qué variante de ZLP55 corresponde a Recepción y cómo se vincula con `RESUMEN EXPORTACION`? | Extracto del mismo corte y parámetros SAP confirmados. | Fuente: reunión 2026-12-30, [T30], líneas 531–587; contradicción con diagnóstico anterior §2. |
| ¿Pedido, factura y OC tienen relación uno a uno o múltiple? | Un pedido trazado en ZLP55, planificación vigente y reporte diario. | Fuente: reunión 2026-12-30, [T30], líneas 599–631; contraste: TABLERO §6.2 por factura. |
| ¿Qué fechas son de llegada, inicio y fin; cuáles son reales y cuáles planificadas? | Calendario mensual y un caso con ingreso manual de Alberto. | Fuente: reunión 2026-12-30, [T30], líneas 575–587, 779–807 y 835–845. |
| ¿Quién propone y quién confirma fechas, reparto diario y cambios? | Validación conjunta del calendario y de un ajuste por llegada no prevista. | Fuente: reunión 2026-12-30, [T30], líneas 721–731, 779–807 y 835–845. |
| ¿La diferencia diaria exige el día calendario anterior o admite el corte anterior disponible? | Un caso con día faltante y resultado aceptado por Operaciones. | Fuente: reunión 2026-12-30, [T30], líneas 543–573; contraste: TABLERO R09. |

Las capacidades y el factor creación/reposición se examinan en
[ADR 0002](0002-capacidad-y-plazos.md). Este ADR no define tablas físicas,
migraciones ni cambios en cargas o fórmulas vigentes. La ampliación requiere
resolver las dudas y seguir el flujo de aprobación de specs de AGENTS.md.

[T30]: <../fase_1/fuentes/ExplicacionHondaOperacion-2026-12-30 13-06-00.txt>
[anterior]: ../fase_1/fuentes/diagnostico_reunion_operaciones.docx
