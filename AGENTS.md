# Guía de trabajo para Honda Operación

## Contexto

Este repositorio contiene extractos SAP, un esquema SQL y un diagnóstico inicial en `docs/fase_1/`. Los documentos de esa carpeta distinguen hechos observados, hipótesis y preguntas pendientes. `data/`, `database/` y `docs/` están excluidos de Git por la configuración actual.

## Al trabajar en el proyecto

- Usar el proyecto anterior como base funcional. Antes de implementar una función, localizar su equivalente en el paquete anterior y reutilizar su lógica. Citar el script en la especificación, comparar resultados con el mismo caso y documentar las diferencias aprobadas. Consultar cualquier discrepancia pendiente antes de cambiar el comportamiento.

- Consultar la especificación del módulo en `specs/` y el diagnóstico de origen antes de modificar una regla operativa.
- Conservar la procedencia del dato, el archivo de origen y sus valores originales. Tratar códigos SAP, órdenes y otros identificadores como texto para conservar espacios y ceros iniciales cuando correspondan.
- Distinguir una conciliación numérica observada de una regla de negocio aprobada. Registrar las decisiones pendientes en la especificación correspondiente y avanzar con la lectura, validación y trazabilidad que sí estén definidas.
- Considerar que un código SAP puede corresponder a distintas personas en períodos diferentes y que una persona puede usar varios códigos. Atribuir actividad a una persona según la maestra vigente o una corrección confirmada para el corte correspondiente.
- Distinguir los códigos `SP` del personal directo de Honda y los `SPT` del personal de MP, según el informe de Operaciones. Conservar ambas categorías en los datos de origen y aplicar las exclusiones de productividad en el cálculo correspondiente.
- Al cambiar una transformación, actualizar la especificación y verificarla con un caso del corte analizado o con un ejemplo acordado con Operaciones. Informar qué quedó verificado y qué decisión sigue pendiente.

## Tareas revisables

- Dividir cada especificación en tareas numeradas con un resultado observable. Para cada tarea, indicar la fuente que sustenta el comportamiento, el alcance, las dependencias y un criterio de aceptación reproducible. Si dos resultados pueden revisarse por separado, definir dos tareas.
- Trabajar sobre la tarea acordada. Revisar el código existente y reutilizarlo cuando ya resuelva el requisito. Cada cambio debe corresponder a su criterio de aceptación. Registrar las mejoras ajenas al alcance como tareas futuras.
- Citar el archivo, la hoja o la confirmación de Operaciones que sustenta cada regla. Un conteo del piloto o una regla del ETL anterior dan evidencia de ese caso. Las reglas cuya vigencia siga abierta deben figurar como preguntas concretas en la especificación.
- Al presentar una tarea para revisión, indicar qué cambió, el resultado esperado y el observado, y cómo repetir la comprobación. Si falta evidencia para un criterio, dejarlo pendiente y avanzar con las partes verificables de la tarea.

## Decisiones e implementación

- No adivinar requisitos, reglas de negocio, significados de campos ni resultados esperados. Consultar primero la especificación y las fuentes disponibles. Si queda una decisión que afecte el alcance, el comportamiento observable, los datos o el criterio de aceptación, plantearla al usuario y esperar su respuesta antes de continuar con el trabajo que dependa de ella. Mientras tanto, se pueden completar las partes independientes ya acordadas.
- **KISS (mantenerlo simple).** Elegir la solución más directa que cumpla los criterios de aceptación y resulte fácil de leer, revisar y probar.
- **DRY (evitar duplicación).** Reutilizar la lógica existente cuando represente la misma regla. Mantener una sola implementación de esa regla y evitar abstracciones que mezclen comportamientos distintos.
- **YAGNI (implementar lo necesario hoy).** Añadir solo el código, las dependencias y la configuración que exige la tarea actual. Registrar las posibles mejoras como tareas futuras.

## Primer módulo

La especificación inicial está en `specs/productividad.md`. Los archivos `3001.xlsx` y `3005.XLSX` permiten trabajar en la captura y conciliación de actividad por código SAP. El libro de seguimiento recibido contiene una hoja `Base` con asignaciones de personal que requiere validar su vigencia y posibles conflictos antes de atribuir productividad a una persona.
