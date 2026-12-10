# Tareas — PANEL

**Spec:** [`spec.md`](spec.md), versión 0.1, aprobada el 10 de diciembre de
2026; el enfoque técnico está en [`spec.md#7-enfoque-técnico`](spec.md#7-enfoque-técnico).
**Estado:** V01 pendiente. I03b y M06 están verificadas; el piloto necesita
`0008` para la tarjeta de Movimientos. La spec está aprobada.

## Resumen

| ID | Resultado | Depende de | Hecho cuando | Estado / evidencia |
| --- | --- | --- | --- | --- |
| V01 | Inicio con tarjetas de todos los módulos | I03b, M06 | Tras el ingreso se ven las tarjetas de Productividad, Libro, Movimientos, Pendientes, Packing, Exportación y Áreas; con estado real, enlaces y `por_confirmar`. | [ ] Pendiente. |

## Tarea abierta

### V01 — Inicio con tarjetas de todos los módulos

- [ ] Pendiente
- **Fuente:** `spec.md` R01–R08 y C01–C05; decisión de Daniel del
  10-dic-2026.
- **Alcance:** extender la vista de inicio para mostrar tarjetas con datos
  reales, estado, enlaces y etiquetas. Reutiliza `base.html` y
  `productividad.css`. Incluye la preparación del piloto: respaldo,
  `migrate honda_operacion 0008` y verificación de `ver_movimientos`.
- **No incluye:** indicadores, clasificación, pantallas nuevas de módulos ni
  administración de usuarios.
- **Depende de:** I03b, M06 y `0008` aplicada; las decisiones D01–D04 de la
  spec.
- **Hecho cuando:** tras el ingreso se ven las tarjetas de PRODUCTIVIDAD,
  Libro, Movimientos, Pendientes, Packing, Exportación y Áreas; Productividad,
  Libro y Movimientos muestran datos reales o «Sin cargar» (Movimientos con
  `ver_movimientos`); Pendientes, Packing, Exportación y Áreas enlazan a su
  hoja con `por_confirmar`; sin sesión se pide ingreso; sin permiso, la tarjeta
  no se muestra.
- **Evidencia:** pendiente.
- **Bloqueo:** ninguno; aplican los valores por defecto de D01–D04.

## Reglas de cierre

- V01 no se implementa antes de I03b y M06.
- Las tarjetas no publican totales no aprobados.
- La suite completa debe seguir pasando.
