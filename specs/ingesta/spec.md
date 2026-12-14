# Especificación — INGESTA

**ID:** INGESTA
**Versión:** 0.4 (una sola representación por celda en la consulta)
**Estado:** aprobada
**Aprobación:** v0.1 aprobada por Daniel el 10 de diciembre de 2026 para el
bloque funcional visible. La v0.2 aprobada documenta la decisión del 10-dic-2026
sobre LT22. La v0.3 fue aprobada explícitamente por Daniel el 14-dic-2026:
cambia R07 y R08 y agrega R12, R13, C10, C11, D08 y D09. **La v0.4 fue aprobada
explícitamente por Daniel el 14-dic-2026:** cambia R07, R08 y R12, y ajusta C09
y C10.
**Última actualización:** 2026-12-14

**Impacto de la v0.3.** Solo cambia la presentación de la consulta del libro
(`/ingesta/`): no altera modelos, migraciones, carga, bytes, huellas ni el
versionado por hoja, y no toca PRODUCTIVIDAD ni MOVIMIENTOS. Tampoco decide
D-A (fuente, frecuencia y modo de captura); esa decisión sigue abierta para la
ingesta de crudos y el avance por hora. Habilita I03b.1 e I03b.2; no publica
indicadores ni cambia el estado `por_confirmar` de las hojas.

**Impacto de la v0.4.** Cambia R07, R08 y R12, ajusta C09 y C10 y sus
referencias en §2, §4, §6, §7.1, §7.3, §7.6, §7.7 y §7.8. La consulta muestra
una sola representación por celda, como texto y sin flecha ni desplegable de
«Valor original»; el valor original permanece en el XLSX archivado y la
búsqueda encuentra la fila por el valor original o por el formateado. Aplica
también a `LT22`, que conserva la representación aprobada en C09. Solo cambia
la presentación de `/ingesta/`: no altera modelos, migraciones, carga, bytes,
huellas, catálogo ni versionado por hoja, y no toca PRODUCTIVIDAD ni
MOVIMIENTOS. Sustituye el desplegable implementado en I03b.1 y habilita
I03b.3. No decide D-A.

## 1. Objetivo

Archivar una copia congelada del libro de seguimiento de cada corte, registrar
todas sus hojas con procedencia y huella, validar los encabezados contra un
contrato y ofrecer una consulta del libro de solo lectura. No calcula indicadores,
no clasifica movimientos y no sustituye los reportes SAP.

## 2. Alcance y exclusiones

**Incluye:**

- Carga manual de una copia congelada del libro por corte.
- Archivo de los bytes y SHA-256; un origen por contenido y un evento por
  intento de carga.
- Registro de todas las hojas: nombre, fila de encabezado, rango, columnas,
  SHA-256, estado y período.
- Contratos de hoja con encabezados requeridos, columnas clave, módulo y tipo.
- Consulta del libro de solo lectura, con la representación de cada celda,
  filtros por corte y hoja, búsqueda y estado (`por_confirmar` cuando
  corresponda).
- Representación legible de cada celda según el formato numérico que declara el
  propio XLSX, como una sola representación en texto y sin desplegable; el valor
  original permanece en el XLSX archivado.
- Separación en bloques de las hojas que contienen varias tablas, títulos de
  bloque o encabezados repetidos.
- Versionado por hoja: una hoja cambiada crea una versión nueva; la anterior
  sigue consultable.
- Permisos `archivar_libro` y `ver_ingesta`.

**Excluye:**

- Calcular indicadores, clasificar movimientos o conciliar totales de negocio.
- Reemplazar el detalle de los reportes SAP o sus íconos.
- Importar automáticamente desde una carpeta o inferir la fecha del nombre.
- Editar el libro, completar celdas o convertir fechas y fórmulas.
- Interpretar `#REF!` o los códigos de ícono SAP (`@09@`, `@0A@`) como estados
  o etiquetas de negocio.
- Publicar `ZLP_75`, `ZLP_55`, `Local`, `Hub` o `Recepcion` como indicadores.

## 3. Actores y permisos

| Actor | Puede | No puede |
| --- | --- | --- |
| Administrador local | Archivar el libro, ver la consulta del libro y confirmar el corte | Calcular indicadores ni aprobar reglas de Operaciones |
| Operador habilitado | Archivar y ver según sus permisos | Cambiar contratos ni publicar hojas |
| Operaciones | Validar hojas y equivalencias | — |

Los permisos son `archivar_libro` y `ver_ingesta`. Se otorgan al grupo del
administrador local y se comprueban con `user.has_perm`, de forma independiente
de `permisos_productividad`.

## 4. Fuentes y trazabilidad

| Fuente | Hojas | Filas | Bytes | SHA-256 |
| --- | ---: | ---: | ---: | --- |
| `data/Seguimiento 02-12-2026.xlsx` | 10 | 2.872 | 902.398 | `892b042d4051592391593705b48b3791f8b5224879152c7b2ec79ebfccd73bfd` |
| `data/Seguimiento 03-12-2026.xlsx` | 10 | 2.834 | 787.905 | `aeb255044e7b50507804ca96c500bd62c05ad39bd76fd1b163a9a617208d91e8` |

El conteo de filas incluye el encabezado de cada hoja. Hojas del corte del 3 de
diciembre:

| Hoja | Filas | Fila de encabezado | Rol | Estado inicial |
| --- | ---: | ---: | --- | --- |
| `Base` | 49 | 1 | Maestra de personas | `habilitada` (PRODUCTIVIDAD) |
| `ZLP_70` | 43 | 1 | Control de productividad | `habilitada` (PRODUCTIVIDAD) |
| `LT22` | 1.774 | 1 | Control de movimientos | `habilitada` (MOVIMIENTOS, control) |
| `ZLP_99` | 2 | 1 | Control de packing | `por_confirmar` (PACKING) |
| `LRF1` | 336 | 1 | Control de pendientes | `por_confirmar` (PENDIENTES) |
| `ZLP_75` | 101 | 2 | Resumen de exportación por confirmar | `por_confirmar` |
| `ZLP_55` | 263 | 2 | Resumen de exportación por confirmar | `por_confirmar` |
| `Local` | 64 | 1 | Tablero de área | `por_confirmar` |
| `Hub` | 38 | 1 | Tablero de área | `por_confirmar` |
| `Recepcion` | 164 | 1 | Tablero de área | `por_confirmar` |

Otras fuentes:

- [`docs/fase_1/02_inventario_reportes_sap.md`](../../docs/fase_1/02_inventario_reportes_sap.md)
- [`docs/fase_1/03_relaciones_entre_reportes.md`](../../docs/fase_1/03_relaciones_entre_reportes.md)
- [`docs/fase_1/05_calidad_de_datos.md`](../../docs/fase_1/05_calidad_de_datos.md)
- `Proyecto_ETL_fuente/src/etl/jobs/usuarios.py` y `lt22.py`

El formato de cada celda se toma del estilo declarado en el XLSX
(`xl/styles.xml`: `cellXfs` y `numFmts`), no de una heurística sobre el valor.
La consulta no expone el valor original junto a esa representación: el XLSX
archivado lo conserva y la búsqueda lo acepta igual que el texto formateado.

Los archivos de `data/` no se versionan. La especificación cita nombres,
tamaños y huellas; el `.rar` original sigue siendo el artefacto canónico.

## 5. Reglas y estados

| ID | Regla | Fuente |
| --- | --- | --- |
| R01 | Archivar los bytes exactos por SHA-256: un solo origen por contenido. Registrar cada intento, incluida una repetición, con hora de importación. Un archivo distinto crea otro origen. | M03a; decisión de diseño del 10-dic-2026 |
| R02 | Cargar una copia congelada por corte con fecha explícita. No inferir la fecha desde el nombre, los metadatos ni la fecha de modificación. | R15 de PRODUCTIVIDAD; M03b |
| R03 | Registrar todas las hojas del libro: nombre, fila de encabezado, rango, columnas, huella y estado. Una hoja desconocida se marca; no se importa por suposición. | Diagnóstico; catálogo del 10-dic-2026 |
| R04 | Validar cada hoja contra su contrato: fila de encabezado, encabezados requeridos y columnas clave. El error identifica hoja y celda; no bloquea las hojas de otros módulos. | M02; P01 |
| R05 | La huella del libro completo es de archivo; la identidad y el versionado son por hoja. Una hoja cambiada crea una versión nueva y la anterior sigue consultable. | R09; M03a; decisión del 10-dic-2026 |
| R06 | INGESTA no calcula indicadores, no clasifica ni reemplaza el detalle SAP. Cada módulo consume solo sus hojas de contrato; el detalle y los íconos siguen en el reporte SAP. | PRODUCTIVIDAD; MOVIMIENTOS R05 |
| R07 | La consulta del libro es de solo lectura y muestra, por celda, una única representación en texto: la legible cuando existe según R08 y R12, o el valor en crudo cuando no. No ofrece flecha ni desplegable de «Valor original», ni abre la celda para mostrar el serial; ese valor permanece en el XLSX archivado. La búsqueda encuentra la fila por el valor original o por la representación mostrada, sin distinguir mayúsculas. Muestra el estado `por_confirmar`, no publica totales oficiales ni indicadores y exige `ver_ingesta`. | Solicitud de Daniel del 10-dic-2026; ajustes del 14-dic-2026 |
| R08 | Conservar textos, ceros iniciales, espacios y seriales en el origen. La consulta muestra una representación legible de fechas, horas, porcentajes y decimales tomada del formato declarado por el XLSX (R12), sin exponer ni desplegar el valor original; ese valor sigue en el XLSX archivado y la búsqueda lo acepta igual que la representación. No se interpreta `#REF!` ni se completan celdas, y el período se registra explícitamente. | AGENTS; diagnóstico; decisión de Daniel del 14-dic-2026 |
| R09 | La carga es manual por corte; no se vigilan carpetas ni se importa automáticamente. El libro no se edita en la aplicación. | Decisión del 10-dic-2026 |
| R10 | No se elimina historia. Una corrección del libro crea una versión nueva; la anterior sigue consultable. | R08; M03a |
| R11 | `LRF1`, `ZLP_99`, `ZLP_75`, `ZLP_55`, `Local`, `Hub` y `Recepcion` quedan `por_confirmar` hasta que su spec o regla se apruebe; solo se ven en la consulta del libro. `LT22` queda habilitada como control de MOVIMIENTOS. | Decisión del 10-dic-2026 |
| R12 | La representación legible de una celda usa el formato numérico que el propio XLSX declara en su estilo. No se deduce el tipo por el valor ni se crean mapas por suposición. Si la celda tiene una representación legible, la tabla muestra solo esa representación, como texto y sin flecha ni desplegable. Un formato no reconocido o un valor no convertible se muestran en crudo. El valor original no se expone en la consulta: permanece en el XLSX archivado y la búsqueda lo encuentra. | Decisión de Daniel del 14-dic-2026; hallazgos de la consulta |
| R13 | Las hojas con varias tablas se muestran por bloques de filas contiguas con datos. Los títulos de bloque (fila combinada en todo el ancho usado) y los encabezados repetidos no se tratan como filas de datos. Un bloque sin el encabezado registrado se muestra con letras de columna de Excel; no se inventan encabezados. Las filas vacías de borde se omiten y los tramos vacíos internos se indican sin mostrarse como filas. | Decisión de Daniel del 14-dic-2026; ZLP_55, ZLP_75, Local, Hub y Recepcion |

## 6. Datos y validaciones

- **Archivo:** XLSX legible, máximo 20 MiB y 100 MiB descomprimido.
- **Huella del archivo:** SHA-256 sobre los bytes originales.
- **Huella de la hoja:** SHA-256 sobre el JSON canónico de celdas con
  coordenada y valor, ordenado; permite comparar versiones de una hoja.
- **Encabezados:** cada contrato declara la fila de encabezado y los campos
  requeridos. `ZLP_75` y `ZLP_55` usan la fila 2; las demás, la fila 1.
- **Valores:** texto original; conservar ceros, espacios y seriales. La
  consulta muestra una sola representación por celda según R12 y no expone el
  valor original; el XLSX no se altera y la búsqueda acepta el valor original o
  la representación.
- **Presentación en la tabla:** una celda con representación legible se muestra
  solo con ese texto; no hay flecha, enlace ni desplegable de «Valor original»,
  ni apertura de celda para ver el serial. Una celda sin formato reconocido o
  con un valor no convertible se muestra con su valor en crudo.
- **Búsqueda:** localiza la fila por el valor original o por la representación
  mostrada, sin distinguir mayúsculas. Buscar un serial de fecha u hora
  encuentra la misma fila que buscar su texto formateado.
- **Formatos declarados:** la consulta lee el atributo `s` de cada celda y
  `xl/styles.xml` (`cellXfs` → `numFmtId` y `numFmts` personalizados). La
  representación se aplica así:

  | `numFmtId` | Tipo declarado | Presentación |
  | --- | --- | --- |
  | 14, 16, 17 | Fecha | `DD/MM/AAAA` |
  | 18, 19, 20, 21, 164 | Hora | `HH:MM:SS` (24 h, redondeo al segundo) |
  | 9 | Porcentaje | `0%` |
  | 10 | Porcentaje | `0.00%` |
  | 1 | Entero | sin decimales |
  | 2 | Decimal | `0.00` |
  | 0, 49 (`@`) | General o texto | en crudo (el texto tal como está) |
  | Otro | No reconocido | en crudo |

  La conversión de serial a fecha u hora solo se aplica cuando la celda declara
  ese formato: un número sin él se muestra en crudo. Las fechas usan la base
  1899-12-30; los seriales anteriores a 61 se muestran en crudo. La hora se
  redondea al segundo y se muestra en 24 h. El porcentaje multiplica por 100
  con los decimales declarados. Los números se redondean con los decimales
  declarados. El separador decimal es `.`. Las fechas y horas que ya vienen en
  texto no se reinterpretan.
- **Códigos y errores:** `#REF!`, `@09@`, `@0A@` y similares se muestran como
  texto del origen; no se interpretan ni se convierten en estados (D08).
- **Bloques y secciones:** un bloque es un tramo máximo de filas contiguas con
  al menos una celda no vacía. Un título de bloque es una fila combinada en todo
  el ancho usado con un único valor (por ejemplo `A1:S1`). Un encabezado
  repetido es una fila cuyos valores coinciden con la fila de encabezado
  registrada. Ni el título ni el encabezado repetido son filas de datos; el
  encabezado repetido abre un bloque nuevo con los mismos encabezados. Si el
  primer encabezado del bloque no coincide con el registrado, el bloque usa las
  letras de columna (`A`…`AD`) y todas sus filas se muestran como datos. Las
  filas vacías de borde se omiten; los tramos vacíos internos se indican con el
  rango omitido y no consumen página. Los conteos del catálogo
  (`HojaOrigen.filas` y `rango`) no cambian.
- **Consulta de LT22:** en los cortes 02-12 y 03-12, la consulta muestra los
  encabezados del extracto MOVIMIENTOS de 69 columnas y una representación
  legible de fechas/horas como única representación, sin flecha ni desplegable.
  Esa representación tiene precedencia sobre R12; el formato declarado solo
  completa las columnas que no cubre. Los valores y encabezados originales
  siguen en el XLSX archivado, la búsqueda encuentra la fila por el serial o por
  la fecha/hora formateada, y la hoja se identifica por su huella aprobada.
- **Estados:** `archivada` (registrada, sin módulo), `por_confirmar` (sin regla
  aprobada) y `habilitada` (un módulo la consume).
- **Errores:** archivo ilegible, hoja desconocida, hoja faltante, encabezado
  distinto o fila de encabezado incorrecta. Cada error identifica hoja y celda
  cuando corresponda; no se guarda una hoja inválida.
- **Período:** se registra la fecha del corte y, si la hoja lo declara, el
  período o acumulado; no se deduce del nombre.

## 7. Enfoque técnico

Módulo Django local que archiva el libro, registra sus hojas y las expone en
una consulta del libro. No incorpora reglas de negocio ni indicadores.

### 7.1 Módulos y responsabilidades

| Módulo | Responsabilidad | No hace |
| --- | --- | --- |
| `src/honda_operacion/ingesta.py` | Leer el libro, listar hojas, calcular huellas y validar contratos. | Calcular indicadores ni clasificar. |
| `src/honda_operacion/productividad.py` | Leer valores; una variante para la consulta devuelve además el formato declarado por celda. | Cambiar el contrato actual de `leer_hoja` ni interpretar el tipo por el valor. |
| `src/honda_operacion/consulta_ingesta.py` | Calcular una sola representación por celda, detectar bloques, buscar y paginar. | Escribir, clasificar, calcular totales ni exponer el valor original. |
| `models.ArchivoOrigen` | Guardar nombre, SHA-256, bytes y fecha de recepción. | Interpretar hojas. |
| `models.CargaOrigen` | Registrar cada intento, el corte y si es repetición. | Deducir la fecha del corte. |
| `models.HojaOrigen` | Guardar nombre, fila de encabezado, rango, huella, encabezados y estado. | Publicar totales. |
| `models.ContratoHoja` | Declarar módulo, tipo, fila de encabezado, encabezados requeridos y columnas clave. | Aprobar reglas de negocio. |
| `models.HojaVigente` | Seleccionar la hoja vigente por corte y nombre. | Borrar versiones anteriores. |
| `management/commands/archivar_libro.py` | Archivar un libro real y registrar sus hojas. | Importar datos a un módulo. |
| `templates/consulta_ingesta.html` | Consulta del libro: cortes, archivos, hojas y selector de bloque. | Mostrar indicadores, inventar encabezados ni desplegar el valor original. |
| `static/ingesta.css` | Ancho de columna, desplazamiento y separadores de bloque. | Duplicar la identidad visual. |
| `test_ingesta.py` | Verificar archivo, hojas, contratos, versiones y consulta. | — |

### 7.2 Modelo de datos y migraciones

| Modelo | Campos principales | Restricciones |
| --- | --- | --- |
| `ArchivoOrigen` | `nombre`, `sha256`, `contenido`, `recibido_en` | `sha256` único; un origen por contenido. |
| `CargaOrigen` | `archivo`, `corte`, `nombre_recibido`, `registrada_en`, `repetida` | Cada intento aceptado es un evento. |
| `HojaOrigen` | `archivo`, `nombre`, `fila_encabezado`, `sha256`, `filas`, `columnas`, `encabezados`, `estado`, `periodo` | Una hoja por archivo y nombre. |
| `ContratoHoja` | `nombre`, `modulo`, `tipo`, `fila_encabezado`, `encabezados_requeridos`, `columnas_clave`, `estado` | Un contrato por nombre de hoja. |
| `HojaVigente` | `corte`, `hoja` | Una hoja vigente por corte y nombre; el historial queda en `HojaOrigen`. |

Las migraciones nuevas siguen a `0005`; no se renumeran las existentes. Los
permisos `archivar_libro` y `ver_ingesta` se declaran en el modelo y se
otorgan al grupo del administrador local. La v0.3 no agrega modelos ni
migraciones: la representación legible y los bloques se calculan al leer el
XLSX archivado y no se persisten. La v0.4 tampoco: solo cambia qué se muestra
por celda, porque una única representación se calcula al leer y no se guarda.

### 7.3 Entradas, salidas y errores

| Entrada | Validación | Salida | Error |
| --- | --- | --- | --- |
| Libro XLSX | Legible, tamaño, hojas y contratos | Archivo, eventos y hojas registradas | Identifica hoja y celda; no archiva |
| Repetición | Misma huella | Un origen y un evento nuevo con `repetida=True` | — |
| Libro corregido | Misma fecha de corte, otra huella | Versiones nuevas de las hojas cambiadas | No sobrescribe la anterior |
| Consulta del libro | Sesión y `ver_ingesta` | Hojas con conteos, encabezados, huella y estado | `403` sin permiso |
| Consulta de LT22 | Sesión, `ver_ingesta` y huella de hoja aprobada | Encabezados MOVIMIENTOS y fechas/horas legibles como única representación, sin desplegable | Sin huella aprobada, usa los encabezados propios de la hoja |
| Formato de celda | Estilo `s`, `cellXfs` y `numFmts` legibles | Una sola representación legible por celda, sin desplegable del valor original | Formato no reconocido o valor no convertible: se muestra en crudo |
| Búsqueda en la consulta | Texto de búsqueda | Encuentra la fila por el valor original o por la representación mostrada | Sin coincidencia: no muestra filas |
| Hoja con varios bloques | Filas contiguas, títulos combinados y encabezado repetido | Bloques con selector, búsqueda y paginación por bloque | Sin bloques con datos: «No hay filas de datos»; no se inventan filas ni encabezados |

### 7.4 Reutilización del ETL anterior

| Regla | Script anterior | Diferencia | Aprobación |
| --- | --- | --- | --- |
| Lectura de la maestra | `usuarios.py` lee un CSV, filtra `SPT` e inserta usuarios | La aplicación archiva el libro y no crea usuarios ni filtra filas | Diferencia aprobada para el piloto |
| Lectura de movimientos | `lt22.py` lee un CSV de 33 columnas | La aplicación lee la hoja `LT22` del libro y no la clasifica | D06; M05 |
| Archivo de bytes | No existe en el ETL anterior | Se reutiliza el patrón de M03a: un origen por SHA-256 y un evento por intento | M03a |
| Formato XLSX | El ETL anterior usa CSV | La aplicación lee XLSX y conserva coordenadas | Decisión de arquitectura |
| Presentación legible y bloques | `conversion_csv.py::convertir_excel_a_csv` exporta la primera hoja a CSV, sin formatos de celda ni bloques | La consulta lee el XLSX archivado, aplica el formato declarado por celda como única representación y separa bloques | Decisión de Daniel del 14-dic-2026 |

### 7.5 Seguridad y permisos

- La consulta del libro es de solo lectura y exige `ver_ingesta`; el archivo exige
  `archivar_libro`.
- El libro puede contener datos personales; la base queda fuera de Git.
- No se vigilan carpetas ni se ejecutan importaciones automáticas.
- No se copian credenciales ni datos del ETL anterior.

### 7.6 Estrategia de pruebas

| Nivel | Comando | Cobertura |
| --- | --- | --- |
| Archivo | `.venv/bin/python src/manage.py test honda_operacion.test_ingesta` | Dos libros, repetición, origen único y eventos. |
| Hojas | El mismo comando | 10 hojas, fila de encabezado, huellas, desconocida y faltante. |
| Versiones | El mismo comando | Hoja cambiada, versión nueva y anterior consultable. |
| Consulta | El mismo comando | 200 con permiso, 403 sin permiso, estados `por_confirmar`. |
| Formatos | El mismo comando | Fecha, hora, porcentaje, entero, decimal, formato desconocido, valor sin formato, `@09@`, `#REF!` y vacíos; una sola representación por celda, sin desplegable, y búsqueda por el valor original o el formateado. |
| Bloques | El mismo comando | ZLP_55, ZLP_75, Local, Hub y Recepcion; títulos y encabezados repetidos; bordes y tramos vacíos; búsqueda y paginación por bloque. |
| Regresión | `.venv/bin/python src/manage.py test honda_operacion` | La suite completa sigue pasando. |

### 7.7 Riesgos y decisiones abiertas

| Riesgo o decisión | Impacto | Estado |
| --- | --- | --- |
| Nombres y encabezados variables | Contratos que fallan en otros cortes | D01 abierta |
| Fórmulas sin valor cacheado | Hoja vacía o incompleta | R08; se marca |
| Crecimiento del libro | Límite de 20/100 MiB | D07 abierta |
| Duplicidad con `ArchivoMovimientos` | Dos modelos de archivo | Unificación futura |
| `ZLP_75`/`ZLP_55` sin validar | No se publican | R11; Operaciones |
| Datos personales en la vista | Acceso indebido | `ver_ingesta` |
| Formatos personalizados no reconocidos | Se muestra el valor en crudo | R12 |
| El valor original no se ve en pantalla | Un dato raro no se puede auditar en la consulta | El XLSX archivado conserva bytes y valores; la búsqueda acepta ambas formas | R12; I03b.3 |
| Bloques detectados por estructura | Un título no detectado se ve como fila; un encabezado no repetido usa letras de columna | R13; probar con los cortes 02-12 y 03-12 |
| Códigos de ícono sin mapa | No se presentan como estado de negocio | D08 abierta |

### 7.8 Trazabilidad

| Criterio | Componente | Prueba o evidencia |
| --- | --- | --- |
| C01, C02 | `archivar_libro`, modelos | `test_ingesta`; hashes |
| C03 | `CargaOrigen` | `test_ingesta`; dos cargas |
| C04 | `HojaOrigen`, `HojaVigente` | `test_ingesta`; copia corregida |
| C05 | `ContratoHoja` | `test_ingesta`; hoja desconocida/faltante |
| C06, C07 | `templates/consulta_ingesta.html` | `test_ingesta`; 200/403 |
| C08 | `ingesta.py`, `consulta_ingesta.py` | Revisión; no hay cálculo |
| C09 | `consulta_ingesta.py`, `templates/consulta_ingesta.html` | `test_ingesta`; LT22 de ambos cortes |
| C10 | `consulta_ingesta.py`, `templates/consulta_ingesta.html` | `test_ingesta`; formatos declarados, representación única y búsqueda por ambas formas |
| C11 | `consulta_ingesta.py`, `templates/consulta_ingesta.html` | `test_ingesta`; bloques de ZLP_55, ZLP_75 y tableros |

## 8. Criterios de aceptación

| ID | Criterio verificable | Fuente | Tareas |
| --- | --- | --- | --- |
| C01 | Los libros del 02-12 y 03-12 se archivan con sus huellas y bytes recuperables. | R01 | I01 |
| C02 | El 03-12 registra 10 hojas con fila de encabezado, filas, columnas, huella y estado; `LRF1`, `ZLP_99`, `ZLP_75`, `ZLP_55` y los tableros quedan `por_confirmar`. | R03, R11 | I02 |
| C03 | Dos cargas del mismo archivo dejan un origen y dos eventos; un archivo distinto crea otro origen. | R01 | I01 |
| C04 | Una hoja cambiada crea una versión nueva y la anterior sigue consultable. | R05, R10 | I04 |
| C05 | Una hoja desconocida o un encabezado distinto se reporta con hoja y celda; las demás hojas no se bloquean. | R03, R04 | I02 |
| C06 | La consulta del libro muestra cortes, archivos y hojas con conteos, encabezados, huella, estado, filtros y búsqueda; 403 sin permiso; no muestra totales. | R07 | I03b |
| C07 | `LRF1`, `ZLP_99`, `ZLP_75`, `ZLP_55`, `Local`, `Hub` y `Recepcion` solo aparecen en la consulta del libro como `por_confirmar`. | R11 | I03b |
| C08 | INGESTA no calcula indicadores, no clasifica y no reemplaza el detalle SAP. | R06 | Todas las tareas |
| C09 | En los cortes 02-12 y 03-12, la consulta de LT22 muestra los encabezados del extracto MOVIMIENTOS y fechas/horas legibles como única representación, sin desplegable; los valores originales permanecen en el XLSX archivado y no se altera. | R08, R11 | I03b |
| C10 | La consulta muestra una sola representación por celda según el formato declarado por el XLSX: el texto legible cuando existe y el valor en crudo cuando el formato no se reconoce o el valor no se convierte; no hay flecha ni desplegable de «Valor original»; la búsqueda encuentra la fila por el valor original o el formateado; `@09@`, `@0A@` y `#REF!` quedan en crudo. | R07, R08, R12 | I03b.1, I03b.3 |
| C11 | `ZLP_55` y `ZLP_75` se ven por bloques, sin títulos ni encabezados repetidos como datos; `Local`, `Hub` y `Recepcion` se agrupan por bloques; la búsqueda y la paginación respetan el bloque; no se inventan encabezados. | R07, R13 | I03b.2 |

## 9. Dudas abiertas

| ID | Pregunta | Falta | Bloquea |
| --- | --- | --- | --- |
| D01 | ¿Los nombres de hoja se mantienen en todos los cortes? | Confirmación de Operaciones | Contratos estables |
| D02 | ¿Qué hojas son diarias y cuáles acumuladas o mensuales? | Confirmación de Operaciones | Período |
| D03 | ¿`ZLP_75` y `ZLP_55` equivalen a `RESUMEN EXPORTACION`? | Validación de Operaciones | Publicación futura |
| D04 | ¿`Local`, `Hub` y `Recepcion` entran al dashboard? | Decisión de Daniel/Operaciones | Spec de dashboard |
| D05 | ¿Cuál es la fuente canónica de `LT22`, `LRF1` y `ZLP_99`? | Evidencia y confirmación | Conciliaciones |
| D06 | ¿La consulta del libro es solo para el administrador? | Decisión de Daniel | Permisos |
| D07 | ¿Cuántos cortes se conservan y por cuánto tiempo? | Decisión de Daniel | Retención |
| D08 | ¿Qué significan los códigos de ícono SAP (`@09@`, `@0A@` y similares)? | Mapa aprobado por Operaciones | Mostrarlos como ícono o estado; no bloquea la consulta en crudo |
| D09 | ¿El libro es la fuente aceptada para el avance por corte u hora, o se usan los crudos? ¿Con qué frecuencia y modo de captura? (D-A de `brechas_diagnostico.md`) | Decisión de Daniel/Operaciones | Ingesta de crudos, avance horario, specs de módulos y P16/P17; no bloquea I03b.1 ni I03b.2 |

## 10. Historial de cambios

| Fecha | Versión | Cambio | Autor |
| --- | --- | --- | --- |
| 2026-12-10 | 0.1 | Borrador inicial: archivo del libro, catálogo de hojas, consulta del libro y versionado por hoja. | OpenCode |
| 2026-12-10 | 0.1 | Aprobación explícita de Daniel para el bloque funcional visible. | Daniel |
| 2026-12-10 | 0.2 | Consulta de LT22 con encabezados MOVIMIENTOS y representación legible de fechas/horas; se conserva el valor original. Decisión de Daniel registrada en I03b. | OpenCode |
| 2026-12-14 | 0.3 | Borrador: representación legible desde el formato declarado por el XLSX (R12) y bloques/secciones (R13); C10, C11 y D08/D09. | OpenCode |
| 2026-12-14 | 0.3 | Aprobación explícita de Daniel para implementar I03b.1 e I03b.2. | Daniel |
| 2026-12-14 | 0.4 | Borrador: una sola representación por celda, en texto y sin desplegable del valor original; búsqueda por el valor original o el formateado; `LT22` conserva C09 (R07, R08, R12, C09 y C10). | OpenCode |
| 2026-12-14 | 0.4 | Aprobación explícita de Daniel para implementar I03b.3. | Daniel |
