# Plan de avance de Honda Operación

## Punto de partida

El piloto de productividad en Django completó P01 a P07. El cierre del 2 de diciembre de 2026 está guardado en SQLite local y tiene 55 filas trazables. Las cuatro actividades MP suman 1388 en 27 filas de 3001 y 1054 en 19 filas de 3005, en línea con el seguimiento de Operaciones. El piloto reconoce cargas repetidas, conserva versiones y permite confirmar una corrección desde la terminal. [Evidencia de productividad](productividad/spec.md)

P08 quedó verificada con el cierre del 3 de diciembre. Sus 42 filas MP coinciden con el seguimiento y suman 1324 en 3001 y 901 en 3005. El cierre del día 2 se conservó íntegro.

P09 y P10 quedaron verificadas en el piloto local. El usuario confirmó el ingreso con la cuenta provisional, la visualización del rol y los permisos y los resultados de la carga web. Al repetir la carga se conservaron las dos versiones originales y sus totales. El 4 de diciembre el usuario revisó y aprobó la consulta P11. P12 incorpora el historial y la activación de versiones SAP desde la web. Pasó las pruebas de integración en una base temporal. Quedan pendientes los lineamientos visuales de MP, la cuenta definitiva y el entorno de entrega. [Especificación](productividad/spec.md)

## Objetivos

**Primera entrega propuesta.** Alberto entra como administrador, importa los reportes de 3001 y 3005 para una fecha operativa, revisa las incidencias y los totales, y puede confirmar una versión corregida. Cada resultado se puede rastrear hasta su archivo y fila. La entrega se acepta con el cierre piloto y un segundo cierre contrastado con Operaciones en el entorno acordado.

**Objetivo del proyecto.** Ampliar la aplicación para que Operaciones consulte los indicadores acordados a partir de los reportes SAP, con historial, trazabilidad y una interfaz que siga los lineamientos de MP. Despacho, pendientes, movimientos y el dashboard completo requieren su propio alcance y casos de control. Su inclusión en la fecha de entrega se confirma con el responsable del proyecto. [Hallazgos sobre los datos y las reglas pendientes](../docs/fase_1/07_hallazgos_y_preguntas_pendientes.md)

## Viernes 4 de diciembre

Se completaron la ficha y la validación del segundo cierre. El usuario verificó el historial de P12. El ensayo automático P13.1 pasó con ambos días en una base temporal. Daniel realizará la [validación interna P13.2](ensayo_productividad.md) sin esperar la reunión prevista en el calendario original. Queda por confirmar si el 18 se espera una demostración local o una aplicación accesible para él.

## Lunes 7 de diciembre

Daniel completó los diez pasos del ensayo interno P13.2 en la base de prueba. Confirmó 1061 como total MP de 3005 al activar la corrección y volvió al original de 1054. Las 30 pruebas automáticas pasaron. La [guía](ensayo_productividad.md) registra los bloqueos, las versiones, las diferencias SAP y el estado final de los cierres. Daniel confirmó que la entrega del 18 será una demostración en su Mac. El piloto local conserva los dos cierres, las cuatro versiones originales activas y la cuenta provisional `AlbertoMP-H` con su rol. Django pasó `check` y tiene las cuatro migraciones del módulo aplicadas. La identidad visual de FormularioMP se aplicó y se revisó en las pantallas locales. La [preparación técnica P15.1](archivo/productividad_historial.md#p15--ensayo-de-la-entrega-local-con-alberto) comprobó las cuatro vistas del piloto. Daniel eligió el puerto 8000 con la base piloto y la cuenta provisional para el ensayo con Alberto. El 7 de diciembre comunicó que Alberto validó el flujo. El piloto registra una carga repetida y otra con corrección de 3005, actualmente inactiva. Faltan sus observaciones y los resultados de consulta y activación para cerrar el registro de P15.2.

## Miércoles 10 de diciembre

El cliente canceló la simulación del 18 y pidió priorizar funcionalidad visible.
La entrega deja de ser una demo y pasa a ser un bloque de pantallas usables:
inicio con tarjetas, consulta del libro de seguimiento y consulta de movimientos.
Quedaron redactados los borradores de INGESTA, PANEL, PRODUCTIVIDAD v0.4
(R09 por hoja) y MOVIMIENTOS v0.4 (`LT22` como control y consulta web). Fueron
aprobados por Daniel el 10-dic-2026. El orden visible propuesto es I01, I02,
I03a, I03a.1, I03b, M06 y V01; P16–P17 van después. P15.3 queda cancelada. I01,
I02, I03a, I03b y M06 quedaron verificadas y mergeadas el 10-dic-2026
(`e9e334b`, `8eb6ca8`, `7e86090`, `ff77873`, `77d4ad6`, `7606429`, `b63f618`
y `d49faba`). I03a.1 cargó el piloto por la web: `0007`, 2 orígenes, 5 eventos,
20 hojas y 20 vigencias. La consulta quedó en `spec.md` v0.2. La migración
`0008` se aplicó al piloto el mismo día a las 16:43 (Lima), con respaldo
`database/respaldo_pre_0008.sqlite3`; su estado se verificó el 11-dic. El
siguiente paso fue V01.

El calendario siguiente se conserva como referencia histórica; la fecha del 18
ya no es una demostración.

## Jueves 11 de diciembre

V01 se mergeó a `main` en `6ac27a5` (fast-forward a las 11:02) y se revisó
formalmente con veredicto `APROBADO`. La revisión encontró un bloqueo
documental: la evidencia decía que `0008` seguía pendiente en el piloto. La
lectura de solo lectura confirmó que `0008` está aplicada desde el 10-dic a las
16:43 (Lima), con respaldo previo, y que `ver_movimientos` está en el grupo y en
`AlbertoMP-H`. El piloto conserva 2 orígenes, 5 eventos, 20 hojas, 20 vigencias,
3 archivos de movimientos, 2 cierres y 5 reportes. El acta corregida está en
[`panel/tasks.md`](panel/tasks.md#revisión-formal--11-dic-2026). La suite pasó
98 pruebas.

Se contrastó el diagnóstico de Operaciones con las specs, el código y los
archivos del piloto. El resultado está en
[`brechas_diagnostico.md`](brechas_diagnostico.md). Lo esencial: los
fundamentos de datos y trazabilidad están alineados; la ingesta de crudos, el
avance por corte u hora y los deltas están cubiertos a medias; la administración
mensual de usuarios, los dashboards con indicadores y la regla N+1 no existen.
La prioridad es acordar con Operaciones la fuente, la frecuencia y el modo de
captura. Esa decisión condiciona I03b.1, P16, P17 y las specs de Pendientes,
Packing, Exportación, Áreas y dashboard. I03b.1 no se definió y la spec de
INGESTA sigue en v0.2 aprobada. I04 y M05 no dependen de esa decisión.

El siguiente paso es confirmar con Operaciones la fuente y la frecuencia de
captura antes de definir I03b.1. *(Superado el 14-dic-2026: ver la jornada
siguiente.)*

## Lunes 14 de diciembre

Daniel decidió corregir la consulta del libro **antes de P16** y no esperar la
decisión de fuente y frecuencia. El alcance es el completo: representación
legible tomada del formato que declara el propio XLSX, separación en bloques y
ajuste de lectura. La fuente del formato es el XLSX, sin mapas por hoja.

INGESTA pasó a [`spec.md`](ingesta/spec.md) v0.3 (R12, R13, C10, C11, D08 y
D09) y [`tasks.md`](ingesta/tasks.md) registra I03b.1 (formatos) e I03b.2
(bloques y secciones). Daniel aprobó la v0.3 el mismo 14-dic-2026, así que ambas
quedan habilitadas: I03b.1 primero y I03b.2 tras su merge. D-A sigue abierta para
la ingesta de crudos y el avance por hora, y condiciona el contenido de P16/P17;
no la presentación de la consulta.

El mismo 14-dic-2026 Daniel pidió simplificar la consulta: una sola
representación por celda, sin desplegable de «Valor original», también en `LT22`,
con búsqueda por el valor original o el formateado. La v0.4 de INGESTA fue
**aprobada** el mismo día y registra I03b.3, que se implementa después del merge
de I03b.2.

## Jueves 17 de diciembre

I04 quedó integrada en `main` (`cc5b073`, `6825460`) y cerrada con veredicto
`APROBADO`. El versionado por hoja conserva la historia de cada corte y las
repeticiones completan el catálogo heredado de I01 conservando las vigencias
existentes. `0009` se verificó en una copia del piloto y queda pendiente de
aplicar a su base original. M05 sigue pendiente y D-A continúa abierta.
[Revisión de cierre de I04](ingesta/tasks.md#revisión-de-cierre-de-i04--17-dic-2026).

## Martes 22 de diciembre

TABLERO v0.4 quedó aprobado explícitamente por Daniel el 21-dic-2026.
T01–T03 se revisaron `APROBADO` y quedaron en `main`. T04 (`46dfc6a`)
ya estaba en `main` al revisarse; recibió veredicto `APROBADO` y
confirmación explícita de Daniel el 22-dic-2026. La revisión reejecutó
155 pruebas y ambos checks sin incidencias.
[Evidencia y acta](tablero/tasks.md#revisión-de-t04--22-dic-2026).
El MVP queda cerrado a nivel de tareas. Para la puesta en marcha se
identificaron los responsables de D02; queda verificar la integración en
una copia de la base piloto. No se han aplicado migraciones ni cargas de
TABLERO al piloto original.
Daniel solicitó separar ambos asuntos: [T05](tablero/tasks.md#t05--responsable-de-los-parámetros-d02)
registra la decisión operativa de D02 y
[T06](tablero/tasks.md#t06--verificación-de-integración-en-copia-del-piloto)
verifica la integración en una copia aislada. Luego confirmó que Alberto
(`AlbertoMP-H`) mantiene el plan de Local y los parámetros por factura;
Ricardo (`RicardoMP360`) y Anderson, dueño (`AndersonMP360`), solo consultarán
Local y Recepción con cuentas propias. D02 quedó registrada en la spec sin
cambiar las reglas de acceso. [T07](tablero/tasks.md#t07--habilitación-de-cuentas-de-operación-y-lectura)
separa la habilitación de cuentas de la decisión y de la verificación.
T05 recibió revisión documental `APROBADO`. T06 se ejecutó en copia aislada
y su revisión dio `APROBADO` para ese alcance, no para el despliegue real.
Daniel aprobó explícitamente el alcance de T07 el 22-dic-2026, pero no
autorizó escribir en el piloto original: antes de habilitar cuentas allí
se requieren respaldo y migraciones en un paso separado y autorizado y,
después, permiso específico para modificar las cuentas.
En esa misma fecha, Daniel aprobó
[T06.1](tablero/tasks.md#t061--respaldo-y-migraciones-del-piloto-original)
como paso previo y autorizó el respaldo y las migraciones pendientes en
`productividad_piloto.sqlite3`. La tarea se ejecutó: respaldo conservado,
7 migraciones aplicadas y datos anteriores intactos. La revisión independiente
emitió `APROBADO`, confirmado explícitamente por Daniel. Después Daniel
autorizó específicamente la escritura de cuentas de T07 en el piloto
original. T07 aún no se ejecutó; no se autorizaron cargas de XLSX ni
parámetros operativos.

## Calendario original hasta la entrega

La meta es el **viernes 18 de diciembre de 2026**. El plan reserva **54 horas en nueve jornadas de seis horas**, incluida la entrega. El 8 y el 9 son feriados nacionales en Perú y se dejan fuera del cálculo. Si decides trabajarlos, aportan hasta 12 horas de margen. [Calendario oficial de feriados](https://www.gob.pe/feriados)

| Fecha | Trabajo | Resultado que se puede revisar |
| --- | --- | --- |
| Vie 4 | Preparar el segundo cierre, precisar las entradas de carga y acordar el alcance del 18. Solicitar los lineamientos de MP. | Solicitud del corte y del control enviada o lista para compartir. Entorno y alcance de entrega por confirmar si quedan abiertos. |
| Lun 7 | Habilitar la fecha operativa y los archivos como entradas. Aplicar la maestra y las reglas que correspondan al corte recibido. | Prueba del piloto y carga de una segunda fecha. Si están los archivos reales, contrastar los dos cierres con sus controles. |
| Jue 10 | Habilitar el acceso de Alberto y comprobar su permiso para importar y confirmar versiones. | Caso de acceso autorizado y caso de intento de carga sin ese permiso. |
| Vie 11 | Conectar la carga web con el flujo de Django que ya concilia y guarda. | Alberto puede cargar un cierre y ver el resultado o un mensaje que indique el archivo o campo con problema. |
| Lun 14 | Mostrar el resumen por fecha y centro, las incidencias de asignación y la procedencia de las filas. Aplicar los lineamientos de MP disponibles a esa vista. | Los resultados de la pantalla se pueden contrastar con el control de los dos cierres. |
| Mar 15 | Mostrar las versiones y permitir que Alberto confirme cuál queda activa. | Una corrección registrada se puede revisar y activar. El resumen cambia para su centro y la versión anterior sigue disponible. |
| Mié 16 | Ensayar el flujo completo con Alberto en el entorno acordado. | Alberto completa un caso de carga, consulta y corrección. Sus observaciones quedan registradas. |
| Jue 17 | Corregir observaciones prioritarias, repetir las pruebas afectadas y dejar lista la versión de entrega. | Versión lista para presentar, con pasos de uso y resultados de conciliación. |
| Vie 18 | Presentar la primera entrega y compartir las instrucciones de uso. | Flujo demostrado con evidencia de las pruebas y pendientes acordados para el siguiente incremento. |

Como pauta para cada jornada, reservar cuatro horas para la tarea, una para comprobarla y una para ajustes o coordinación. Si el plazo obliga a recortar, priorizar el flujo de productividad con Alberto y acordar un calendario distinto para los módulos adicionales.

## Siguiente incremento · MOVIMIENTOS

El 7 de diciembre Daniel eligió MOVIMIENTOS como siguiente módulo y confirmó que deben admitirse los tres archivos recibidos. La [especificación](movimientos/spec.md) registra dos formatos: 33 columnas en el archivo inicial y 69 en los archivos `-2` y `-3`. M01 inventarió los tres; M02 y M02b verificaron la lectura de celdas e íconos de origen. Daniel pidió registrar cada carga repetida en el historial. M03a archivó los tres originales en la base piloto y registra los intentos de carga con la hora de importación. M03b esperará la fecha, hora y parámetros de extracción SAP, ausentes de los libros. M04 requiere confirmar con Operaciones los roles de usuario, los estados incluidos y la correspondencia de las categorías del ETL anterior con ZLP70.

## Lunes 28 de diciembre · inicio por áreas y HUB diario

Daniel aprobó explícitamente [PANEL v0.3](panel/spec.md) y
[TABLERO v0.6](tablero/spec.md): primer resumen de HUB solo con líneas
y diferencia frente al día calendario anterior confirmado, visible
inicialmente para personal autorizado. El orden de entrega propuesto
es [V03](panel/tasks.md#v03--priorizar-local-y-recepción-diarios),
[T14](tablero/tasks.md#t14--archivar-y-resumir-hub-diario) y
[V04](panel/tasks.md#v04--incorporar-hub-diario-al-inicio);
V03 y T14 son independientes, V04 espera ambas revisadas y mergeadas.
Cada tarea exige rama limpia, pruebas y revisión; la aprobación
documental no autoriza cargar ni migrar el piloto.

V03 quedó integrada en `main` en `6d0c3c2` y Daniel solicitó su cierre
formal el 28-dic-2026. La evidencia final registra 191 pruebas conformes,
checks y controles, con límites de validación visual y de uso real
documentados. El acta final independiente queda pendiente de incorporar.
T14 sigue habilitada y V04 conserva sus dependencias.
[Cierre de V03](panel/tasks.md#cierre-formal-de-v03--28-dic-2026).

## Martes 29 de diciembre · reorientación y cierre de T15

Daniel aprobó [TABLERO v0.7](tablero/spec.md): reemplazar por etapas Power BI
y usar Apache ECharts para la visualización. La prioridad operativa es
pendientes y fuera de fecha de Despacho Local y HUB, y pendientes del día
en Recepción. T14 conserva su alcance aprobado, pero no condiciona Local.

La primera entrega acotada, [T15](tablero/tasks.md#cierre-formal-de-t15-29-dic-2026),
quedó integrada en `main` local (`ffc93dd`) y cerrada con revisión
`APROBADO`. Consulta líneas pendientes de packing del corte diario; no
incluye vencimiento, gráficos ni paridad con Power BI. La revisión pasó
en SQLite temporal sin acceder al piloto.

El siguiente paso es validar el indicador de fuera de fecha de Local
con Operaciones y un control PBIX/SAP (D09). El gráfico intradía queda
condicionado a verificar cortes comparables (D10).

## Miércoles 30 de diciembre · cierre de T16

[T16](tablero/tasks.md#cierre-formal-de-t16-30-dic-2026) quedó integrada en
`main` y `origin/main` (`5383f01`) y cerrada con revisión independiente
`APROBADO` de OpenCode. Añade a `/local/` los reales acumulados de picking y
packing por corte con ECharts 6.0.0 servido localmente y las variaciones
firmadas con hora de referencia, conservando metas, proyecciones, adjuntos,
R13, T15 y permisos. La revisión reejecutó 7/7 pruebas específicas y 202/202
de la suite, ambos `check`, controles de MOVIMIENTOS y `node --check`; la
prueba en navegador consta documentada. D10 sigue pendiente por falta de dos
cortes SAP reales comparables del mismo día; no se declara paridad con Power
BI ni se accedió al piloto.
