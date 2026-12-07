# Plan técnico — MOVIMIENTOS

**Spec:** [`spec.md`](spec.md), versión 0.1, borrador con alcance aprobado el
7 de diciembre de 2026.
**Estado:** migrado desde `historial.md`; no habilita tareas nuevas mientras
M03b y M04 sigan bloqueadas.
**Aprobación técnica:** pendiente para clasificación y conciliación.
**Última actualización:** 2026-12-07

## 1. Alcance técnico

Leer los tres XLSX recibidos, conservar sus celdas e íconos, archivar los bytes
por huella y registrar cada intento de carga. No clasifica movimientos, no
aplica filtros y no produce indicadores. La clasificación se planificará cuando
Operaciones confirme las reglas.

## 2. Módulos y responsabilidades

| Módulo | Responsabilidad | No hace |
| --- | --- | --- |
| `src/honda_operacion/movimientos.py` | Leer los dos formatos, validar encabezados, conservar celdas e íconos y devolver la huella. | Clasificar, filtrar ni conciliar. |
| `src/honda_operacion/movimientos_esquemas.json` | Encabezados originales de los formatos de 33 y 69 columnas. | Interpretar roles SAP. |
| `models.ArchivoMovimientos` | Guardar bytes, huella, columnas y filas. | Guardar reglas de negocio. |
| `models.CargaMovimientos` | Registrar cada intento de carga y si es repetición. | Deducir la hora de extracción. |
| `management/commands/guardar_movimientos.py` | Archivar un archivo real y registrar el intento. | Vincular el archivo a una fecha operativa. |
| `test_movimientos.py`, `test_archivo_movimientos.py` | Verificar lectura, errores, archivo e idempotencia. | — |

## 3. Modelo de datos y migraciones

| Modelo | Campos principales | Restricciones |
| --- | --- | --- |
| `ArchivoMovimientos` | `nombre`, `sha256`, `columnas`, `contenido`, `filas`, `registrado_en` | `sha256` único; un origen por contenido. |
| `CargaMovimientos` | `archivo`, `nombre_recibido`, `registrada_en`, `repetida` | Cada intento aceptado es un evento; no elimina eventos anteriores. |

La migración `0005` agrega ambas tablas. No se enlazan por una fecha inferida a
los cierres de productividad.

## 4. Entradas, salidas y errores

| Entrada | Validación | Salida | Error |
| --- | --- | --- | --- |
| `MOVIMIENTOS*.XLSX` | `Sheet1`, encabezados del esquema, dibujo de estados, parejas A+B completas y únicas | Filas con valores de texto, archivo, fila y huella; íconos por celda | Identifica archivo y celda; no archiva |
| Comando `guardar_movimientos` | Archivo legible y huella calculable | Origen y evento de carga | Falla sin agregar eventos |
| Repetición | Misma huella | Un origen y un evento nuevo con `repetida=True` | — |

## 5. Reutilización del proyecto anterior

| Regla | Script anterior | Diferencia | Aprobación |
| --- | --- | --- | --- |
| Lectura de movimientos | `src/etl/jobs/lt22.py` recibe un CSV de 33 columnas | La aplicación lee XLSX de 33 y 69 columnas; el paquete anterior no trae lector de Excel ni un manifiesto que pruebe que estos archivos corresponden a ese CSV. | Diferencia documentada; no se puede contrastar con el mismo caso. |
| Renombrado y descarte de campos | `lt22.py` renombra, descarta columnas y elimina filas sin fecha de confirmación | La aplicación conserva todas las columnas y filas originales. | Diferencia aprobada para preservar el origen; filtros pendientes (D03). |
| Clasificación de almacenes | `lt22.py` clasifica pares de tipos de almacén en `tipo_movimiento` | La aplicación no clasifica hasta que Operaciones confirme la equivalencia con ZLP70. | Bloqueada (D04). |
| Persistencia | `lt22.py` escribe `tbl_lt22` | La aplicación archiva bytes y JSON; la tabla de indicadores no existe todavía. | Decisión de secuencia. |

La lectura de XLSX reutiliza `leer_hoja` de
`src/honda_operacion/productividad.py`. El código anterior está en
`docs/fase_1/proyecto_anterior/Proyecto_ETL_fuente/src/etl/jobs/lt22.py`.

## 6. Seguridad y permisos

- El comando es local y no crea una superficie web.
- Los bytes originales se guardan en SQLite, que está fuera de Git.
- No se copian credenciales ni datos del ETL anterior.
- La hora registrada es la de importación; no se presenta como extracción SAP.

## 7. Estrategia de pruebas

| Nivel | Comando | Cobertura |
| --- | --- | --- |
| Lectura | `.venv/bin/python src/manage.py test honda_operacion.test_movimientos` | 3 pruebas: tres formatos, encabezado alterado, clave vacía o repetida. |
| Archivo | `.venv/bin/python src/manage.py test honda_operacion.test_archivo_movimientos` | 2 pruebas: idempotencia por huella y conservación de bytes/celdas. |
| Lectura manual | `PYTHONPATH=src .venv/bin/python -m honda_operacion.movimientos data/MOVIMIENTOS.XLSX data/MOVIMIENTOS-2.XLSX data/MOVIMIENTOS-3.XLSX` | Conteos, centros e íconos sin escribir en la base. |
| Archivo real | `.venv/bin/python src/manage.py guardar_movimientos data/MOVIMIENTOS.XLSX` | Agrega un evento al historial; no repetir en el piloto sin decisión. |

## 8. Riesgos y decisiones abiertas

| Riesgo o decisión | Impacto | Estado |
| --- | --- | --- |
| Fecha y hora de extracción | No se puede identificar el corte | D01 bloquea M03b |
| Roles de columnas repetidas | Clasificación incorrecta | D02 bloquea M04 |
| Estados y anulaciones incluidos | Indicador incorrecto | D03 bloquea M04 |
| Equivalencia de categorías con ZLP70 | Conciliación inválida | D04 bloquea M04 |
| Clave orden+posición entre archivos | Duplicados o uniones incorrectas | D05 bloquea M04 |

## 9. Trazabilidad

| Criterio | Componente | Prueba o evidencia |
| --- | --- | --- |
| C01, C02 | `movimientos.py` | `test_movimientos`; conteos 392/1866/1773 |
| C03 | `leer_iconos` | `test_movimientos`; 1568/5598/5319 |
| C04 | `guardar_movimientos`, modelos | `test_archivo_movimientos`; dos cargas, un origen y dos eventos |
| C05 | `ArchivoMovimientos` | Pendiente de D01; no hay prueba de extracción |
| C06 | Clasificación futura | Pendiente de D02–D05 |
