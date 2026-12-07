# Fase 5 — Implementar una sola tarea

Lee `00-reglas-comunes.md`.

## Puerta

1. La spec y el plan deben estar aprobados.
2. La tarea debe existir, estar pendiente y tener sus dependencias completas.
3. `git status --porcelain` debe estar vacío. Si hay cambios ajenos, detente y
   repórtalos sin tocarlos.
4. Trabaja en `task/<capacidad>-<id>`. Si estás en `main`, créala desde un
   árbol limpio. Si la rama es de otra tarea, detente.

## Procedimiento

1. Implementa solo el alcance de la tarea. No adelantes la siguiente.
2. Añade o ajusta pruebas para la regla. Usa las herramientas del proyecto:
   `.venv/bin/python src/manage.py test ...`.
3. Verifica los conteos, totales, hashes y errores del «Hecho cuando».
4. Si una regla parece incorrecta, detente y repórtalo. No cambies la spec para
   que pase el código.
5. Marca la tarea como hecha solo si el criterio se cumple y hay evidencia.
   En `specs/<capacidad>/tasks.md` actualiza únicamente el estado y la evidencia
   de esa tarea; no cambies reglas, criterios ni el plan.
6. Commitea solo los archivos de la tarea con rutas explícitas:
   `git add -- <rutas>` y `feat(<capacidad>): <ID> <resumen en imperativo>`.
7. Reporta rama, hash, `git status --porcelain` vacío y evidencia.
8. Actualiza `memory.md` solo al cerrar con evidencia o al registrar un bloqueo.
9. No hagas merge ni push.

## Salida

Tarea y criterios cubiertos, archivos modificados, comandos y resultados,
desviaciones, hash del commit y bloqueo si quedó pendiente.
