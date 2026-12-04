# Plan de avance de Honda Operación

## Punto de partida

El piloto de productividad en Django completó P01 a P07. El cierre del 2 de diciembre de 2026 está guardado en SQLite local y tiene 55 filas trazables. Las cuatro actividades MP suman 1388 en 27 filas de 3001 y 1054 en 19 filas de 3005, en línea con el seguimiento de Operaciones. El piloto reconoce cargas repetidas, conserva versiones y permite confirmar una corrección desde la terminal. [Evidencia de productividad](productividad.md)

P08 quedó verificada con el cierre del 3 de diciembre. Sus 42 filas MP coinciden con el seguimiento y suman 1324 en 3001 y 901 en 3005. El cierre del día 2 se conservó íntegro.

P09 y P10 quedaron verificadas en el piloto local. El usuario confirmó el ingreso con la cuenta provisional, la visualización del rol y los permisos y los resultados de la carga web. Al repetir la carga se conservaron las dos versiones originales y sus totales. El 4 de diciembre el usuario revisó y aprobó la consulta P11. P12 incorpora el historial y la activación de versiones SAP desde la web. Pasó las pruebas de integración en una base temporal. Quedan pendientes los lineamientos visuales de MP, la cuenta definitiva y el entorno de entrega. [Especificación](productividad.md)

## Objetivos

**Primera entrega propuesta.** Alberto entra como administrador, importa los reportes de 3001 y 3005 para una fecha operativa, revisa las incidencias y los totales, y puede confirmar una versión corregida. Cada resultado se puede rastrear hasta su archivo y fila. La entrega se acepta con el cierre piloto y un segundo cierre contrastado con Operaciones en el entorno acordado.

**Objetivo del proyecto.** Ampliar la aplicación para que Operaciones consulte los indicadores acordados a partir de los reportes SAP, con historial, trazabilidad y una interfaz que siga los lineamientos de MP. Despacho, pendientes, movimientos y el dashboard completo requieren su propio alcance y casos de control. Su inclusión en la fecha de entrega se confirma con el responsable del proyecto. [Hallazgos sobre los datos y las reglas pendientes](../docs/fase_1/07_hallazgos_y_preguntas_pendientes.md)

## Viernes 4 de diciembre

Se completaron la ficha y la validación del segundo cierre. El usuario verificó el historial de P12. El ensayo automático P13.1 pasó con ambos días en una base temporal. Daniel realizará la [validación interna P13.2](ensayo_productividad.md) sin esperar la reunión prevista en el calendario original. Queda por confirmar si el 18 se espera una demostración local o una aplicación accesible para él.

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
