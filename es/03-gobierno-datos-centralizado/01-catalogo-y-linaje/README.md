# 3.1 Catálogo de Datos, Glosario de Negocio y Linaje End-to-End

> ⬅ [Volver a Capa 3: Gobierno de Datos Centralizado](../README.md) | 🇬🇧 [Read in English](../../../en/03-centralized-data-governance/01-data-catalog-lineage/README.md)

**Estándares de referencia:** DAMA-DMBOK2 (Gestión de Metadatos) | TOGAF 10 | Seguridad Zero Trust  
**Mapeo en nube:** Google Cloud Dataplex Catalog · Microsoft Purview · OpenLineage

## 1. Metamodelo de Metadatos (Gobierno en Tres Pilares)

Un Catálogo de Datos solo genera valor cuando conecta la semántica del negocio con la ejecución técnica y la salud operativa. Este blueprint estructura los metadatos en tres pilares integrados:

| Pilar de Metadatos | Atributos Gobernados | Rol Responsable | Mapeo en Nube (GCP / Azure) |
| :--- | :--- | :--- | :--- |
| **Metadatos de Negocio** | Definiciones oficiales, sinónimos, Elementos Críticos de Datos (CDEs), dominio, clasificación Zero Trust, Data Owner | Data Owner `[A]` / Data Steward `[R]` | Dataplex Business Glossary / Purview Glossary |
| **Metadatos Técnicos** | Esquemas, tipos de datos, llaves naturales, transformaciones de enmascaramiento/hash (`SHA-256`), linaje tabla y columna | Data Custodian `[R]` | Dataplex Data Lineage / Purview Data Map |
| **Metadatos Operativos** | *Trust Score* (`95/85/50`), frescura (alerta `> 730 días`), tasa de aprobación en *Quality Gates*, SLA de remediación (`MTTR < 24h`) | Data Steward `[R]` / DGO | Dataplex Auto DQ / Cloud Monitoring |

## 2. Catálogo de Activos Gobernados (Conectado 1 a 1 con la PoC)

Todos los activos catalogados corresponden directamente a la [PoC Ejecutable de Calidad + MDM](../poc-calidad-mdm/README_POC.md):

| Nombre del Activo | Zona Medallion | Clasificación | Data Owner | Data Steward | Frecuencia / SLA |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `core_clientes.csv` | Bronze | Restringida / PII | Operaciones Core | Steward Clientes | Autoritativa (Trust 95) |
| `crm_clientes.csv` | Bronze | Restringida / PII | Comercial | Steward Clientes | Contacto Reciente (Trust 85) |
| `legado_clientes.csv` | Bronze | Restringida / PII | Operaciones Legado | Steward Clientes | Histórica (Trust 50) |
| `gold_clientes_golden_record.csv` | Gold (SSOT) | Confidencial (PII Enmascarado) | Dominio Clientes | Steward Clientes | SSOT Certificado · Enmascarado |
| `gold_clientes_xref.csv` | Gold (Trazabilidad) | Interna (Llave Hasheada) | DGO / Arquitectura | Steward MDM | *Unmerge* reversible / Auditoría |
| `cuarentena_rechazos.csv` | Control | Confidencial (PII Enmascarado) | Dominio Origen | Data Steward | `MTTR < 24h` |
| `zona_gris_stewardship.csv` | Control | Confidencial (PII Enmascarado) | Dominio Clientes | Data Steward | Revisión manual Merge/Split |

## 3. Glosario Corporativo de Negocio (CDEs Clave)

| Término de Negocio | Definición Oficial | Regla de Gobierno | Owner |
| :--- | :--- | :--- | :--- |
| **Golden Record (SSOT)** | Registro maestro único y certificado por cliente que consolida identidad autoritativa (*Trust Score*) y contacto más reciente. | Un único `mdm_golden_id` por entidad verificada. | Data Owner Clientes |
| **Cliente Activo** | Cliente con `estado_cliente = ACTIVO` y al menos un producto vigente, aprobado en las 6 dimensiones de calidad DAMA. | `FALLECIDO + producto ACTIVO` se bloquea a Cuarentena. | Owners Comercial y Finanzas |
| **Trust Score** | Peso autoritativo de confiabilidad por sistema origen para resolver conflictos de atributos en supervivencia. | Core (`95`) > CRM (`85`) > Legado (`50`). | DGO / Arquitectura |
| **Zona Gris (Stewardship)** | Pares candidatos que exigen decisión humana antes de consolidarse. | Se dispara ante cualquier conflicto de `num_doc` o similitud `80%–91%`. | Data Steward |
| **Llave Natural Enmascarada y Hash** | Representación Zero Trust de `tipo_doc-num_doc` combinando máscara parcial (`CC-****5120`) y hash `SHA-256` truncado. | Prohibido exponer PII en texto plano en Gold, XREF y Control. | Seguridad y DGO |

## 4. Linaje End-to-End (Nivel Tabla y Columna)

```mermaid
flowchart LR
    B1["core_clientes.csv (Bronze · Trust 95)"] --> QG["apply_quality_gates() · 6 Dimensiones DAMA"]
    B2["crm_clientes.csv (Bronze · Trust 85)"] --> QG
    B3["legado_clientes.csv (Bronze · Trust 50)"] --> QG
    QG -->|"Rechazados (5)"| Q["cuarentena_rechazos.csv (Enmascarado · MTTR < 24h)"]
    QG -->|"Aprobados (19)"| MDM["run_mdm_engine() · Match, Merge y Supervivencia"]
    MDM -->|"Conflicto ID / 80-91% (3)"| GZ["zona_gris_stewardship.csv (Revisión Humana)"]
    MDM -->|"SSOT Certificado (14)"| GR["gold_clientes_golden_record.csv (PII Enmascarado)"]
    MDM -->|"Auditoría / Unmerge (19)"| XR["gold_clientes_xref.csv (Máscara + SHA-256)"]
    QG --> SC["scorecard_calidad.md (KPIs Ejecutivos)"]
    MDM --> SC
```

### Matriz de Linaje Columna a Columna (Elementos Críticos de Datos)

| Columna Origen (Bronze) | Transformación en Pipeline (`run_mdm_pipeline.py`) | Columna Destino (Gold / Control) | Control de Calidad y Seguridad |
| :--- | :--- | :--- | :--- |
| `tipo_doc`, `num_doc` | Limpieza mayúsculas, validación de dominio (`VALID_DOC_TYPES`), patrón exacto (`DOC_PATTERNS`), `mask_doc()`, `hash_natural_key()` | `num_doc_enmascarado` (Golden), `llave_natural_enmascarada` y `llave_natural_hash` (XREF) | Completitud, Validez, Exactitud, Unicidad · PII Zero Trust |
| `nombre_completo` | `normalize_text()` (ASCII, mayúsculas) + similitud `SequenceMatcher`; ganador por mayor `Trust Score` | `nombre_legal` (Golden) | Completitud · Supervivencia por Trust Score |
| `email`, `telefono`, `direccion` | Regex RFC (`EMAIL_REGEX`), rango numérico de teléfono (7–15 dígitos), supervivencia por fecha reciente, `mask_email()`, `mask_phone()`, `mask_address()` | `email_enmascarado`, `telefono_enmascarado`, `direccion_enmascarada` (Golden) | Validez, Exactitud · PII Zero Trust |
| `fecha_nacimiento`, `fecha_actualizacion` | Rango de fecha (`1900..hoy`), bloqueo de fechas futuras, `upd_date >= dob`, control de frescura (`> 730 días`) | `fecha_nacimiento`, `ultima_actualizacion` (Golden) y `scorecard_calidad.md` | Validez, Exactitud, Oportunidad |
| `estado_cliente`, `tiene_producto_activo` | Compuerta lógica cruzada (`FALLECIDO + SI -> Cuarentena`) | `estado_cliente` (Golden) / `cuarentena_rechazos.csv` | Consistencia · Compuerta Bloqueante |

## 5. Protocolo de Análisis de Impacto ante Cambios (*Change Impact Analysis*)

El linaje convierte los cambios de esquema en decisiones arquitectónicas controladas en lugar de incidentes en producción.

**Escenario real sobre esta PoC:** *¿Qué se impacta si el sistema Core introduce un nuevo tipo de documento (`PPT`) o cambia la longitud de dígitos de `num_doc`?*
1. **Impacto aguas arriba (*Quality Gates*):** `VALID_DOC_TYPES` y `DOC_PATTERNS` en `apply_quality_gates()` desviarán de inmediato los registros entrantes a `cuarentena_rechazos.csv` bajo `Validez` / `Exactitud`, evitando contaminación silenciosa en Gold.
2. **Impacto intermedio (MDM y XREF):** `llave_natural` cambia de formato, alterando `llave_natural_hash` (`SHA-256`) en `gold_clientes_xref.csv`; el cruce determinístico contra históricos exige una regla documentada antes de pasar a producción.
3. **Impacto aguas abajo (Consumo):** Los tableros ejecutivos, reportes regulatorios y modelos de IA que consumen `gold_clientes_golden_record.csv` quedan protegidos porque `num_doc_enmascarado` conserva su contrato de salida.
4. **Flujo de gobierno:** El *Data Custodian* radica solicitud de cambio → el *Data Owner* de Clientes aprueba el nuevo valor de dominio → el *Data Steward* actualiza glosario y reglas → prueba de regresión automatizada confirma cero picos inesperados en Cuarentena antes del despliegue.

⬅ [Volver a Capa 3: Gobierno de Datos Centralizado](../README.md)
