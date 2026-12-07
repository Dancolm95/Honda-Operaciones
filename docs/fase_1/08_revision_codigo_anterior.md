# 08 · Revisión del código ETL anterior

## Alcance de la evidencia

Se examinó, sin ejecutarlo, `proyecto_anterior/Proyecto_ETL.rar`. El paquete contiene scripts Python de extracción, transformación y carga, 19 CSV de entrada, 11 CSV procesados y configuración. También contiene un archivo de entorno con credenciales, que no se abrió ni se reproduce aquí. Los datos históricos del paquete no se cargaron en PostgreSQL. No se encontró código de interfaz o servidor de la aplicación anterior dentro de este archivo. Los resultados de abajo describen **lo que el código intenta hacer**. La ejecución efectiva, el resultado de cada carga y la correspondencia con la instancia local siguen sin comprobarse.

| Evidencia en el RAR | CSV de entrada | Destino o salida declarada | Hallazgo |
| --- | --- | --- | --- |
| `src/etl/jobs/lt22.py` | `lt22.csv` | `tbl_lt22` | Renombra por posición a 18 campos, deriva `llave` de los dos tipos de almacén y clasifica `tipo_movimiento`. |
| `src/etl/jobs/produccion.py` | `produccion.csv` | `tbl_produccion` | Filtra códigos `SPT`, suma las cuatro actividades en `total` y construye la PK como fecha + SAP + centro. |
| `src/etl/jobs/usuarios.py` | `usuarios.csv` | `tbl_usuarios` | Filtra códigos `SPT` y concatena nombre y apellido. No almacena fechas de vigencia de la asignación. |
| `src/etl/jobs/despacho_3001.py` | `local.csv` | `tbl_despacho_3001` | Calcula líneas pendientes, volumen, fecha de entrega y un estado `FLGP`. |
| `src/etl/jobs/despacho_3005.py` | `exportacion.csv` | `tbl_despacho_3005` | Calcula líneas pendientes de picking y packing, fecha de entrega y `FLGP`. |
| `src/etl/jobs/indicador_produccion.py` | Consulta `tbl_despacho_3001` | `tbl_indicador_produccion` | Agrupa repuestos por fecha de creación y cierre y calcula saldo, apertura e indicador. |
| `src/etl/jobs/run_etl.py` | Invoca scripts individuales | Varias tablas | La lista incluye charlas, cincos, dos despachos, indicador, LT22, producción y seguridad. Extornos, reclamos y usuarios están comentados. |

Hay código adicional para charlas, cincos, cruz de seguridad, extornos y reclamos. Los archivos `aud_pack.py`, `aud_pick.py`, `aud_rec.py`, `barridos.py`, `busquedas.py` y `ciclicos.py` están vacíos en el paquete. `aud_kits.py` contiene un esqueleto sin transformación ni inserción definidas. La presencia de un CSV de entrada para estas áreas no demuestra que se cargara su tabla.

## Transformaciones que dejan de ser hipótesis de código

### Movimientos LT22

El script de LT22 toma `ALMACENORIGEN` y `ALMACENDESTINO`, los convierte a texto numérico y concatena ambos valores en `LLAVE`. La tabla de clasificación codificada incluye `902301 → ABASTECIMIENTO`, `301916 → PICKING`, `902916 → PICKING`, `901301 → LIBERACION KITS`, `301301 → TRASLADO INTERNO`, `301914 → PICKING KITS`, `301911 → SALIDA POR RESERVA`, `911301 → DEVOLUCION POR RESERVA`, `916301 → EXTORNO`, `920301 → ABASTECIMIENTO POR TRANSFERENCIA` y `916902 → EXTORNO`. Los otros pares reciben un valor nulo. Se descartan las filas sin fecha de confirmación y varios campos auxiliares del CSV de entrada. El destino `tbl_lt22.llave` representa, por tanto, una **clasificación de origen y destino**, no un identificador único de posición. El código inserta por `COPY` en el orden de las 18 columnas esperadas.

En la vista SQL `vt_produccion_volumen` solo entran `PICKING` y `ABASTECIMIENTO` para usuarios de confirmación con prefijo `SPT`. La clasificación anterior explica de dónde podía salir ese tipo. Para el corte Excel de la fase 1, el par `902 → 301` coincidió en cantidad con la columna Recepción de ZLP70, pero el código lo llama `ABASTECIMIENTO`. Se trata de dos métricas de nombre distinto y la equivalencia operativa requiere confirmación. Además, `301 → 914` se clasifica como `PICKING KITS`, mientras que la conciliación inicial agrupó `914` y `916` como picking. Esa conciliación es numérica, no una regla aprobada.

### Producción y usuarios

`produccion.py` recalcula `TOTAL = RECEPCION + PICKING + PACKING + MANTENIMIENTO`, elimina valores totales cero y construye `LLAVE = FECHA + SAP + CENTRO`. Esto explica las tres columnas de `tbl_produccion` que no tienen origen directo en los Excel 3001 y 3005. El CSV histórico `produccion.csv` ya contiene fecha y centro antes de este script. La procedencia previa de esos dos campos no aparece en el paquete. El filtrado `SPT` está codificado en `produccion.py` y `usuarios.py`; en estos scripts no se encontró una regla de exclusión específica para Kits ni una maestra con vigencia mensual. Un código de usuario se conserva como clave primaria en `tbl_usuarios`, sin historial de personas por período.

### Despacho e indicadores

`despacho_3001.py` calcula `lineas_pendientes` a partir de `total_repuestos` y el porcentaje `avance`, convierte `volumen` desde piezas por repuesto y obtiene `fecha_de_entrega` con `tbl_calendario`. El cálculo de fecha en `functions/lt3001.py` usa cero días iniciales para un transportista específico y uno para los demás; ramas antiguas por cantidad de líneas están comentadas. `despacho_3005.py` calcula los pendientes como `lineas - entero(lineas × porcentaje / 100)` para picking y packing. `functions/lt3005.py` usa días hábiles según vía y calendario. Ambos despachos comparan la fecha calculada y el estado de packing para formar `FLGP`, con valores `OK`, `NG`, `PT` o `ERROR`. Estas fórmulas son **lógica histórica del código**, no aprobación de vigencia actual. El informe de operaciones menciona una regla de despacho N+1 que debe contrastarse con ellas.

`indicador_produccion.py` obtiene `total_repuestos` de despacho 3001 cuando el usuario de embalaje empieza por `SPT` o es nulo. Suma por fecha de creación y por fecha de cierre, calcula saldo diario, saldo acumulado y apertura anterior. El campo `indicador` compara `trabajado_fecha` y `apertura` con el umbral codificado 1700. Su definición actual y unidad requieren validación.

## Datos conservados dentro del paquete

Los 19 CSV de entrada contienen registros. Los once CSV procesados también contienen registros, incluidos 23 313 en `lt22_limpio.csv`, 2 021 en `produccion_limpio.csv`, 827 en `despacho3001_limpio.csv` y 26 en `despacho3005_limpio.csv`. Son conteos de archivos del RAR, no filas de la base local. El CSV de entrada LT22 tiene 33 columnas y su salida procesada 18. Los CSV `local.csv` y `exportacion.csv` tienen 19 y 26 columnas; sus salidas tienen 23 y 30 por los campos calculados. La existencia de una salida procesada prueba que el paquete contiene el archivo, sin certificar la versión del script que la produjo ni su inserción en PostgreSQL.

## Carga y trazabilidad observadas en el código

Una comprobación sintáctica estática de los 37 archivos Python de `src/` encontró dos errores `unexpected indent`: `src/etl/functions/lt3001.py` en la línea 26 y `src/etl/functions/lt3005.py` en la línea 47. Los jobs `despacho_3001.py` y `despacho_3005.py` importan esas funciones. Por ello, **los dos jobs de despacho incluidos en este RAR no pueden iniciarse tal como están**, antes de intentar leer un CSV o conectarse a PostgreSQL. La existencia de CSV procesados de despacho indica que el paquete incluye salidas, pero no demuestra que esta versión concreta del código las haya generado. No se corrigieron ni ejecutaron los scripts.

Los scripts usan rutas fijas a CSV, convierten valores y escriben `data/processed/*.csv` antes de intentar un `COPY`. `run_etl.py` ejecuta los jobs secuencialmente como subprocesos y muestra sus salidas, sin detener la secuencia por un código de error devuelto. Para LT22, el script elimina por fecha de confirmación el día anterior, consulta fechas existentes y omite cualquier nueva fila cuya fecha ya exista, sin comparar número de orden y posición. Los dos despachos y el indicador borran primero el mes actual en su tabla y luego intentan recargarlo. Producción y usuarios omiten claves que ya existen. Estos comportamientos no preservan cortes por hora en las tablas de destino. `tbl_log` recibe una marca de tiempo solo cuando un script llega a la inserción registrada; no aporta una versión del CSV de origen ni un identificador de corte.

Hay riesgos concretos al interpretar el histórico. Un intento de carga de LT22 con fecha ya presente omitiría posiciones nuevas de esa misma fecha. Un borrado mensual de despacho confirmado antes de fallar el `COPY` podría dejar incompleto el mes. La PK de producción evita dos registros con la misma fecha, usuario y centro, y el directorio de usuarios no representa cambios de titular a lo largo del tiempo. Son propiedades del código revisado, sin evidencia de que hayan causado una pérdida en la instancia local, que está vacía.

## Correspondencia y pendientes de validación

El código confirma los **destinos declarados** de los CSV `lt22`, `produccion`, `usuarios`, `local` y `exportacion` y la dependencia de indicador de producción respecto de despacho 3001. La similitud de columnas permite vincular MOVIMIENTOS con `lt22.csv`, PACKING NUEVO con `local.csv` y HUB con `exportacion.csv`, pero los libros Excel recibidos no llevan un manifiesto que pruebe que fueron los archivos exactos transformados por estos scripts. Los resúmenes 3001 y 3005 tienen siete columnas, mientras que `produccion.csv` tiene nueve. El paso que agrega fecha y centro permanece sin identificar. PENDIENTES y RESUMEN EXPORTACION carecen de jobs directos en el paquete. La lista de transacciones y reportes del informe de reunión debe conciliarse con el origen de esos archivos.

La [matriz de correspondencia](04_matriz_correspondencia_bd_excel.md) conserva el detalle por campo. Las [preguntas pendientes](07_hallazgos_y_preguntas_pendientes.md) distinguen lo que confirma el código de lo que debe validar operaciones.
