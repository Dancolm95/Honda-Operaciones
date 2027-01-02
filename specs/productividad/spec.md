# Especificación — PRODUCTIVIDAD

**ID:** PRODUCTIVIDAD
**Versión:** 0.5 (Operarios, Turno y desempeño según maqueta — borrador)
**Estado:** **borrador; requiere aprobación explícita.** La v0.4 sigue siendo la
última versión aprobada (Daniel, 10-dic-2026) para el bloque funcional visible
y se conserva como historial. La v0.3 sigue como base del piloto y de la demo
cancelada. La v0.5 propone únicamente alcance funcional y de presentación para
las pantallas `Configuración → Operarios`, `Turno` e `Histórico → Desempeño por
operario` de la
[maqueta](../../docs/maqueta/Maqueta-Honda-Desempeno-General.html); sus datos,
operarios, fechas y reglas de ejemplo no son reales ni aprobados. No implementa
código ni migraciones. Ver el [inventario](../inventario_rediseno_maqueta.md) y
el [ADR 0003](../../docs/adr/0003-rediseno-maqueta.md).
**Aprobación:** v0.4 aprobada por Daniel el 10 de diciembre de 2026 para el bloque funcional visible.
**Última actualización:** 2027-01-01

## 1. Objetivo

Registrar los valores de los extractos SAP 3001 y 3005 por código y centro,
conciliar el total publicado contra la suma de las cuatro actividades y
consolidar el indicador MP con exclusiones y atribución de personal
verificables. El resultado debe poder rastrearse hasta el archivo, la fila y la
regla que lo sustenta.

## 2. Alcance y exclusiones

**Incluye:**

- Lectura de los reportes 3001 y 3005 y de las hojas `Base` y `ZLP_70` del
  libro archivado del corte. El archivo y las hojas se registran en INGESTA;
  las demás hojas no pertenecen a esta capacidad.
- Conciliación por fila y consolidación MP por centro.
- Almacenamiento del cierre, sus reportes y sus versiones.
- Carga web, consulta, historial y activación de versiones.
- Acceso con permisos de importación y activación.
- Ensayo interno y preparación de la demostración local.

**Excluye:**

- Despacho, pendientes, movimientos y dashboard completo. Cada uno requiere su
  propia spec.
- Un indicador operativo definitivo mientras no se confirmen las exclusiones y
  la vigencia de `Base` para otros períodos.
- La aprobación de Operaciones sobre la presentación de incidencias.
- La cuenta definitiva y el entorno de entrega, aún por confirmar.

### 2.1 Alcance propuesto v0.5 (borrador)

La maqueta aporta estructura e interacción, no datos ni reglas. El borrador
propone:

- **Configuración → Operarios:** vista de personal activo/inactivo según la
  fecha consultada, códigos SAP con vigencia, ficha y métricas, con acciones
  para registrar, añadir código, cerrar vigencia, dar de baja, reactivar y
  editar perfil. Requiere definir identidad, fuente, vigencias y permisos
  (D10); los nombres, códigos y fechas de la maqueta son ficticios.
- **Turno (`Gestionar turno`):** asignación por operario y actividad en Local
  (Picking/Packing y otras aprobadas), con valor inicial/vigente, atendidas,
  pendientes, avance, estado y acciones; filtros, modales de asignar/ajustar/
  justificar y bitácora del turno. No se implementa como simulación ni en
  memoria: requiere modelos, reglas de asignación, persistencia, historial,
  correcciones y permisos (D11).
- **Histórico → Desempeño por operario:** filtros por mes, área y persona,
  Top 3, KPI, ranking y detalle diario. Requiere reglas de agregación,
  población, privacidad, períodos y presentación (D12); los rankings y cifras
  de la maqueta no se publican.
- **Navegación y accesos:** las pantallas anteriores se integran al shell y
  navegación del rediseño PANEL v0.4; `/cargar/`, `/cierres/` y las consultas
  existentes de Productividad se conservan accesibles hasta D15 de PANEL.
- **Sin cambios en lo aprobado:** conciliación, exclusiones MP/Kits,
  versiones, activación, permisos y reglas R01–R16 se conservan; el rediseño
  no altera cierres ni vuelve a calcular indicadores desde plantillas/JS.

## 3. Actores y permisos

| Actor | Puede | No puede |
| --- | --- | --- |
| Operador de productividad (`AlbertoMP-H`, provisional) | Ingresar, importar cierres, consultar, revisar historial y activar versiones | Administrar usuarios o cambiar reglas |
| Usuario sin `importar_cierre` | Consultar lo que su rol permita | Importar un cierre |
| Usuario sin `activar_reporte` | Consultar | Activar una versión |
| Administrador local | Ejecutar comandos de carga y activación | Sustituir la autorización de la web |

La cuenta `AlbertoMP-H` es provisional. La cuenta definitiva queda pendiente.

## 4. Fuentes y trazabilidad

| Fuente | Qué aporta | Ubicación |
| --- | --- | --- |
| `3001-2.xlsx`, `3005-2.XLSX` | Corte del 2 de diciembre: 33 y 22 filas | `data/` |
| `3001-3.xlsx`, `3005-3.XLSX` | Corte del 3 de diciembre: 28 y 22 filas | `data/` |
| `Seguimiento 02-12-2026.xlsx`, `Seguimiento 03-12-2026.xlsx` | Libro archivado: hojas `Base` y `ZLP_70`; las demás se archivan en INGESTA y no se consumen | `data/` |
| INGESTA | Archivo, catálogo de hojas, huellas y vista técnica | [`specs/ingesta/spec.md`](../ingesta/spec.md) |
| Confirmaciones de Operaciones | Kits, corrección `SPT09668`, totales de control | Registradas en este documento y en el [historial](../archivo/productividad_historial.md) |
| `Proyecto_ETL_fuente/src/etl/jobs/produccion.py` | Antecedente de suma de actividades y descarte de filas sin actividad | `docs/fase_1/proyecto_anterior/` |
| `Proyecto_ETL_fuente/src/etl/jobs/usuarios.py` | Antecedente de carga de la maestra | `docs/fase_1/proyecto_anterior/` |
| Diagnóstico | Inventario, calidad y relaciones entre reportes | `docs/fase_1/` |

Detalle completo y evidencia: [`productividad_historial.md`](../archivo/productividad_historial.md).

## 5. Reglas y estados

| ID | Regla | Fuente |
| --- | --- | --- |
| R01 | Leer cada fila y conservar archivo, fila, centro, código original y los siete valores de origen. El código se conserva como texto; la comparación usa una copia sin espacios exteriores. | Extractos; P01 |
| R02 | Calcular `suma_componentes = Recepción + Picking + Packing + Mantenimiento` y marcar `total_difiere` cuando el `Total` publicado sea distinto. No sustituir el total publicado. | Extractos; P02 |
| R03 | Conservar las filas `SP` y las de Kits en el origen. Excluirlas solo del indicador MP y registrar el motivo. `SPT09567` es Kits para este corte. | Confirmación de Operaciones del 3-dic-2026 |
| R04 | Aplicar la corrección confirmada de `SPT09668` a `BARRIENTOS ORTIZ, MIGUEL ANGEL` para el corte del 2 de diciembre. No trasladarla al 3 de diciembre sin confirmación. | Confirmación de Alberto del 3-dic-2026 |
| R05 | Atribuir cada código MP con la maestra vigente del corte. Si hay ausencia, nombre vacío o varias personas sin corrección, dejar la fila sin atribución y mostrar los candidatos. | `Base`; P04 |
| R06 | Guardar cierre, reportes y filas en una transacción. Conservar fecha operativa, fuente de la fecha, hora de importación, hora de extracción cuando exista y procedencia por fila. | P05 |
| R07 | Reconocer una repetición por nombre de archivo, número de fila y los siete valores. Repetir no duplica el cierre ni altera los totales. | P06 |
| R08 | Conservar un reporte corregido como versión inactiva. Mantener una sola versión activa por cierre y centro. Permitir volver a la anterior con confirmación explícita. | P07; confirmación del usuario |
| R09 | Exigir revisión antes de guardar si cambió la hoja `Base` o la hoja de control `ZLP_70` del libro del corte, aunque las asignaciones sean iguales. Se conserva la huella del archivo, `Base!A:C` y `ZLP_70`; las demás hojas no bloquean el cierre. | Confirmación del usuario del 4-dic-2026; P08.2a/b; P17 |
| R10 | Autorizar la importación y la activación en el servidor con los permisos `importar_cierre` y `activar_reporte`. Sin sesión, redirigir al ingreso; sin permiso, rechazar sin modificar datos. | P09 |
| R11 | La carga web acepta fecha, seguimiento y un reporte por centro; rechaza adjuntos faltantes, ilegibles, repetidos byte por byte, fechas sin reglas o seguimiento modificado sin guardar. Limita cada XLSX a 20 MiB y 100 MiB descomprimido. | P10 |
| R12 | La consulta muestra totales, procedencia, diferencias y incidencias de asignación de la versión activa. No recalcula indicadores ni consulta la maestra actual. | P11 |
| R13 | La activación exige POST con CSRF, permiso y confirmación del ID visto. Verifica en la misma transacción que la versión siga siendo la vigente; si cambió, pide revisar de nuevo. | P12 |
| R14 | Una carga rechazada no agrega historial. Cada guardado aceptado registra fecha, archivos, ID y resultado por centro en la misma transacción. | P13.2a |
| R15 | La fecha operativa proviene del libro de seguimiento o de una confirmación registrada, no de una fecha inferida del nombre del reporte SAP. | P08.3; diagnóstico |
| R16 | La identidad visual de la demostración sigue FormularioMP. Es una decisión de presentación, no una regla de negocio. | P14 |
| R17 (v0.5, borrador) | La ficha de operario, su estado activo/inactivo por fecha y sus códigos SAP con vigencia solo se publican cuando exista fuente y regla aprobadas (D10). No se infieren del ejemplo de la maqueta ni se asocian códigos por suposición; una persona con varios códigos conserva todos sus vínculos y vigencias. | Maqueta, `Configuración → Operarios`; D10; reglas de datos |
| R18 (v0.5, borrador) | Las asignaciones de Turno y su bitácora se persisten solo con reglas aprobadas (D11): valores iniciales y vigentes, ajustes o justificaciones con autor y momento, y permiso de servidor. No se usa el estado en memoria ni el selector de demostración; una pantalla sin reglas muestra estado pendiente y no cifras de ejemplo. | Maqueta, `Turno`/`Gestionar turno`; D11 |
| R19 (v0.5, borrador) | `Desempeño por operario` calcula y muestra únicamente indicadores con fórmula, población, período y privacidad aprobados (D12), reutilizando datos y atribución existentes; distingue sin dato de cero y no publica el ranking, Top 3 ni cifras de ejemplo. | Maqueta, `Histórico → Desempeño por operario`; D12 |
| R20 (v0.5, borrador) | El rediseño reutiliza `productividad.py`, los modelos existentes y las pantallas de cierre/versiones sin cambiar R01–R16 ni recalcular en el navegador. Ninguna función de carga, consulta o activación se retira mientras su destino en el acceso secundario o en `Cargar SAP` no esté verificado (PANEL D15). | Inventario §3 y §5; PANEL R20 |
| R21 (v0.5, borrador) | El acceso a las pantallas nuevas sigue la navegación y permisos que defina PANEL v0.4 (D11): cada escritura es POST con CSRF y permiso efectivo del servidor; los lectores no ven acciones de edición. `Vista de maqueta` no se traslada a producción. | Maqueta, cabecera y menú; PANEL R17/R19 |

## 6. Datos y validaciones

- **Códigos:** texto; conservar espacios y ceros iniciales.
- **Centros:** `3001` y `3005` como texto.
- **Actividades:** `Recepción`, `Picking`, `Packing`, `Mantenimiento`; el total
  publicado se conserva aparte.
- **Fecha operativa:** fecha del corte, con la fuente registrada.
- **Hora de extracción:** opcional; no se deduce de la fecha del archivo ni de
  los metadatos del XLSX.
- **Huellas:** SHA-256 del archivo, de las filas de `Base!A:C` y de `ZLP_70`.
- **Procedencia:** archivo, hoja, fila y columna por fila; las hojas ajenas se
  archivan en INGESTA y no se leen para el indicador.
- **Versiones:** una activa por cierre y centro; las anteriores consultables.
- **Errores:** encabezado incorrecto, código duplicado, archivo ilegible,
  adjunto faltante, fecha sin reglas, seguimiento modificado, permiso ausente.
  Cada error identifica archivo y celda cuando corresponda, y no guarda cambios.

## 7. Enfoque técnico

Aplicación Django local que lee los reportes SAP y el seguimiento, concilia por
fila, consolida MP, guarda cierres versionados y los expone en una web con
acceso restringido. No incluye despacho, pendientes, movimientos ni dashboard.

### 7.1 Módulos y responsabilidades

| Módulo | Responsabilidad | No hace |
| --- | --- | --- |
| `src/honda_operacion/productividad.py` | Leer XLSX, conciliar totales, clasificar SP/SPT/Kits, resolver `Base`, resumir y ejecutar la CLI de solo lectura. | Persistir ni autorizar. |
| `src/honda_operacion/ingesta.py` | Archivar el libro, registrar sus hojas y exponer la vista técnica. | Calcular indicadores ni sustituir el detalle SAP. |
| `src/honda_operacion/carga.py` | Formulario web, validación de adjuntos y llamada al comando de carga con el usuario de la sesión. | Reimplementar reglas de conciliación. |
| `src/honda_operacion/consulta.py` | Consulta de cierres, procedencia de filas, historial y activación con control de versión vigente. | Recalcular indicadores ni consultar la maestra actual. |
| `src/honda_operacion/acceso.py` | Rol único, permisos `importar_cierre` y `activar_reporte`, y puerta `ejecutar_operacion`. | Crear cuentas desde SAP o `Base`. |
| `src/honda_operacion/models.py` | Cierre, reportes, cargas e historial. | Guardar reglas de negocio. |
| `management/commands/guardar_cierre.py` | Cargar, conciliar, reconocer repeticiones y conservar versiones. | Aprobar el cierre ante Operaciones. |
| `management/commands/activar_reporte.py` | Activar una versión en una transacción y actualizar el resumen del centro. | Alterar la maestra. |
| `management/commands/crear_operador.py` | Preparar el rol y la cuenta local. | Otorgar privilegios globales. |
| `templates/` y `static/` | Acceso, carga, consulta, historial e identidad visual. | Sustituir la autorización del servidor. |

### 7.2 Modelo de datos y migraciones

| Modelo | Campos principales | Restricciones |
| --- | --- | --- |
| `CierreProductividad` | `fecha_operativa`, `origen_fecha_operativa`, `importado_en`, `resumen`, archivo del corte y huellas de `Base`/`ZLP_70` | Un cierre por fecha operativa cuando el comando lo identifica. |
| `ReporteProductividad` | `cierre`, `centro`, `archivo`, `hoja`, `sha256`, `extraido_en`, `filas`, `activo` | Una sola versión activa por cierre y centro. Permisos `importar_cierre` y `activar_reporte`. |
| `CargaProductividad` | `cierre`, `registrada_en`, `reportes` | Historial de intentos aceptados. |

Las filas se guardan como JSON con los valores originales, los campos
calculados y la hoja de procedencia. Las migraciones `0001` a `0004` crean los
modelos; las posteriores a `0005` agregan el enlace con INGESTA y la
procedencia, sin renumerar.

### 7.3 Entradas, salidas y errores

| Entrada | Validación | Salida | Error |
| --- | --- | --- | --- |
| Reporte 3001/3005 | XLSX legible, encabezados del formato, códigos no duplicados, máximo 20 MiB / 100 MiB descomprimido | Filas con procedencia, valores originales y conciliación | Identifica archivo y celda; no guarda |
| Seguimiento | Libro archivado; hojas `Base` y `ZLP_70`, encabezados y huellas SHA-256 del archivo, `Base!A:C` y `ZLP_70` | Asignaciones y control `ZLP_70` | Cambio en `Base` o `ZLP_70` exige revisión; una hoja ajena no bloquea |
| Formulario web | Fecha, tres adjuntos, extracción opcional, permisos | Recibo con resumen activo | Rechazo antes de persistir |
| Activación | POST con CSRF, permiso, ID confirmado y versión vigente | Nueva versión activa y resumen actualizado | `409` si cambió la versión; no modifica |
| Consulta | Sesión y permisos | Totales, filas y procedencia de la versión activa | `403` sin permiso; `404` si no existe |

### 7.4 Reutilización del ETL anterior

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

### 7.5 Seguridad y permisos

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

### 7.6 Estrategia de pruebas

| Nivel | Comando | Cobertura |
| --- | --- | --- |
| Suite completa | `.venv/bin/python src/manage.py test honda_operacion` | 35 pruebas del módulo. |
| Acceso | `.venv/bin/python src/manage.py test honda_operacion.test_acceso` | 5 pruebas de rol, permisos y sesión. |
| Carga web | `.venv/bin/python src/manage.py test honda_operacion.test_carga` | 6 pruebas de adjuntos, repetición y corrección. |
| Consulta | `.venv/bin/python src/manage.py test honda_operacion.test_consulta` | 5 pruebas de totales, procedencia e incidencias. |
| Versiones | `.venv/bin/python src/manage.py test honda_operacion.test_versiones` | 5 pruebas de historial, activación y concurrencia. |
| Integración INGESTA | `.venv/bin/python src/manage.py test honda_operacion.test_carga` | Una hoja ajena no bloquea; un cambio en `Base` o `ZLP_70` exige revisión. |
| Ensayo | `.venv/bin/python src/manage.py test honda_operacion.test_ensayo` | 1 recorrido completo de 1054 → 1061 → 1054. |
| Conciliación y CLI | `python3 src/honda_operacion/productividad.py --data-dir data --detalle` | Conteos, totales y diferencias del corte. |

Las pruebas usan bases temporales. La base piloto solo se lee, salvo que una
tarea indique lo contrario y lo justifique.

### 7.7 Riesgos y decisiones abiertas

| Riesgo o decisión | Impacto | Estado |
| --- | --- | --- |
| Vigencia de `Base` en otros cortes | Atribución incorrecta | D01 abierta |
| Hojas ajenas modificadas | Bloqueo indebido del corte | R09 v0.4; P17 |
| Otras exclusiones de Kits y total de control | Indicador MP incompleto | D02 abierta |
| Parámetros y hora de extracción SAP | Trazabilidad temporal | D03 abierta |
| Códigos sin asignación o en conflicto | Regla de presentación | D04 abierta |
| Fila MP con actividad cero | Conteo del indicador | D05 abierta |
| `REPOSICION` frente a `Recepción` | Comparación con seguimiento | D06 abierta |
| Registro de una maestra revisada | Versionado de `Base` | D07 abierta |
| Cuenta y entorno de entrega | Operación del 18-dic | D08 abierta |
| Observaciones de Alberto | Cierre de P15.2 | D09 abierta |

### 7.8 Trazabilidad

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
| C15 | `guardar_cierre`, INGESTA | `test_carga`; hoja ajena no bloquea |

### 7.9 Enfoque propuesto v0.5 (borrador)

**Reutilización.** Las pantallas nuevas no sustituyen la conciliación ni
duplican atribución: reutilizan `productividad.py` (lectura, conciliación,
clasificación y resolución de personas), los modelos `CierreProductividad`,
`ReporteProductividad` y `CargaProductividad` y las consultas existentes
(`consulta.py`). Los códigos SAP y alias se conservan como texto y con
procedencia; la relación con `Base` del día sigue las reglas ya aprobadas. El
shell y la navegación vienen de PANEL v0.4.

**Datos que faltan.** Operarios, turno y desempeño por operario no tienen hoy
modelos ni reglas aprobadas en la aplicación. Antes de crear tablas o
migraciones se requiere una spec aprobada y resolver D10–D13. No se usan como
fuente los nombres, códigos, fechas, asignaciones o cifras de la maqueta ni el
estado en memoria del prototipo. El rediseño puede entregar estados
explícitos de pendiente sin simular datos.

**Cálculo y servidor.** Cualquier indicador nuevo de desempeño se calcula en
Python sobre datos aprobados, con la misma trazabilidad a archivo/hoja/fila
cuando corresponda; las plantillas y JavaScript no recalculan ni alteran
cierres. Cada escritura (alta, vigencia, asignación, ajuste, justificación,
reactivación) será POST con CSRF, permiso del servidor y registro de autor y
fecha; las correcciones conservan historial. Ninguna regla de R01–R16 cambia
por el rediseño.

**Reutilización del ETL anterior.** No se localizó una interfaz equivalente en
`docs/fase_1/proyecto_anterior/Proyecto_ETL_fuente/`; la carga de la maestra se
contrasta con `usuarios.py` en §7.4 y las reglas de atribución vigentes no se
reinterpretan. La maqueta HTML es referencia visual y de interacción, no
especificación de negocio.

**Pruebas.** Base temporal y fixtures controlados; pruebas de permisos, POST,
historial, estados sin datos y no regresión de totales 1388/1054/1324/901.
Contraste en navegador con las secciones `Operarios`, `Turno` y `Desempeño por
operario` de la maqueta, sin copiar sus datos de ejemplo. El piloto solo se lee
salvo autorización expresa.

## 8. Criterios de aceptación

| ID | Criterio verificable | Fuente | Tareas |
| --- | --- | --- | --- |
| C01 | El corte del 2-dic devuelve 33 filas de 3001 y 22 de 3005; 3005 conserva sus 22 totales publicados en cero. | P01 | P01 |
| C02 | El corte del 2-dic muestra 0 diferencias de total en 3001 y 21 en 3005; la suma de actividades de 3005 es 1061. | P02 | P02 |
| C03 | La consolidación MP del 2-dic da 27 filas y 1388 en 3001, y 19 filas y 1054 en 3005, con motivos de exclusión. | P03 | P03 |
| C04 | Las 46 filas MP del 2-dic se resuelven con `Base` o la corrección confirmada; un conflicto sin corrección no se atribuye. | P04 | P04 |
| C05 | El cierre guardado conserva 55 filas y permite rastrear cada una hasta archivo y fila. | P05 | P05 |
| C06 | Repetir la misma carga deja un cierre, dos reportes y los mismos totales. | P06 | P06 |
| C07 | Una corrección de 3005 queda inactiva; al activarla el total pasa de 1054 a 1061 y al volver al original regresa a 1054. | P07 | P07, P12 |
| C08 | Sin sesión se pide ingreso; sin `importar_cierre` o `activar_reporte` se rechaza la operación sin modificar datos. | P09 | P09 |
| C09 | La carga web del 2-dic guarda 55 filas y muestra 1388 y 1054; un adjunto inválido no guarda. | P10 | P10 |
| C10 | La consulta del 2-dic muestra 1388 y 1054, la procedencia de las 55 filas, la fila Kits y 21 diferencias en 3005. | P11 | P11 |
| C11 | El historial muestra la versión activa y la inactiva; activar exige confirmación y no altera el otro centro. | P12 | P12 |
| C12 | El corte del 3-dic da 1324 en 3001 y 901 en 3005; sus 50 filas se guardan sin alterar el cierre del 2-dic. | P08.3/P08.4 | P08 |
| C13 | El ensayo automático reproduce 1054 → 1061 → 1054 en 3005 y conserva los otros tres totales. | P13.1 | P13 |
| C14 | La demostración local conserva los cuatro reportes activos, los totales 1388, 1054, 1324 y 901, y el acceso con la cuenta provisional. | P15.1 | P15 |
| C15 | Modificar una hoja ajena (`LT22` o `LRF1`) sin cambiar `Base` ni `ZLP_70` no bloquea el cierre; cambiar `Base` o `ZLP_70` exige revisión y no guarda. | P17 | P17 |
| C16 (v0.5, borrador) | Con datos y reglas aprobadas, `Operarios` muestra altas, códigos con vigencia, cierres, bajas/reactivaciones y métricas; sin esos datos o permiso muestra estado y no nombres, códigos ni fechas ficticias. Una persona con varios códigos aparece una sola vez. | R17; D10 | P18 |
| C17 (v0.5, borrador) | Con reglas aprobadas, el turno muestra inicial/vigente, atendidas, pendientes, avance, estado y bitácora; cada ajuste/justificación conserva autor, fecha/hora y motivo; sin reglas o datos muestra estado pendiente y no la simulación de la maqueta. | R18; D11 | P19 |
| C18 (v0.5, borrador) | `Desempeño por operario` aplica filtros aprobados de mes/área/persona, concilia sus totales con los cierres/atribuciones existentes, muestra detalle diario real y distingue sin dato de cero; sin reglas aprobadas no publica ranking ni cifras de ejemplo. | R19; D12 | P20 |
| C19 (v0.5, borrador) | Cargar cierre, consultar cierres y procedencia, versiones y activación siguen funcionando con los mismos totales de control 1388/1054/1324/901 y permisos; el shell nuevo no retira ni rompe esos accesos. | R20–R21; R01–R16 | P21 |
| C20 (v0.5, borrador) | No se copian en producción el selector `Vista de maqueta`, los nombres/códigos ficticios, fechas de ejemplo, turnos simulados ni cifras de ranking de la maqueta; cada pantalla bloqueada muestra un estado explícito. | R17–R19; PANEL R17 | P18–P21 |

## 9. Dudas abiertas

| ID | Pregunta | Falta | Bloquea |
| --- | --- | --- | --- |
| D01 | ¿Qué asignaciones de `Base` rigen para períodos distintos del 2 y 3 de diciembre? | Maestra con vigencia o confirmación por corte | P04 en otros cortes |
| D02 | ¿Existen otros códigos de Kits además de `SPT09567`? ¿Cuál es el total de control aprobado? | Confirmación de Operaciones | Cierre operativo |
| D03 | ¿Qué transacción, variante, parámetros, fecha, hora y período corresponden a cada libro SAP? | Pantalla o registro de exportación | P08, P11 |
| D04 | ¿Cómo se reporta un código sin asignación o con varias asignaciones vigentes? | Regla de Operaciones | P04, P11 |
| D05 | ¿Se excluye del conteo MP un código cuya suma de actividades sea cero, conservando la fila? | Confirmación de Operaciones | P03, P08 |
| D06 | ¿`REPOSICION` del seguimiento equivale siempre a `Recepción` del extracto? | Confirmación de Operaciones | P08.4 |
| D07 | ¿Cómo se registra una maestra revisada para un cierre existente sin perder la anterior? | Decisión funcional | P08.2b |
| D08 | ¿Cuál es la cuenta definitiva y el entorno de entrega del 18 de diciembre? | Confirmación de Daniel | P15 |
| D09 | ¿Qué observaciones y resultados de consulta y activación registró Alberto? | Registro del ensayo | P15.2 |
| D10 (v0.5) | ¿Qué identifica a un operario (cuenta, documento, nombre), de dónde salen altas/bajas y códigos SAP con vigencia, cómo se conserva el histórico y qué métricas y permisos muestra `Configuración → Operarios`? | Decisión funcional y reglas de datos; no usar los nombres/códigos ficticios de la maqueta | **Bloquea P18 y cualquier modelo/migración asociada.** |
| D11 (v0.5) | ¿Cómo se define el turno (fecha, área, actividades), quién asigna, ajusta y justifica, cómo se versionan los cambios y qué relación tiene con las metas de TABLERO y los reales SAP? | Decisión funcional y de operación; no asumir que los estados de la maqueta son reglas | **Bloquea P19.** |
| D12 (v0.5) | ¿Qué agregación, población, período, privacidad y fórmula definen KPIs, Top 3, ranking y detalle diario de `Desempeño por operario`? | Decisión con Operaciones y contraste con datos reales; no usar cifras de ejemplo | **Bloquea P20 y, si comparte fuentes, TABLERO T23/PANEL V07.** |
| D13 (v0.5) | ¿Qué retención, correcciones históricas y relación con `Base`/`Seguimiento` y `3001`/`3005` rigen los registros de operarios y turno, y quién puede leerlos? | Decisión funcional y de permisos; PANEL D11 | **Afecta P18–P21; no se infiere de la maqueta.** |

## 10. Historial de cambios

| Fecha | Versión | Cambio | Autor |
| --- | --- | --- | --- |
| 2026-12-07 | 0.1 | Migración desde `specs/productividad.md` a la estructura SDD. Se conserva el original en `historial.md`. | Daniel |
| 2026-12-07 | 0.2 | Aprobación explícita para el alcance del piloto y la demo del 18 de diciembre. | Daniel |
| 2026-12-07 | 0.3 | Fusión del plan técnico en la spec; simplificación del proceso. Sin cambio de reglas. | Daniel |
| 2026-12-10 | 0.4 | R09 por hoja; enlace con INGESTA y procedencia de libro/hoja. Aprobada por Daniel el 10-dic-2026. | OpenCode |
| 2027-01-01 | 0.5 (borrador) | Propone alcance de `Configuración → Operarios`, `Turno` y `Histórico → Desempeño por operario` según la maqueta, sin modelos ni datos ficticios. Añade R17–R21, C16–C20 y D10–D13; conserva v0.4 aprobada como historial. | OpenCode |
