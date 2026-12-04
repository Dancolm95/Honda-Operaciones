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
.venv/bin/python src/manage.py runserver 127.0.0.1:8001 --settings=honda_operacion.settings_ensayo --noreload
```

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
- [ ] **2 · Primera carga.** En **Cargar un cierre**, elige el día 2 y sus tres originales. Pulsa **Validar y guardar**. Deben aparecer 55 filas y los totales de la tabla.
- [ ] **3 · Repetición.** Envía los mismos archivos para el día 2. Debe reconocer los mismos ID. Abre el historial de cada centro y comprueba que solo haya una versión activa, sin duplicados.
- [ ] **4 · Segunda fecha.** Carga el día 3 con sus tres originales. Deben aparecer 50 filas. En **Consultar cierres** alterna las fechas. Verifica las cuatro filas de la tabla y que no haya asignaciones ausentes ni en conflicto.
- [ ] **5 · Origen y personal.** En **Ver filas** del día 2, centro 3001, comprueba que la fila 10 esté excluida por Kits. En 3005 del día 3, la fila 6, SPT09591, debe conservar actividad cero. Abre un código MP y compara la persona con USUARIO REAL en ZLP_70 por centro y código. Comprueba archivo, fila y cuatro actividades en Sheet1.
- [ ] **6 · Bloqueos.** Repite el día 2 usando el mismo SAP para ambos centros. Debe rechazarlo. Después usa ambos SAP originales y el seguimiento de la carpeta **bloqueo** indicada abajo. Debe pedir revisión aunque Base siga igual. Comprueba que los totales y las versiones siguen intactos.
- [ ] **7 · Corrección sin activar.** Carga el día 2 con el seguimiento y 3001 originales. Para 3005 usa únicamente el archivo de **correccion** indicado abajo. Debe aparecer una versión inactiva. En **Historial de 3005 → Revisar**, comprueba recepción 14 en la fila 5, total vigente 1054 y propuesto 1061. Pulsa **Cancelar**. Debe seguir vigente 1054.
- [ ] **8 · Activación.** Vuelve a revisar la versión inactiva y pulsa **Confirmar y activar versión** debajo de las filas. En la consulta debe verse 1061 de MP en 3005 del día 2. Comprueba que los otros tres totales siguen iguales.
- [ ] **9 · Vuelta al original.** Revisa la versión anterior, con recepción 7 en la fila 5, y confirma su activación. Deben verse 1054 y las dos versiones, solo una activa. Comprueba de nuevo los cuatro totales de referencia.
- [ ] **10 · Salida.** En **Mi acceso**, cierra sesión. Abre de nuevo la consulta y comprueba que pide ingresar.

Las dos copias ficticias conservan el nombre original. **Solo se usan en 8001.** Elige la carpeta según el paso.

| Paso | Carpeta | Archivo |
|---|---|---|
| 6 | `/Users/danielcolona/DevProjects/Honda-Operacion/database/ensayo_p13/bloqueo` | Seguimiento 02-12-2026.xlsx |
| 7 | `/Users/danielcolona/DevProjects/Honda-Operacion/database/ensayo_p13/correccion` | 3005-2.XLSX |

## Controles automáticos y registro

Para comprobar también permisos revocados, asignaciones en conflicto, confirmaciones desactualizadas y conciliación con ZLP_70, ejecuta desde la raíz del proyecto:

```bash
.venv/bin/python src/manage.py test honda_operacion --settings=honda_operacion.settings_ensayo
```

Se esperan 30 pruebas y el resultado OK. Django crea una base temporal para ellas. Si una operación cambia otro día o centro, permite acceso sin permiso o altera el total antes de confirmar, detente y registra la incidencia. Evita incluir nombres o contraseñas en las capturas.

| Fecha y responsable | Paso | Esperado | Observado | Pendiente o resuelto |
|---|---|---|---|---|
| | | | | |

**Resultado interno pendiente.** Al terminar, informa los pasos aprobados, las diferencias y el resultado automático. El ensayo queda aprobado internamente cuando pasan los diez pasos y las pruebas, sin incidencias abiertas que afecten los resultados o el acceso.
