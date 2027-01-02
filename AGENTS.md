# Guía de trabajo para Honda Operación

## Contexto

Repositorio de la aplicación de Operaciones: extractos SAP, conciliación de
productividad, archivo de movimientos y documentación de las reglas. El
diagnóstico y el código del ETL anterior viven en `docs/fase_1/`; el `.rar`
original sigue siendo el artefacto canónico y los datos, credenciales y bases
quedan fuera de Git.

## Reparto de herramientas

| Herramienta | Hace | No hace |
| --- | --- | --- |
| OpenCode | Planifica, redacta `spec.md` y `tasks.md`, revisa y reporta estado. | Implementar ni editar código. |
| Codex | Implementa una sola tarea aprobada, con pruebas y commit local. | Planificar, editar specs ni hacer push. |
| Compartido | `AGENTS.md`, `memory.md` y `specs/`. | — |

El handoff entre ambos es `tasks.md`: allí constan el alcance, las dependencias,
el «Hecho cuando» y la evidencia.

## Fuentes de verdad

1. `AGENTS.md` — este documento: reglas, herramientas y verificación.
2. `specs/<capacidad>/spec.md` — objetivo, reglas, criterios, dudas y enfoque
   técnico en `## 7. Enfoque técnico`.
3. `specs/<capacidad>/tasks.md` — tareas, estado, evidencia y bloqueos.
4. `memory.md` — estado real y próximo paso.
5. `specs/hoja_de_ruta.md` — calendario y avance de la entrega.
6. `specs/archivo/` — historial y evidencia ya cerrados; no se editan salvo
   para corregir enlaces.
7. `docs/maqueta/Maqueta-Honda-Desempeno-General.html` — referencia versionada
   de navegación, jerarquía e interacción del rediseño. Sus cifras, nombres,
   fechas, archivos y el selector `Vista de maqueta` son ejemplos y **no** son
   datos, reglas ni permisos aprobados. El
   [inventario de rediseño](specs/inventario_rediseno_maqueta.md) y el
   [ADR 0003](docs/adr/0003-rediseno-maqueta.md) enmarcan su uso.

Una sola `spec.md` vigente por capacidad. Si una regla cambia, primero se
actualiza la spec y la spec vuelve a borrador hasta su aprobación explícita.

## Reglas de datos

- Códigos SAP, órdenes, posiciones y centros son texto: conservan espacios
  exteriores y ceros iniciales.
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
  ejemplo. Si falta una decisión, se detiene y se pregunta.

## Reutilización del ETL anterior

Antes de implementar una función, localiza su equivalente en
`docs/fase_1/proyecto_anterior/Proyecto_ETL_fuente/`. Cita el script y la
función en la spec, compara el comportamiento con el mismo caso y documenta las
diferencias y quién las aprobó. No copies su arquitectura ni sus credenciales.

## Flujo de trabajo

1. **OpenCode `/sdd-spec <capacidad>`** — redacta o actualiza `spec.md` y
   `tasks.md`. Si cambia una regla, la spec queda en borrador.
2. **Aprobación del usuario** — ninguna spec se considera aprobada por la
   existencia del archivo.
3. **Codex `sdd-implement`** — implementa una sola tarea pendiente y
   desbloqueada, añade pruebas, registra evidencia en `tasks.md` y hace commit
   local. Si la tarea es de interfaz, contrasta la pantalla con la sección de la
   maqueta que cita la tarea y registra esa verificación; no copia sus datos de
   ejemplo ni el selector `Vista de maqueta`.
4. **OpenCode `/sdd-review <capacidad> [tarea]`** — revisa la spec o valida la
   tarea con veredicto `APROBADO`, `CAMBIOS NECESARIOS` o `NO VERIFICABLE`.
   En tareas de interfaz comprueba que la sección de la maqueta citada esté
   implementada, que no se hayan introducido datos/permisos de ejemplo y que
   las funciones conservadas mantengan prueba de acceso. La aprobación de una
   spec no sustituye la revisión de cada tarea.
5. **Usuario** — hace el merge lineal y el push al confirmar la tarea.

`/sdd-status <capacidad>` retoma el trabajo: informa fase, bloqueos y próximo
paso sin editar archivos. Una tarea bloqueada no se implementa, y cada sesión
implementa una sola tarea.

## Git

- Los documentos (`AGENTS.md`, `memory.md`, `specs/`) viven en `main`.
- El código se trabaja en `task/<capacidad>-<id>`, creada desde un árbol limpio.
- Antes de editar, `git status --porcelain` debe estar vacío. Si hay cambios
  ajenos, detente y repórtalos.
- Commitea con rutas explícitas: `git add -- <rutas>`. Nunca `git add -A`,
  `git add .` ni `git commit -a`.
- El agente no hace push, no usa `--force` y no reescribe commits publicados.
- No se cambia de rama, no se mergea y no se adelanta la tarea siguiente.

Mensaje de código: `feat(<capacidad>): <ID> <resumen en imperativo>`, con un
cuerpo que registre comandos, resultados y fecha. Para documentación:
`docs(<capacidad>): ...`.

## Verificación

Ejecuta las comprobaciones que correspondan a la tarea y declara qué quedó
verificado y qué no:

```bash
.venv/bin/python src/manage.py test honda_operacion
.venv/bin/python src/manage.py check
.venv/bin/python src/manage.py check --settings=honda_operacion.settings_ensayo
PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX
```

La evidencia con base temporal no demuestra la integración real. La base piloto
solo se lee, salvo que una tarea lo justifique.

**Verificación contra la maqueta (tareas de interfaz):** cada tarea debe citar
la sección o interacción de `docs/maqueta/Maqueta-Honda-Desempeno-General.html`
que implementa y declarar cómo se verificó (pruebas Django de vista/permisos y
contraste en navegador o renderizado equivalente). La verificación debe
comprobar jerarquía, estados vacíos/pendientes, acciones permitidas y que no se
publican cifras, operarios, archivos ni fechas de ejemplo. Si la tarea retira
componentes, debe evidenciar además que no quedan enlaces ni funciones
huérfanas. La maqueta no autoriza escrituras en el piloto ni cambios de
permisos por sí sola.

## Estilo de código y comentarios

- Nombres claros y funciones pequeñas antes que comentarios.
- Comenta solo una decisión, su motivo, un invariante, un límite del contrato o
  una advertencia real; no repitas en prosa lo que la línea ya dice.
- Los comentarios no sustituyen pruebas ni documentación.
- Los IDs existentes (`P01…P15`, `M01…M04`) no se renumeran. Las mejoras ajenas
  al alcance se registran como tareas futuras.
