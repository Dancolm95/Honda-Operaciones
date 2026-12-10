# Tareas — PANEL

**Spec:** [`spec.md`](spec.md), versión 0.1, aprobada el 10 de diciembre de
2026; el enfoque técnico está en [`spec.md#7-enfoque-técnico`](spec.md#7-enfoque-técnico).
**Estado:** V01 implementada y verificada en SQLite temporal el 10-dic-2026.
Revisión pendiente. El piloto aún necesita `0008` para la tarjeta de Movimientos.

## Resumen

| ID | Resultado | Depende de | Hecho cuando | Estado / evidencia |
| --- | --- | --- | --- | --- |
| V01 | Inicio con tarjetas de todos los módulos | I03b, M06 | Tras el ingreso se ven las tarjetas de Productividad, Libro, Movimientos, Pendientes, Packing, Exportación y Áreas; con estado real, enlaces y `por_confirmar`. | [x] Implementada y verificada en SQLite temporal. Revisión pendiente. |

## Tarea abierta

### V01 — Inicio con tarjetas de todos los módulos

- [x] Implementada y verificada en SQLite temporal. Revisión pendiente.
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
- **Evidencia del 10-dic-2026**
  - Rama `task/panel-V01` creada desde `main` limpio (`3b29a38`). La vista de
    inicio reutiliza `base.html` y `productividad.css`. Las tarjetas consultan
    los reportes activos del último cierre, las hojas vigentes del último corte
    y los archivos de movimientos archivados con la fecha del más reciente.
  - `.venv/bin/python src/manage.py test honda_operacion.test_panel honda_operacion.test_consulta_movimientos.MigracionMovimientosTests -v 2`
    pasó 8 pruebas en SQLite en memoria. Cubrió sesión y permisos, tarjetas y
    enlaces, datos cargados y vacíos, fallos de consulta y la migración del permiso.
    Los enlaces abrieron las siete hojas del último corte en la consulta existente.
  - `.venv/bin/python src/manage.py test honda_operacion` pasó las 98 pruebas en
    SQLite en memoria. `manage.py check` pasó con la configuración local y con
    `--settings=honda_operacion.settings_ensayo`. `git diff --check` pasó.
  - `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`
    leyó los tres archivos y reportó 392, 1.866 y 1.773 filas, respectivamente.
  - `migrate honda_operacion 0008` se probó desde `0007` en un archivo SQLite
    temporal. El operador preexistente recibió `ver_movimientos`, vio las siete
    tarjetas y obtuvo HTTP 200 en la consulta de Movimientos. Por indicación de
    Daniel, el piloto quedó sin escrituras. El respaldo, la migración y la
    verificación del permiso en el piloto siguen pendientes.
- **Bloqueo:** ninguno; aplican los valores por defecto de D01–D04.

## Reglas de cierre

- V01 no se implementa antes de I03b y M06.
- Las tarjetas no publican totales no aprobados.
- La suite completa debe seguir pasando.
