# Memoria de continuidad

**Última actualización:** 2026-12-07

Bitácora para retomar el trabajo. No sustituye la constitución, las specs, los
planes ni las tareas. Se actualiza solo después de un avance verificado o de un
bloqueo comprobado.

## Estado actual

- Se adoptó el flujo SDD: `specs/constitucion.md`, `specs/README.md`,
  plantillas y fases en `specs/proceso/fases/`.
- La línea base del piloto quedó en Git con dos commits locales:
  `8082015` (identidad visual y P13.2) y `d8a97cb` (MOVIMIENTOS M02–M03a).
- `AGENTS.md`, los ocho documentos de `docs/fase_1/` y el código fuente del ETL
  anterior están versionados. El `.rar`, los datos y las credenciales siguen
  fuera de Git.
- La suite completa pasa: `.venv/bin/python src/manage.py test honda_operacion`
  ejecuta 35 pruebas.

## Próximo paso

Completar la migración de PRODUCTIVIDAD y MOVIMIENTOS a
`specs/<capacidad>/{spec,plan,tasks}.md` conservando `historial.md`. Después,
confirmar con el usuario el estado de aprobación de la spec de productividad.

## Bloqueos conocidos

- **P15.2:** faltan las observaciones de Alberto y el detalle de consulta y
  activación. Daniel comunicó que el flujo fue validado, pero la base no
  registra qué hizo Alberto.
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
