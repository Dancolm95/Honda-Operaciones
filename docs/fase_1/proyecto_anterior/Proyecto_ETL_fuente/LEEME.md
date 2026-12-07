# Fuente del ETL anterior

Esta carpeta es una copia de lectura del código de `../Proyecto_ETL.rar`,
extraída el 7 de diciembre de 2026. El `.rar` sigue siendo el artefacto
original y la referencia canónica.

**Propósito.** Permitir que las specs y los agentes citen el script concreto
que sustenta una regla y comparen el comportamiento anterior con el actual,
sin depender de abrir el archivo comprimido.

**Exclusiones.** No se copiaron `.env`, `pass.py`, `config.py`, `.git/`,
`data/`, `logs/`, `.vscode/` ni `__pycache__/`. Los dos primeros contienen
credenciales o un *pepper*; el resto son datos locales, historial o artefactos
de ejecución. El código copiado lee sus credenciales de variables de entorno.

**No ejecutar desde aquí.** El ETL espera PostgreSQL o Supabase y variables
`DB_*` o `SUPABASE_*` que no forman parte del repositorio. Esta copia sirve
para lectura y trazabilidad.

## Archivos relevantes

| Módulo | Script | Uso actual |
| --- | --- | --- |
| Productividad | `src/etl/jobs/produccion.py` | Antecedente de lectura, suma de actividades y descarte de filas sin actividad. |
| Productividad | `src/etl/jobs/indicador_produccion.py` | Antecedente del indicador MP y sus exclusiones. |
| Productividad | `src/etl/jobs/usuarios.py` | Antecedente de carga de la maestra de usuarios. |
| Productividad | `src/etl/functions/lt3001.py`, `lt3005.py` | Antecedente de transformación por centro. |
| MOVIMIENTOS | `src/etl/jobs/lt22.py` | Antecedente de renombrado, descarte y clasificación de movimientos. |
| Común | `src/etl/utils/`, `src/etl/functions/cargar_datos.py` | Conversión, encabezados y carga. |

Las reglas vigentes no se deducen de este código: están en
`specs/`. Cualquier diferencia entre el ETL anterior y el comportamiento
actual debe quedar registrada en la spec o en el plan de la capacidad.
