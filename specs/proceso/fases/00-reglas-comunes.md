# Reglas comunes de las fases SDD

## Lectura obligatoria

Antes de actuar, lee:

1. `AGENTS.md`
2. `specs/constitucion.md`
3. `specs/README.md`
4. `memory.md`
5. La carpeta de la capacidad: `spec.md`, `plan.md`, `tasks.md` e `historial.md`
   si existen.
6. Las fuentes citadas por la spec que sean relevantes para la fase.

## Coordinación

`/sdd-flow` conduce las fases mediante un coordinador que solo mantiene
`memory.md` y delega en planner, implementer y reviewer. El coordinador no
edita producto, no ejecuta shell y no encadena implementación de varias tareas.

## Puertas

- Una spec en `borrador` no habilita el plan.
- Un plan sin aprobación técnica no habilita tareas.
- Una tarea bloqueada no se implementa.
- Una tarea solo se cierra si su «Hecho cuando» se cumple con evidencia.
- No se infiere una aprobación por la existencia de archivos, por un plan
  previo ni por una implementación que ya funcione.

## Prohibiciones

- No inventar reglas, significados de campos, fechas ni resultados esperados.
- No convertir una duda abierta en supuesto.
- No cambiar la spec para que pase el código.
- No hacer `git push`, `--force` ni reescribir commits publicados.
- No usar `git add -A` ni `git add .`.
- No mezclar dos tareas en una sesión.

## Evidencia

Toda verificación se reporta con:

- comando ejecutado;
- resultado observado;
- conteos, totales o hashes esperados frente a los observados;
- archivos modificados;
- fecha.

## Si falta una decisión

Detente. Explica:

1. qué decisión falta;
2. qué fuente la aportaría;
3. qué tarea o criterio bloquea;
4. qué partes independientes sí se pueden completar.

No avances sobre la parte bloqueada.
