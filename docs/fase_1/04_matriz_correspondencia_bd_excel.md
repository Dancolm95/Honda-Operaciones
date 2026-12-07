# 04 · Matriz de correspondencia entre PostgreSQL y Excel

Las 21 tablas están vacías. Por tanto, ningún mapeo Excel–tabla tiene una coincidencia de filas comprobable. Esta matriz documenta las 119 columnas físicas de Excel y distingue tres situaciones: **candidata estructural** cuando coinciden función aparente, estructura y tipos observables, **hipótesis** cuando el rol o la transformación necesita validación y **sin destino directo** cuando falta evidencia para asignarlo. El tipo de destino proviene del catálogo vivo. Los cruces entre Excel que apoyan estas lecturas están en [Relaciones entre reportes](03_relaciones_entre_reportes.md).

La [revisión del ETL anterior](08_revision_codigo_anterior.md) encontró destinos declarados de CSV homólogos a MOVIMIENTOS, PACKING NUEVO, HUB y los resúmenes de producción. Esto confirma qué transformación codificó la solución anterior, pero no la carga de los Excel exactos de este corte ni la ejecución en la base local.

Los números de los libros 3001 y 3005 se parecen a los nombres de dos tablas de despacho. El contenido de ambos libros es actividad por usuario. La forma de las tablas de despacho se aproxima, en cambio, a PACKING NUEVO y HUB. Esta distinción cambia qué clave merece contrastarse en cada caso.

El [informe de la reunión](fuentes/diagnostico_reunion_operaciones.docx) llama ZLP70 a los resúmenes por usuario, LT22 al historial de movimientos, LRF1 al pendiente general y ZLP99 al packing local. Atribuir estos nombres SAP a los libros es contexto testimonial. No confirma que esas extracciones alimentaran las tablas homónimas de PostgreSQL ni documenta una carga anterior. El informe pide conservar cortes horarios y una maestra de asignaciones mensuales de usuarios. Son necesidades descritas para una solución futura, sin columnas equivalentes verificadas en la base actual.

## 3001

Tabla candidata principal: `public.tbl_produccion`.

| Col. | Dato de origen | Tipo Excel | Destino · tipo SQL | Evaluación | Evidencia o diferencia |
| --- | --- | --- | --- | --- | --- |
| A | Usuario | texto | `sap` · character varying(100) | Candidata estructural | Código de usuario. También es candidato a tbl_usuarios.sap. |
| B | Nombre | texto | `usuario` · character varying(100) | Hipótesis | Nombre completo aparente. Alternativa tbl_usuarios.nombre_completo. Falta confirmar qué guarda produccion.usuario. |
| C | Recepción | número | `recepcion` · integer | Candidata estructural | Etiqueta y función aparente compatibles. |
| D | Picking | número | `picking` · integer | Candidata estructural | Etiqueta y función aparente compatibles. |
| E | Packing | número | `packing` · integer | Candidata estructural | Etiqueta y función aparente compatibles. |
| F | Mantenimiento | número | `mantenimiento` · integer | Candidata estructural | Etiqueta y función aparente compatibles. |
| G | Total | número | `total` · integer | Candidata estructural | La suma por fila de las cuatro actividades coincide en 19/19. |

## 3005

Tabla candidata principal: `public.tbl_produccion`.

| Col. | Dato de origen | Tipo Excel | Destino · tipo SQL | Evaluación | Evidencia o diferencia |
| --- | --- | --- | --- | --- | --- |
| A | Usuario | texto | `sap` · character varying(100) | Candidata estructural | Código de usuario. También es candidato a tbl_usuarios.sap. |
| B | Nombre | texto | `usuario` · character varying(100) | Hipótesis | Nombre completo aparente. Alternativa tbl_usuarios.nombre_completo. Falta confirmar qué guarda produccion.usuario. |
| C | Recepción | número | `recepcion` · integer | Candidata estructural | Etiqueta y función aparente compatibles. |
| D | Picking | número | `picking` · integer | Candidata estructural | Etiqueta y función aparente compatibles. |
| E | Packing | número | `packing` · integer | Candidata estructural | Etiqueta y función aparente compatibles. |
| F | Mantenimiento | número | `mantenimiento` · integer | Candidata estructural | Etiqueta y función aparente compatibles. |
| G | Total | número | `total` · integer | Candidata estructural | Los 16 totales son cero y las cuatro actividades suman 282. |

## HUB

Tabla candidata principal: `public.tbl_despacho_3005`.

| Col. | Dato de origen | Tipo Excel | Destino · tipo SQL | Evaluación | Evidencia o diferencia |
| --- | --- | --- | --- | --- | --- |
| A | F.Creación | fecha | `fcreacion` · date | Candidata estructural | Etiqueta y función aparente compatibles. |
| B | # DT | texto | `dt` · character varying(50) | Candidata estructural | PK de destino. Los siete identificadores son texto de diez dígitos con ceros iniciales. |
| C | Cliente | texto | `cliente` · character varying(50) | Candidata estructural | Etiqueta y función aparente compatibles. |
| D | Vía | texto | `via` · character varying(20) | Candidata estructural | Etiqueta y función aparente compatibles. |
| E | # de Líneas | número | `lineas` · integer | Candidata estructural | Etiqueta y función aparente compatibles. |
| F | Status Picking | texto | `status_picking` · character varying(20) | Candidata estructural | Razón expresada como texto con barra y espacios. |
| G | % Picking | número | `picking` · real | Candidata estructural | El valor numérico está en escala 0–100. La escala histórica de real se desconoce. |
| H | Estado | texto | `estado` · character varying(20) | Hipótesis | Primer Estado, junto al picking. Contiene códigos de ícono SAP como texto. |
| I | Status Packing | texto | `status_packing` · character varying(20) | Candidata estructural | Razón expresada como texto con barra y espacios. |
| J | % Packing | número | `packing` · real | Candidata estructural | El valor numérico está en escala 0–100. |
| K | Estado | texto | `estado2` · character varying(50) | Hipótesis | Segundo Estado, junto al packing. El sufijo 2 solo existe en PostgreSQL. |
| L | L. Time | texto | `ltime` · character varying(5) | Candidata estructural | Etiqueta y función aparente compatibles. |
| M | Tiempo Operativo Real | texto | `tiempo_operativo_real` · integer | Candidata estructural | Dígitos guardados como texto frente a integer. |
| N | Fecha Fin Packing | fecha | `fecha_fin_de_packing` · date | Candidata estructural | Etiqueta y función aparente compatibles. |
| O | Factura | sin valor | `factura` · character varying(20) | Candidata estructural | El encabezado identifica el concepto. El formato de origen queda indeterminado. |
| P | F.Factura | sin valor | `ffactura` · date | Candidata estructural | El encabezado identifica el concepto. El formato de origen queda indeterminado. |
| Q | Referencia | sin valor | `referencia` · character varying(20) | Candidata estructural | El encabezado identifica el concepto. El formato de origen queda indeterminado. |
| R | Total F. | número | `totalf` · real | Candidata estructural | Etiqueta y función aparente compatibles. |
| S | Despacho Honda | sin valor | `despacho_honda` · character varying(20) | Candidata estructural | El encabezado identifica el concepto. El formato de origen queda indeterminado. |
| T | ETD Callao | sin valor | `etd_callao` · character varying(20) | Candidata estructural | El encabezado identifica el concepto. El formato de origen queda indeterminado. |
| U | ETA Plan | sin valor | `etaplan` · character varying(20) | Candidata estructural | El encabezado identifica el concepto. El formato de origen queda indeterminado. |
| V | ETA Genpo | sin valor | `etagenpo` · character varying(20) | Candidata estructural | El encabezado identifica el concepto. El formato de origen queda indeterminado. |
| W | Lead Total Time | texto | `lead_total_time` · integer | Candidata estructural | Dígitos guardados como texto frente a integer. Unidad y referencia temporal desconocidas. |
| X | BL o AWB | sin valor | `bloawb` · character varying(20) | Candidata estructural | El encabezado identifica el concepto. El formato de origen queda indeterminado. |
| Y | Almacenaje | número | `almacenaje` · integer | Candidata estructural | Etiqueta y función aparente compatibles. |
| Z | DUA | sin valor | `dua` · character varying(50) | Candidata estructural | El encabezado identifica el concepto. El formato de origen queda indeterminado. |

## MOVIMIENTOS

Tabla candidata principal: `public.tbl_lt22`.

| Col. | Dato de origen | Tipo Excel | Destino · tipo SQL | Evaluación | Evidencia o diferencia |
| --- | --- | --- | --- | --- | --- |
| A | Número de orden de transporte | texto | `numero_orden` · character varying(100) | Candidata estructural | Etiqueta y función aparente compatibles. |
| B | Posición de orden de transporte | texto | `posicion_orden` · character varying(5) | Candidata estructural | Etiqueta y función aparente compatibles. |
| C | Material | texto | `material` · character varying(100) | Candidata estructural | Etiqueta y función aparente compatibles. |
| D | Diferenciación stock | texto | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| E | Stock especial | sin valor | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| F | Tipo alm.procedencia | texto | `almacen_origen` · character varying(5) | Hipótesis | Tipo de almacén en origen. El nombre de destino omite «tipo». |
| G | Ubic.proced. | texto | `ubicacion_origen` · character varying(100) | Candidata estructural | Tres ubicaciones numéricas textuales conservan ceros iniciales. 148 filas coinciden con cuatro documentos de compras. |
| H | Ctd teórica 'desde' | número | `cantidad_origen` · double precision | Candidata estructural | Etiqueta y función aparente compatibles. |
| I | Unidad de medida alternativa | texto | `unidad_de_medida` · character varying(5) | Hipótesis | Unidad alternativa en el origen. Validar si se preserva esa unidad. |
| J | Cl.confirmación | texto | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| K | Status confirmación | sin valor | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| L | Usuario | texto | `usuario_creacion` · character varying(10) | Hipótesis | Primer Usuario. El rol de creación se infiere por descarte y por estructura. No consta en el encabezado. |
| M | Usuario | texto | `usuario_confirmacion` · character varying(10) | Hipótesis | Segundo Usuario. Junto con centro cubre todos los movimientos en los dos resúmenes. Falta confirmar su rol. |
| N | Usuario | sin valor | — | Sin destino directo | Tercer Usuario, vacío en todo el extracto. |
| O | Fecha confirmación | sin valor | — | Sin destino directo | Primera Fecha confirmación, vacía en las 392 filas. Q sí tiene fecha. |
| P | Hora de confirmación | hora | — | Sin destino directo | Primera Hora de confirmación. Las 392 horas valen medianoche. |
| Q | Fecha confirmación | fecha | `fecha_confirmacion` · date | Hipótesis | Segunda Fecha confirmación, presente en las 392 filas. |
| R | Hora de confirmación | hora | `hora_de_confirmacion` · time without time zone | Hipótesis | Segunda Hora de confirmación, con 364 valores distintos. |
| S | Posición a subsist. | sin valor | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| T | Subsitema stat.conf. | sin valor | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| U | Centro | texto | `centro` · character varying(10) | Candidata estructural | Etiqueta y función aparente compatibles. |
| V | Lote | sin valor | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| W | Fecha creación | fecha | `fecha_creacion` · date | Candidata estructural | Etiqueta y función aparente compatibles. |
| X | CpoRell. | sin valor | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| Y | Tipo almacén destino | texto | `almacen_destino` · character varying(5) | Hipótesis | Tipo de almacén en destino. El nombre de destino omite «tipo». |
| Z | Ubicación de destino | texto | `ubicacion_destino` · character varying(30) | Candidata estructural | 223 ubicaciones numéricas textuales conservan ceros iniciales. |
| AA | Ctd. teór. hacia | número | `cantidad_destino` · double precision | Candidata estructural | Etiqueta y función aparente compatibles. |
| AB | CpoRell. | sin valor | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| AC | Stat.confirm.procedencia/destino | sin valor | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| AD | CpoRell. | sin valor | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| AE | Tipo-alm retorno | sin valor | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| AF | Ubicación de retorno | sin valor | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| AG | Ctd. teórica retorno | número | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |

## PACKING NUEVO

Tabla candidata principal: `public.tbl_despacho_3001`.

| Col. | Dato de origen | Tipo Excel | Destino · tipo SQL | Evaluación | Evidencia o diferencia |
| --- | --- | --- | --- | --- | --- |
| A | Transporte | texto | `transporte` · character varying(100) | Candidata estructural | PK de destino. Identificador textual. |
| B | Nombre us. asig. DT | texto | — | Sin destino directo | Nombre del usuario asignado. Su función es distinta de la etiqueta de usuario de cierre en N. |
| C | Fecha de creación DT | fecha | `fecha_de_creacion_dt` · date | Candidata estructural | Etiqueta y función aparente compatibles. |
| D | Dest. Mercancia | texto | `dest_mercancia` · character varying(100) | Candidata estructural | Etiqueta y función aparente compatibles. |
| E | Fecha cierre embalaje | sin valor | `fecha_cierre_embalaje` · date | Candidata estructural | El encabezado identifica el concepto. El formato de origen queda indeterminado. |
| F | % Picking | número | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| G | % Segregación | número | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| H | Status Embalaje | sin valor | — | Sin destino directo | Hay un ícono en cada fila. No se verificó que status de embalaje equivalga a estatus_de_orden_de_transporte. |
| I | % Avance | número | `avance` · real | Candidata estructural | Etiqueta y función aparente compatibles. |
| J | Numero de cajas | número | `numero_de_cajas` · character varying(100) | Candidata estructural | Recuento numérico en Excel frente a varchar en PostgreSQL. |
| K | Total repuestos | número | `total_repuestos` · integer | Candidata estructural | Etiqueta y función aparente compatibles. |
| L | Número de piezas | número | `numero_de_piezas` · integer | Candidata estructural | Etiqueta y función aparente compatibles. |
| M | Cantidad entregas | número | `cantidad_entregas` · character varying(100) | Candidata estructural | Recuento numérico en Excel frente a varchar en PostgreSQL. |
| N | Usuario cierra embalaje | sin valor | `usuario_embalaje` · character varying(100) | Hipótesis | Usuario de cierre frente a usuario_embalaje. Campo origen vacío. |
| O | Nombre del transportista | texto | `nombre_del_transportista` · character varying(100) | Candidata estructural | Etiqueta y función aparente compatibles. |
| P | Agencia transporte | texto | `agencia_transporte` · character varying(100) | Candidata estructural | Etiqueta y función aparente compatibles. |
| Q | Status global Trans. | texto | `stat_global_transp` · character varying(100) | Candidata estructural | Etiqueta y función aparente compatibles. |

## PENDIENTES

Tabla candidata principal: `public.tbl_lt22`.

| Col. | Dato de origen | Tipo Excel | Destino · tipo SQL | Evaluación | Evidencia o diferencia |
| --- | --- | --- | --- | --- | --- |
| A | Número de orden de transporte | texto | `numero_orden` · character varying(100) | Hipótesis | Coincide con nueve OT de MOVIMIENTOS. PENDIENTES tiene una fila por OT y LT22 incluye posición. |
| B | Cola | texto | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| C | Prioridad orden transporte | texto | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| D | Clase de transporte | texto | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| E | Fecha creación | fecha | `fecha_creacion` · date | Hipótesis | Atributo de la OT. En el cruce por OT, centro y fecha quedan ocho claves comunes. |
| F | Hora creación | hora | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| G | Tmp.planif.sist.WM | número | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| H | Un.tiempo | texto | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| I | Centro | texto | `centro` · character varying(10) | Hipótesis | Atributo de la OT. Los dos centros coinciden con el dominio observado en MOVIMIENTOS. |
| J | *(sin encabezado)* | sin valor | — | Sin destino directo | Columna sin encabezado ni valores. |

## RESUMEN EXPORTACION

El catálogo carece de una tabla identificable al nivel de factura y documento de compras de este reporte.

| Col. | Dato de origen | Tipo Excel | Destino · tipo SQL | Evaluación | Evidencia o diferencia |
| --- | --- | --- | --- | --- | --- |
| A | Referencia | sin valor | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| B | Documento | texto | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| C | Nº de factura | texto | — | Sin destino directo | HUB.Factura carece de valores. El rol de factura de compras frente a factura de despacho está abierto. |
| D | Documento compras | texto | — | Sin destino directo | Cuatro documentos coinciden con MOVIMIENTOS.G. Falta evidencia de un campo propio de compras en BD. |
| E | ETA Honda | texto | — | Sin destino directo | Fecha almacenada como texto DD.MM.AAAA. Su sentido depende del documento. |
| F | Nro Bultos | texto | — | Sin destino directo | Recuento almacenado como texto, con una fila vacía. |
| G | Nombre de proveedor | texto | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| H | Cant. Lineas | número | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| I | Lineas Ingresadas | número | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| J | Ctd.Ln. Pendientes | número | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| K | % Avance Ln. | texto | — | Sin destino directo | Porcentaje textual con símbolo %. Sin tabla de avance de estos documentos identificada. |
| L | Estatus Ln. | texto | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| M | Fecha inicio | fecha | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| N | Fecha fin | fecha | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| O | Cant. Pedido | número | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| P | Cant. Entregado | número | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| Q | Cant. por entregar | número | — | Sin destino directo | Sin campo equivalente identificado para este dato y granularidad. |
| R | % Avance | texto | — | Sin destino directo | Porcentaje textual con símbolo %. Sin tabla de avance de estos documentos identificada. |
| S | Tratado por | texto | — | Sin destino directo | Hay códigos comunes con usuarios de otros reportes. tbl_usuarios.sap sería una referencia de actor, sin destino probado para este documento. |

## Lectura inversa del catálogo

Columnas sin fuente directa en las cuatro tablas con mayor semejanza estructural. Se cuentan ambos libros de producción y se consolidan campos repetidos entre reportes.

| Tabla | Columnas candidatas distintas | Columnas sin origen directo en los libros |
| --- | --- | --- |
| `tbl_produccion` | 7 | `fecha`, `centro`, `llave` |
| `tbl_lt22` | 16 | `llave`, `tipo_movimiento` |
| `tbl_despacho_3001` | 13 | `fecha_asignado_dt`, `hora_asignado_dt`, `hora_cierre_embalaje`, `estatus_de_orden_de_transporte`, `peso_total`, `volumen_total`, `lineas_pendientes`, `flgp`, `volumen`, `fecha_de_entrega` |
| `tbl_despacho_3005` | 26 | `lineas_pendientes_picking`, `lineas_pendientes_packing`, `flgp`, `fecha_de_entrega` |

El código anterior construye la PK de producción como fecha + SAP + centro y recalcula `total` como suma de las cuatro actividades. Su CSV intermedio ya incluye fecha y centro. Todavía falta identificar cómo se añadieron desde los Excel de siete columnas. En LT22, el ETL deriva `llave` al concatenar los tipos de almacén de origen y destino y asigna `tipo_movimiento` según una lista de pares. `902301` se clasifica como `ABASTECIMIENTO`, `301916` como `PICKING` y `301914` como `PICKING KITS`. La clasificación completa y sus límites se documentan en la [revisión del código](08_revision_codigo_anterior.md). La vista consume los tipos `PICKING` y `ABASTECIMIENTO`.

En despacho, el ETL codifica los cálculos de líneas pendientes, fecha de entrega y `FLGP`. HUB guarda dos estados con la misma etiqueta, y PACKING NUEVO guarda números donde la tabla admite texto. La base vacía impide verificar en una carga real si se convirtieron los tipos, se conservaron ceros iniciales o se interpretaron los íconos.

## Tablas con coincidencias conceptuales parciales

| Tabla o grupo | Posible dato compartido | Evidencia y límite |
| --- | --- | --- |
| `tbl_usuarios` | Código SAP y nombre de 3001/3005 | Nueve códigos conservan el mismo nombre en ambos libros. Origen de nombre, apellido y responsable por separado pendiente. |
| `tbl_data_sku` | MOVIMIENTOS.C, U e I frente a codigo, centro y unidad_medida | 295 materiales y dos centros en el detalle. La BD declara centro entero y el archivo usa texto. Faltan descripción y costos en el detalle. |
| `tbl_calendario`, `tbl_periodo_facturacion` | Fechas operativas | Podrían servir para consultas por fecha. No hay correspondencia de períodos ni fuente de calendario comprobada. |
| `tbl_aud_kits`, `tbl_aud_rec`, `tbl_aud_pick`, `tbl_aud_pack` | OT, SKU, código, usuario o transporte | Los reportes carecen del registro de auditoría y de sus resultados como unidad de observación. |
| `tbl_barridos`, `tbl_busquedas` | Material y ubicación | Los movimientos describen traslados. Faltan conteo físico o resultado de búsqueda. |
| `tbl_extornos`, `tbl_reclamos` | Transporte, SKU, pedido o cliente | No se identificó un reporte de extorno o reclamo entre los siete. |
| `tbl_charla_seguridad`, `tbl_cincos`, `tbl_cruz_seguridad` | Fecha o estado genérico | Ninguno de los libros identifica estas actividades. |
| `tbl_indicador_produccion` | Indicadores por fecha | No se verificó el origen de carga, apertura ni saldos diarios. |
| `tbl_log` | Actividad técnica | El catálogo declara una marca de tiempo predeterminada. Sin fuente Excel identificada. |

La transformación comprobada en PostgreSQL es la agregación definida en `vt_produccion_volumen`. También están declarados dos valores predeterminados en el catálogo. Su presencia no prueba la ejecución de una carga histórica. Véase el [inventario de PostgreSQL](01_inventario_base_datos.md).
