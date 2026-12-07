# Plan técnico — PRODUCTIVIDAD

**Spec:** [`spec.md`](spec.md), versión 0.2, aprobada el 7 de diciembre de 2026.
**Versión:** 0.2
**Estado:** aprobado para el alcance del piloto y la demo del 18 de diciembre;
habilita las tareas de verificación y demo.
**Aprobación técnica:** aprobada por Daniel el 7 de diciembre de 2026.
**Última actualización:** 2026-12-07

## 1. Alcance técnico

Aplicación Django local que lee los reportes SAP y el seguimiento, concilia por
fila, consolida MP, guarda cierres versionados y los expone en una web con
acceso restringido. No incluye despacho, pendientes, movimientos ni dashboard.

## 2. Módulos y responsabilidades

| Módulo | Responsabilidad | No hace |
| --- | --- | --- |
| `src/honda_operacion/productividad.py` | Leer XLSX, conciliar totales, clasificar SP/SPT/Kits, resolver `Base`, resumir y ejecutar la CLI de solo lectura. | Persistir ni autorizar. |
| `src/honda_operacion/carga.py` | Formulario web, validación de adjuntos y llamada al comando de carga con el usuario de la sesión. | Reimplementar reglas de conciliación. |
| `src/honda_operacion/consulta.py` | Consulta de cierres, procedencia de filas, historial y activación con control de versión vigente. | Recalcular indicadores ni consultar la maestra actual. |
| `src/honda_operacion/acceso.py` | Rol único, permisos `importar_cierre` y `activar_reporte`, y puerta `ejecutar_operacion`. | Crear cuentas desde SAP o `Base`. |
| `src/honda_operacion/models.py` | Cierre, reportes, cargas e historial. | Guardar reglas de negocio. |
| `management/commands/guardar_cierre.py` | Cargar, conciliar, reconocer repeticiones y conservar versiones. | Aprobar el cierre ante Operaciones. |
| `management/commands/activar_reporte.py` | Activar una versión en una transacción y actualizar el resumen del centro. | Alterar la maestra. |
| `management/commands/crear_operador.py` | Preparar el rol y la cuenta local. | Otorgar privilegios globales. |
| `templates/` y `static/` | Acceso, carga, consulta, historial e identidad visual. | Sustituir la autorización del servidor. |

## 3. Modelo de datos y migraciones

| Modelo | Campos principales | Restricciones |
| --- | --- | --- |
| `CierreProductividad` | `fecha_operativa`, `origen_fecha_operativa`, `importado_en`, `resumen` | Un cierre por fecha operativa cuando el comando lo identifica. |
| `ReporteProductividad` | `cierre`, `centro`, `archivo`, `extraido_en`, `filas`, `activo` | Una sola versión activa por cierre y centro. Permisos `importar_cierre` y `activar_reporte`. |
| `CargaProductividad` | `cierre`, `registrada_en`, `reportes` | Historial de intentos aceptados. |

Las filas se guardan como JSON con los valores originales y los campos
calculados. Las migraciones `0001` a `0004` crean y amplían estos modelos.

## 4. Entradas, salidas y errores

| Entrada | Validación | Salida | Error |
| --- | --- | --- | --- |
| Reporte 3001/3005 | XLSX legible, encabezados del formato, códigos no duplicados, máximo 20 MiB / 100 MiB descomprimido | Filas con procedencia, valores originales y conciliación | Identifica archivo y celda; no guarda |
| Seguimiento | Hoja `Base`, encabezados y huellas SHA-256 del archivo y `Base!A:C` | Asignaciones y control `ZLP_70` | Cambio detectado exige revisión; no guarda |
| Formulario web | Fecha, tres adjuntos, extracción opcional, permisos | Recibo con resumen activo | Rechazo antes de persistir |
| Activación | POST con CSRF, permiso, ID confirmado y versión vigente | Nueva versión activa y resumen actualizado | `409` si cambió la versión; no modifica |
| Consulta | Sesión y permisos | Totales, filas y procedencia de la versión activa | `403` sin permiso; `404` si no existe |

## 5. Reutilización del proyecto anterior

| Regla | Script anterior | Diferencia | Aprobación |
| --- | --- | --- | --- |
| Suma de actividades y descarte de filas sin actividad | `src/etl/jobs/produccion.py` | El ETL descarta filas con suma cero; la aplicación conserva todas las filas MP y cuenta la fila sin actividad. | Diferencia documentada; criterio general pendiente (D05). |
| Indicador MP y exclusiones | `src/etl/jobs/indicador_produccion.py` | El ETL selecciona códigos SPT y aplica sus filtros; la aplicación conserva SP/SPT y aplica Kits y correcciones confirmadas por corte. | Confirmaciones de Operaciones del 3-dic-2026. |
| Carga de la maestra | `src/etl/jobs/usuarios.py` | El ETL lee `usuarios.csv` y omite códigos ya guardados; la aplicación lee `Base` del seguimiento y no crea cuentas. | Diferencia aprobada para el piloto. |
| Repetición de claves | `src/etl/jobs/produccion.py` | El ETL omite claves ya guardadas por fecha, SAP y centro; la aplicación reconoce la repetición y conserva correcciones como versiones. | P06/P07. |
| Autenticación y consulta web | No existe equivalente; `src/etl/views/__init__.py` está vacío | La aplicación usa Django y permisos del modelo. | Decisión de arquitectura. |

El código anterior se copió para lectura en
`docs/fase_1/proyecto_anterior/Proyecto_ETL_fuente/`, sin `.env`, credenciales ni
datos. El `.rar` original sigue siendo el artefacto canónico.

## 6. Seguridad y permisos

- `ejecutar_operacion` es la única puerta para importar y activar desde la web.
  Comprueba el permiso del usuario de la sesión antes de llamar al comando.
- `permisos_productividad` exige un grupo con un único miembro activo llamado
  `AlbertoMP-H`. Si el grupo tiene varios miembros o la cuenta está inactiva,
  deniega ambos permisos.
- La clave de sesión se guarda en `database/.django_secret_key` con permisos
  `600`, fuera de Git, o se toma de `DJANGO_SECRET_KEY`.
- El piloto y el ensayo usan bases y cookies separadas.
- Los comandos locales de administración siguen disponibles; no sustituyen la
  autorización web.

## 7. Estrategia de pruebas

| Nivel | Comando | Cobertura |
| --- | --- | --- |
| Suite completa | `.venv/bin/python src/manage.py test honda_operacion` | 35 pruebas del módulo. |
| Acceso | `.venv/bin/python src/manage.py test honda_operacion.test_acceso` | 5 pruebas de rol, permisos y sesión. |
| Carga web | `.venv/bin/python src/manage.py test honda_operacion.test_carga` | 6 pruebas de adjuntos, repetición y corrección. |
| Consulta | `.venv/bin/python src/manage.py test honda_operacion.test_consulta` | 5 pruebas de totales, procedencia e incidencias. |
| Versiones | `.venv/bin/python src/manage.py test honda_operacion.test_versiones` | 5 pruebas de historial, activación y concurrencia. |
| Ensayo | `.venv/bin/python src/manage.py test honda_operacion.test_ensayo` | 1 recorrido completo de 1054 → 1061 → 1054. |
| Conciliación y CLI | `python3 src/honda_operacion/productividad.py --data-dir data --detalle` | Conteos, totales y diferencias del corte. |

Las pruebas usan bases temporales. La base piloto solo se lee, salvo que una
tarea indique lo contrario y lo justifique.

## 8. Riesgos y decisiones abiertas

| Riesgo o decisión | Impacto | Estado |
| --- | --- | --- |
| Vigencia de `Base` en otros cortes | Atribución incorrecta | D01 abierta |
| Otras exclusiones de Kits y total de control | Indicador MP incompleto | D02 abierta |
| Parámetros y hora de extracción SAP | Trazabilidad temporal | D03 abierta |
| Códigos sin asignación o en conflicto | Regla de presentación | D04 abierta |
| Fila MP con actividad cero | Conteo del indicador | D05 abierta |
| `REPOSICION` frente a `Recepción` | Comparación con seguimiento | D06 abierta |
| Registro de una maestra revisada | Versionado de `Base` | D07 abierta |
| Cuenta y entorno de entrega | Operación del 18-dic | D08 abierta |
| Observaciones de Alberto | Cierre de P15.2 | D09 abierta |

## 9. Trazabilidad

| Criterio | Componente | Prueba o evidencia |
| --- | --- | --- |
| C01, C02 | `productividad.py` | CLI y `tests.py` |
| C03, C04 | `productividad.py` | CLI, `tests.py`; 1388/1054 y 46 asignaciones |
| C05, C06, C07 | `guardar_cierre`, `activar_reporte`, modelos | `test_carga`, `test_versiones` |
| C08 | `acceso.py` | `test_acceso` |
| C09 | `carga.py` | `test_carga` |
| C10 | `consulta.py` | `test_consulta` |
| C11 | `consulta.py` | `test_versiones` |
| C12 | `guardar_cierre` | cierre del 3-dic, 1324/901 |
| C13 | flujo completo | `test_ensayo` |
| C14 | piloto local | P15.1 y `manage.py check` |
