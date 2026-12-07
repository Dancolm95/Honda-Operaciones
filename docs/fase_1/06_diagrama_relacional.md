# 06 · Diagrama relacional

## PostgreSQL · dependencia física

Las 21 tablas de `public` tienen cero claves foráneas declaradas. El diagrama muestra la dependencia tabla–vista y la secuencia usada como valor predeterminado. Las seis PK y el resto de tablas figuran en el [inventario del catálogo](01_inventario_base_datos.md). El diagrama describe estructura, aunque todos los conteos de tabla y vista sean cero.

```mermaid
flowchart LR
    LT["tbl_lt22"] -->|"filtra y agrupa"| VP["vt_produccion_volumen"]
    SEQ["tbl_reclamos_secuencia_seq"] -->|"valor predeterminado de secuencia"| RC["tbl_reclamos"]
```

## Excel · coincidencias observadas en el corte

Las flechas indican el sentido de lectura de la prueba. Cada etiqueta especifica la clave y su cobertura. Los cruces por nombre se hicieron con el ajuste tipográfico documentado. La unidad de observación cambia entre libros.

```mermaid
flowchart TD
    C1["3001 · 19 usuarios"] ---|"9 usuarios y nombres exactos"| C5["3005 · 16 usuarios"]
    C1 -->|"usuario M y centro · 107 posiciones"| MOV["MOVIMIENTOS · 392 posiciones"]
    C5 -->|"usuario M y centro · 285 posiciones"| MOV
    PEN["PENDIENTES · 340 órdenes"] -->|"OT, centro y fecha · 8 órdenes y 47 posiciones"| MOV
    EXP["RESUMEN EXPORTACION · 76 documentos de compras"] -->|"documento en ubicación G · 4 documentos y 148 posiciones"| MOV
    C1 -->|"4 nombres ajustados y 9 transportes"| PACK["PACKING NUEVO · 22 transportes"]
    HUB["HUB · 7 DT · sin DT común con PACKING NUEVO"]
```

Para las claves comunes, cada usuario del resumen por centro puede aparecer en muchas posiciones; cada orden de PENDIENTES puede compartir varias posiciones; cada documento de compras compartido aparece en varios movimientos. Un código de usuario también puede repetirse en varios documentos de exportación, por lo que cruzarlos con movimientos por usuario genera pares muchos a muchos. Las multiplicidades exactas, los denominadores y los cruces sin evidencia están en [Relaciones entre reportes](03_relaciones_entre_reportes.md).

## Excel y PostgreSQL · correspondencias estructurales por validar

Las líneas discontinuas representan hipótesis de procedencia. No hay filas de destino con las que verificar que esos libros alimentaron las tablas. PENDIENTES solo comparte atributos de cabecera con LT22. RESUMEN EXPORTACION carece de una tabla candidata al nivel de documento de compras.

```mermaid
flowchart LR
    C["3001 y 3005"] -.->|"actividad por usuario"| PR["tbl_produccion"]
    C -.->|"código y nombre"| US["tbl_usuarios"]
    M["MOVIMIENTOS"] -.->|"orden y posición"| LT["tbl_lt22"]
    P["PENDIENTES"] -.->|"OT, fecha y centro"| LT
    H["HUB"] -.->|"DT y etapas de despacho"| D5["tbl_despacho_3005"]
    N["PACKING NUEVO"] -.->|"transporte y embalaje"| D1["tbl_despacho_3001"]
```

El detalle por columna y los campos de destino sin origen identificable están en la [matriz de correspondencia](04_matriz_correspondencia_bd_excel.md).

El [informe de la reunión](fuentes/diagnostico_reunion_operaciones.docx) describe una maestra de usuarios con asignación mensual y reportes adicionales de exportación. Estos elementos no aparecen como archivos propios en el conjunto recibido y carecen de relaciones por valores verificables en este corte. Por eso no se les asigna una arista en los diagramas de datos observados.

## Dependencia adicional identificada en el ETL anterior

El script `indicador_produccion.py` consulta `tbl_despacho_3001` y agrupa sus repuestos por fechas de creación y cierre para poblar `tbl_indicador_produccion`. Los jobs de ambos despachos consultan `tbl_calendario` al calcular fechas de entrega. Son dependencias del [código recibido](08_revision_codigo_anterior.md), sin clave foránea declarada.

```mermaid
flowchart LR
    CAL["tbl_calendario"] -.->|"días hábiles para fecha de entrega"| D1["tbl_despacho_3001"]
    CAL -.->|"días hábiles para fecha de entrega"| D5["tbl_despacho_3005"]
    D1 -->|"agregación por fecha"| IND["tbl_indicador_produccion"]
```
