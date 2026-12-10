# Tareas — INGESTA

**Spec:** [`spec.md`](spec.md), versión 0.1, aprobada el 10 de diciembre de
2026; el enfoque técnico está en [`spec.md#7-enfoque-técnico`](spec.md#7-enfoque-técnico).
**Estado:** I01, I02, I03a, I03b e I04 pendientes. La spec está aprobada.
La carga es manual por corte; no hay vigilancia de carpetas.

## Resumen

| ID | Resultado | Depende de | Hecho cuando | Estado / evidencia |
| --- | --- | --- | --- | --- |
| I01 | Archivar el libro del corte | — | 02-12 y 03-12 archivados por SHA-256; dos cargas del mismo archivo dejan un origen y dos eventos; bytes y hash recuperables. | [ ] Pendiente. |
| I02 | Registrar hojas y contratos | I01 | El 03-12 registra 10 hojas con fila de encabezado, rango, huella y estado; hoja desconocida o encabezado distinto se reporta sin bloquear las demás. | [ ] Pendiente. |
| I03a | Carga y vista previa del libro | I02 | Subir el libro del 03-12 desde la web, ver las 10 hojas detectadas con estado y corregir errores de archivo o encabezado sin guardar. | [ ] Pendiente. |
| I03b | Consulta del libro | I03a | Elegir corte y hoja, filtrar, buscar y abrir filas en crudo; 403 sin permiso; `LRF1`, `ZLP_99`, `ZLP_75`, `ZLP_55` y tableros como `por_confirmar`; sin totales. | [ ] Pendiente. |
| I04 | Versionado y correcciones por hoja | I02 | Repetir el mismo archivo no duplica; una hoja cambiada crea versión nueva y la anterior sigue consultable. | [ ] Pendiente. |

## Tareas abiertas

### I01 — Archivar el libro del corte

- [ ] Pendiente
- **Fuente:** `spec.md` R01, R02 y R09; M03a; confirmación de Daniel del
  10-dic-2026.
- **Alcance:** modelos `ArchivoOrigen` y `CargaOrigen`; comando
  `archivar_libro` que recibe la fecha del corte explícita, valida el XLSX y su
  tamaño, guarda los bytes, calcula SHA-256 y registra el intento. Declara los
  permisos `archivar_libro` y `ver_ingesta`. No lee hojas ni calcula
  indicadores.
- **No incluye:** registrar hojas, validar contratos, consulta del libro ni
  consumo por módulos.
- **Depende de:** —
- **Hecho cuando:** los libros del 02-12 y 03-12 se archivan; dos cargas del
  mismo archivo dejan un origen y dos eventos; un archivo distinto crea otro
  origen; bytes y hash se recuperan.
- **Evidencia:** pendiente.
- **Bloqueo:** ninguno.

### I02 — Registrar hojas y contratos

- [ ] Pendiente
- **Fuente:** `spec.md` R03–R05 y R11; catálogo del 10-dic-2026.
- **Alcance:** `HojaOrigen`, `ContratoHoja` y `HojaVigente`; semilla de los 10
  contratos con fila de encabezado, encabezados requeridos, módulo y estado;
  huella por hoja; hoja desconocida marcada; error con hoja y celda.
- **No incluye:** consulta del libro, versionado de correcciones ni consumo por
  módulos.
- **Depende de:** I01.
- **Hecho cuando:** el 03-12 registra 10 hojas con sus conteos y estados;
  `LRF1`, `ZLP_99`, `ZLP_75`, `ZLP_55` y los tableros quedan `por_confirmar`;
  una hoja desconocida o un encabezado distinto se reporta sin bloquear las
  demás.
- **Evidencia:** pendiente.
- **Bloqueo:** ninguno.

### I03a — Carga y vista previa del libro

- [ ] Pendiente
- **Fuente:** `spec.md` R02, R04 y R07; permiso `archivar_libro` y `ver_ingesta`.
- **Alcance:** formulario web para elegir la fecha del corte y subir el libro;
  validación de tamaño y XLSX; archivo del libro y registro de hojas; vista
  previa de las 10 hojas con estado y errores. Reutiliza el servicio de I01/I02.
- **No incluye:** navegación de filas, filtros, versionado ni módulos.
- **Depende de:** I02.
- **Hecho cuando:** se sube el 03-12 desde la web y se ven las 10 hojas con su
  estado; un archivo inválido o un encabezado distinto muestra el error y no
  guarda.
- **Evidencia:** pendiente.
- **Bloqueo:** ninguno.

### I03b — Consulta del libro

- [ ] Pendiente
- **Fuente:** `spec.md` R07, R11 y C06; permiso `ver_ingesta`.
- **Alcance:** pantalla de solo lectura para elegir corte y hoja, filtrar,
  buscar, paginar y abrir filas en crudo; muestra encabezados, conteos, huella
  y estado; marca `por_confirmar`; no muestra totales.
- **No incluye:** indicadores, clasificación ni edición.
- **Depende de:** I03a.
- **Hecho cuando:** responde 200 con permiso y 403 sin permiso; muestra las 10
  hojas del 03-12; permite filtrar por corte y hoja y buscar; `LRF1`, `ZLP_99`,
  `ZLP_75`, `ZLP_55` y los tableros aparecen como `por_confirmar`; no hay
  totales.
- **Evidencia:** pendiente.
- **Bloqueo:** ninguno técnico; D06 decide quién recibe el permiso.

### I04 — Versionado y correcciones por hoja

- [ ] Pendiente
- **Fuente:** `spec.md` R05 y R10; decisión del 10-dic-2026.
- **Alcance:** reconocer la repetición por hash; para un libro nuevo del mismo
  corte, comparar huellas de hoja y crear una versión nueva solo de las
  cambiadas; conservar la anterior; mostrar qué cambió.
- **No incluye:** activar versiones de módulos ni modificar el libro.
- **Depende de:** I02.
- **Hecho cuando:** repetir el mismo archivo no duplica hojas; una copia con
  una hoja cambiada crea una versión nueva y la anterior sigue consultable; el
  cambio se identifica.
- **Evidencia:** pendiente.
- **Bloqueo:** ninguno.

## Reglas de cierre

- I01–I04 no se implementan antes de aprobar la spec.
- La aprobación de Operaciones sobre `ZLP_75`/`ZLP_55` y los tableros se
  registra por separado; no habilita su publicación.
- La suite completa debe seguir pasando en cada tarea.
