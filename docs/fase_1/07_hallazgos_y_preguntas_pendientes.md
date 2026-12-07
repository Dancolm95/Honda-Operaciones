# 07 · Hallazgos y preguntas pendientes

## Fuente adicional de contexto

Se incorporó al proyecto una [copia del informe de la reunión con operaciones](fuentes/diagnostico_reunion_operaciones.docx). Se usa como registro de lo conversado, con una procedencia distinta de los conteos de PostgreSQL y de los valores Excel. El texto incluye propuestas para una aplicación futura. Esas propuestas se registran como necesidades expresadas, sin tratarlas como reglas ya implementadas en la base actual.

| Afirmación del informe | Qué aclara | Qué falta verificar |
| --- | --- | --- |
| 3001 corresponde a operación local y 3005 a exportación; ambos resúmenes proceden de ZLP70. | Da contexto a los dos grupos de productividad por usuario. | Parámetros y fecha de cada extracción; confirmación de la transacción o variante SAP desde los archivos originales. |
| LT22 mide movimientos de recepción y usa fecha de creación del día y origen 902 para la medición indicada. | Ayuda a interpretar MOVIMIENTOS.F y W y el cruce con los resúmenes. | Definición exacta de «creación», estados incluidos y conciliación de conteos por período. |
| LRF1 muestra pendientes acumulados; ZLP99 controla packing local. | Ayuda a interpretar PENDIENTES y PACKING NUEVO. | Identificación de transacción en cada extracto y criterios de filtro vigentes. |
| La maestra relaciona trabajadores con códigos SAP por mes, con códigos reutilizados y trabajadores con varios códigos. | Un código SAP no equivale necesariamente a una persona estable a lo largo del tiempo. | Archivo de maestra, fechas de vigencia y casos concretos para comprobar asignaciones. |
| El informe indica que Total de 3005 debe recalcularse por un error conocido. | Es consistente con el cero observado en sus 16 filas. | Fórmula exacta, criterio de exclusión y total de control aprobado. |
| Se guardaban o necesitaban cortes horarios y una línea base al cierre del día anterior para exportación. | Explica por qué un único archivo actual no permite reconstruir avances horarios o del día. | Disponibilidad de cortes anteriores y correspondencia entre ZLP75, ZLP55 y los archivos recibidos. |
| El informe recoge plazos operativos y el cambio de la regla de despacho a N+1. | Define preguntas relevantes para interpretar pendientes y vencimientos. | Fecha de vigencia, definición del reloj operativo y aprobación de la regla actual. |

El informe habla de una maestra y seis reportes SAP. El directorio recibido contiene siete Excel y ninguna maestra. Tampoco identifica de forma inequívoca HUB y RESUMEN EXPORTACION con ZLP75 o ZLP55. Esta diferencia de inventario queda abierta.

## Evidencia incorporada del código anterior

El paquete [Proyecto_ETL.rar](proyecto_anterior/Proyecto_ETL.rar) contiene scripts ETL y CSV históricos. La [revisión del código](08_revision_codigo_anterior.md) confirma que el ETL construía `tbl_produccion.llave` con fecha + SAP + centro, recalculaba `total` sumando las cuatro actividades, derivaba `tbl_lt22.llave` de los tipos de almacén y clasificaba `tipo_movimiento` por esos pares. También confirma que los despachos calculaban pendientes, fecha de entrega y `FLGP`, y que `tbl_indicador_produccion` dependía de `tbl_despacho_3001`. Estas son reglas codificadas de la solución previa. Su ejecución histórica y su vigencia operativa actual no están demostradas por la instancia local vacía.

El código trata `301 → 914` como `PICKING KITS`, aunque la conciliación numérica inicial lo había agrupado con picking. La comparación entre 189 posiciones y 186 de picking en 3005 debe revisarse con esa distinción y con los estados especiales. El ETL de usuarios solo guarda una fila por código SAP y carece de fechas de asignación. Esto no permite reconstruir desde `tbl_usuarios` qué persona usó un código en meses anteriores.

La comprobación sintáctica estática encontró errores de indentación en las dos funciones de fecha de entrega que importan los jobs de despacho. Esta copia del RAR no puede ejecutar esos jobs tal como fue recibida. Los CSV procesados del paquete deben interpretarse como archivos históricos presentes, sin atribuir su generación a esta versión exacta de los scripts.

## Qué quedó comprobado

| Hallazgo | Efecto en la interpretación | Evidencia |
| --- | --- | --- |
| El PostgreSQL local tiene 21 tablas vacías, seis PK y cero FK. La vista de producción también devuelve cero filas. | Puede reconstruirse el modelo declarado. La procedencia y cardinalidad histórica entre tablas quedan abiertas. | [Catálogo y diccionario](01_inventario_base_datos.md) |
| Los siete libros contienen 872 filas en siete hojas y corresponden a distintos niveles de detalle. | Sumar filas de archivos diferentes mezcla usuarios, documentos, órdenes y posiciones. | [Inventario y claves](02_inventario_reportes_sap.md) |
| Al cruzar OT, centro y fecha se identifican ocho órdenes de PENDIENTES y 47 posiciones de MOVIMIENTOS. | Un cruce solo por OT incluye 41 posiciones adicionales. | [Pruebas de cobertura](03_relaciones_entre_reportes.md) |
| Los usuarios M y el centro de MOVIMIENTOS enlazan con los resúmenes en 392/392 posiciones. Los nueve usuarios compartidos entre los resúmenes conservan el nombre. | El centro permite distinguir actividad de una misma persona en ambos resúmenes. | [Cruces por usuario](03_relaciones_entre_reportes.md) |
| Cuatro documentos de compras aparecen en la ubicación de procedencia de 148 posiciones del tipo de almacén 902. | Hay una referencia común aun cuando las etiquetas de las columnas son distintas. | [Cruce documento–ubicación](03_relaciones_entre_reportes.md) |
| 3005 informa Total = 0 para sus 16 usuarios aunque las actividades suman 282. | El resultado de una consolidación depende del campo que se use. | [Conciliación por fila](05_calidad_de_datos.md) |
| Dos libros codifican estados mediante dibujos. | Ignorarlos ocultaría anulaciones, diferencias y estados de embalaje. | [Inventario de íconos](05_calidad_de_datos.md) |

## Hipótesis con evidencia parcial

1. **Los resúmenes 3001 y 3005 describen actividad por centro según la reunión.** El cruce de usuarios de la columna M por centro y la coincidencia de recepción con los recuentos del par 902 → 301 apoyan esa lectura para este corte. El ETL clasifica ese par como `ABASTECIMIENTO`, por lo que la equivalencia con la actividad llamada «Recepción» queda por validar. Falta conocer la fecha del resumen y sus filtros.
2. **MOVIMIENTOS, HUB y PACKING NUEVO tienen estructura homóloga a los CSV `lt22`, `exportacion` y `local` del ETL.** Los scripts declaran como destinos `tbl_lt22`, `tbl_despacho_3005` y `tbl_despacho_3001`. No existe un manifiesto que pruebe que estos Excel exactos se transformaron con esos scripts ni registros locales para verificarlo. [Matriz por columna](04_matriz_correspondencia_bd_excel.md)
3. **La ubicación de procedencia podría referenciar el documento de compras en ciertas recepciones.** Coinciden valores en cuatro documentos. En ninguno de los cuatro el número de movimientos del corte reproduce las líneas ingresadas. El vínculo documental y su ventana temporal siguen abiertos.
4. **Los dos libros de despacho podrían corresponder a circuitos diferentes.** Reportan DT y transportes sin intersección aun al comparar sin ceros iniciales. Los datos no bastan para determinar si la diferencia obedece al circuito, al centro, a los filtros o al período.

## Validación con el responsable de la operación

| Prioridad | Pregunta concreta | Evidencia que resolvería la pregunta |
| --- | --- | --- |
| Alta | ¿Esta instancia es una copia de estructura? ¿Existe un corte autorizado con datos de la solución anterior? | Confirmación del alcance del volcado y, si existe, una muestra anonimizada del mismo período. Permitiría contrastar el mapeo y la cardinalidad real. |
| Alta | ¿Qué transacción, variante, centro, zona horaria, fecha y hora de corte se usaron para cada exportación? ¿Qué período cubren 3001/3005? | Parámetros de extracción. MOVIMIENTOS tiene una fecha de confirmación y los dos resúmenes carecen de fecha propia. |
| Alta | El código suma las cuatro actividades y filtra `SPT`. ¿Coincide ese cálculo con el total operativo aprobado para 3005 y qué usuarios de Kits se excluyen? | Total de control del mismo corte y listado vigente de exclusiones. |
| Alta | ¿Dónde está la maestra de usuarios y cómo se registran sus asignaciones por mes? | Archivo o tabla histórica que vincule persona, código SAP, centro y período de vigencia. |
| Alta | ¿Qué seis reportes y qué maestra menciona el informe? ¿Cuáles de los siete Excel actuales corresponden a ZLP75 y ZLP55? | Lista de entradas y variantes SAP con ejemplos de encabezados y parámetros. |
| Alta | ¿Cuál es el alcance del número de OT? ¿Centro, almacén u otro atributo forman parte de su identidad? ¿Cómo se relacionan pendientes y confirmaciones en el tiempo? | Definición SAP de orden/posición y seguimiento de una OT con varias posiciones y centros. |
| Alta | ¿Qué roles distinguen los tres Usuario y los dos pares de fecha/hora de confirmación en MOVIMIENTOS? | Nombres técnicos de los campos y una posición trazada desde creación hasta confirmación. |
| Alta | El ETL llama `ABASTECIMIENTO` a 902 → 301 y `PICKING KITS` a 301 → 914. ¿Cómo se traducen esos tipos a las cuatro actividades del reporte ZLP70 y qué estados se excluyen? | Regla aprobada y conciliación de 189 posiciones frente a 186 de picking en 3005. |
| Media | ¿Cuándo contiene la ubicación 902 un documento de compras? ¿Cómo se relacionan facturas, documentos, líneas y cantidades recibidas? | Ejemplo anonimizado para uno de los cuatro documentos compartidos y el alcance de RESUMEN EXPORTACION. |
| Media | ¿Qué distinguen los circuitos de HUB y PACKING NUEVO? ¿Debe conservarse la representación de diez dígitos del DT? | Definiciones de DT y transporte, origen por centro y un caso trazable por circuito. |
| Media | ¿Qué significan los códigos de embalaje, las dos columnas Estado de HUB, el Lead Total Time de seis dígitos y una fecha fin con avance parcial? | Leyenda SAP, unidad de tiempo y definición operativa de los hitos. |
| Media | Se identificaron las fórmulas codificadas de llaves, fechas de entrega y pendientes. ¿Cuáles siguen vigentes, especialmente tras el cambio comunicado a N+1? | Confirmación de operaciones con fechas de vigencia y casos de control. |
| Media | ¿Qué fuente alimentaba auditorías, búsquedas, seguridad, extornos, reclamos, calendario, costos y períodos? | Inventario de entradas manuales y demás reportes de la solución anterior. |
| Media | ¿Qué cortes horarios y cierres diarios anteriores se conservan? | Archivos con fecha y hora de extracción y línea base del día anterior para contrastar diferencias. |
| Media | ¿Desde cuándo rige N+1 para despacho y cómo se cuentan fines de semana, feriados y horas de corte? | Regla vigente aprobada y ejemplos de pedidos con vencimiento. |
| Media | ¿El volumen de la vista debe interpretarse como conteo × piezas? | Definición del indicador y caso de control. La fórmula está confirmada en la vista y su interpretación operativa sigue abierta. |

El [diagrama relacional](06_diagrama_relacional.md) distingue las dependencias declaradas, las coincidencias de valor entre reportes y las correspondencias pendientes de validación.

El RAR contiene archivos de configuración y credenciales. Para continuar la revisión técnica se necesitan los módulos de interfaz o servidor, si existen, y el diccionario o manifiesto que vincule cada Excel con los CSV de entrada. La revisión de la fase 1 se hizo sin ejecutar el código ni alterar la base local.
