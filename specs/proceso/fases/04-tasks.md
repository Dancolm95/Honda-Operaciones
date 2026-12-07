# Fase 4 — Desglosar el plan en tareas

Lee `00-reglas-comunes.md`.

## Puerta

La spec y el plan deben estar aprobados. Si no lo están, o si el plan no cubre
los criterios, detente y explica qué falta.

## Procedimiento

1. Escribe `specs/<capacidad>/tasks.md` según `specs/plantillas/tasks.md`.
2. Conserva los IDs existentes; no renumeres.
3. Ordena por dependencia. Cada tarea indica:
   - fuente que la sustenta;
   - alcance y exclusiones;
   - dependencias;
   - «Hecho cuando» reproducible;
   - evidencia esperada.
4. Incluye tareas bloqueadas como bloqueadas, con la decisión o el dato que
   falta. No las ocultes ni las marques como pendientes simples.
5. Separa las mejoras ajenas al alcance como tareas futuras.
6. No empieces la implementación.

## Salida

Ruta de `tasks.md`, número de tareas, tareas bloqueadas y siguiente tarea
habilitada.
