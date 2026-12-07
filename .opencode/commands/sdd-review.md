---
description: SDD · Revisar la spec o validar una tarea sin editar archivos
agent: reviewer
subagent: false
---
Capacidad: `specs/$1/`. Tarea opcional: $2

Si no se indica tarea, revisa `specs/$1/spec.md` contra `specs/$1/tasks.md` y
las fuentes citadas. Si se indica, valida esa tarea con el diff de la rama
contra `main` y su «Hecho cuando».

No edites archivos, no corrijas defectos y no infieras aprobaciones. Emite
`APROBADO`, `CAMBIOS NECESARIOS` o `NO VERIFICABLE` con evidencia.
