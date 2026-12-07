# P13.2 · Guía de validación interna de productividad

Daniel realiza el ensayo en lugar de Alberto. El resultado acredita la prueba interna de la aplicación local. La aceptación de Operaciones y el acceso desde otros equipos se revisan por separado.

## Antes de comenzar

La base de prueba empieza vacía. Las credenciales y las sesiones son independientes del piloto. Cierra las pestañas del puerto 8000. **Antes de cada carga o activación comprueba el puerto 8001 y la franja ENSAYO P13 · Base de prueba. Si falta alguno, detente.**

En Terminal, define una contraseña de ensayo de al menos 12 caracteres. Escríbela dos veces aunque no aparezca en pantalla. El parámetro de configuración debe ir en la misma línea que el comando.

```bash
cd /Users/danielcolona/DevProjects/Honda-Operacion
.venv/bin/python src/manage.py changepassword AlbertoMP-H --settings=honda_operacion.settings_ensayo
```

Abre [el ensayo](http://127.0.0.1:8001/). Si el servidor está detenido, ejecútalo desde esa misma carpeta y deja abierta la terminal.

```bash
.venv/bin/python src/manage.py runserver 127.0.0.1:8001 --settings=honda_operacion.settings_ensayo
```

El servidor de ensayo recarga el código y las plantillas cuando se guardan cambios. Para ver un cambio en el navegador, actualiza la página. Si cambias `src/honda_operacion/static/app.css`, usa **⌘⇧R** para solicitar el CSS actualizado. Para reiniciar el servidor manualmente, pulsa **Ctrl+C** en la terminal que lo ejecuta y repite el comando anterior. Django no requiere compilar el proyecto.

## Archivos y resultados de referencia

En el selector de archivos de macOS puedes pulsar **⌘⇧G** y pegar la ruta de la carpeta. Los originales están en `/Users/danielcolona/DevProjects/Honda-Operacion/data`. Deja vacías las horas de extracción. No edites ni guardes de nuevo los originales.

| Fecha de 2026 | Seguimiento | 3001 · Local | 3005 · Exportación |
|---|---|---|---|
| 2 de diciembre | Seguimiento 02-12-2026.xlsx | 3001-2.xlsx | 3005-2.XLSX |
| 3 de diciembre | Seguimiento 03-12-2026.xlsx | 3001-3.xlsx | 3005-3.XLSX |

| Día | Centro | Filas SAP / MP | Total SAP | Suma de actividades | Total MP | Filas con diferencia |
|---|---|---:|---:|---:|---:|---:|
| 02 | 3001 | 33 / 27 | 1460 | 1460 | **1388** | 0 |
| 02 | 3005 | 22 / 19 | 0 | 1061 | **1054** | 21 |
| 03 | 3001 | 28 / 21 | 1362 | 1362 | **1324** | 0 |
| 03 | 3005 | 22 / 21 | 905 | 905 | **901** | 0 |

Los controles provienen de Sheet1 y ZLP_70 de cada día. Las diferencias del día 2 en 3005 son esperadas. La web compara el total SAP con la suma de actividades. El contraste fila por fila con ZLP_70 está cubierto por las pruebas automáticas.

## Recorrido manual

Marca cada punto solo si coincide con lo esperado. Si interrumpes la prueba, puedes retomarla por fecha y centro. No borres la base ni repitas el alta de la cuenta.

- [x] **1 · Acceso.** Abre [Consultar cierres](http://127.0.0.1:8001/cierres/) sin sesión. Debe pedir ingreso. Prueba una contraseña incorrecta y después la correcta con AlbertoMP-H. En **Mi acceso** deben aparecer el rol Administrador de productividad y los dos permisos.
- [x] **2 · Primera carga.** En **Cargar un cierre**, elige el día 2 y sus tres originales. Pulsa **Validar y guardar**. Deben aparecer 55 filas y los totales de la tabla.
- [x] **3 · Repetición.** Envía los mismos archivos para el día 2. En **Historial de cargas del cierre** aparece una entrada con fecha y hora por cada envío aceptado. Las entradas de repetición apuntan a los mismos ID de versión y no agregan versiones. En **Historial de 3001** y **Historial de 3005** debe haber una sola versión activa por centro.
- [x] **4 · Segunda fecha.** Carga el día 3 con sus tres originales. Deben aparecer 50 filas. En **Consultar cierres** alterna las fechas. Verifica las cuatro filas de la tabla y que no haya asignaciones ausentes ni en conflicto.
- [x] **5 · Origen y personal.** En **Ver filas** del día 2, centro 3001, comprueba que la fila 10 esté excluida por Kits. En 3005 del día 3, la fila 6, SPT09591, debe conservar actividad cero. Abre un código MP y compara la persona con USUARIO REAL en ZLP_70 por centro y código. Comprueba archivo, fila y cuatro actividades en Sheet1.
- [x] **6 · Bloqueos.** Se comprobó el rechazo al elegir el mismo reporte SAP en ambos centros. La copia de seguimiento de bloqueo también fue rechazada con un aviso de revisión por cambio del archivo mientras `Base!A:C` seguía igual. La base de ensayo conservó los totales y las versiones activas.
- [x] **7 · Corrección sin activar.** Carga el día 2 con el seguimiento y 3001 originales. En el campo **Reporte SAP · 3005 Exportación**, usa la copia de corrección indicada en la tabla siguiente. Debe aparecer una versión inactiva. En **Historial de 3005 → Revisar**, comprueba recepción 14 en la fila 5, total vigente 1054 y propuesto 1061. Pulsa **Cancelar**. Debe seguir vigente 1054.
- [x] **8 · Activación.** Vuelve a revisar la versión inactiva y pulsa **Confirmar y activar versión** debajo de las filas. En la consulta debe verse 1061 de MP en 3005 del día 2. Comprueba que los otros tres totales siguen iguales.
- [x] **9 · Vuelta al original.** Revisa la versión anterior, con recepción 7 en la fila 5, y confirma su activación. Deben verse 1054 y las dos versiones, solo una activa. Comprueba de nuevo los cuatro totales de referencia.
- [x] **10 · Salida.** En **Mi acceso**, cierra sesión. Abre de nuevo la consulta y comprueba que pide ingresar.

Las copias del ensayo tienen el mismo nombre que sus originales. Comprueba la carpeta en el selector de archivos. **Usa estas copias solo en el puerto 8001.**

| Paso | Campo de carga | Ruta completa |
|---|---|---|
| 6 | Seguimiento del día | `/Users/danielcolona/DevProjects/Honda-Operacion/database/ensayo_p13/bloqueo/Seguimiento 02-12-2026.xlsx` |
| 6 | Reporte SAP · 3001 Local | `/Users/danielcolona/DevProjects/Honda-Operacion/data/3001-2.xlsx` |
| 6 | Reporte SAP · 3005 Exportación | `/Users/danielcolona/DevProjects/Honda-Operacion/data/3005-2.XLSX` |
| 7 | Seguimiento del día | `/Users/danielcolona/DevProjects/Honda-Operacion/data/Seguimiento 02-12-2026.xlsx` |
| 7 | Reporte SAP · 3001 Local | `/Users/danielcolona/DevProjects/Honda-Operacion/data/3001-2.xlsx` |
| 7 | Reporte SAP · 3005 Exportación | `/Users/danielcolona/DevProjects/Honda-Operacion/database/ensayo_p13/correccion/3005-2.XLSX` |

La copia de bloqueo conserva los valores de `Base` y `ZLP_70`, pero cambia el archivo. La aplicación debe solicitar revisión por el cambio del libro completo. En la copia de corrección, `Sheet1!C5` vale 14 en lugar de 7. El número de **Versión** en el historial es el ID del reporte guardado. Cada repetición del mismo reporte remite a ese ID.

## Controles automáticos y registro

Para comprobar también permisos revocados, asignaciones en conflicto, confirmaciones desactualizadas y conciliación con ZLP_70, ejecuta desde la raíz del proyecto:

```bash
.venv/bin/python src/manage.py test honda_operacion --settings=honda_operacion.settings_ensayo
```

Se esperan 30 pruebas y el resultado OK. Django crea una base temporal para ellas. Si una operación cambia otro día o centro, permite acceso sin permiso o altera el total antes de confirmar, detente y registra la incidencia. Evita incluir nombres o contraseñas en las capturas.

| Fecha y responsable | Paso | Esperado | Observado | Pendiente o resuelto |
|---|---|---|---|---|
| | | | | |

**Resultado interno aprobado el 7 de diciembre de 2026.** Daniel confirmó los diez pasos. Las 30 pruebas automáticas pasaron. Las aclaraciones sobre el ID de versión y las 21 diferencias de 3005 quedaron documentadas abajo. La aceptación de Operaciones se registra por separado.

## Revisión de Daniel del 4 de diciembre

Se reportaron sin problemas el ingreso, la primera carga y la segunda fecha. Se verificó la exclusión por Kits. La captura del día 4 confirma el rechazo por fecha sin reglas. Faltan los dos bloqueos del paso 6 y el resultado de los pasos 7 a 10.

Para repetir el paso 3, cargar dos veces los originales del día 2 en el ensayo. En **Consultar cierres → Historial de cargas del cierre** deben aparecer dos entradas nuevas con hora de Lima y los mismos ID de versión. La fecha de registro inicial se conserva. Revisar la celda de Kits en la fila 10 de 3001 y el aviso de 21 de 22 filas en 3005. Las repeticiones anteriores a la migración no tienen hora registrada.

## Revisión de Daniel del 7 de diciembre

En la base de ensayo se observaron dos cargas aceptadas del día 2, ambas como repetición. Para 3001 apuntan al ID de versión 3 y para 3005 al ID 4. Esos ID identifican los reportes guardados y no el número de veces que se cargó el archivo. Los cierres del ensayo se crearon en orden inverso: el día 3 recibió los ID 1 y 2, y el día 2 recibió los ID 3 y 4. La repetición no creó versiones adicionales. Daniel confirmó los pasos 3 y 5 y el rechazo del primer caso del paso 6 por reportes SAP idénticos. Quedan pendientes el segundo caso del paso 6 y los pasos 7 a 10. El 7 de diciembre se ejecutaron las 30 pruebas automáticas con la configuración del ensayo en una base temporal. Todas pasaron.

Daniel confirmó después el rechazo de la copia de bloqueo, la creación de la corrección inactiva y la vuelta al original. Informó que los pasos 9 y 10 salieron bien. En SQLite se verificaron las versiones 4 activa y 5 inactiva para 3005 del día 2, el total MP vigente de 1054 y los otros tres totales de referencia. El paso 8 queda pendiente de confirmar visualmente si mostró 1061 al activar la versión 5. El aviso «21 de 22» corresponde a la conciliación del total SAP con las actividades de las 22 filas. En ambas versiones de 3005 del día 2, SAP publicó cero en la columna G de todas las filas. La suma de actividades es positiva en 21 filas. La fila 7, `SPT09591`, tiene cero en ambos valores. La corrección cambia el valor de recepción de la fila 5 y mantiene ese conteo de diferencias. La suma de actividades de todas las filas pasa de 1061 a 1068, mientras el total de las filas MP pasa de 1054 a 1061.

Daniel confirmó finalmente que al activar la versión 5 visualizó 1061 como total MP de 3005. El paso 8 quedó aprobado. Después volvió a activar la versión original 4, por lo que el cierre de ensayo conserva 1054 como total vigente de 3005 del día 2.

## P15.2 · Validación con Alberto

El 7 de diciembre de 2026 Daniel reiteró en esta conversación que la validación
con Alberto ya se realizó. Se registra su confirmación del flujo validado.
No se comunicaron observaciones específicas de Alberto.

El registro previo de la base piloto consigna dos cargas del día 2 y la
corrección como versión 5 inactiva. Estos datos no identifican qué consultó
Alberto ni acreditan una activación, reversión o cancelación realizada por él.
Los diez pasos de P13.2 documentados arriba corresponden al ensayo de Daniel.

P15.2 conserva pendiente su cierre documental porque el criterio vigente pide
el resultado detallado del recorrido. La sesión con Alberto consta como
realizada. Los comentarios específicos solo se incorporarán si se comunican.
