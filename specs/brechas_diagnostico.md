# Brechas entre el diagnóstico de Operaciones y las specs vigentes

**Fecha:** 2026-12-11
**Estado:** análisis de planificación. No es una spec de capacidad ni una
decisión aprobada. Las propuestas no habilitan implementación.
**Alcance:** contrastar
[`diagnostico_reunion_operaciones.docx`](../docs/fase_1/fuentes/diagnostico_reunion_operaciones.docx)
con las specs de PRODUCTIVIDAD, MOVIMIENTOS, INGESTA y PANEL, el código, Git y
el piloto.

## Cómo leer este documento

| Marca | Significado |
| --- | --- |
| **Verificado** | Comprobado en esta sesión con archivo, comando, consulta de solo lectura o prueba. |
| **Reportado** | Aparece en el diagnóstico o en los análisis de sesiones anteriores, sin comprobación suficiente. |
| **Propuesto** | Recomendación de OpenCode; no aprobada. |
| **Aprobado** | Decisión explícita de Daniel registrada en una spec o en `memory.md`. |

Las propuestas del diagnóstico son necesidades expresadas para una solución
futura. No son reglas vigentes por sí mismas. La distinción ya estaba registrada
en [`docs/fase_1/07_hallazgos_y_preguntas_pendientes.md`](../docs/fase_1/07_hallazgos_y_preguntas_pendientes.md).

## 1. Decisión principal pendiente (D-A)

> **Pregunta para Operaciones:** ¿qué fuente se acepta para reconstruir el
> avance por corte u hora: el libro `Seguimiento` consolidado, los reportes
> crudos de SAP (`LT22`, `ZLP70`, `LRF1`, `ZLP75`, `ZLP55`, `ZLP99`) o una
> combinación? ¿Con qué frecuencia se captura cada fuente: un corte diario,
> varios cortes al día u hora por hora? ¿La captura es manual o automática?

Esta decisión condiciona I03b.1, P16, P17 y las specs de PENDIENTES, PACKING,
EXPORTACIÓN, ÁREAS y dashboards. No se resuelve por suposición.

### 1.1 Qué información debe conservarse

**Ya cubierto (verificado):**

- Bytes originales y SHA-256 del libro y de cada archivo de movimientos
  (`specs/ingesta/spec.md` R01; `specs/movimientos/spec.md` M03a).
- Fecha del corte explícita, sin deducirla del nombre (`INGESTA` R02).
- Hora de importación de cada intento
  (`CargaOrigen.registrada_en`, `ArchivoMovimientos.registrado_en`).
- Hoja, fila, columna, valor original y huella por hoja (`INGESTA` R03–R08).
- Repetición idempotente y versionado por hoja (`INGESTA` R01, R05, R10).

**Falta definir (propuesto como mínimo):**

1. **Hora de la fuente**, distinta de la hora de importación. Hoy no se puede
   distinguir cuándo se extrajo el reporte de SAP de cuándo se subió.
2. **Parámetros de extracción**: transacción o variante, centro, período, zona
   horaria y filtros. Es la deuda de M03b y de `INGESTA` D07 de MOVIMIENTOS.
3. **Quién capturó** y si fue manual o automático.
4. **Qué versión es la línea base** del día anterior para exportación.
5. **Retención** de cortes y snapshots.

### 1.2 Frecuencia de captura

| Opción | Qué permite | Qué exige | Estado |
| --- | --- | --- | --- |
| Un corte diario por libro | Cierre diario, historial y comparación entre días | Lo actual: carga manual por corte (`INGESTA` R09) | **Verificado** como diseño vigente |
| Varios cortes al día | Avance intradía y control de turnos | Definir horas, quién captura y cómo se identifica cada corte | **Propuesto** |
| Hora por hora | Tabla de avance horario y alertas tempranas | Automatización o disciplina manual horaria; más almacenamiento y reglas de agregación | **Reportado** en el diagnóstico, no aprobado |

**Verificado en los archivos del piloto:**

- `data/` contiene tres variantes de cada reporte crudo y dos libros
  `Seguimiento` (02 y 03). No hay archivos con granularidad horaria. La fecha
  de cada variante no está impresa en el archivo: los cortes identificados en
  las specs son el 02 y el 03, y la correspondencia del resto debe confirmarse.
- `ZLP_75` y `ZLP_55` incluyen dos secciones en la misma hoja:
  `FINAL DIA ANTERIOR` y `ACTUAL`/`ACTUALIZADO`. Eso permite una base diaria,
  pero no reconstruye una serie horaria.
- `LT22` del libro del 03-12 tiene 1.774 filas contando el encabezado (1.773 de
  datos) y el `MOVIMIENTOS-3` crudo tiene 1.773 filas de datos; son
  comparables, pero no hay cortes intermedios.

### 1.3 Captura manual o automática

| Opción | Ventaja | Límite | Estado |
| --- | --- | --- | --- |
| Manual por corte | Trazabilidad explícita y control humano; ya funciona | Depende de la persona y de la hora | **Aprobado** (`INGESTA` R09) |
| Automática programada | Permite hora por hora sin intervención | Requiere acceso a SAP, credenciales fuera de Git, manejo de fallos y una spec nueva | **Propuesto**, no aprobado |
| Asistida con carpeta vigilada | Menos pasos manuales | Hoy está prohibida por `INGESTA` R09 | **No aprobado** |

La captura automática no se puede implementar sin cambiar `INGESTA` y acordar
el origen, la frecuencia y el responsable.

## 2. Tabla de brechas

| # | Brecha del diagnóstico | Estado | Qué está cubierto | Qué falta | Evidencia | Decisión necesaria |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Ingesta limpia de los reportes crudos a la base | **Parcial** | Libro archivado con hash; valores originales; `MOVIMIENTOS` lee tres crudos; `Base` y `ZLP70` se procesan para productividad | Ingerir como conjunto los crudos de productividad, pendientes, packing, exportación y áreas; hoy `LRF1`, `ZLP99`, `ZLP75`, `ZLP55`, `Local`, `Hub` y `Recepcion` solo se consultan en crudo | `specs/ingesta/spec.md` R01–R11; `data/` con tres variantes de 3001/3005, HUB, MOVIMIENTOS, PACKING NUEVO, PENDIENTES y RESUMEN EXPORTACION; `productividad.py:leer_hoja`; `movimientos.py` | D-A; si se ingieren crudos, definir contrato por reporte y qué hacer con los íconos |
| 2 | Timestamp, avance hora a hora y deltas de exportación | **Parcial** | Hora de importación por intento; repetición sin duplicar; versión por hoja; el libro trae base del día anterior y estado actual en `ZLP_75`/`ZLP_55` | Tabla de avance por corte u hora; edición manual excepcional; cálculo automático de delta; publicar `ZLP_75`/`ZLP_55`; captura horaria | `specs/ingesta/spec.md` R01, R05, R09; `specs/panel/spec.md` R06; hojas verificadas del libro 03-12; `consulta_ingesta.py` | D-A; fórmula y línea base aprobadas por Operaciones |
| 3 | Módulo de administración de usuarios (`SPT` ↔ código SAP por mes, varios códigos, `TRIM`) | **No cubierto** | `Base` se lee por corte; comparación sin espacios; conflicto sin corrección no se atribuye; control de cambios de `Base` por huella y revisión | Pantalla o modelo editable de asignaciones mensuales; vigencia; una persona con dos códigos; historial de la maestra | `specs/productividad/spec.md` R01, R05, R09; `productividad.py:resolver_asignacion_base`; correcciones fijas en `REGLAS_POR_CORTE`; D01, D04 y D07 | Quién mantiene la maestra, con qué vigencia y cómo se aprueban los códigos múltiples |
| 4 | Tablero diario en tiempo real y acumulado mensual | **No cubierto** | Panel de tarjetas con estado y enlaces; consultas de cierres, libro y movimientos | Porcentaje de meta, alertas SLA, avance por hora y consolidado mensual; el panel prohíbe calcular indicadores | `specs/panel/spec.md` R06; `specs/productividad/spec.md` §2; `panel.py` | Spec de dashboard y aprobación de metas, SLA y período; depende de D-A y D01–D05 |
| 5 | Regla de despacho N+1 | **No cubierto** | Nada en las specs vigentes; el ETL anterior tiene una regla distinta de menos de 60 líneas | Spec de PENDIENTES/despacho; fecha de vigencia; reloj operativo; fines de semana, feriados y hora de corte | `docs/fase_1/07_hallazgos_y_preguntas_pendientes.md` líneas 15 y 64; `docs/fase_1/08_revision_codigo_anterior.md` línea 33 | Operaciones debe confirmar N+1 y su calendario antes de escribir la spec |
| 6 | Los seis reportes SAP más `Base` | **Parcial** | 10 hojas catalogadas; `Base` y `ZLP70` procesadas; `LT22` como control; tres archivos de movimientos | Clasificar `LT22` y medir «Creación»; publicar pendientes, packing, exportación y áreas; identificar `HUB` y `RESUMEN EXPORTACION`; ubicar la maestra | `specs/ingesta/spec.md` tabla de hojas; `specs/movimientos/spec.md` R10; `docs/fase_1/02_inventario_reportes_sap.md` línea 7; D03 y D05 de INGESTA | D-A; D03/D05; reglas de Operaciones para cada reporte |

### 2.1 Divergencias que no son una brecha funcional

| Tema | Lectura verificada | Efecto |
| --- | --- | --- |
| Pandas | El diagnóstico pide Python/Pandas; el código usa el parser XLSX de la biblioteca estándar (`productividad.py:leer_hoja`) | No es un incumplimiento funcional. Es una decisión de arquitectura que conviene dejar escrita; migrar a Pandas no aporta trazabilidad por celda por sí solo |
| Íconos | `MOVIMIENTOS` los conserva a propósito (`specs/movimientos/spec.md` R05); `INGESTA` no interpreta `#REF!` | El diagnóstico pide «ignorar símbolos corruptos»; la aplicación opta por conservarlos y no inventar su significado. Falta decidir cómo se muestran en la consulta |
| Automatización | `INGESTA` R09 exige carga manual por corte y prohíbe vigilar carpetas | Si la hora por hora es requisito, cambia una regla vigente y la spec debe volver a borrador |

## 3. Efecto sobre P16 y P17

**Sí afecta a ambas.** No conviene iniciarlas antes de D-A.

| Tarea | Supuesto actual | Qué cambia con la decisión |
| --- | --- | --- |
| P16 — Procedencia del libro y la hoja | El cierre se enlaza al libro `Seguimiento` y a las hojas `Base` y `ZLP70`; cada fila SAP guarda hoja y huella | Si el origen aceptado son los crudos, el enlace debe apuntar a `3001`/`3005` y a una fuente de `Base`; si es una combinación, hay que declarar la fuente canónica por indicador. También falta la hora de extracción, que hoy no se conserva |
| P17 — R09 por hoja | Se comparan huellas de `Base` y `ZLP70` del libro; una hoja ajena no bloquea | Con captura horaria hay varias versiones por día y cambia el significado de «hoja ajena». Con crudos, R09 debe reescribirse sobre pares de reportes, no sobre hojas. La regla vigente no cubre ese caso |

Las demás brechas no bloquean P16/P17 por su mecánica. La administración de
usuarios sí influye en el contenido de `Base`, pero P16/P17 pueden trabajar con
la hoja del corte mientras la maestra siga siendo la del libro.

## 4. Hallazgos verificados sobre la consulta del libro

Estos hallazgos son insumo para I03b.1, **no** un alcance aprobado. Se
comprobaron el 11-dic-2026 sobre `Seguimiento 03-12-2026.xlsx` y el código.

| Hallazgo | Estado | Evidencia |
| --- | --- | --- |
| `ZLP_55` tiene dos secciones: `FINAL DIA ANTERIOR` (A1:S1, encabezado en la fila 2, datos 3–123) y `ACTUALIZADO` (A124:S124, encabezado en la fila 125, datos 126–263) | **Verificado** | Celdas combinadas y valores del XLSX |
| `ZLP_75` repite la estructura: `FINAL DIA ANTERIOR` (A1:AD1) y `ACTUAL` (A47:AD47), con encabezado en las filas 2 y 48 | **Verificado** | Celdas combinadas y valores del XLSX |
| La consulta excluye solo la fila de encabezado registrada; las filas 1 y 125 de `ZLP_55` se muestran como datos | **Verificado** | `consulta_ingesta.py:filas_para_consulta` |
| `productividad.leer_hoja` no lee el atributo de estilo `s`, por lo que se pierde el `numFmtId` declarado | **Verificado** | `productividad.py:97-118` |
| Formatos declarados: fecha `14`, hora `164`, decimal `2`, entero `1`, porcentaje `9/10` | **Verificado** | `styles.xml` y celdas de muestra; `ZLP_55!M3` fecha, `LRF1!F2` hora, `ZLP_75!G3` decimal |
| `ZLP_75!AA3:AD3` declara formato entero `0`, aunque el valor tenga decimales; una representación «legible» los redondearía | **Verificado** | `ZLP_75` estilo de celda |
| `@09@` y `@0A@` son códigos de ícono exportados como texto en `ZLP_75!H3` y `K3`; no hay mapa aprobado | **Verificado** | Valores de celda |
| `#REF!` aparece en `Hub!T2`; la consulta lo muestra en crudo | **Verificado** | Valor de celda y código |
| `Local`, `Hub` y `Recepcion` son tableros con bloques: `Local` tiene tablero (1–12), picking (17–27) y packing (48–69), con filas intermedias y celdas combinadas | **Verificado** | Estructura de filas del XLSX |
| El análisis previo habla de 12 rem por columna; el CSS vigente usa `min-width: 10rem` en tablas de texto | **Reportado con imprecisión** | `productividad.css`; el desplazamiento horizontal es real, pero no se midió en navegador en esta sesión |
| La consulta solo formatea fechas y horas de `LT22` y solo para dos huellas aprobadas | **Verificado** | `consulta_ingesta.py:22-25, 75-86` |

**Consecuencia:** cualquier corrección de la consulta cambia reglas de
presentación de INGESTA (hoy R08 solo permite representar fechas y horas). Por
el flujo de `AGENTS.md`, primero se acuerda D-A, después se redacta la spec
v0.3 en borrador y solo su aprobación explícita habilita I03b.1. **En esta
sesión no se redactó la v0.3 ni se definió el alcance de I03b.1.**

**Actualización del 14-dic-2026:** Daniel decidió corregir la consulta antes de
P16 con el alcance completo y el formato declarado por el XLSX. Se redactó
[`ingesta/spec.md`](ingesta/spec.md) v0.3 (R12, R13, C10, C11, D08 y D09) e
I03b.1/I03b.2 en [`ingesta/tasks.md`](ingesta/tasks.md). Daniel aprobó la v0.3
ese mismo día: ambas tareas quedan habilitadas y pendientes de implementación.
D-A sigue abierta para la ingesta de crudos y el avance por hora.

El mismo 14-dic-2026 pidió simplificar la consulta: una sola representación por
celda, en texto y sin desplegable de «Valor original», también en `LT22`, con
búsqueda por el valor original o el formateado. La
[`ingesta/spec.md`](ingesta/spec.md) v0.4 fue aprobada el mismo día y
[`ingesta/tasks.md`](ingesta/tasks.md) registra I03b.3, que se implementa
después del merge de I03b.2.

## 5. Orden de trabajo propuesto

1. **Confirmar D-A con Operaciones** (fuente, frecuencia y modo de captura).
2. Si se mantiene el libro: definir I03b.1 y ejecutarla antes de P16, porque es
   la base de las tarjetas de Pendientes, Packing, Exportación y Áreas.
   *(Definida el 14-dic-2026 junto con I03b.2; ver `ingesta/tasks.md`.)*
3. Si se aceptan los crudos: escribir primero la spec de ingesta de crudos y
   redefinir P16/P17; no implementarlos con el supuesto actual.
4. I04 y M05 no dependen de D-A y pueden avanzar con el libro y los archivos
   actuales.
5. Las specs de PENDIENTES, PACKING, EXPORTACIÓN y ÁREAS dependen de D-A, D03 y
   D05. El dashboard depende además de metas, SLA y reglas de indicadores.
6. La administración de usuarios puede especificarse en paralelo, pero su
   implementación depende de que Operaciones entregue la maestra y la vigencia.

Este orden es **propuesto**. No reemplaza la prioridad que confirme Daniel.
