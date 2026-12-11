# Tareas — PRODUCTIVIDAD

**Spec:** [`spec.md`](spec.md), versión 0.4, aprobada el 10 de diciembre de
2026; el enfoque técnico está en [`spec.md#7-enfoque-técnico`](spec.md#7-enfoque-técnico).
**Estado del corte:** P01–P14 verificadas en el piloto o en base temporal.
P15.1 verificada; Daniel confirmó que la validación con Alberto de P15.2 ya
se realizó. Falta el detalle documental del recorrido para su cierre formal.
P15.3 queda cancelada por decisión del 10-dic-2026: la prioridad es la
entrega funcional visible. La presentación de incidencias con Operaciones sigue
pendiente. P16 y P17 van después del bloque visible de INGESTA, MOVIMIENTOS y PANEL;
dependen de INGESTA y de la aprobación de R09 v0.4. Además, la decisión de
fuente, frecuencia y captura registrada en
[`../brechas_diagnostico.md`](../brechas_diagnostico.md) condiciona su alcance:
si el origen aceptado deja de ser el libro, P16 y P17 deben redefinirse.

Los IDs se conservan desde el
[`productividad_historial.md`](../archivo/productividad_historial.md). La
evidencia detallada está en ese documento; aquí se registra el estado y el
criterio verificable.

## Resumen

| ID | Resultado | Depende de | Hecho cuando | Estado / evidencia |
| --- | --- | --- | --- | --- |
| P01 | Leer un reporte SAP | Extractos | 33 filas en 3001 y 22 en 3005; valores y coordenadas conservados; encabezado o código duplicado se reporta con celda. | [x] Verificado. `productividad.py:leer_reporte_sap`; CLI `--detalle`. |
| P02 | Conciliar el total por fila | P01 | 0 diferencias en 3001 y 21 en 3005; 3005 conserva 22 ceros publicados; suma 1061. | [x] Verificado. `conciliar_totales_reporte`; CLI. |
| P03 | Consolidar MP del piloto | P02, exclusiones confirmadas | 27 filas y 1388 en 3001; 19 y 1054 en 3005; motivos de exclusión registrados. | [x] Verificado. CLI; cruce con `ZLP_70`. |
| P04 | Resolver la asignación con `Base` | P03, maestra del corte | 46 filas MP resueltas; conflicto sin corrección no se atribuye; candidatos visibles. | [x] Verificado. `resolver_asignacion_base`; CLI. |
| P05 | Guardar un cierre | P01–P04 | Cierre con 55 filas, fecha operativa, importación y procedencia; transacción completa. | [x] Verificado. Modelos; SQLite piloto. |
| P06 | Reimportar el mismo archivo | P05 | Repetir deja un cierre, dos reportes y los mismos totales. | [x] Verificado. `guardar_cierre`; base temporal. |
| P07 | Registrar un extracto corregido | P06, confirmación de activación | Corrección inactiva; activar cambia solo el centro; la anterior sigue consultable. | [x] Verificado. `activar_reporte`; base temporal. |
| P08 | Cargar un segundo cierre | P01–P07 | 28 y 22 filas SAP; 1324 y 901 MP; 50 filas guardadas sin alterar el cierre 1. | [x] Verificado. Cierre del 3-dic; `test_carga`. |
| P09 | Acceso y permisos | P07, migraciones | Sin sesión pide ingreso; sin permiso rechaza; permisos independientes. | [x] Verificado. Continuidad de sesión real tras reinicio confirmada (P09.5 cerrada el 7-dic-2026). |
| P10 | Cargar desde la web | P05, P08 | 55 filas y 1388/1054; corrección de 3005 inactiva; errores no guardan. | [x] Verificado. `test_carga`; usuario confirmó el 4-dic. |
| P11 | Consultar por fecha y centro | P03, P05, P07 | Totales, 55 filas, procedencia, Kits y 21 diferencias; sin POST. | [x] Verificado. `test_consulta`; usuario aprobó el 4-dic. |
| P12 | Revisar y activar versiones | P07, P09.4, P11 | Historial con activa e inactiva; 1054 → 1061 → 1054; 3001 intacto. | [x] Verificado. `test_versiones`. |
| P13 | Ensayo de productividad | P08–P12 | P13.1 automático y P13.2 manual con 1054 → 1061 → 1054. | [x] Verificado internamente el 7-dic. `test_ensayo`. |
| P14 | Identidad visual local | P09 | Acceso, encabezado y pie con FormularioMP; recursos con HTTP 200; revisión en Chrome. | [x] Verificado en local. P14.1–P14.4. |
| P15 | Ensayo de entrega con Alberto | P08–P14 | P15.1: cuatro reportes activos y totales 1388/1054/1324/901. P15.2: recorrido y observaciones registradas. | [ ] P15.1 verificada; P15.2 en curso; P15.3 cancelada el 10-dic-2026. |
| P15.3 | Demostración del 18 | P15.1, P15.2, P09.5 | Demo ejecutada con evidencia y pendientes acordados. | [ ] Cancelada el 10-dic-2026. |
| P16 | Procedencia del libro y la hoja | I01–I02 | Cierre enlazado al libro y a las hojas `Base`/`ZLP_70`; filas SAP con hoja y huella; totales 1388/1054 y 1324/901 intactos. | [ ] Pendiente. |
| P17 | R09 por hoja | P16, R09 v0.4 | Una hoja ajena modificada no bloquea; cambiar `Base` o `ZLP_70` exige revisión y no guarda. | [ ] Pendiente. |

## Tareas abiertas

### P14.4 — Jerarquía visual de Productividad

- [x] Implementada el 7-dic-2026. Revisada por OpenCode el 7-dic-2026: los
  criterios verificables del «Hecho cuando» se cumplen y el bloqueo por falta
  de commit quedó resuelto en el commit de código `bb84695` y el de
  documentación. La revisión visual en navegador consta en la evidencia y no
  se reprodujo en la revisión. Pendiente: confirmación del usuario para el
  cierre.
- **Fuente y aprobación:** R16 de la spec y solicitud explícita de implementar
  el plan «Ajuste de identidad visual de Productividad» en esta conversación.
  El usuario confirmó que el alcance es exclusivamente visual.
- **Depende de:** P14, verificada.
- **Alcance ejecutado:** hoja `productividad.css` específica, tarjetas de
  acceso y centros, jerarquía tipográfica, acciones, tablas, estados,
  metadatos y avisos. Consolidación de estilos locales de las plantillas.
- **Hecho cuando:** las pantallas del plan siguen la paleta de MP y conservan
  textos, datos, formatos, controles, permisos, enlaces y comportamiento.
- **Evidencia del 7-dic-2026:**
  - `.venv/bin/python src/manage.py test honda_operacion`: 35 pruebas, OK.
  - `.venv/bin/python src/manage.py check` y el mismo comando con
    `--settings=honda_operacion.settings_ensayo`: sin incidencias.
  - `git diff --check`: sin errores.
  - `GET /static/productividad.css` mediante el cliente Django: HTTP 200,
    `Content-Type: text/css`.
  - Comparación de 15 vistas renderizadas antes y después: mismos textos,
    enlaces y atributos funcionales de formularios, incluidos parámetros,
    métodos y campos. Se excluyeron del contraste los estilos y el valor
    aleatorio del token CSRF.
  - Lectura del piloto con SQLite `PRAGMA query_only = ON`: dos cierres con
    totales 1388/1054 y 1324/901. Las vistas de historial se renderizaron
    usando transacciones de lectura diferidas en el proceso de verificación.
  - Revisión en navegador de acceso, carga, resultado, consulta, detalle,
    historial activo e inactivo, confirmación, errores y acceso restringido.
    Foco visible, imágenes cargadas y tabla desplazable con cabecera fija.
    Las activaciones y reversiones se cubrieron con la suite en base temporal.
  - Capturas locales antes y después en `database/evidencia_p14_4/`, fuera
    de Git. [Consulta actualizada](../../database/evidencia_p14_4/after-consulta-2.png),
    [acceso actualizado](../../database/evidencia_p14_4/after-acceso.png) y
    [historial actualizado](../../database/evidencia_p14_4/after-version-5.png).
    `render.py` y `compare.py` en esa carpeta conservan los comandos de
    renderizado y comparación usados con `/private/tmp/honda-visual/`.
- **Límite de evidencia:** resultado de carga y errores revisados mediante
  renderizado local. El recibo de muestra se construyó para la vista previa.
  Las cargas reales se verificaron con las pruebas existentes en base temporal.
- **Bloqueo:** ninguno técnico.

#### Revisión solicitada de Mi acceso

- El usuario pidió mostrar «Administrador» debajo del ID, añadir «Cargar
  archivos Excel de SAP» a los permisos, hacer clickeable toda la tarjeta
  «Consultar cierres» y aplicar rojo tenue al cierre de sesión.
- Se conservaron «Importar cierres» y «Activar versiones de reportes». La
  carga de Excel comparte el permiso existente `importar_cierre`.
- Verificación: `manage.py test honda_operacion.test_acceso`, 5 pruebas OK;
  `git diff --check` sin errores. Se comprobó la pantalla renderizada en el
  navegador y el enlace completo de la tarjeta de consulta.
- [Captura de la revisión](../../database/evidencia_p14_4/after-acceso-revision.png).
  Esta solicitud autoriza los cambios de texto respecto de la evidencia inicial.

### P16 — Procedencia del libro y de la hoja

- [ ] Pendiente
- **Fuente:** `spec.md` R06 y R09; INGESTA I01–I02.
- **Alcance:** enlazar el cierre con el `ArchivoOrigen` y las hojas `Base` y
  `ZLP_70`; guardar `hoja` y `sha256` en cada reporte SAP y en sus filas;
  persistir las huellas del archivo, `Base!A:C` y `ZLP_70`. No cambia la
  conciliación.
- **No incluye:** aceptar hojas ajenas modificadas ni cambiar el umbral de
  revisión; eso es P17.
- **Depende de:** I01 e I02 de INGESTA.
- **Hecho cuando:** el cierre del 3-dic queda enlazado a su libro y hojas; cada
  fila SAP conserva archivo, hoja y huella; los totales 1388/1054 y 1324/901
  siguen iguales.
- **Evidencia:** pendiente.
- **Bloqueo:** decisión de fuente, frecuencia y captura (D-A de
  [`../brechas_diagnostico.md`](../brechas_diagnostico.md)). Si el origen
  aceptado no es el libro, el enlace a `Base`/`ZLP_70` y la procedencia deben
  redefinirse.

### P17 — R09 por hoja

- [ ] Pendiente
- **Fuente:** `spec.md` R09 v0.4, C15 y P16; decisión pendiente de Daniel.
- **Alcance:** cambiar `guardar_cierre` para aceptar un libro con
  `archivo_distinto_base_igual` cuando `Base` y `ZLP_70` no cambiaron; una hoja
  ajena modificada no bloquea. Ampliar `verificar_seguimiento` para calcular y
  comparar la huella de `ZLP_70`. Un cambio en `Base` o `ZLP_70` exige revisión
  y no guarda.
- **No incluye:** versionar una maestra revisada (P08.2b) ni publicar hojas
  nuevas.
- **Depende de:** P16 y la aprobación explícita de R09 v0.4.
- **Hecho cuando:** una copia del 3-dic, con el mismo nombre y fecha, que
  modifica `LT22` o `LRF1` guarda el mismo cierre; una copia con `Base` o
  `ZLP_70` modificada se rechaza con revisión.
- **Evidencia:** pendiente.
- **Bloqueo:** aprobación de R09 v0.4 y decisión de fuente, frecuencia y captura
  (D-A de [`../brechas_diagnostico.md`](../brechas_diagnostico.md)). Con captura
  horaria o con crudos, R09 debe reescribirse antes de implementar.

### P09.5 — Conservar la sesión local

- [x] Hecha el 7-dic-2026
- **Fuente:** incidencia de Daniel del 7-dic-2026 y `spec.md` R10.
- **Alcance:** la clave de firma persiste en `database/.django_secret_key` con
  permisos `600`; una sesión válida debe seguir si se reinicia Django.
- **Depende de:** P09.2.
- **Hecho cuando:** se inicia sesión, se reinicia el servidor y la misma sesión
  sigue autenticada sin volver a escribir la contraseña.
- **Evidencia:** el 7-dic-2026 Daniel ingresó con `AlbertoMP-H` en el puerto
  8000; tras reiniciar Django, la sesión siguió activa y `/cierres/` cargó sin
  volver a ingresar. La firma ya se había validado entre dos procesos.
- **Bloqueo:** ninguno técnico; es una comprobación manual.

### P11 — Presentación de incidencias

- [ ] Pendiente con Operaciones
- **Fuente:** `spec.md` C10 y D04.
- **Alcance:** validar con Operaciones cómo se muestran los códigos sin
  asignación y en conflicto.
- **Depende de:** P11 y D04.
- **Hecho cuando:** Operaciones revisa la pantalla y confirma que la
  presentación permite decidir sin atribuir actividad por suposición.
- **Evidencia:** la consulta web fue aprobada por Daniel el 4-dic; la
  presentación de incidencias no tiene confirmación de Operaciones.
- **Bloqueo:** D04.

### P15.2 — Ensayo con Alberto

- [ ] Validación realizada, pendiente de registro detallado
- **Fuente:** `spec.md` C14 y D09; guía
  [`../ensayo_productividad.md`](../ensayo_productividad.md).
- **Alcance:** Alberto ingresa con `AlbertoMP-H` en el piloto del puerto 8000,
  carga, consulta y revisa una corrección; se registran sus observaciones y el
  resultado de cada paso.
- **Depende de:** P15.1 y la disponibilidad de Alberto.
- **Decisión del 7-dic:** se cierra en una sesión previa con Alberto, con una
  carga de repetición idempotente del día 2, consulta y revisión de la
  corrección. La demo del 18 usa esos datos ya cargados.
- **Hecho cuando:** constan sus observaciones y el resultado detallado de
  consulta y activación, no solo el aviso de que el flujo fue validado.
- **Evidencia:** Daniel comunicó el 7-dic que Alberto validó el flujo. En la
  base piloto constan dos cargas del 2-dic; la corrección es la versión 5 y
  quedó inactiva. La base no registra qué consultó ni si activó y revirtió.
  En esta conversación Daniel reiteró que la validación con Alberto ya se
  hizo. No se comunicaron observaciones específicas. Esto no acredita por
  separado los pasos de consulta, activación o cancelación.
- **Bloqueo:** D09, pendiente del registro detallado exigido para el cierre.
  La disponibilidad de Alberto para realizar la validación ya está resuelta.

### P15.3 — Demostración del 18 de diciembre

- [ ] Cancelada el 10-dic-2026
- **Decisión:** el cliente canceló la simulación y pidió priorizar funcionalidad
  visible. No se ejecuta; los datos ya cargados se conservan.
- **Fuente:** `spec.md` C14, `hoja_de_ruta.md` y decisión del 10-dic-2026.
- **Alcance:** demo local en la Mac de Daniel, solo productividad, con Alberto
  conduciendo y los datos ya cargados. No se hace una carga nueva durante la
  demo.
- **Depende de:** P15.1, P15.2 y P09.5.
- **Hecho cuando:** Alberto completa el recorrido de acceso, consulta de los dos
  cierres, procedencia, historial, revisión, activación y reversión; se registran
  sus observaciones y los totales 1388/1054/1324/901; al terminar quedan la
  versión 4 activa y la versión 5 inactiva.
- **Evidencia:** pendiente.
- **Bloqueo:** ninguno, una vez cerrados P15.2 y P09.5.

#### P15.3a — Registrar la aprobación de la spec y su enfoque técnico

- [x] Hecha el 7-dic-2026
- **Fuente:** `spec.md` v0.3 y su [enfoque técnico](spec.md#7-enfoque-técnico).
- **Hecho cuando:** la spec figura aprobada con el enfoque técnico fusionado.
- **Evidencia:** este cambio documental.

#### P15.3b — Verificar P09.5

- [x] Hecha el 7-dic-2026
- **Depende de:** P09.5.
- **Hecho cuando:** tras reiniciar Django, la sesión de `AlbertoMP-H` sigue
  activa sin volver a escribir la contraseña.
- **Evidencia:** P09.5 verificada: tras reiniciar Django, la sesión de
  `AlbertoMP-H` persistió y `/cierres/` cargó sin nuevo ingreso.

#### P15.3c — Cerrar P15.2 con Alberto

- [ ] Validación realizada, pendiente de registro detallado en P15.2
- **Depende de:** disponibilidad de Alberto.
- **Hecho cuando:** Alberto hace una carga de repetición del día 2, consulta
  1388/1054, revisa la versión 5 inactiva y cancela sin activar.
- **Evidencia:** Daniel confirmó que la validación ya se hizo. Confirmación
  registrada en P15.2 y en la guía del ensayo. El resultado de cada paso de
  este criterio sigue sin detalle registrado.

#### P15.3d — Verificar el piloto y preparar el backup

- [ ] Pendiente; recomendado antes de la siguiente migración
- **Hecho cuando:** existen dos cierres, cuatro reportes activos, la versión 5
  inactiva y los totales 1388/1054/1324/901; hay copia de la base, `data/` y la
  clave, con hash.
- **Evidencia:** consulta a SQLite y `shasum -a 256`.

#### P15.3e — Guion y ensayo general

- [ ] Cancelada el 10-dic-2026
- **Decisión:** la demo del 18 se cancela; no hay ensayo general.
- **Hecho cuando:** el recorrido de 30–35 minutos se ejecuta completo en una
  sesión de ensayo y se registran tiempos y fallos.
- **Evidencia:** guion con marcas de tiempo.

#### P15.3f — Ejecutar la demo y registrar evidencia

- [ ] Cancelada el 10-dic-2026
- **Decisión:** el cliente pidió priorizar funcionalidad visible; no se ejecuta
  la simulación.
- **Hecho cuando:** la demo se ejecuta con Alberto y se registran observaciones,
  resultados y pendientes acordados.
- **Evidencia:** sección de la demo en
  [`../ensayo_productividad.md`](../ensayo_productividad.md)
  y actualización de `memory.md`.

### P08.2b — Registrar una maestra revisada

- [ ] Pendiente de decisión
- **Fuente:** `spec.md` R09 y D07.
- **Alcance:** definir cómo se registra una nueva versión de `Base` para un
  cierre existente sin perder la anterior.
- **Depende de:** P08.2b y decisión funcional.
- **Hecho cuando:** una maestra revisada se puede asociar al cierre con su
  huella y la anterior sigue consultable.
- **Evidencia:** la detección de cambios y el rechazo ya están verificados; el
  versionado de la maestra no.
- **Bloqueo:** D07.

## Reglas de cierre

- Una tarea solo pasa a cerrada con su «Hecho cuando» cumplido y evidencia
  reproducible.
- Una tarea bloqueada no se implementa ni se marca como hecha.
- La aprobación de Operaciones se registra por separado de la aprobación
  técnica.
