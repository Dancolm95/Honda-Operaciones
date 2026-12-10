# Memoria de continuidad

**Última actualización:** 2026-12-10

Bitácora para retomar el trabajo. No sustituye `AGENTS.md`, las specs ni las
tareas. Se actualiza solo después de un avance verificado o de un bloqueo
comprobado.

## Estado actual

- El proceso SDD quedó simplificado a dos herramientas. OpenCode planifica,
  redacta `spec.md` y `tasks.md`, revisa y reporta estado; Codex implementa una
  sola tarea con pruebas y commit local. El handoff es `tasks.md`.
- El plan técnico de PRODUCTIVIDAD y MOVIMIENTOS se fusionó en
  `## 7. Enfoque técnico` de cada `spec.md` (v0.3). Los historiales quedaron en
  `specs/archivo/` y la guía del ensayo en `specs/ensayo_productividad.md`.
- La línea base del piloto quedó en Git con dos commits locales:
  `8082015` (identidad visual y P13.2) y `d8a97cb` (MOVIMIENTOS M02–M03a).
- Proceso versionado: `458b5c1` (AGENTS, diagnóstico y fuente del ETL),
  `0692963` (primer proceso SDD y memoria) y `cf2db74` (migración de
  PRODUCTIVIDAD y MOVIMIENTOS).
- `AGENTS.md`, los ocho documentos de `docs/fase_1/` y el código fuente del ETL
  anterior están versionados. El `.rar`, los datos y las credenciales siguen
  fuera de Git.
- PRODUCTIVIDAD tiene `spec.md` v0.4 aprobada (R09 por hoja y enlace con
  INGESTA) y `tasks.md` con P16–P17. MOVIMIENTOS tiene `spec.md` v0.4 aprobada
  para M05/M06 (`LT22` como control y consulta web) y `tasks.md`. Las versiones
  v0.3 siguen registradas en el historial de cada spec.
- P15.3 — Demostración del 18 quedó **cancelada** el 10-dic-2026 por decisión
  del cliente. La prioridad es entregar funcionalidad visible, no una
  simulación.
- El 10-dic-2026 se redactaron y aprobaron los borradores de INGESTA y PANEL,
  y el cambio de PRODUCTIVIDAD/MOVIMIENTOS. Orden visible: I01, I02, I03a,
  I03a.1, I03b, M06, V01; después P16–P17, I04 y Pendientes/Packing.
- I01, I02, I03a, I03b y M06 quedaron verificadas, aprobadas y mergeadas a
  `main` el 10-dic-2026 (commits `e9e334b`, `8eb6ca8`, `7e86090`, `ff77873`,
  `77d4ad6`, `7606429`, `b63f618` y `d49faba`). I03a.1 cargó el piloto por la
  web: `0007`, 2 orígenes, 5 eventos, 20 hojas y 20 vigencias; 2.872/2.834
  filas; los 2 cierres, 5 reportes y 3 movimientos siguen intactos. La consulta
  del libro está en `spec.md` v0.2; M06 leyó los 3 archivos de movimientos sin
  escribir. La suite completa tiene 91 pruebas. `0008` sigue pendiente en el
  piloto.
- Adaptadores: OpenCode en `.opencode/agents` (`planner`, `reviewer`) y
  `.opencode/commands` (`sdd-spec`, `sdd-review`, `sdd-status`); Codex en
  `.codex/agents/implementer.toml`, `.agents/skills/sdd-implement` y
  `.codex/rules`. Las reglas de Codex se probaron con `codex execpolicy check`
  (`git push` y `git add .` bloqueados; `git status` permitido).
- La suite completa pasa: `.venv/bin/python src/manage.py test honda_operacion`
  ejecuta 47 pruebas. `manage.py check` pasa en configuración local y de ensayo.
- El 7-dic-2026 Daniel confirmó que, tras reiniciar Django en el puerto 8000,
  la sesión de `AlbertoMP-H` siguió activa y `/cierres/` cargó sin nuevo
  ingreso; P09.5 quedó cerrada.

## Próximo paso

Aplicar `0008` al piloto con respaldo y verificar que `AlbertoMP-H` recibe
`ver_movimientos`; después implementar V01 — Inicio con tarjetas. I03b y M06
están verificadas y mergeadas. V01 agrega las tarjetas de Pendientes, Packing,
Exportación y Áreas, y deja el inicio con datos reales y `por_confirmar`.
P15.2 sigue pendiente solo de registro; P15.3 está cancelada. M03b y M04 siguen
bloqueadas; M05 queda pendiente.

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
