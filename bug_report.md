# Reporte de Hallazgos: Análisis del Proceso ETL

## Metodología de Análisis de Datos

### Cómo Iniciar el Análisis de ETL/Data Testing

1. **Entender los Requisitos y Reglas de Negocio**
   - Revisar documentación (README, especificaciones)
   - Identificar reglas: clientes autorizados, cálculos de impuestos, formatos de datos
   - Definir expectativas: qué datos deben cargarse, cómo transformarse

2. **Análisis de la Fuente (Source)**
   - Examinar estructura y contenido del CSV
   - Contar filas totales y verificar unicidad de claves
   - Identificar tipos de datos, rangos, valores nulos

3. **Revisión del Código ETL**
   - Analizar lógica de transformación
   - Verificar mappings de campos
   - Identificar posibles puntos de falla

4. **Validación del Destino (Target)**
   - Comparar conteos: fuente vs destino
   - Verificar integridad referencial
   - Validar cálculos y transformaciones

5. **Pruebas de Calidad de Datos**
   - Completitud: datos faltantes
   - Precisión: cálculos correctos
   - Consistencia: formatos uniformes
   - Integridad: relaciones válidas
   - Unicidad: sin duplicados

### Checklist de Pruebas ETL

- [ ] Conteo de registros (source vs target)
- [ ] Unicidad de claves primarias
- [ ] Integridad referencial (foreign keys)
- [ ] Validación de cálculos (totales, impuestos)
- [ ] Manejo de nulos y valores por defecto
- [ ] Formatos de fecha y tipos de datos
- [ ] Reglas de negocio específicas
- [ ] Duplicados y anomalías

## Resumen Ejecutivo
Se realizó una auditoría completa del proceso ETL para el Data Warehouse de retail. Se identificaron múltiples fallos críticos que afectan la integridad de los datos y la precisión de los reportes financieros. El proceso actual no es apto para producción sin correcciones.

## Hallazgos Detallados

### Bug ID: ETL-001
**Descripción:** El proceso ETL no filtra las ventas por clientes autorizados. La tabla `fact_ventas` contiene transacciones de clientes no registrados en `dim_clientes` (ej. cliente_id 31 y 32).

**Evidencia:**
- `dim_clientes` tiene 30 clientes autorizados (IDs 1-30).
- En `fact_ventas`, hay registros con `cliente_id` > 30, como el ID 31 en la transacción 8.
- Query SQL: `SELECT DISTINCT cliente_id FROM fact_ventas WHERE cliente_id NOT IN (SELECT id_cliente FROM dim_clientes);` retorna IDs no autorizados.

**Impacto Negocio:** Reportes de ventas incluyen datos de clientes no válidos, inflando métricas de ventas y afectando la precisión financiera.

### Bug ID: ETL-002
**Descripción:** El cálculo de `monto_total` no incluye el impuesto del 8% como indica el comentario en el código.

**Evidencia:**
- Código: `df['monto_total'] = df['cantidad'] * df['precio_unitario']`
- Comentario: "Total mas impuestos (8% de impuesto)"
- En datos: monto_total = cantidad * precio_unitario (sin impuesto).
- Query SQL: `SELECT id_transaccion, cantidad, precio_unitario, monto_total, (cantidad * precio_unitario) AS calculo_sin_impuesto FROM fact_ventas LIMIT 5;` muestra que monto_total coincide con el cálculo sin impuesto.

**Impacto Negocio:** Los totales de ventas están subestimados en un 8%, afectando reportes financieros y cálculos de ingresos.

### Bug ID: ETL-003
**Descripción:** El proceso ETL appendea datos sin verificar duplicados previos, causando multiplicación de registros al ejecutarse múltiples veces.

**Evidencia:**
- CSV fuente: 1000 filas, 993 únicas por `id_transaccion`.
- `fact_ventas`: 4965 filas (993 * 5), indicando 5 ejecuciones.
- Código usa `if_exists='append'`.
- Query SQL: `SELECT id_transaccion, COUNT(*) AS veces_duplicado FROM fact_ventas GROUP BY id_transaccion HAVING COUNT(*) > 1;` muestra transacciones duplicadas.

**Impacto Negocio:** Datos duplicados distorsionan análisis, inflan métricas y consumen espacio innecesario en el DW.

### Bug ID: ETL-004
**Descripción:** Los valores nulos en `sku` se reemplazan con 'ERROR', pero no se valida ni filtra.

**Evidencia:**
- Registros con `sku = 'ERROR'` en `fact_ventas`.
- No hay lógica para rechazar o corregir SKUs inválidos.
- Query SQL: `SELECT * FROM fact_ventas WHERE sku = 'ERROR';` muestra registros con SKUs inválidos.

**Impacto Negocio:** Productos sin SKU válido afectan categorización y análisis de productos vendidos.

## Recomendaciones de Corrección
1. **Filtrado de Clientes:** Agregar join con `dim_clientes` para cargar solo ventas de clientes autorizados.
2. **Cálculo de Impuestos:** Corregir fórmula: `monto_total = (cantidad * precio_unitario) * 1.08`
3. **Prevención de Duplicados:** Cambiar a `if_exists='replace'` o implementar truncado de tabla antes de cargar.
4. **Validación de Datos:** Implementar reglas de calidad para SKUs nulos y otros campos críticos.
5. **Logging y Monitoreo:** Agregar logs detallados y alertas para detectar anomalías en el proceso.

## Métricas de Calidad
- **Cobertura de Datos:** 100% de registros fuente procesados (con duplicados).
- **Integridad Referencial:** 0% - No se valida contra dimensiones.
- **Exactitud:** Baja - Errores en cálculos y filtros.
- **Consistencia:** Baja - Datos duplicados y sin validación.

## Conclusión
El proceso ETL requiere una refactorización completa antes de su implementación en producción. Se recomienda implementar las correcciones priorizando los bugs de mayor impacto (ETL-001 y ETL-002) para asegurar la confiabilidad de los datos del Data Warehouse.