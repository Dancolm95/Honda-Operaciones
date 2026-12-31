# ADR 0001 — Seguimiento mensual de Recepción

**Estado:** Propuesta. **Fecha:** 2026-12-30. **Actualización:** 2026-12-31.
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

## Aclaraciones de Alberto

| Tema | Aclaración operativa | Trazabilidad |
| --- | --- | --- |
| Referencia inicial | Alberto sigue la facturación desde el primer plan, cuando aún puede faltar la orden de compra. El seguimiento puede empezar con la factura. | Fuente: Alberto, [A31], registro 2026-12-31, línea 1. |
| Fechas del plan | Alisson comunica el inicio y el fin previstos de cada plan o contrato. Estas fechas sirven para planificar el trabajo. | Fuente: Alberto, [A31], registro 2026-12-31, línea 2. Identificación de Alisson en la reunión 2026-12-30, [T30], líneas 779–785. |
| Correcciones del mes | Alberto suele recibir cuatro o cinco correcciones mensuales por retrasos, cambios de fechas o incorporación de pedidos y clientes. La frecuencia es orientativa. | Fuente: Alberto, [A31], registro 2026-12-31, líneas 5–6. |

## Actualizaciones propuestas

| Cambio | Alcance propuesto | Trazabilidad |
| --- | --- | --- |
| Identificación de ZLP55 | Documentar su uso reportado en Recepción frente a la etiqueta de Exportación del diagnóstico. La equivalencia exacta con `RESUMEN EXPORTACION` y sus variantes queda pendiente. | Fuente: reunión 2026-12-30, [T30], líneas 531–587; diagnóstico anterior §2. |
| Referencia de avance | La explicación utiliza diferencia contra el día anterior. Validar su correspondencia con R09 antes de cambiar la referencia aprobada al corte anterior más cercano. | Fuente: reunión 2026-12-30, [T30], líneas 543–573; contraste: TABLERO R09 y §6.2. |

## Agregados propuestos

| Regla propuesta | Alcance y límite | Trazabilidad |
| --- | --- | --- |
| Seguimiento mensual por factura | Usar la factura como referencia inicial, aun si falta la orden de compra. Vincular el avance de cada pedido cuando se valide su relación con la factura y ZLP55. | Fuente: Alberto, [A31], registro 2026-12-31, línea 1. Reunión 2026-12-30, [T30], líneas 591–611. |
| Hitos y avance | Distinguir el inicio y fin previstos del plan o contrato de las fechas reales de cada pedido. Registrar estado y avance diario cuando se conozca el vínculo. | Fuente: Alberto, [A31], registro 2026-12-31, línea 2. Reunión 2026-12-30, [T30], líneas 575–587 y 619–651. |
| Control diario de reposición | Contrastar la reposición con ZLP70 del día y conservar la fecha operativa explícita. La reunión observa que la fecha no está visible en el extracto revisado; no acredita por sí sola una fecha para los archivos existentes. | Fuente: reunión 2026-12-30, [T30], líneas 651–685. |
| Actualización con cada corrección | Cada vez que Alberto entregue un plan corregido, actualizar el plan vigente de Recepción con las fechas modificadas y los pedidos o clientes nuevos. Usar las fechas actualizadas para el seguimiento de plazos del [ADR 0002](0002-capacidad-y-plazos.md). | Fuente: Alberto, [A31], registro 2026-12-31, líneas 5–7. |

## Contradicciones y dudas abiertas

| Pregunta | Evidencia necesaria | Origen de la duda |
| --- | --- | --- |
| ¿Qué variante de ZLP55 corresponde a Recepción y cómo se vincula con `RESUMEN EXPORTACION`? | Extracto del mismo corte y parámetros SAP confirmados. | Fuente: reunión 2026-12-30, [T30], líneas 531–587; contradicción con diagnóstico anterior §2. |
| ¿Qué campo identifica la factura entre versiones y cómo se relaciona con pedidos y órdenes de compra? | Un ejemplo de factura inicial y su corrección, con el vínculo posterior a la orden de compra. | Fuente: Alberto, [A31], registro 2026-12-31, línea 1. Contraste con TABLERO §6.2. |
| ¿Cada corrección trae el plan completo o solo los cambios? ¿Cómo se tratan las filas ausentes? | Dos versiones consecutivas y el resultado esperado para una factura omitida, otra reprogramada y una nueva. | Fuente: Alberto, [A31], registro 2026-12-31, líneas 5–7. |
| ¿Dónde se registran la llegada y el inicio y fin reales de cada pedido? | Un caso con fechas del plan y evidencia de ejecución, incluidos los datos manuales. | Fuente: Alberto, [A31], registro 2026-12-31, línea 2. Reunión 2026-12-30, [T30], líneas 575–587 y 619–651. |
| ¿Quién reparte la carga diaria y cómo la ajusta al recibir una corrección? | Un ejemplo de reprogramación con varios pedidos en las mismas fechas. | Fuente: Alberto, [A31], registro 2026-12-31, líneas 2 y 5–7. Reunión 2026-12-30, [T30], líneas 835–845. |
| ¿La diferencia diaria exige el día calendario anterior o admite el corte anterior disponible? | Un caso con día faltante y resultado aceptado por Operaciones. | Fuente: reunión 2026-12-30, [T30], líneas 543–573; contraste: TABLERO R09. |

Las capacidades y el factor creación/reposición se examinan en
[ADR 0002](0002-capacidad-y-plazos.md). Este ADR no define tablas físicas,
migraciones ni cambios en cargas o fórmulas vigentes. La ampliación requiere
resolver las dudas y seguir el flujo de aprobación de specs de AGENTS.md.

## Respuestas de Alberto (A31)

Extractos del mensaje de Alberto compartido en el chat. El 2026-12-31 es la
fecha de registro. La numeración corresponde a los extractos de este apartado.

1. «el plan inicial que ella me envía me pasa la facturación, más todavía no tiene definida una orden de compra, entonces siempre tomo directamente la facturación como tal.»
2. «Ella me da tanto la fecha de inicio como la fecha de fin de cada plan, de cada contrato.»
3. «Ajá, local, sí, termina su N es N más uno, tiene que terminar al día siguiente. Cortan todos los días a las 5 de la tarde y hay que terminarlo antes del siguiente día a las 5 de la tarde.»
4. «En HUB, lo cortan todo antes del mediodía y se suma hasta cuatro a cinco días.»
5. «En recepción, sí, tiene que seguir la fecha del plan»
6. «durante el mes me pasan como cuatro o cinco corregidos o correcciones, porque como toda planificación, a veces va a tener retraso, entonces las fechas se mueven o ingresan pedidos nuevos o clientes nuevos.»
7. «esa planificación de recepción se debe de hacer algo para que se actualice cada vez que uno le pase el plan actualizado.»

[A31]: #respuestas-de-alberto-a31
[T30]: <../fase_1/fuentes/ExplicacionHondaOperacion-2026-12-30 13-06-00.txt>
[anterior]: ../fase_1/fuentes/diagnostico_reunion_operaciones.docx
