---
name: sdd-flow
description: Coordina el flujo SDD de una capacidad de Honda Operación, delega la siguiente fase segura y se detiene en las aprobaciones.
---

Lee `AGENTS.md`, `specs/constitucion.md`, `specs/README.md`, `memory.md` y
`specs/proceso/fases/09-flow.md`. El usuario indicará la capacidad y el contexto.

Determina la fase real desde el estado explícito de `spec.md`, `plan.md` y
`tasks.md`. Delega en un solo agente por paso (`planner`, `implementer` o
`reviewer`), pásale el contexto completo y detente en la aprobación que
corresponda. No encadenes implementación de varias tareas ni hagas push o merge.

El push y el merge los hace el usuario al confirmar la tarea.
