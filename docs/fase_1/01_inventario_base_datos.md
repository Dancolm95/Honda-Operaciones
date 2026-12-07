# 01 · Inventario de PostgreSQL

El 2 de diciembre de 2026 se consultó `dwh_hdp` en PostgreSQL 17.12. El único esquema de usuario es `public`. Sus 21 tablas suman 256 columnas y cero filas. La vista tiene siete columnas y devuelve cero filas.

Una [revisión posterior del código ETL anterior](08_revision_codigo_anterior.md) identificó scripts que declaran cargas hacia varias de estas tablas y archivos CSV históricos dentro del paquete. Los conteos de esta sección siguen describiendo exclusivamente la instancia local consultada el 2 de diciembre. El paquete no demuestra que sus CSV hayan sido cargados en ella.

## Alcance y método

Una transacción `REPEATABLE READ READ ONLY` con `transaction_read_only = on` permitió leer `pg_namespace`, `pg_class`, `pg_attribute`, `pg_attrdef`, `pg_constraint`, `pg_indexes`, `pg_sequences`, `pg_trigger` y la definición de la vista. Se ejecutó `count(*)` sobre cada relación en esa misma instantánea. Se excluyeron los esquemas de sistema. El proyecto incluye un [volcado de estructura](../../database/ETL2.0.sql) que se consultó como texto. Los conteos proceden del servidor local.

## Objetos y propósito aparente

Los propósitos son interpretaciones de la estructura. Los tipos de objeto, conteos y claves proceden del catálogo.

| Objeto en public | Tipo | Columnas | Filas | PK | Propósito aparente |
| --- | --- | --- | --- | --- | --- |
| `tbl_aud_kits` | tabla | 16 | 0 | — | Auditoría de kits por requerimiento, OT y SKU con faltantes o sobrantes. |
| `tbl_aud_pack` | tabla | 14 | 0 | — | Auditoría de embalaje por transporte, caja y destinatario. |
| `tbl_aud_pick` | tabla | 8 | 0 | — | Auditoría de preparación por código, cantidad de piezas y almacén. |
| `tbl_aud_rec` | tabla | 13 | 0 | — | Auditoría de recepción por OT y SKU con conciliación. |
| `tbl_barridos` | tabla | 9 | 0 | — | Comparación de stock físico y SAP por SKU y ubicación. |
| `tbl_busquedas` | tabla | 12 | 0 | — | Seguimiento de búsquedas de material entre ubicación SAP y ubicación encontrada. |
| `tbl_calendario` | tabla | 36 | 0 | fecha_calendario | Calendario con atributos civiles, laborales y festivos por fecha. |
| `tbl_charla_seguridad` | tabla | 2 | 0 | — | Registro de fecha y estado asociado a charlas de seguridad. |
| `tbl_cincos` | tabla | 2 | 0 | — | Registro de fecha y estado de la actividad denominada «cincos». Su alcance requiere confirmación. |
| `tbl_cruz_seguridad` | tabla | 2 | 0 | — | Registro de fecha y estado de la cruz de seguridad. |
| `tbl_data_sku` | tabla | 6 | 0 | — | Catálogo de materiales con centro, unidad y costos. |
| `tbl_despacho_3001` | tabla | 23 | 0 | transporte | Seguimiento de despacho y embalaje por transporte. |
| `tbl_despacho_3005` | tabla | 30 | 0 | dt | Seguimiento de despacho por DT con picking, packing, facturación e hitos de transporte. |
| `tbl_extornos` | tabla | 21 | 0 | — | Seguimiento de devoluciones o extornos por transporte, SKU, cantidad y causa. |
| `tbl_indicador_produccion` | tabla | 7 | 0 | — | Medición de carga, apertura y saldos de producción por fecha. |
| `tbl_log` | tabla | 2 | 0 | — | Bitácora de tabla modificada y momento de modificación. |
| `tbl_lt22` | tabla | 18 | 0 | — | Detalle de orden, posición, material, origen, destino y confirmación. |
| `tbl_periodo_facturacion` | tabla | 2 | 0 | — | Asignación de fechas a períodos de facturación. |
| `tbl_produccion` | tabla | 10 | 0 | llave | Actividad de producción por fecha, usuario y centro, con llave propia. |
| `tbl_reclamos` | tabla | 18 | 0 | secuencia | Seguimiento de reclamos por secuencia, cliente, pedido y cierre. |
| `tbl_usuarios` | tabla | 5 | 0 | sap | Directorio de usuarios por código SAP. |
| `vt_produccion_volumen` | vista | 7 | 0 | — | Agregación de movimientos confirmados según usuario, centro, fecha y tipo. |

## Restricciones y dependencias comprobadas

Hay seis restricciones de clave primaria y seis índices únicos de tipo B-tree que las respaldan. El catálogo registra cero claves foráneas, restricciones UNIQUE adicionales, CHECK, EXCLUDE o triggers de usuario. Quince tablas carecen de PK. Los campos obligatorios y los valores predeterminados figuran en el diccionario.

| Tabla | Restricción | Definición |
| --- | --- | --- |
| `tbl_calendario` | `tbl_calendario_pk` | `PRIMARY KEY (fecha_calendario)` |
| `tbl_despacho_3001` | `tbl_despacho_3001_pkey` | `PRIMARY KEY (transporte)` |
| `tbl_despacho_3005` | `tbl_despacho_3005_pkey` | `PRIMARY KEY (dt)` |
| `tbl_produccion` | `tbl_produccion_pk` | `PRIMARY KEY (llave)` |
| `tbl_reclamos` | `tbl_reclamos_pkey` | `PRIMARY KEY (secuencia)` |
| `tbl_usuarios` | `tbl_usuarios_pk` | `PRIMARY KEY (sap)` |

La secuencia `public.tbl_reclamos_secuencia_seq` alimenta el valor predeterminado de `tbl_reclamos.secuencia`, una columna de texto. La vista `vt_produccion_volumen` depende de `tbl_lt22`. Selecciona usuarios de confirmación con prefijo `SPT` y tipos `PICKING` o `ABASTECIMIENTO`. Agrupa por fecha de confirmación, usuario, tipo y centro. Calcula `conteo = count(tipo_movimiento)`, `piezas = sum(cantidad_origen)::integer` y `volumen = conteo × piezas`. Varias filas elegibles pueden contribuir a una fila de la vista. La base vacía impide medir multiplicidades entre tablas.

## Posibles vínculos internos sin filas para verificarlos

La PK del lado de referencia permite, como máximo, una coincidencia por valor en estos cruces hipotéticos. La existencia de la pareja y el número real de filas dependientes siguen abiertos. Ninguna de las cuatro combinaciones está declarada como FK.

| Columna de referencia (PK) | Columna candidata | Cardinalidad estructural posible | Fundamento y límite |
| --- | --- | --- | --- |
| `tbl_usuarios.sap` | `tbl_produccion.sap` | Un usuario a cero o muchas filas de producción | En los libros de actividad, nueve usuarios aparecen en ambos centros. No hay registros de usuarios o producción en la BD para verificar el cruce. |
| `tbl_usuarios.sap` | `tbl_lt22.usuario_confirmacion` | Un usuario a cero o muchas posiciones | El cruce de la columna M con los resúmenes por centro cubre 392 posiciones. Tanto el rol de M como la carga al directorio requieren validación. |
| `tbl_calendario.fecha_calendario` | `tbl_produccion.fecha` | Una fecha a cero o muchas filas de actividad | La PK y el tipo date hacen posible la consulta. No se conoce la cobertura histórica del calendario. |
| `tbl_despacho_3001.transporte` | `tbl_aud_pack.transporte` | Un transporte a cero o muchas filas de auditoría | Ambas estructuras distinguen transporte y embalaje. Los siete libros no contienen las auditorías que permitirían comprobar la asociación. |

## Diccionario del catálogo

Orden físico de columnas. «Admite NULL» describe la declaración del catálogo. En la vista se informa el tipo de salida.

### `tbl_aud_kits`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `fecha_requerimiento` | date | Sí | — |
| 2 | `fecha_auditoria` | date | Sí | — |
| 3 | `numero_ot` | character varying(50) | Sí | — |
| 4 | `sku` | character varying(100) | Sí | — |
| 5 | `kits_und` | integer | Sí | — |
| 6 | `lote` | character varying(50) | Sí | — |
| 7 | `codigos` | text | Sí | — |
| 8 | `cantidad` | integer | Sí | — |
| 9 | `usuario` | character varying(100) | Sí | — |
| 10 | `validacion` | character varying(50) | Sí | — |
| 11 | `sobrante` | integer | Sí | — |
| 12 | `faltante` | integer | Sí | — |
| 13 | `observaciones` | text | Sí | — |
| 14 | `auditor` | character varying(100) | Sí | — |
| 15 | `lista` | character varying(50) | Sí | — |
| 16 | `estatus` | character varying(50) | Sí | — |

### `tbl_aud_pack`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `fecha` | date | Sí | — |
| 2 | `tipo` | character varying(50) | Sí | — |
| 3 | `transporte` | character varying(100) | Sí | — |
| 4 | `caja_id` | character varying(50) | Sí | — |
| 5 | `destinatario` | character varying(100) | Sí | — |
| 6 | `codigos` | text | Sí | — |
| 7 | `cantidad` | integer | Sí | — |
| 8 | `usuario` | character varying(100) | Sí | — |
| 9 | `validacion` | character varying(50) | Sí | — |
| 10 | `sobrante` | integer | Sí | — |
| 11 | `faltante` | integer | Sí | — |
| 12 | `observaciones` | text | Sí | — |
| 13 | `auditor` | character varying(100) | Sí | — |
| 14 | `obs` | text | Sí | — |

### `tbl_aud_pick`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `fecha` | date | Sí | — |
| 2 | `codigo` | character varying(50) | Sí | — |
| 3 | `cantidad_pzas` | integer | Sí | — |
| 4 | `usuario` | character varying(100) | Sí | — |
| 5 | `almacen` | character varying(100) | Sí | — |
| 6 | `condicion` | character varying(50) | Sí | — |
| 7 | `nombre_auditor` | character varying(100) | Sí | — |
| 8 | `observaciones` | text | Sí | — |

### `tbl_aud_rec`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `fecha` | date | Sí | — |
| 2 | `numero_ot` | character varying(50) | Sí | — |
| 3 | `sku` | character varying(50) | Sí | — |
| 4 | `qty_pzas` | integer | Sí | — |
| 5 | `usuario` | character varying(50) | Sí | — |
| 6 | `validacion` | boolean | Sí | — |
| 7 | `sobrante` | integer | Sí | — |
| 8 | `faltante` | integer | Sí | — |
| 9 | `inventario` | integer | Sí | — |
| 10 | `observaciones` | text | Sí | — |
| 11 | `auditor` | character varying(100) | Sí | — |
| 12 | `conciliado` | boolean | Sí | — |
| 13 | `no_conciliado` | boolean | Sí | — |

### `tbl_barridos`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `fecha` | date | Sí | — |
| 2 | `sku` | character varying(20) | Sí | — |
| 3 | `ubicacion` | character varying(20) | Sí | — |
| 4 | `stock_sap` | integer | Sí | — |
| 5 | `stock_fisico` | integer | Sí | — |
| 6 | `diferencia` | integer | Sí | — |
| 7 | `estatus` | character varying(20) | Sí | — |
| 8 | `auditor` | character varying(50) | Sí | — |
| 9 | `observacion` | character varying(100) | Sí | — |

### `tbl_busquedas`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `fecha` | date | No | — |
| 2 | `material` | character varying(50) | No | — |
| 3 | `cantidad` | integer | No | — |
| 4 | `estado` | character varying(50) | No | — |
| 5 | `ubicacion_sap` | character varying(100) | No | — |
| 6 | `ubicacion_encontrada` | character varying(100) | Sí | — |
| 7 | `usuario` | character varying(50) | No | — |
| 8 | `area` | character varying(100) | No | — |
| 9 | `pedido_por` | character varying(100) | No | — |
| 10 | `auditor` | character varying(100) | No | — |
| 11 | `observaciones` | text | Sí | — |
| 12 | `encontrado_en_ubicacion` | boolean | No | — |

### `tbl_calendario`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `fecha_calendario` | date | No | — |
| 2 | `fecha_calendario_legible` | character varying(10) | Sí | — |
| 3 | `mes_calendario` | integer | Sí | — |
| 4 | `dia_calendario` | integer | Sí | — |
| 5 | `anio_calendario` | integer | Sí | — |
| 6 | `trimestre_calendario` | integer | Sí | — |
| 7 | `dia_nombre` | character varying(9) | Sí | — |
| 8 | `dia_de_la_semana` | integer | Sí | — |
| 9 | `dia_de_la_semana_en_mes` | integer | Sí | — |
| 10 | `dia_de_la_semana_en_anio` | integer | Sí | — |
| 11 | `dia_de_la_semana_en_trimestre` | integer | Sí | — |
| 12 | `dia_del_trimestre` | integer | Sí | — |
| 13 | `dia_del_anio` | integer | Sí | — |
| 14 | `semana_del_mes` | integer | Sí | — |
| 15 | `semana_del_trimestre` | integer | Sí | — |
| 16 | `semana_del_anio` | integer | Sí | — |
| 17 | `mes_nombre` | character varying(10) | Sí | — |
| 18 | `semana_inicio` | date | Sí | — |
| 19 | `semana_fin` | date | Sí | — |
| 20 | `mes_inicio` | date | Sí | — |
| 21 | `mes_fin` | date | Sí | — |
| 22 | `trimestre_inicio` | date | Sí | — |
| 23 | `trimestre_fin` | date | Sí | — |
| 24 | `anio_inicio` | date | Sí | — |
| 25 | `anio_fin` | date | Sí | — |
| 26 | `es_feriado` | integer | Sí | — |
| 27 | `es_epoca_festiva` | integer | Sí | — |
| 28 | `feriado_nombre` | character varying(100) | Sí | — |
| 29 | `epoca_festiva_nombre` | character varying(100) | Sí | — |
| 30 | `es_dia_entre_semana` | integer | Sí | — |
| 31 | `es_dia_habil` | integer | Sí | — |
| 32 | `dia_habil_anterior` | date | Sí | — |
| 33 | `dia_habil_siguiente` | date | Sí | — |
| 34 | `es_bisiesto` | integer | Sí | — |
| 35 | `dias_en_mes` | integer | Sí | — |
| 36 | `periodo` | character varying(7) | Sí | — |

### `tbl_charla_seguridad`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `fecha` | date | Sí | — |
| 2 | `estado` | character varying(5) | Sí | — |

### `tbl_cincos`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `fecha` | date | Sí | — |
| 2 | `estado` | character varying(5) | Sí | — |

### `tbl_cruz_seguridad`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `fecha` | date | Sí | — |
| 2 | `estado` | character varying(5) | Sí | — |

### `tbl_data_sku`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `codigo` | character varying(20) | Sí | — |
| 2 | `descripcion` | character varying(50) | Sí | — |
| 3 | `centro` | integer | Sí | — |
| 4 | `unidad_medida` | character varying(5) | Sí | — |
| 5 | `costo_almacen` | real | Sí | — |
| 6 | `costo_venta` | real | Sí | — |

### `tbl_despacho_3001`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `transporte` | character varying(100) | No | — |
| 2 | `fecha_de_creacion_dt` | date | Sí | — |
| 3 | `dest_mercancia` | character varying(100) | Sí | — |
| 4 | `fecha_asignado_dt` | date | Sí | — |
| 5 | `hora_asignado_dt` | character varying(100) | Sí | — |
| 6 | `fecha_cierre_embalaje` | date | Sí | — |
| 7 | `hora_cierre_embalaje` | character varying(100) | Sí | — |
| 8 | `usuario_embalaje` | character varying(100) | Sí | — |
| 9 | `avance` | real | Sí | — |
| 10 | `numero_de_cajas` | character varying(100) | Sí | — |
| 11 | `numero_de_piezas` | integer | Sí | — |
| 12 | `total_repuestos` | integer | Sí | — |
| 13 | `cantidad_entregas` | character varying(100) | Sí | — |
| 14 | `nombre_del_transportista` | character varying(100) | Sí | — |
| 15 | `agencia_transporte` | character varying(100) | Sí | — |
| 16 | `stat_global_transp` | character varying(100) | Sí | — |
| 17 | `estatus_de_orden_de_transporte` | character varying(100) | Sí | — |
| 18 | `peso_total` | character varying(100) | Sí | — |
| 19 | `volumen_total` | character varying(100) | Sí | — |
| 20 | `lineas_pendientes` | integer | Sí | — |
| 21 | `flgp` | character varying(2) | Sí | — |
| 22 | `volumen` | integer | Sí | — |
| 23 | `fecha_de_entrega` | date | Sí | — |

### `tbl_despacho_3005`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `fcreacion` | date | No | — |
| 2 | `dt` | character varying(50) | No | — |
| 3 | `cliente` | character varying(50) | Sí | — |
| 4 | `via` | character varying(20) | Sí | — |
| 5 | `lineas` | integer | Sí | — |
| 6 | `status_picking` | character varying(20) | Sí | — |
| 7 | `picking` | real | Sí | — |
| 8 | `estado` | character varying(20) | Sí | — |
| 9 | `status_packing` | character varying(20) | Sí | — |
| 10 | `packing` | real | Sí | — |
| 11 | `estado2` | character varying(50) | Sí | — |
| 12 | `ltime` | character varying(5) | Sí | — |
| 13 | `tiempo_operativo_real` | integer | Sí | — |
| 14 | `fecha_fin_de_packing` | date | Sí | — |
| 15 | `factura` | character varying(20) | Sí | — |
| 16 | `ffactura` | date | Sí | — |
| 17 | `referencia` | character varying(20) | Sí | — |
| 18 | `totalf` | real | Sí | — |
| 19 | `despacho_honda` | character varying(20) | Sí | — |
| 20 | `etd_callao` | character varying(20) | Sí | — |
| 21 | `etaplan` | character varying(20) | Sí | — |
| 22 | `etagenpo` | character varying(20) | Sí | — |
| 23 | `lead_total_time` | integer | Sí | — |
| 24 | `bloawb` | character varying(20) | Sí | — |
| 25 | `almacenaje` | integer | Sí | — |
| 26 | `dua` | character varying(50) | Sí | — |
| 27 | `lineas_pendientes_picking` | integer | Sí | — |
| 28 | `lineas_pendientes_packing` | integer | Sí | — |
| 29 | `flgp` | character(2) | Sí | — |
| 30 | `fecha_de_entrega` | date | Sí | — |

### `tbl_extornos`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `nro_de_trans` | character varying(50) | No | — |
| 2 | `segmento` | character varying(50) | Sí | — |
| 3 | `sku` | character varying(50) | No | — |
| 4 | `cantidad_retornada` | integer | No | — |
| 5 | `entrega` | character varying(50) | Sí | — |
| 6 | `centro` | character varying(50) | Sí | — |
| 7 | `pedido` | character varying(50) | Sí | — |
| 8 | `cliente` | character varying(100) | Sí | — |
| 9 | `fecha` | date | No | — |
| 10 | `responsable` | character varying(100) | Sí | — |
| 11 | `estatus_final` | character varying(50) | Sí | — |
| 12 | `categoria` | character varying(50) | Sí | — |
| 13 | `observacion` | text | Sí | — |
| 14 | `causa_potencial` | text | Sí | — |
| 15 | `accion_correctiva` | text | Sí | — |
| 16 | `usuario` | character varying(50) | Sí | — |
| 17 | `ultimo_inventario` | date | Sí | — |
| 18 | `tipo_inventario` | character varying(50) | Sí | — |
| 19 | `resultado` | character varying(50) | Sí | — |
| 20 | `ultimo_extorno` | date | Sí | — |
| 21 | `veces_extornado` | integer | No | — |

### `tbl_indicador_produccion`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `fecha` | date | Sí | — |
| 2 | `carga_del_dia` | integer | Sí | — |
| 3 | `trabajado_fecha` | integer | Sí | — |
| 4 | `saldo_dia` | integer | Sí | — |
| 5 | `saldo_final` | integer | Sí | — |
| 6 | `apertura` | integer | Sí | — |
| 7 | `indicador` | integer | Sí | — |

### `tbl_log`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `tabla_modificada` | character varying(30) | No | — |
| 2 | `timestamp_modificacion` | timestamp without time zone | Sí | `CURRENT_TIMESTAMP` |

### `tbl_lt22`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `numero_orden` | character varying(100) | Sí | — |
| 2 | `posicion_orden` | character varying(5) | Sí | — |
| 3 | `material` | character varying(100) | Sí | — |
| 4 | `almacen_origen` | character varying(5) | Sí | — |
| 5 | `ubicacion_origen` | character varying(100) | Sí | — |
| 6 | `cantidad_origen` | double precision | Sí | — |
| 7 | `unidad_de_medida` | character varying(5) | Sí | — |
| 8 | `usuario_creacion` | character varying(10) | Sí | — |
| 9 | `usuario_confirmacion` | character varying(10) | Sí | — |
| 10 | `fecha_confirmacion` | date | Sí | — |
| 11 | `hora_de_confirmacion` | time without time zone | Sí | — |
| 12 | `centro` | character varying(10) | Sí | — |
| 13 | `fecha_creacion` | date | Sí | — |
| 14 | `almacen_destino` | character varying(5) | Sí | — |
| 15 | `ubicacion_destino` | character varying(30) | Sí | — |
| 16 | `cantidad_destino` | double precision | Sí | — |
| 17 | `llave` | character varying(10) | Sí | — |
| 18 | `tipo_movimiento` | character varying(50) | Sí | — |

### `tbl_periodo_facturacion`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `fecha` | date | Sí | — |
| 2 | `periodo` | character varying(10) | Sí | — |

### `tbl_produccion`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `fecha` | date | Sí | — |
| 2 | `sap` | character varying(100) | Sí | — |
| 3 | `usuario` | character varying(100) | Sí | — |
| 4 | `recepcion` | integer | Sí | — |
| 5 | `picking` | integer | Sí | — |
| 6 | `packing` | integer | Sí | — |
| 7 | `mantenimiento` | integer | Sí | — |
| 8 | `total` | integer | Sí | — |
| 9 | `centro` | character varying(100) | Sí | — |
| 10 | `llave` | character varying(100) | No | — |

### `tbl_reclamos`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `secuencia` | character varying(50) | No | `nextval('tbl_reclamos_secuencia_seq'::regclass)` |
| 2 | `fecha_correo` | date | Sí | — |
| 3 | `cliente` | character varying(100) | Sí | — |
| 4 | `pedido` | character varying(50) | Sí | — |
| 5 | `item` | character varying(50) | Sí | — |
| 6 | `cantidad` | integer | Sí | — |
| 7 | `linea` | character varying(50) | Sí | — |
| 8 | `dt` | character varying(50) | Sí | — |
| 9 | `fecha` | date | Sí | — |
| 10 | `hora` | time without time zone | Sí | — |
| 11 | `packing` | character varying(50) | Sí | — |
| 12 | `condicion` | character varying(50) | Sí | — |
| 13 | `responsable` | character varying(100) | Sí | — |
| 14 | `categoria` | character varying(50) | Sí | — |
| 15 | `detalle` | text | Sí | — |
| 16 | `estatus_final` | character varying(50) | Sí | — |
| 17 | `fecha_cierre` | date | Sí | — |
| 18 | `excel` | character varying(20) | Sí | — |

### `tbl_usuarios`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `sap` | character varying(10) | No | — |
| 2 | `nombre` | character varying(30) | Sí | — |
| 3 | `apellido` | character varying(30) | Sí | — |
| 4 | `nombre_completo` | character varying(100) | Sí | — |
| 5 | `responsable` | character varying(30) | Sí | — |

### `vt_produccion_volumen`

| Posición | Columna | Tipo PostgreSQL | Admite NULL | Predeterminado |
| --- | --- | --- | --- | --- |
| 1 | `fecha_confirmacion` | date | Sí | — |
| 2 | `usuario_confirmacion` | character varying(10) | Sí | — |
| 3 | `tipo_movimiento` | character varying(50) | Sí | — |
| 4 | `conteo` | bigint | Sí | — |
| 5 | `piezas` | integer | Sí | — |
| 6 | `volumen` | bigint | Sí | — |
| 7 | `centro` | character varying(10) | Sí | — |
