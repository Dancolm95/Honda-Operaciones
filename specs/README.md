# Organización de specs

## Regla general

- Una capacidad tiene una carpeta `specs/<capacidad>/` con `spec.md`,
  `plan.md` y `tasks.md`.
- `spec.md` es la única especificación vigente de esa capacidad. Define
  alcance, reglas, datos, criterios y dudas.
- `plan.md` describe la solución técnica y solo existe si la spec está aprobada
  y los bloqueos del corte están resueltos o excluidos.
- `tasks.md` solo existe si el plan está aprobado. Cada tarea tiene fuente,
  alcance, dependencias, criterio reproducible y «Hecho cuando».
- `historial.md`, cuando exista, conserva la versión anterior completa. No es
  normativo: sirve para trazabilidad y evidencia.
- La constitución es `constitucion.md`. Ninguna spec, plan o tarea puede
  contradecirla.

## Estados

| Estado | Significado |
| --- | --- |
| `borrador` | En elaboración; no habilita plan ni tareas. |
| `aprobada` | Confirmada explícitamente por el usuario o por Operaciones. Habilita el plan. |
| `aprobada técnicamente` | El usuario aprobó el plan; habilita las tareas. |
| `vigente` | Regla en uso para el alcance indicado, con evidencia registrada. |
| `bloqueada` | No se puede avanzar sin una decisión o un dato externo. |
| `cerrada` | Tarea con «Hecho cuando» cumplido y evidencia. |

Un estado no se infiere por la existencia de archivos ni por una implementación
que ya funcione.

## Capacidades

| Capacidad | Spec | Plan | Tareas | Estado | Próximo paso |
| --- | --- | --- | --- | --- | --- |
| PRODUCTIVIDAD | `productividad/spec.md` | `productividad/plan.md` | `productividad/tasks.md` | Spec v0.2 aprobada el 7-dic-2026; plan v0.2 aprobado técnicamente. P01–P14 y P15.1 verificadas; P15.2 y P15.3 en curso. | Cerrar P09.5 y P15.2; preparar y ejecutar la demo del 18. |
| MOVIMIENTOS | `movimientos/spec.md` | `movimientos/plan.md` | `movimientos/tasks.md` | Borrador con alcance aprobado. M01–M03a verificadas; M03b y M04 bloqueadas. | Obtener los datos de extracción SAP (M03b) y las reglas de Operaciones (M04). |

## Nomenclatura

- Capacidades en mayúsculas en la prosa: PRODUCTIVIDAD, MOVIMIENTOS.
- IDs de tarea estables: `P01…P15` para productividad y `M01…M04` para
  movimientos. No se renumeran al migrar.
- IDs de criterio: `C01…` dentro de cada spec.
- Fechas en formato `AAAA-MM-DD`; en prosa, `7 de diciembre de 2026`.
- Códigos SAP, órdenes y centros siempre como texto.

## Trazabilidad mínima

Cada regla cita al menos una fuente:

- archivo, hoja, fila o columna del corte;
- confirmación de Operaciones con fecha y autor;
- script y función del proyecto anterior;
- documento de `docs/fase_1/`.

Una tarea cita la regla o el criterio de la spec que cubre. Una evidencia cita
el comando y el resultado observado.

## Flujo de trabajo

```text
/sdd-flow <capacidad> "contexto"
/sdd-status <capacidad>
/sdd-spec <capacidad> "contexto"
/sdd-clarify <capacidad>
/sdd-plan <capacidad>
/sdd-tasks <capacidad>
/sdd-implement <capacidad> <tarea>
/sdd-validate <capacidad> <tarea>
/sdd-change <capacidad> "cambio"
```

Las instrucciones canónicas de cada fase están en `specs/proceso/fases/`. Los
comandos de OpenCode y los skills de Codex solo las invocan.

## Adaptadores

| Herramienta | Agentes | Invocación | Límite |
| --- | --- | --- | --- |
| OpenCode | `.opencode/agents/` | `/sdd-flow`, `/sdd-spec`, `/sdd-plan`, … | Permisos de edición y shell por agente. |
| Codex | `.codex/agents/` | Skills `.agents/skills/sdd-*/` | No hay permisos por archivo; el `.rules` bloquea `push`, `add -A`, `reset --hard` y `clean -fd`. |

El coordinador de OpenCode es `.opencode/agents/coordinator.md`: puede mantener
`memory.md` y delegar en planner, implementer y reviewer, pero no editar
producto ni ejecutar shell. En Codex, el hilo principal hace de coordinador con
el skill `sdd-flow`; `.codex/agents/coordinator.toml` queda disponible para una
delegación explícita.

En Codex, el proyecto debe confiar en la capa `.codex/` para que se apliquen las
reglas de shell. En OpenCode, los comandos se ejecutan en la sesión del agente
especializado, no en un subagente invisible.

El agente nunca hace push: el usuario confirma la tarea y publica.
