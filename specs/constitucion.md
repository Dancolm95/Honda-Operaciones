# Constitución de Honda Operación

## Propósito

Construir y mantener la aplicación de Operaciones a partir de los reportes SAP,
la maestra de personal y las confirmaciones de Operaciones. Cada resultado debe
poder rastrearse hasta su archivo, fila y regla. Este documento fija las reglas
que ninguna spec, plan, tarea o implementación puede contradecir.

## Fuentes de verdad

En orden de precedencia:

1. **Los archivos de origen** de `data/` y `database/` tal como se recibieron.
   Se leen sin modificarlos y se conserva su contenido y su huella.
2. **Las confirmaciones de Operaciones** registradas con fecha, autor y alcance
   en la spec de la capacidad. Una confirmación de un corte no rige otro corte
   por inferencia.
3. **El proyecto anterior** `docs/fase_1/proyecto_anterior/Proyecto_ETL.rar` y su
   copia de lectura en `Proyecto_ETL_fuente/`. Es la base funcional que se
   reutiliza; no es una fuente de requisitos nuevos.
4. **El diagnóstico** de `docs/fase_1/*.md`, que documenta hechos observados,
   hipótesis y preguntas pendientes.
5. **Las specs vigentes** de `specs/<capacidad>/spec.md`, que traducen las
   fuentes anteriores en reglas y criterios verificables.

Si dos fuentes se contradicen, se registra la contradicción en la spec y se
detiene la parte afectada. No se resuelve por suposición.

## Reutilización del proyecto anterior

- Antes de implementar una función, localizar su equivalente en
  `Proyecto_ETL_fuente/`.
- Citar el script y la función en la spec o el plan que sustenta la regla.
- Comparar el comportamiento anterior con el caso actual, no solo con la
  lectura del código.
- Documentar las diferencias y quién las aprobó. Una diferencia no aprobada
  queda como pregunta abierta.
- No se copia el ETL anterior como arquitectura: se reutiliza su lógica cuando
  representa la misma regla y se adapta al modelo y a los controles actuales.
- El código anterior puede contener credenciales o datos locales. No se
  incorporan secretos, `.env`, bases ni archivos de datos al repositorio.

## Invariantes de datos

- **Identificadores como texto.** Códigos SAP, órdenes, posiciones y códigos de
  centro se conservan como texto, con espacios exteriores y ceros iniciales.
  La comparación puede usar una copia normalizada, pero el valor original se
  conserva.
- **Procedencia.** Cada fila conserva archivo, hoja, fila, columna cuando
  corresponda y huella del archivo. Un resultado sin procedencia no es
  verificable.
- **Original y calculado.** El valor publicado por SAP y el valor calculado se
  guardan por separado. Una corrección no sobrescribe el original.
- **Observado no es regla.** Una conciliación numérica de un corte demuestra ese
  corte; no autoriza una regla para otros períodos.
- **SP y SPT.** `SP` identifica personal directo de Honda y `SPT` personal de
  MP, según el informe de Operaciones. Ambos se conservan en el origen. Las
  exclusiones de Kits y de personal se aplican solo al indicador que
  corresponda y dejan motivo registrado.
- **Identidad personal.** Un código SAP puede corresponder a personas distintas
  en períodos distintos y una persona puede usar varios códigos. La atribución
  usa la maestra vigente para el corte o una corrección confirmada. Una
  asignación ambigua queda pendiente; no se atribuye actividad por parecido.
- **Idempotencia.** Repetir una carga del mismo contenido no duplica el origen
  ni altera los totales del cierre. Cada intento aceptado queda en el historial.
- **Versiones.** Un archivo corregido se conserva como versión nueva. La versión
  activa es única por cierre y centro. La anterior sigue consultable.
- **Sin datos inventados.** No se completan campos faltantes, fechas de
  extracción ni asignaciones con valores de ejemplo.

## Seguridad y acceso

- La autorización se valida en el servidor antes de leer, importar o activar.
  La interfaz puede reflejar capacidades, pero no es la autoridad.
- La clave de firma de sesiones vive en `database/.django_secret_key`, fuera de
  Git, o en `DJANGO_SECRET_KEY`. No se versionan credenciales.
- El piloto y el ensayo usan bases y cookies independientes. Una prueba no
  escribe en la base piloto salvo que la tarea lo indique y lo justifique.
- Los comandos locales de administración no sustituyen la autorización de la
  web.

## Verificación y evidencia

Una tarea solo se cierra con evidencia reproducible:

- comando ejecutado y resultado;
- conteos, totales y hashes esperados frente a los observados;
- pruebas automáticas que cubren la regla;
- archivos modificados y su relación con el criterio de aceptación;
- diferencias respecto del proyecto anterior, si las hay.

La evidencia con datos de ejemplo o con una base temporal demuestra el
contrato, no la integración real. Se declara qué quedó verificado y qué no.

## Flujo SDD y puertas

1. **Constitución.** Este documento.
2. **Spec.** Una sola `spec.md` vigente por capacidad. Nace en borrador y solo
   se marca aprobada con confirmación explícita del usuario o de Operaciones.
3. **Revisión de spec.** El reviewer detecta ambigüedades, contradicciones y
   dependencias. No inventa soluciones.
4. **Plan.** Solo se crea si la spec está aprobada y los bloqueos del corte
   están resueltos o excluidos. Describe módulos, datos, contratos, pruebas y
   reutilización del ETL anterior.
5. **Tareas.** Solo se crean desde un plan aprobado. Cada tarea tiene fuente,
   alcance, dependencias, criterio reproducible y «Hecho cuando».
6. **Implementación.** Una sola tarea por sesión, en su rama, con árbol limpio
   al iniciar. No se adelantan tareas ni se cambian reglas para que pase el
   código.
7. **Validación.** El reviewer recorre los criterios y emite `APROBADO`,
   `CAMBIOS NECESARIOS` o `NO VERIFICABLE`.
8. **Cierre.** El usuario confirma y hace el push. El agente no hace push.

Un borrador no se considera aprobado por la existencia de archivos, por un plan
previo ni por una implementación que ya funcione.

## Git y commits

- Ninguna tarea se cierra sin commit local.
- No se inicia una tarea con el árbol sucio. Si hay cambios ajenos, se detiene
  y se reporta.
- Una rama por tarea de código: `task/<capacidad>-<id>`.
- Se commitea con rutas explícitas; nunca `git add -A` ni `git add .`.
- El mensaje sigue `feat(<capacidad>): <ID> <resumen en imperativo>` para
  código, y `docs(<capacidad>): ...` para documentación.
- **El agente no hace push, no usa `--force` y no reescribe commits
  publicados.** El push lo hace el usuario al confirmar la tarea.
- El merge a `main` lo hace el usuario, en lineal, tras la validación.

## Decisiones pendientes

Una decisión que afecte alcance, regla, dato o criterio de aceptación se
registra como pregunta concreta en la spec, con la fuente que falta y el
bloqueo que produce. Mientras siga abierta:

- no se convierte en supuesto;
- la tarea dependiente queda bloqueada;
- se puede avanzar en las partes independientes ya acordadas.

## Glosario mínimo

| Término | Significado |
| --- | --- |
| Corte | Fecha y conjunto de archivos que representan la actividad de un período. |
| Cierre | Resultado conciliado de un corte, con fecha operativa y procedencia. |
| Reporte | Extracto SAP 3001 o 3005 leído desde un XLSX. |
| Seguimiento | Libro de Operaciones con la hoja `Base` y los totales por código. |
| Versión | Copia conservada de un reporte para un cierre y centro. |
| Activar | Elegir la versión que sustenta el resultado de un centro. |
| Kits | Área excluida del indicador de producción, con motivo registrado. |
| Bloqueo | Decisión o dato externo que impide cerrar una tarea con evidencia. |
