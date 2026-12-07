# Memoria de continuidad

**Última actualización:** 2026-12-07

Bitácora para retomar el trabajo. No sustituye la constitución, las specs, los
planes ni las tareas. Se actualiza solo después de un avance verificado o de un
bloqueo comprobado.

## Estado actual

- Se adoptó el flujo SDD: constitución, índice, plantillas, fases y adaptadores.
- La línea base del piloto quedó en Git con dos commits locales:
  `8082015` (identidad visual y P13.2) y `d8a97cb` (MOVIMIENTOS M02–M03a).
- Proceso versionado: `458b5c1` (AGENTS, diagnóstico y fuente del ETL),
  `0692963` (constitución, plantillas y memoria) y `cf2db74` (migración de
  PRODUCTIVIDAD y MOVIMIENTOS).
- `AGENTS.md`, los ocho documentos de `docs/fase_1/` y el código fuente del ETL
  anterior están versionados. El `.rar`, los datos y las credenciales siguen
  fuera de Git.
- PRODUCTIVIDAD y MOVIMIENTOS tienen `spec.md`, `plan.md`, `tasks.md` e
  `historial.md`. La spec de productividad está aprobada (v0.2, 7-dic-2026) y su
  plan aprobado técnicamente; la de movimientos es borrador con alcance
  aprobado.
- P15.3 — Demostración del 18 quedó creada con sus subtareas. La demo usa los
  datos ya cargados y Alberto conduce.
- Adaptadores listos: OpenCode en `.opencode/agents` y `.opencode/commands`;
  Codex en `.codex/agents`, `.agents/skills` y `.codex/rules`. Las reglas de
  Codex se probaron con `codex execpolicy check` (`git push` y `git add .`
  bloqueados; `git status` permitido).
- El coordinador SDD quedó en `.opencode/agents/coordinator.md` y en
  `.codex/agents/coordinator.toml`; se invoca con `/sdd-flow` o con el skill
  `sdd-flow`. Solo mantiene `memory.md`, delega en planner, implementer y
  reviewer, y no edita producto ni ejecuta shell.
- La suite completa pasa: `.venv/bin/python src/manage.py test honda_operacion`
  ejecuta 35 pruebas. `manage.py check` pasa en configuración local y de ensayo.
- El 7-dic-2026 Daniel verificó el ingreso con `AlbertoMP-H` en el puerto 8000.
  P09.5 sigue pendiente del reinicio de Django y de comprobar que la sesión
  continúa activa.

## Próximo paso

Cerrar P09.5 y P15.2. Para P15.2, agendar con Alberto una carga de repetición
idempotente del día 2, consulta y revisión de la corrección. Después, preparar el
backup y el guion de la demo del 18. M03b y M04 siguen bloqueadas; no se
implementan hasta que lleguen los datos o las reglas externas.

## Bloqueos conocidos

- **P15.2:** pendiente la sesión con Alberto. Se hará una carga de repetición
  idempotente, consulta y revisión de la corrección. La base no registra todavía
  qué hizo Alberto.
- **M03b:** faltan fecha, hora, zona y parámetros de extracción SAP.
- **M04:** faltan reglas de Operaciones sobre roles, estados, filtros y
  equivalencia de categorías del ETL anterior con ZLP70.
- **Productividad, otros cortes:** faltan la vigencia de las asignaciones de
  `Base`, otras exclusiones de Kits y un total de control aprobado.

## Reglas de actualización

- Registrar solo avances con evidencia: comando ejecutado, resultado y fecha.
- Enlazar la spec, tarea o commit de origen; no copiar requisitos completos.
- No declarar una spec aprobada sin confirmación explícita del usuario.
- No declarar una tarea cerrada si su «Hecho cuando» no se cumplió.
