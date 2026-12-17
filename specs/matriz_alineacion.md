# Matriz de alineación — diagnóstico de Operaciones

**Fecha de registro:** 2026-12-17
**Estado:** referencia de planificación entregada por Daniel. No es una spec de
capacidad ni una aprobación; las specs vigentes siguen siendo la fuente de las
reglas. Sirve para ordenar el avance visible y evitar presentar como cubierto lo
que sigue parcial o no cubierto.

| Requerimiento del diagnóstico | Estado | Evidencia / brecha |
| --- | --- | --- |
| 1. Ingesta limpia (CSV/Excel → base, ignorando formato visual/símbolos) | Parcial | INGESTA archiva el libro con SHA-256 y lee hojas sin interpretar formato; MOVIMIENTOS lee 3 archivos y conserva íconos. Pero consume el libro «Seguimiento» consolidado, no los 6 reportes crudos de SAP; LRF1, ZLP_99, ZLP_75, ZLP_55 quedan `por_confirmar` y no se procesan (INGESTA R11). Además MOVIMIENTOS conserva los íconos a propósito (R05), no los ignora. |
| 2. Control por timestamp + avance hora a hora + deltas ZLP75/ZLP55 | Parcial | Cada carga tiene fecha/hora (`importado_en`, `registrada_en`, `CargaOrigen`) y versionado por hoja; repetir no duplica (INGESTA R01/R05, MOVIMIENTOS R06). Falta: tabla de avance hora por hora, edición manual excepcional, y el cálculo automático de delta de exportación. ZLP_75/ZLP_55 no se publican (PANEL R05, INGESTA D03). La carga es manual por corte, no cada hora (INGESTA R09). |
| 3. Módulo de administración de usuarios (SPT ↔ código SAP por mes, múltiples códigos, TRIM) | No cubierto | PRODUCTIVIDAD resuelve Base del corte y compara sin espacios (R01/R05), y conserva versiones de Base (R09). Pero no hay pantalla editable ni modelo de asignación mensual; no hay soporte explícito de una persona con dos códigos (caso Yesenia 9680/9681). D01 (vigencia), D04 (ambiguos) y D07 (maestra versionada) siguen abiertas. |
| 4. Vistas diferenciadas: tablero diario en tiempo real + acumulado mensual | No cubierto | PANEL existe, pero es solo tarjetas de estado/enlaces y prohíbe explícitamente calcular indicadores (R06). INGESTA es consulta de libro en crudo. No hay % de meta, alertas SLA ni consolidado mensual. PRODUCTIVIDAD excluye «dashboard completo» de su alcance. |
| 5. Regla de despacho N+1 (reemplazo de <60 líneas mismo día) | No cubierto | No aparece en ninguna spec. Solo se menciona como pregunta pendiente en `docs/fase_1/07_hallazgos…` y `08_revision_codigo_anterior.md`. No hay spec de PENDIENTES/despacho. |
| 6. Los 6 reportes (LT22, ZLP70, LRF1, ZLP75, ZLP55, ZLP99) + Base | Parcial | INGESTA registra las 10 hojas. ZLP70 se procesa (productividad). LT22 solo como control de conteos, sin clasificar ni medir «Creación» (MOVIMIENTOS R10, M04 bloqueada). LRF1/ZLP99/ZLP75/ZLP55 solo consulta cruda. |

## Uso en PANEL v0.2

La pantalla «Estado de fuentes» de PANEL v0.2 (borrador) hace visible el estado
de las filas 1 y 6 con datos reales y etiquetas legibles; no afirma que las
filas 2, 3, 4 o 5 estén cubiertas ni publica indicadores.
