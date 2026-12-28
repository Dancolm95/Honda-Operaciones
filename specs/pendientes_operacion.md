# Pendientes del piloto y del inicio de Honda Operación

**24 de diciembre de 2026 · Para revisar con Daniel al retomar el proyecto.**

Estas siete observaciones provienen de las notas de Daniel sobre el uso de la
aplicación. El orden refleja el riesgo para el piloto y el impacto en el trabajo
diario de Alberto. Las propuestas y preguntas sirven para preparar las tareas
con OpenCode. Salvo el punto 1, quedan pendientes de aprobación; este registro
no autoriza cambios nuevos en el piloto.

**Seguimiento (24-dic-2026):** el punto 1 se definió como
[TABLERO T13](tablero/tasks.md#t13--respaldo-y-aplicación-de-0013-y-0014-al-piloto),
se aprobó y autorizó expresamente, se aplicó en el piloto original y recibió
[revisión independiente `APROBADO`](tablero/tasks.md#revisión-independiente-de-t13--24-dic-2026).
Quedan por definir los puntos 2–7; no se convierten en tareas aprobadas
por su presencia en esta lista. T13 no acreditó una carga horaria real
ni cerró T07.

## Prioridades propuestas

| Orden | Prioridad | Pendiente | Motivo |
| --- | --- | --- | --- |
| 1 | Crítica | Aplicar las dos migraciones pendientes del piloto | Las metas y las cargas horarias de Local dependen de ellas. |
| 2 | Crítica | Dar prioridad a Local, HUB y Recepción en el inicio y reforzar la identidad visual de MP | Alberto necesita reconocer el avance y las desviaciones de cada área al ingresar. |
| 3 | Alta | Ofrecer «Volver al inicio» tras cargar los crudos | El comprobante deja a Alberto sin una salida visible en un flujo que repite durante la jornada. |
| 4 | Alta | Aclarar «Resumen de datos cargados» | Los conteos actuales dificultan saber qué información está al día y qué falta. |
| 5 | Media | Revisar la utilidad de «Fuentes del último corte» | La tabla permite rastrear hojas del libro, pero puede confundirse con el estado de los crudos. |
| 6 | Media | Hacer que el logo de MP360 lleve al inicio | Facilita el regreso desde cualquier pantalla con sesión iniciada. |
| 7 | Baja | Revisar la ubicación de «Permisos» | La lista ocupa espacio en el inicio y las acciones disponibles ya reflejan el acceso de cada cuenta. |

## Qué aclarar antes de generar las tareas

### 1. Migraciones del piloto · TABLERO (resuelto por T13)

El 24-dic-2026 se consultó `django_migrations` con `sqlite3 -readonly`.
La última migración registrada de `honda_operacion` era `0012_parametro_factura`.
El código ya incluye `0013_metas_local` y `0014_conjuntos_horarios`. Las pruebas
en bases temporales no acreditan la integración en el piloto.

Al retomar, comprobar qué sigue pendiente. Tomar como referencia la
[verificación en copia y el respaldo de T06 y T06.1](tablero/tasks.md#resumen).
Prever respaldo recuperable, comprobación de datos previos y validación de
metas y cargas horarias en copia. La autorización anterior cubrió hasta
`0012`. Para escribir en el piloto se requiere autorización específica.

**Estado posterior:** Daniel autorizó específicamente `0013` y `0014` en
T13. El piloto llegó a `0014` con respaldo recuperable y revisión
independiente de conservación de los datos anteriores. El párrafo previo
describe el estado **antes** de T13, no un bloqueo vigente. No se cargaron
metas ni conjuntos horarios reales en esa tarea.

### 2. Inicio por áreas e identidad visual · PANEL y TABLERO

**Aprobación documental (28-dic-2026):** [PANEL v0.3](panel/spec.md) y
[TABLERO v0.6](tablero/spec.md) están **aprobadas expresamente**, con
[V03–V04](panel/tasks.md#inicio-por-áreas-v03--tareas-aprobadas)
y [T14](tablero/tasks.md#incremento-hub-diario-v06--tarea-aprobada).
V03 está integrada en `main` en `6d0c3c2` y cerrada por aceptación
expresa de Daniel el 28-dic-2026. Su acta final independiente queda
pendiente de incorporar. T14 sigue habilitada y V04 conserva sus
dependencias de revisión y merge. Daniel pidió
primero las tres áreas, Recepción diaria con los cinco crudos y HUB
diario desde su propio XLSX; admitió diferencias negativas. El
`HUB-21.XLSX` corregido suma 8368 y el del 22, 8366; ello permite
contrastar el −2 de `Hub!B5` sin aprobar otras fórmulas. Quedan por
confirmar una posible ampliación futura del acceso lector de HUB
y del cálculo fuera de días calendario consecutivos, y el diseño
visual con Alberto. La aprobación no autoriza escrituras en el piloto.

La anterior versión v0.2 de PANEL priorizaba el estado de fuentes;
v0.3 aprobó las tarjetas por áreas sin eliminar esos enlaces.
Local tiene una vista horaria T12
aprobada y mergeada según confirmación de Daniel, sin acta de revisión
independiente documentada. Recepción conserva su versión inicial y HUB
tiene un primer alcance diario aprobado, pendiente de implementar.

- ¿Qué dato o gráfico necesita ver Alberto primero en cada área? Para Local,
  considerar meta, proyección y real de la última hora cargada.
- ¿Qué debe ver cada perfil mientras HUB sigue pendiente o un área carece de
  datos? Respetar los accesos vigentes y distinguir «sin carga» de un cero real.
- ¿Qué lineamientos de MP deben guiar colores, tipografía y jerarquía visual?
  Revisar también el contraste entre indicadores, acciones y detalles secundarios.

### 3. Regreso después de cargar crudos · TABLERO

El [comprobante de carga](../src/honda_operacion/templates/carga_tablero.html)
muestra el resultado y vuelve a presentar el formulario. Dar a Alberto una
acción visible para volver al inicio sin reenviar los archivos. Confirmar si
también necesita abrir directamente el tablero del corte que acaba de cargar.

### 4. Resumen de datos cargados · PANEL

Definir qué debe poder comprobar Alberto de un vistazo. Una opción es mostrar
por área la fecha del corte, la hora de extracción cuando exista, los faltantes
y la acción disponible. Distinguir la hora de extracción de la de importación
y el corte diario de Recepción de las horas de Local. ¿Qué información necesita
seguir visible del libro, los cierres de Productividad y Movimientos?

### 5. Fuentes del último corte · PANEL e INGESTA

La tabla del [inicio actual](../src/honda_operacion/templates/acceso.html)
describe diez hojas del libro de seguimiento. No valida los cinco crudos de
cada hora de Local. Preguntar a Alberto en qué situaciones consulta esas hojas
y qué decisión toma con ellas. Según el uso, valorar mantener la tabla,
plegarla o trasladarla a una consulta secundaria conservando los enlaces y
la trazabilidad.

### 6. Logo de MP360 · Navegación compartida

El [encabezado](../src/honda_operacion/templates/mp360.html) presenta el logo
como imagen. Considerar un enlace al inicio accesible con teclado y con un
nombre claro. Se puede revisar junto con el punto 3, manteniendo el botón
explícito en el comprobante para que el regreso sea fácil de encontrar.

### 7. Permisos · PANEL

Confirmar si Alberto consulta esta lista en su trabajo diario o solo al revisar
una cuenta. Valorar moverla al perfil y mantener visible el rol. El cambio
propuesto afecta únicamente a la presentación. Conservar las restricciones de
consulta, carga y edición, y comprobar la vista de administrador y de lectores.

## Al retomar con OpenCode

Consultar el estado de [TABLERO](tablero/tasks.md) y
[PANEL](panel/tasks.md) antes de crear tareas. Para cada punto, revisar
si ya existe una tarea que lo cubra, resolver las preguntas aplicables y
registrar el alcance, las dependencias y el «Hecho cuando» en la capacidad
correspondiente. Enlazar aquí las tareas que se generen para seguir los siete
pendientes sin duplicarlos.
