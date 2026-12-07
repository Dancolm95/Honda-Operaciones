# Fase 6 — Validar una tarea

Lee `00-reglas-comunes.md`. No modifiques archivos.

## Procedimiento

1. Revisa el diff de la rama de la tarea contra `main`
   (`git diff main...HEAD`) y el commit que la cierra.
2. Recorre cada criterio de aceptación y cada regla de la tarea. Relaciona
   regla, evidencia, resultado y archivo/línea.
3. Ejecuta las pruebas disponibles. Declara las que no pudiste ejecutar.
4. Comprueba:
   - que no se modificó la spec para acomodar el código;
   - que el alcance no se amplió;
   - que no hay datos de ejemplo convertidos en reglas;
   - que no se hizo push ni merge;
   - que el árbol queda limpio.
5. Emite un veredicto: `APROBADO`, `CAMBIOS NECESARIOS` o `NO VERIFICABLE`.
6. Para cada hallazgo bloqueante, indica archivo y línea, requisito afectado,
   evidencia y resultado esperado. Separa las sugerencias no bloqueantes.

## Salida

Veredicto, hallazgos, pruebas ejecutadas y criterios no verificables.
