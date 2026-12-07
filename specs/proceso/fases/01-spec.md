# Fase 1 — Elaborar o actualizar la spec

Lee `00-reglas-comunes.md`.

## Entrada

Capacidad y contexto adicional del usuario.

## Procedimiento

1. Comprueba si existe `specs/<capacidad>/spec.md`. Es la única spec vigente:
   actualízala, no crees una versión paralela.
2. Contrasta las fuentes citadas. Si una fuente no está disponible, dilo y no
   la completes por suposición.
3. Identifica las decisiones funcionales pendientes que afectan al corte y
   pregúntalas al usuario. No las resuelvas.
4. Redacta o actualiza `spec.md` con las secciones de
   `specs/plantillas/spec.md`: objetivo, alcance y exclusiones, actores,
   fuentes, reglas, datos y validaciones, criterios verificables, dudas e
   historial de cambios.
5. Mantén el estado `borrador` hasta que el usuario o el responsable funcional
   confirme la aprobación.
6. No crees `plan.md`, `tasks.md` ni código.

## Salida

Rutas modificadas, estado de la spec, decisiones aplicadas, dudas abiertas y el
siguiente punto de aprobación.
