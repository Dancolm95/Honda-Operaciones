---
name: sdd-implement
description: Implementa una sola tarea aprobada de Honda Operación con pruebas, evidencia y commit local sin push.
---

Lee `AGENTS.md`, `specs/<capacidad>/spec.md` y `specs/<capacidad>/tasks.md`
antes de actuar. El usuario indicará la capacidad y la tarea.

Comprueba que la spec esté aprobada, que la tarea esté pendiente y con
dependencias completas. No empieces con el árbol sucio.

Implementa solo esa tarea y sus pruebas; actualiza únicamente el estado y la
evidencia en `tasks.md`. No edites `spec.md` ni `memory.md`. Trabaja en
`task/<capacidad>-<id>`, commitea solo los archivos de la tarea con
`git add -- <rutas>` y no hagas push ni merge.
