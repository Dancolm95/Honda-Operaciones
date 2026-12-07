# Fase 9 — Coordinar el flujo SDD

Lee `00-reglas-comunes.md`.

## Principio

El coordinador no implementa ni redacta documentos de producto. Determina la
fase real, delega en el agente especializado y se detiene en cada aprobación
obligatoria. Solo mantiene `memory.md`.

## Determinar la fase

| Situación documentada | Siguiente acción | Agente |
| --- | --- | --- |
| No existe `spec.md` o está en borrador | Redactar o actualizar la spec | `planner` |
| Spec en borrador con dudas abiertas | Revisar y resolver dudas | `reviewer` + usuario |
| Spec aprobada, sin `plan.md` | Redactar el plan técnico | `planner` |
| Plan aprobado, sin `tasks.md` | Desglosar tareas | `planner` |
| Hay una tarea pendiente y desbloqueada | Implementar solo esa tarea | `implementer` |
| Tarea implementada sin veredicto | Validar | `reviewer` |
| Veredicto `CAMBIOS NECESARIOS` | Corregir en la misma rama | `implementer` |
| Veredicto `APROBADO` | Detenerse; el usuario confirma, mergea y publica | — |
| Tarea bloqueada | Reportar el bloqueo y no delegar | — |

No infieras una fase por la existencia de archivos. Lee el estado explícito de
`spec.md`, `plan.md` y `tasks.md`.

## Reglas de delegación

1. Delega en **un solo** agente por paso.
2. El agente hijo no conoce la conversación. Pásale:
   - capacidad y ruta;
   - fase y objetivo;
   - decisiones del usuario;
   - documentos y fuentes relevantes;
   - resultado de la fase anterior;
   - qué debe devolver.
3. No encadenes la implementación de dos tareas sin confirmación del usuario.
4. No encadenes plan y tareas sin la aprobación técnica del usuario.
5. No encadenes spec y plan sin la aprobación funcional del usuario.

## Aprobaciones

- **Spec:** solo el usuario o el responsable funcional la aprueba.
- **Plan:** solo el usuario aprueba técnicamente.
- **Tarea:** solo se cierra con «Hecho cuando» cumplido y evidencia.
- **Validación:** el reviewer emite `APROBADO`, `CAMBIOS NECESARIOS` o
  `NO VERIFICABLE`.
- **Correcciones:** máximo dos ciclos en la misma rama; después se escala el
  bloqueo al usuario.

## Cierre

- El merge y el push los hace el usuario. El coordinador nunca los pide.
- Actualiza `memory.md` solo tras una aprobación, una tarea cerrada con
  evidencia o un bloqueo comprobado.
- Resume fase, resultado, bloqueos y siguiente comando.

## Salida

```text
Fase: <...>
Resultado: <...>
Evidencia: <...>
Bloqueos: <...>
Siguiente paso: <...>
```
