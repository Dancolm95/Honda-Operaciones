# Guía de trabajo para Honda Operación

## Contexto

Repositorio de la aplicación de Operaciones: extractos SAP, conciliación de
productividad, archivo de movimientos y documentación de las reglas. El flujo de
trabajo es SDD: constitución, spec, plan, tareas, implementación y validación.

## Lectura obligatoria

Antes de cualquier tarea funcional, lee:

1. `specs/constitucion.md` — fuentes de verdad, invariantes y puertas.
2. `specs/README.md` — capacidades, estados y convenciones.
3. `memory.md` — estado real y próximo paso.
4. La carpeta de la capacidad: `spec.md`, `plan.md`, `tasks.md` e `historial.md`.
5. Las fuentes citadas por la spec que sean relevantes.

`docs/fase_1/` contiene el diagnóstico y el código fuente del ETL anterior en
`docs/fase_1/proyecto_anterior/Proyecto_ETL_fuente/`. El `.rar` original sigue
siendo el artefacto canónico; los datos, credenciales y bases están fuera de
Git.

## Reglas de datos

- Códigos SAP, órdenes, posiciones y centros se tratan como texto: conservan
  espacios exteriores y ceros iniciales.
- Cada fila conserva archivo, hoja, fila, columna y huella cuando corresponda.
- El valor publicado por SAP y el valor calculado se guardan por separado.
- `SP` es personal directo de Honda y `SPT` personal de MP. Ambos se conservan
  en el origen; las exclusiones se aplican solo al indicador correspondiente.
- Un código SAP puede corresponder a personas distintas en períodos distintos.
  La atribución usa la maestra vigente del corte o una corrección confirmada.
  Una asignación ambigua no se atribuye por suposición.
- Una conciliación observada no es una regla aprobada para otro corte.
- Repetir una carga no duplica el origen ni altera los totales. Cada intento
  aceptado queda en el historial.
- No se completan fechas, asignaciones ni campos faltantes con valores de
  ejemplo.

## Proyecto anterior

`Proyecto_ETL.rar` contiene la lógica que se reutiliza. Antes de implementar una
función, localiza su equivalente en `Proyecto_ETL_fuente/`, cita el script y la
función en la spec o el plan, compara el comportamiento con el mismo caso y
documenta las diferencias y quién las aprobó. No copies su arquitectura ni sus
credenciales.

## Flujo SDD

Las instrucciones canónicas están en `specs/proceso/fases/`. Los comandos de
OpenCode (`.opencode/commands/`) y los skills de Codex (`.agents/skills/`) solo
las invocan.

El comando `/sdd-flow <capacidad>` conduce estas fases mediante un coordinador
que delega en los tres agentes, no implementa ni edita documento de producto y
se detiene en cada aprobación.

| Fase | Comando | Agente | Puerta |
| --- | --- | --- | --- |
| Flujo | `/sdd-flow <capacidad>` | coordinator | Siguiente fase segura; se detiene en cada aprobación. |
| Spec | `/sdd-spec <capacidad>` | planner | Borrador hasta aprobación explícita. |
| Revisión | `/sdd-clarify <capacidad>` | reviewer | Sin bloqueos del corte. |
| Plan | `/sdd-plan <capacidad>` | planner | Spec aprobada y bloqueos resueltos. |
| Tareas | `/sdd-tasks <capacidad>` | planner | Plan aprobado técnicamente. |
| Implementación | `/sdd-implement <capacidad> <tarea>` | implementer | Una tarea, árbol limpio, evidencia. |
| Validación | `/sdd-validate <capacidad> <tarea>` | reviewer | Veredicto independiente. |
| Estado | `/sdd-status <capacidad>` | reviewer | Solo lectura. |
| Cambio | `/sdd-change <capacidad> "cambio"` | planner | Primero la spec. |

Reglas:

- No se infiere una aprobación por la existencia de archivos.
- Una tarea bloqueada no se implementa.
- No se cambia la spec para que pase el código.
- Una sesión implementa una sola tarea y no adelanta la siguiente.
- Si falta una decisión, se detiene y se pregunta; no se convierte en supuesto.

## Implementación

- Antes de editar, `git status --porcelain` debe estar vacío. Si hay cambios
  ajenos, detente y repórtalos.
- Trabaja en `task/<capacidad>-<id>`. Si estás en `main`, créala desde un árbol
  limpio. No cambies de rama, no mergees y no hagas push.
- Implementa solo el alcance de la tarea aprobada.
- Añade o ajusta pruebas para la regla. Verifica conteos, totales, hashes y
  errores del «Hecho cuando».
- Usa las herramientas reales del proyecto:
  `.venv/bin/python src/manage.py test honda_operacion`.
- Marca la tarea como hecha solo si el criterio se cumple y hay evidencia. En
  `tasks.md` actualiza solo el estado y la evidencia de esa tarea; no cambies
  reglas, criterios ni el plan.

## Commits

- Ninguna tarea se cierra sin commit local.
- Commitea solo los archivos de la tarea con `git add -- <rutas>`; nunca
  `git add -A` ni `git add .`.
- Mensaje: `feat(<capacidad>): <ID> <resumen en imperativo>`, con cuerpo de
  evidencia (comandos, resultados, fecha). Para documentación:
  `docs(<capacidad>): ...`.
- **El agente no hace push, no usa `--force` y no reescribe commits
  publicados.** El push lo hace el usuario al confirmar la tarea.
- El merge a `main` lo hace el usuario, en lineal, tras la validación.

## Verificación

- Suite completa: `.venv/bin/python src/manage.py test honda_operacion`.
- Configuración local: `.venv/bin/python src/manage.py check`.
- Configuración de ensayo:
  `.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo`.
- Conteos de productividad:
  `python3 src/honda_operacion/productividad.py --data-dir data --detalle`.
- Lectura de movimientos:
  `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX`.

Declara qué quedó verificado y qué no. La evidencia con base temporal no
demuestra la integración real.

## Especificaciones y tareas

- Una sola `spec.md` vigente por capacidad.
- `plan.md` solo con spec aprobada; `tasks.md` solo con plan aprobado.
- Cada tarea indica fuente, alcance, dependencias, criterio reproducible y
  «Hecho cuando».
- Los IDs existentes (`P01…P15`, `M01…M04`) no se renumeran.
- Las mejoras ajenas al alcance se registran como tareas futuras.
- Las decisiones pendientes se registran como preguntas concretas con la fuente
  que falta y el bloqueo que producen.

## Estilo de código y comentarios

- Nombres claros y funciones pequeñas antes que comentarios.
- Comenta solo lo que no se deduce del código: una decisión, su motivo, un
  invariante, un límite del contrato o una advertencia real.
- No repitas en prosa lo que la línea ya dice ni añadas cabeceras de bloque por
  defecto.
- Los comentarios no sustituyen pruebas ni documentación.
