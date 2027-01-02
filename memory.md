# Memoria de continuidad

**Última actualización:** 2027-01-01

Bitácora para retomar el trabajo. No sustituye `AGENTS.md`, las specs ni las
tareas. Se actualiza solo después de un avance verificado o de un bloqueo
comprobado.

## Estado actual

- **Rediseño según maqueta preparado en borrador el 1-ene-2027, sin código ni
  retiros.** La
  [`Maqueta-Honda-Desempeno-General.html`](docs/maqueta/Maqueta-Honda-Desempeno-General.html)
  quedó versionada en Git (`.gitignore` con excepción `docs/maqueta/`) como
  referencia visual; sus datos y el selector `Vista de maqueta` no son reglas.
  Se añadió el [inventario de rediseño](specs/inventario_rediseno_maqueta.md)
  con clasificación conservar/mover/retirar/pendiente, lógica reutilizable y
  destinos antes de retirar la interfaz anterior; el
  [ADR 0003](docs/adr/0003-rediseno-maqueta.md) en estado **Propuesta**; el
  [mapa actual y propuesto](architecture.md); y los borradores
  [PANEL v0.4](specs/panel/spec.md), [TABLERO v0.9](specs/tablero/spec.md) y
  [PRODUCTIVIDAD v0.5](specs/productividad/spec.md) con tareas nuevas
  (V05–V08, T17–T23, P18–P21) **bloqueadas hasta aprobación explícita**.
  No se editó código de aplicación, no se ejecutaron cargas ni migraciones y
  no se hizo push. Las specs aprobadas previas conservan su historial; las
  versiones en borrador no están aprobadas. Las cifras, operarios, fechas,
  archivos y rankings de la maqueta son ejemplos y no se publican. HUB y el
  resumen mensual PBIX siguen bloqueados por T14/decisiones; Operarios, Turno y
  Desempeño por operario no tienen modelos ni reglas aprobadas.

- **TABLERO v0.8 aprobada y T16 cerrada el 30-dic-2026.** T16, implementada
  por Codex e integrada en `main` y `origin/main` (`5383f01`), añade a
  `/local/` los reales acumulados de picking y packing por corte con ECharts
  6.0.0 local y las variaciones firmadas con hora de referencia, conservando
  metas, proyecciones, adjuntos, R13, T15 y permisos. La revisión independiente
  de OpenCode dio `APROBADO`: 7/7 pruebas específicas, 202/202 de la suite,
  ambos `check`, `makemigrations --check --dry-run`, controles de MOVIMIENTOS
  y `node --check` conformes; la prueba en navegador consta documentada. Sin
  despliegue ni acceso al piloto. **D10 sigue pendiente** por falta de dos
  cortes SAP reales comparables del mismo día; no se declara paridad con Power
  BI. Ver el [cierre formal](specs/tablero/tasks.md#cierre-formal-de-t16-30-dic-2026).

- **TABLERO v0.7 aprobada y T15 cerrada el 29-dic-2026.** El objetivo es
  reemplazar Power BI por etapas, con Apache ECharts para la visualización.
  T15, implementada por Antigravity e integrada en `main` local (`ffc93dd`),
  añade a `/local/` las líneas pendientes de packing del corte diario y su
  detalle trazable. La revisión independiente dio `APROBADO`: 4/4 pruebas
  específicas, 195/195 de la suite, ambos checks y controles de MOVIMIENTOS
  conformes. Sin despliegue ni acceso al piloto. Ver el
  [cierre formal](specs/tablero/tasks.md#cierre-formal-de-t15-29-dic-2026).

- **PANEL V03 cerrada por aceptación expresa de Daniel el 28-dic-2026.**
  Implementación final `6d0c3c2` integrada en `main` y `origin/main`.
  Evidencia final de 191 pruebas, ambos checks, migraciones y MOVIMIENTOS
  conformes. Se verificó la corrección intercalada desde otra conexión en
  copia temporal del piloto. El acta final independiente queda pendiente
  de incorporar. El cierre y los límites de verificación están en
  [PANEL V03](specs/panel/tasks.md#cierre-formal-de-v03--28-dic-2026).

- **PANEL v0.3 y TABLERO v0.6 aprobadas expresamente por Daniel el
  28-dic-2026.** Alcance mínimo: Local y Recepción primero en el inicio;
  actualización completa de Recepción con cinco crudos; HUB con líneas
  y diferencia contra el día calendario anterior confirmado, incluidos
  negativos, visible inicialmente solo a personal autorizado. V03
  está cerrada e integrada en `main`; T14 está habilitada para
  implementación en su rama de tarea. V04 conserva sus dependencias.
  La aprobación de las specs no autoriza cargas ni migraciones en el
  piloto original. El diseño detallado con Alberto y la ampliación de
  acceso HUB a lectores quedan para después.
- **Contraste que sustentó los borradores del 24-dic.** Daniel
  confirmó que el inicio debe priorizar Local, Recepción y HUB por
  últimos crudos verificables; Recepción seguirá pidiendo los cinco
  crudos, y HUB puede mostrar diferencias negativas. El
  `HUB-21.XLSX` inicialmente recibido era idéntico al del 22;
  Daniel lo sustituyó. La nueva huella
  `09a52e83081f77fc74ca998466875b7d38bfca2d40276c89ad5a27c23afabc8a`
  corresponde a 24 DT y 8368 líneas, iguales a `ZLP_75!Tabla8` del
  21 y `Tabla7` del 22; `HUB-22.XLSX` suma 8366 y el libro da −2.
  Se redactaron [PANEL V03–V04](specs/panel/tasks.md#inicio-por-áreas-v03--tareas-aprobadas)
  y [TABLERO T14](specs/tablero/tasks.md#incremento-hub-diario-v06--tarea-aprobada).
  No se autorizaron cargas ni migraciones
  nuevas en el piloto.
- **T13 (TABLERO) aplicada al piloto y revisada `APROBADO` el
  24-dic-2026.** Daniel aprobó la tarea y autorizó expresamente `0013` y
  `0014`; Codex reconcilió en lectura las cargas de prueba y sesiones,
  ensayó en copias, conservó un respaldo recuperable y migró el original
  hasta `0014` sin borrar cargas ni modificar cuentas. El commit
  documental `029e24e` registra la ejecución. En la
  [revisión independiente](specs/tablero/tasks.md#revisión-independiente-de-t13--24-dic-2026)
  se recuperó el respaldo en memoria, se compararon 22 tablas de datos
  anteriores sin diferencias y se confirmaron dos migraciones y cinco
  tablas nuevas vacías en el original. Pasaron 179 pruebas, ambos `check`
  y los tres controles MOVIMIENTOS; la huella del piloto siguió estable.
  No se verificaron ingreso HTTP real, carga horaria operativa ni serie
  horaria histórica. El servidor quedó apagado por indicación de Daniel.
  La migración no cierra T07 ni autoriza nuevas escrituras.
- **TABLERO v0.5 (Local) aprobada explícitamente por Daniel el
  23-dic-2026; T08–T11 implementadas, revisadas `APROBADO` y en
  `main`; T12 aprobada y mergeada en `main` según confirmación posterior
  de Daniel, sin acta de revisión independiente documentada.** Daniel confirmó
  que para todos los cortes el packing real de Local debe ser solo
  el MP de `3001`: el cierre 21-12 da 1123, no 1163; las 40
  líneas de `PACKING NUEVO` se conservan como origen, pero no se
  suman. Alberto confirmó meta diaria 1243 para el 21-12 y
  proyecciones horarias manuales generalmente iguales durante
  el mes, con cambios excepcionales por día. Se redactaron
  [spec v0.5](specs/tablero/spec.md) y
  [T08–T12](specs/tablero/tasks.md#incremento-local-v05--tareas-aprobadas)
  para Local; Recepción mantiene su MVP y HUB se planificará después.
  Los tres módulos se contemplan por etapas para contrastar
  con `Seguimiento`, sin dar por conciliadas las tablas que
  difieren del SAP.
  Daniel confirmó después diez horas para el desplegable, que Alberto
  ingresa componentes `2W`, `4W` y `OLVA` (meta = suma), que la
  `Base` de cada `Seguimiento` corresponde a ese día, que las
  excepciones solo cambian las horas necesarias y que debe
  conservarse un historial consultable de valores previos.
  Daniel confirmó además que **cada carga horaria exige los
  cinco crudos**, incluido `PACKING NUEVO` para extender
  funciones en el futuro. D03, D04 y D05 quedan resueltas
  para planificación; la causa de los 693 de la tabla del 22
  sigue desconocida y no altera los 950 del SAP. T08 (`b2785f3`)
  ya estaba en `main` y `origin/main` al revisarse: el diff de
  `main...HEAD` estaba vacío y se contrastó el commit con su padre.
  La suite completa pasó **157/157**, TABLERO **42/42** y ambos `check`
  sin incidencias. La lectura independiente del piloto confirmó
  **1187/1123** para el 21 y **950/770** para el 22, con huella estable.
  [Revisión T08](specs/tablero/tasks.md#revisión-independiente-de-t08--24-dic-2026).
  T09 (`4e98b23`) pasó 161 pruebas y ambos `check`; la Base diaria
  se verificó en pruebas, no en el piloto. T10 (`43531dc`) pasó 167
  pruebas y ambos `check`; su migración `0013` se probó solo en base
  temporal. La huella del piloto cambió antes de crear la rama T10
  por causa no identificada; en ese momento permanecía en `0012`, sin
  planes v0.4.
  [Revisiones T09 y T10](specs/tablero/tasks.md#revisión-independiente-de-t09--24-dic-2026).
  T11 (`44a63de`) pasó 176 pruebas y ambos `check`; preserva
  versiones por hora y compatibilidad con Recepción en fixtures
  sintéticas, no acredita una serie histórica real. La migración
  `0014` se probó solo en base temporal en T11; el piloto llegó a
  `0014` después, en T13.
  [Revisión T11](specs/tablero/tasks.md#revisión-independiente-de-t11--24-dic-2026).
  El 24-dic-2026, `main` contiene el commit `a76ae73` de
  [T12](specs/tablero/tasks.md#t12--pantalla-compacta-de-local).
  Daniel confirmó su aprobación y merge; no consta un acta de revisión
  independiente. La autorización posterior para migrar se limitó a T13.
- **Contraste del 22-12 incorporado al borrador.** Los cinco crudos nuevos
  son legibles; MP `3001` da picking 950 y packing 770, igual a
  `Local!B7:B8`; la regla antigua sumaría 46 de `PACKING NUEVO`
  y mostraría 816. La meta `Local!B5=C5` cambia a 864 frente a
  1243 el 21, pero las proyecciones horarias del Excel son iguales:
  Daniel aclaró que Alberto no las corrigió por descuido. Había
  seis trabajadores menos y Alberto modifica manualmente meta
  y proyecciones cuando cambia la dotación; no hay fórmula
  automática aprobada. D05 quedó resuelta después, según la
  decisión registrada arriba. La
  tabla de picking del libro solo suma 693 (brecha 257 con el
  crudo), mientras la de packing suma 770. `Base` reasigna
  `SPT09701` entre los libros del 21 y el 22. D04 registra
  la discrepancia de colaboradores sin inventar su causa.
  En ese contraste no se había autorizado una carga ni conciliado
  una serie real de cortes horarios. Daniel confirmó después algunas
  cargas de prueba, conservadas durante T13; no acreditan una serie
  horaria real.
- **T07 aún abierta para revisión.** Las cuentas ya se aplicaron al piloto
  el 22-dic-2026 con autorización; los accesos se probaron por HTTP
  simulado en copia. Faltan activar con seguridad las cuentas lectoras,
  verificar ingreso real de las tres y revisión independiente. Esta
  nota actualiza el estado anterior de T07 descrito más abajo.
- **TABLERO v0.4 aprobado; T01–T04 cerradas a nivel de tareas.** T01–T03
  constan revisadas `APROBADO` y en `main`. T04 (`46dfc6a`) ya estaba en
  `main` cuando se revisó el 22-dic-2026; la revisión sobre
  `a1c38dc..46dfc6a` dio `APROBADO` y Daniel confirmó expresamente su
  aprobación. La suite completa pasó 155 pruebas y los checks local y de
  ensayo no reportaron incidencias. **Al cierre de T04**, la integración
  en la base piloto real seguía sin verificar (sin migraciones ni cargas
  de TABLERO).
  [Acta de T04](specs/tablero/tasks.md#revisión-de-t04--22-dic-2026).
- **TABLERO T05, T06 y T06.1 revisadas `APROBADO`; T07 habilitada
  (22-dic-2026).** Daniel
  confirmó a Alberto (`AlbertoMP-H`) para cargar y mantener ambos parámetros
  desde la web; Ricardo (`RicardoMP360`) y Anderson, dueño
  (`AndersonMP360`), tendrán cuentas individuales solo para Local y
  Recepción. T05 registra D02 y fue revisada documentalmente. T06 se
  ejecutó en copia aislada y obtuvo veredicto `APROBADO` limitado a esa
  verificación. T06.1 respaldó y migró `productividad_piloto.sqlite3`
  hasta `honda_operacion 0012` y `admin 0003` y recibió veredicto
  `APROBADO`, confirmado por Daniel. El respaldo previo sigue conservado;
  no se cargaron XLSX ni se alteraron cuentas en esa tarea. Daniel
  autorizó específicamente la escritura de cuentas de T07 en el piloto
  original. En ese momento T07 aún no se había ejecutado; las cuentas se
  aplicaron después, según el estado actualizado arriba. No se autorizaron
  cargas ni parámetros en T07.
  [Tareas](specs/tablero/tasks.md#puesta-en-marcha--tareas-definidas-el-22-dic-2026).
- **V01 (PANEL) está cerrada.** Se implementó en `6ac27a5` (10-dic-2026
  16:51), se mergeó a `main` el 11-dic-2026 11:02 y se revisó formalmente ese
  mismo día con veredicto `APROBADO`. La evidencia, el recorrido de C01–C05 y
  la corrección documental B1 están en
  [`specs/panel/tasks.md`](specs/panel/tasks.md#revisión-formal--11-dic-2026).
- **Piloto verificado en solo lectura el 17-dic-2026.** `0008` está aplicada
  desde el 10-dic-2026 16:43 (Lima); existe
  `database/respaldo_pre_0008.sqlite3` (8.802.304 bytes, SHA-256
  `79bd092423d4a490c8b7c6da63c63b6dff398c842cabc84c528923b11fa14536`,
  última migración `0007`). El permiso `ver_movimientos` (id 65) está en el
  grupo «Administrador de productividad» y `AlbertoMP-H` lo tiene efectivo.
  El piloto conserva 2 orígenes, 5 eventos, 20 hojas, 20 vigencias, 3 archivos
  de movimientos, 2 cierres y 5 reportes. Huella del piloto verificada el
  17-dic-2026:
  `de01de7fe0a7da1a0e3981d2d514de1ae5237461823fe42a1d07f9438c8eb80c`.
  Tiene 9 filas en `django_session` (frente a 7 en la lectura previa); el
  origen de las dos adicionales no se determinó y la huella se mantuvo estable
  antes y después de las verificaciones. No hay cambios en los conteos de
  negocio.
- **Bloque funcional visible completo:** I01, I02, I03a, I03a.1, I03b,
  I03b.1–I03b.3, M06, V01 y V02 están verificados, mergeados y revisados.
  P01–P14 y P15.1 están verificadas; P15.2 solo espera el registro documental
  del recorrido con Alberto; P15.3 está cancelada desde el 10-dic-2026.
- **Suite y comprobaciones del 17-dic-2026 (V02):** 9 pruebas de `test_panel`,
  109 pruebas de la suite completa, `manage.py check` local y de ensayo,
  `makemigrations --check --dry-run`, `git diff --check` y lectura de los tres
  archivos de movimientos (392/1.866/1.773 filas). Render de `/` sobre copia
  temporal del piloto: HTTP 200, 10 enlaces a hojas, 2 «En uso», 1 «Control»,
  7 `por_confirmar` y 12 consultas `SELECT`. La huella del piloto original no
  cambió.
- **Tabla de brechas:** [`specs/brechas_diagnostico.md`](specs/brechas_diagnostico.md).
  Contrasta el diagnóstico de Operaciones con las specs, el código, Git y los
  archivos del piloto. Es un análisis de planificación, no una spec aprobada.
- **Hallazgos que afectan el orden:**
  - La fuente para reconstruir el avance por corte u hora sigue sin decidirse.
    Condiciona P16, P17, la ingesta de crudos y las futuras specs de
    PENDIENTES, PACKING, EXPORTACIÓN, ÁREAS y dashboards. No bloquea I03b.1,
    I03b.2 ni I03b.3, que solo cambian la presentación de la consulta sobre el
    libro ya archivado.
  - La ingesta es parcial: el libro consolidado se archiva y `MOVIMIENTOS` lee
    tres crudos, pero no se ingieren como conjunto los crudos de productividad,
    pendientes, packing, exportación y áreas. En `data/` hay tres variantes de
    crudos y libros del 02 y 03; la fecha de cada variante debe confirmarse y no
    hay archivos horarios.
  - `ZLP_75` y `ZLP_55` traen en la misma hoja una sección
    `FINAL DIA ANTERIOR` y otra `ACTUAL`/`ACTUALIZADO`. Eso permite una base
    diaria, no una serie horaria. Está verificado en el XLSX del 03-12.
  - La administración mensual de usuarios, los dashboards con indicadores y la
    regla N+1 no existen en ninguna spec. No se pueden implementar sin spec y
    decisión de Operaciones.
  - La consulta del libro pierde el formato declarado por el XLSX y trata cada
    hoja como una sola tabla. Los detalles verificados están en
    `specs/brechas_diagnostico.md` §4.
- **INGESTA v0.4 aprobada; I03b.1–I03b.3 revisadas y APROBADAS.** El
  14-dic-2026 Daniel aprobó la v0.3 (formatos legibles y bloques) y la v0.4
  (una sola representación por celda, sin desplegable de «Valor original»,
  también en `LT22`, con búsqueda por el valor original o el formateado).
  I03b.1, I03b.2 e I03b.3 están en `main` (`c7baba1`, `20367dc`, `d247ecb`) y
  se revisaron formalmente el 17-dic-2026 con veredicto `APROBADO`: 57 pruebas
  de ingesta OK, 107 de la suite completa OK, check y ensayo OK,
  `makemigrations --check --dry-run` sin cambios, CLI de movimientos
  392/1.866/1.773 filas y huella del piloto estable antes y después. La
  evidencia está en `specs/ingesta/tasks.md`.
- **I04 (INGESTA) cerrada el 17-dic-2026.** `main` contiene `cc5b073` y
  `6825460`. La revisión final `APROBADO` confirmó que repetir un XLSX
  heredado de I01 completa su catálogo y conserva las vigencias existentes.
  Una corrección muestra ambas huellas y permite consultar la versión
  anterior. Pasaron 63 pruebas de INGESTA y 115 de la suite completa. La
  migración `0009` se verificó en una copia en memoria del piloto. El
  original sigue en `0008`. [Revisión de cierre de I04](specs/ingesta/tasks.md#revisión-de-cierre-de-i04--17-dic-2026).
- **PANEL v0.2 aprobada; V02 implementada, revisada y mergeada.** El
  17-dic-2026 Daniel pidió una pantalla dentro de la app con el estado de las
  fuentes y que el dueño la vería en vivo en su laptop; consideró genérica la
  pantalla «Mi acceso» de 7 tarjetas. Se redactó `specs/panel/spec.md` v0.2 y
  Daniel la aprobó y confirmó D05–D07: reemplazar en `/` las siete tarjetas
  conservando nombres y enlaces, mostrar juntos estado técnico y explicación
  legible, y listar las fechas de todos los cortes cargados. V02 se implementó
  en `cc96959`, `9b0e47a`, `a11689d` y `e28612c`, se revisó formalmente el
  17-dic-2026 con veredicto `APROBADO` y quedó mergeada en `main` (`e28612c`).
  La evidencia y la revisión están en `specs/panel/tasks.md`; la spec §7.7 se
  sincronizó el mismo día. La matriz de referencia quedó en
  `specs/matriz_alineacion.md`.
- **Proceso y adaptadores:** OpenCode planifica, redacta specs y revisa; Codex
  implementa una tarea aprobada con pruebas y commit local. Adaptadores en
  `.opencode/agents` (`planner`, `reviewer`), `.opencode/commands`
  (`sdd-spec`, `sdd-review`, `sdd-status`), `.codex/agents/implementer.toml`,
  `.agents/skills/sdd-implement` y `.codex/rules`.
- **Git:** `main` y `origin/main` ya contenían `6825460` al cierre de I04.
  La rama `task/ingesta-I04` apunta a ese mismo commit. El `.rar`, los datos,
  las credenciales y las bases quedan fuera de Git.

## Decisiones confirmadas

| Fecha | Quién | Decisión | Registro |
| --- | --- | --- | --- |
| 2026-12-10 | Daniel | Aprobar INGESTA, PANEL, PRODUCTIVIDAD v0.4 y MOVIMIENTOS v0.4 para el bloque visible | Encabezados de cada `spec.md`; [`hoja_de_ruta.md`](specs/hoja_de_ruta.md) |
| 2026-12-10 | Daniel | Cancelar la demostración del 18 y priorizar funcionalidad visible | `hoja_de_ruta.md`; `specs/productividad/tasks.md` P15.3 |
| 2026-12-10 | Daniel | Mostrar `LT22` de ambos cortes con el encabezado del extracto MOVIMIENTOS de 69 columnas | `specs/ingesta/spec.md` v0.2; I03b |
| 2026-12-10 | Daniel | Aprobar V01; su alcance incluye respaldo, `0008` y verificación del permiso en el piloto | `specs/panel/spec.md`; `specs/panel/tasks.md` |
| 2026-12-11 | Revisor independiente | Cerrar V01 con veredicto `APROBADO` tras corregir B1 | `specs/panel/tasks.md` |
| 2026-12-14 | Daniel | Corregir la consulta del libro antes de P16, con alcance completo (formatos legibles y bloques) y usando el formato declarado por el XLSX | `specs/ingesta/spec.md` v0.3; `specs/ingesta/tasks.md` I03b.1–I03b.2 |
| 2026-12-14 | Daniel | Aprobar INGESTA v0.3 y habilitar I03b.1 e I03b.2 | Encabezado de `specs/ingesta/spec.md`; historial de cambios |
| 2026-12-14 | Daniel | Mostrar una sola representación por celda en la consulta del libro, sin desplegable de «Valor original», también en `LT22`, y buscar por el valor original o el formateado | `specs/ingesta/spec.md` v0.4 (aprobada); `specs/ingesta/tasks.md` I03b.3 |
| 2026-12-14 | Daniel | Aprobar INGESTA v0.4 y habilitar I03b.3 | Encabezado de `specs/ingesta/spec.md`; historial de cambios |
| 2026-12-14 | Daniel | Corregir en I03b.2 los bloques de `Local` a los tramos reales (1–12, 14–27, 48–61, 69) y buscar dentro del bloque seleccionado, con enlace al bloque que sí tenga coincidencias | `specs/ingesta/tasks.md` I03b.2 |
| 2026-12-17 | Daniel | Llevar el estado de fuentes a una pantalla dentro de la app (la actual «Mi acceso» de 7 tarjetas resulta genérica); el dueño la verá en vivo en el laptop de Daniel | `specs/panel/spec.md` v0.2; `specs/panel/tasks.md` V02 |
| 2026-12-17 | Daniel | Aprobar PANEL v0.2 y confirmar D05–D07: reemplazar en `/` las siete tarjetas conservando nombres y enlaces, mostrar estado técnico y explicación legible juntos, y listar las fechas de todos los cortes cargados | `specs/panel/spec.md` v0.2 aprobada; `specs/panel/tasks.md` V02 habilitada |
| 2026-12-17 | Revisor (OpenCode) | Revisión formal de INGESTA I03b.1, I03b.2 e I03b.3 con veredicto `APROBADO` | `specs/ingesta/tasks.md` |
| 2026-12-17 | Revisor (OpenCode) | Revisión formal de V02 con veredicto `APROBADO` tras corregir B1–B3; mergeada en `main` (`e28612c`) | `specs/panel/tasks.md` |
| 2026-12-17 | Revisión de cierre | I04 `APROBADO` tras verificar `6825460` en `main` | [Acta de I04](specs/ingesta/tasks.md#revisión-de-cierre-de-i04--17-dic-2026) |
| 2027-01-01 | Daniel | Preparar el rediseño según la maqueta sin implementar: versionar la maqueta, inventariar pantallas y lógica reutilizable, actualizar borradores de PANEL/TABLERO/PRODUCTIVIDAD con tareas pequeñas (inicio/navegación; Turno/Histórico/Configuración; retiro verificado), actualizar arquitectura/memoria/AGENTS y proponer ADR; nada se aprueba por existir el documento | [ADR 0003](docs/adr/0003-rediseno-maqueta.md); [inventario](specs/inventario_rediseno_maqueta.md); borradores de specs |

No hay una decisión confirmada sobre la fuente, la frecuencia o el modo de
captura. Las propuestas de `specs/brechas_diagnostico.md` no son aprobaciones.

## Decisiones pendientes

### D-A — Fuente, frecuencia y captura (principal)

> ¿Qué fuente se acepta para reconstruir el avance por corte u hora: el libro
> `Seguimiento` consolidado, los reportes crudos de SAP (`LT22`, `ZLP70`,
> `LRF1`, `ZLP75`, `ZLP55`, `ZLP99`) o una combinación? ¿Con qué frecuencia se
> captura cada fuente: un corte diario, varios cortes al día u hora por hora?
> ¿La captura es manual o automática?

Dependen de la respuesta: la ingesta de crudos, el avance por hora, P16, P17 y
las specs de PENDIENTES, PACKING, EXPORTACIÓN, ÁREAS y dashboards. I03b.1 e
I03b.2 no dependen de D-A: solo presentan el libro ya archivado.

### Otras decisiones registradas

| Pregunta | Depende | Fuente |
| --- | --- | --- |
| ¿Qué asignaciones de `Base` rigen para períodos distintos del 2 y 3 de diciembre? ¿Cómo se registra una persona con dos códigos y una maestra revisada? | P04, P11 y el contenido de P16; no la mecánica de P16/P17 | PRODUCTIVIDAD D01, D04, D07 |
| ¿Existen otros códigos de Kits además de `SPT09567` y cuál es el total de control aprobado? | Cierre operativo y futuros indicadores | PRODUCTIVIDAD D02, D05 |
| ¿Qué transacción, variante, fecha, hora, zona y período corresponden a cada extracción SAP? | M03b y la trazabilidad temporal de cualquier fuente | MOVIMIENTOS D01; PRODUCTIVIDAD D03 |
| ¿`ZLP_75` y `ZLP_55` equivalen a `RESUMEN EXPORTACION`? ¿Cuál es la fuente canónica de `LT22`, `LRF1` y `ZLP_99`? | EXPORTACIÓN, PENDIENTES, PACKING y conciliaciones | INGESTA D03, D05 |
| ¿Desde cuándo rige N+1, cómo se cuentan fines de semana, feriados y horas de corte? | Spec de PENDIENTES/despacho | `docs/fase_1/07_hallazgos_y_preguntas_pendientes.md` |
| ¿Qué reglas de roles, estados y equivalencia con `ZLP70` rigen para clasificar `LT22`? | M04; no bloquea M05 como control | MOVIMIENTOS D02–D05 |

## Próximo paso

**Rediseño de maqueta (borradores del 1-ene-2027): esperar decisiones y
aprobación explícita.** Revisar con Daniel las dudas D11–D15 de PANEL,
D11–D13 de TABLERO y D10–D13 de PRODUCTIVIDAD; aprobar o corregir las specs
v0.4/v0.9/v0.5 y el [ADR 0003](docs/adr/0003-rediseno-maqueta.md). Solo
después se habilita la primera tarea según el orden acordado: PANEL V05 (shell
y navegación) y V06 (inicio operativo real), luego Turno/Histórico/
Configuración y finalmente el retiro verificado en PANEL V08. No implementar
código, no crear modelos/migraciones de Operarios/Turno/Desempeño, no
publicar datos de ejemplo ni tocar el piloto. HUB y PBIX siguen bloqueados.

**TABLERO v0.7: preparar el indicador de fuera de fecha de Despacho Local.**
Cerrar D09 con Operaciones mediante un control PBIX/SAP: visual y unidad,
filtros, fecha y calendario de referencia, y tratamiento de cerrados tarde.
D10 sigue abierta para la evolución intradía; requiere cortes comparables
antes de incorporar ese gráfico con ECharts. T14 conserva su autorización
pero no está en el camino crítico de Local. V04 sigue esperando T14 y el
acta final independiente de V03 aún queda por incorporar.

**Pendientes de Operación:** T13 está revisada `APROBADO`; continuar con
los puntos 2–7 de [pendientes_operacion.md](specs/pendientes_operacion.md).
El contenido inicial de las tres áreas ya tiene alcance mínimo aprobado;
la identidad visual detallada y las ampliaciones de HUB siguen abiertas.

**TABLERO — T12 aprobada y en `main` por confirmación de Daniel.**
Si se necesita acreditar la revisión independiente, registrar su acta
sin inferir un veredicto de la aprobación comunicada.

**Para generar las próximas tareas**, consultar los
[siete pendientes priorizados del piloto y del inicio](specs/pendientes_operacion.md)
del 24-dic-2026. El primero (migraciones `0013` y `0014`) quedó cerrado
como T13. V03 cubre Local y Recepción en el inicio; HUB espera T14 y V04.
El registro reúne las observaciones y preguntas abiertas para OpenCode. No modifica las
especificaciones aprobadas ni autoriza nuevas escrituras en el piloto.

En paralelo, T07 sigue abierta para activación segura de lectores,
verificación de ingreso real y revisión independiente. M05
(MOVIMIENTOS) sigue pendiente de la
comparación por centro de `LT22` y `MOVIMIENTOS-3` del 03-12, según la
[tarea M05](specs/movimientos/tasks.md#m05--lt22-como-control-de-movimientos).
D-A sigue pendiente para el avance por hora y P16/P17.

## Bloqueos conocidos

- **D-A:** sin fuente ni frecuencia acordadas no se define la ingesta de crudos
  ni el avance por hora, y P16/P17 siguen condicionadas en su contenido. No
  bloquea I03b.1, I03b.2 ni I03b.3.
- **I03b.2 e I03b.3:** implementadas, mergeadas en `main` (`20367dc`,
  `d247ecb`) y revisadas formalmente el 17-dic-2026 (APROBADO); sin bloqueo.
  Los valores esperados de `Local` se corrigieron el 14-dic-2026 a los bloques
  reales del 03-12.
- **P15.2:** falta el registro detallado del recorrido y las observaciones de
  Alberto; la validación ocurrió, pero la base no registra qué hizo.
- **M03b:** faltan fecha, hora, zona y parámetros de extracción SAP.
- **M04:** faltan reglas de Operaciones sobre roles, estados, filtros y
  equivalencia de categorías del ETL anterior con `ZLP70`.
- **Productividad, otros cortes:** faltan vigencia de `Base`, otras exclusiones
  de Kits y un total de control aprobado.
- **TABLERO v0.7 (D09–D10):** continúa pendiente el contrato de fuera de fecha
  de Local y la evidencia de cortes intradía comparables. T15 no depende de
  esas decisiones pendientes ni acredita paridad con Power BI.

## Reglas de actualización

- Registrar solo avances con evidencia: comando ejecutado, resultado y fecha.
- Enlazar la spec, tarea o commit de origen; no copiar requisitos completos.
- No declarar una spec aprobada sin confirmación explícita del usuario.
- No declarar una tarea cerrada si su «Hecho cuando» no se cumplió.
- Distinguir lo verificado de lo reportado y lo propuesto de lo aprobado.
