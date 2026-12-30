# 3.1 Data Catalog, Business Glossary & End-to-End Lineage

> ⬅ [Back to Layer 3: Centralized Data Governance](../README.md) | 🇪🇸 [Ver en Español](../../../es/03-gobierno-datos-centralizado/01-catalogo-y-linaje/README.md)

**Reference standards:** DAMA-DMBOK2 (Metadata Management) | TOGAF 10 | Zero Trust Security  
**Platform mapping:** Google Cloud Dataplex Catalog · Microsoft Purview · OpenLineage

## 1. Metadata Metamodel (Three-Pillar Governance)

A Data Catalog succeeds only when it connects business meaning with technical execution and operational health. This blueprint structures metadata across three integrated pillars:

| Metadata Pillar | Governed Attributes | Primary Role | Cloud Mapping (GCP / Azure) |
| :--- | :--- | :--- | :--- |
| **Business Metadata** | Official definitions, synonyms, Critical Data Elements (CDEs), domain, Zero Trust classification, Data Owner | Data Owner `[A]` / Data Steward `[R]` | Dataplex Business Glossary / Purview Glossary |
| **Technical Metadata** | Schemas, data types, natural keys, masking/hashing transformations (`SHA-256`), table and column-level lineage | Data Custodian `[R]` | Dataplex Data Lineage / Purview Data Map |
| **Operational Metadata** | Trust Score (`95/85/50`), freshness (`> 730 days` alert), quality gate pass rate, incident remediation SLA (`MTTR < 24h`) | Data Steward `[R]` / DGO | Dataplex Auto DQ / Cloud Monitoring |

## 2. Governed Asset Catalog (Connected 1-to-1 with the PoC)

All cataloged assets below correspond directly to the executable [Quality + MDM PoC](../poc-mdm-quality/README_POC.md):

| Asset Name | Medallion Zone | Classification | Data Owner | Data Steward | Update / SLA |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `core_clientes.csv` | Bronze | Restricted / PII | Core Operations | Customer Steward | Authoritative (Trust 95) |
| `crm_clientes.csv` | Bronze | Restricted / PII | Commercial | Customer Steward | Recent Contact (Trust 85) |
| `legado_clientes.csv` | Bronze | Restricted / PII | Legacy Ops | Customer Steward | Historical (Trust 50) |
| `gold_clientes_golden_record.csv` | Gold (SSOT) | Confidential (Masked PII) | Customer Domain | Customer Steward | Certified SSOT · Masked |
| `gold_clientes_xref.csv` | Gold (Traceability) | Internal (Hashed Key) | DGO / Architecture | MDM Steward | Reversible Unmerge / Audit |
| `cuarentena_rechazos.csv` | Control | Confidential (Masked PII) | Source Domain | Data Steward | `MTTR < 24h` |
| `zona_gris_stewardship.csv` | Control | Confidential (Masked PII) | Customer Domain | Data Steward | Manual Merge/Split Review |

## 3. Corporate Business Glossary (Key CDEs)

| Business Term | Official Definition | Governing Rule | Owner |
| :--- | :--- | :--- | :--- |
| **Golden Record (SSOT)** | Single certified master record per customer consolidating authoritative identity (`Trust Score`) and most recent contact attributes. | One unique `mdm_golden_id` per verified entity. | Customer Data Owner |
| **Active Customer** | Customer with `estado_cliente = ACTIVO` and at least one valid product, passing all 6 DAMA quality dimensions. | `FALLECIDO + producto ACTIVO` is blocked to Quarantine. | Commercial & Finance Owners |
| **Trust Score** | Authoritative reliability weight assigned per source system to resolve attribute conflicts during survivorship. | Core (`95`) > CRM (`85`) > Legacy (`50`). | DGO / Architecture |
| **Gray Zone (Stewardship)** | Candidate record pairs requiring human approval before consolidation. | Triggered on any conflicting `num_doc` or similarity `80%–91%`. | Data Steward |
| **Masked Natural Key & Hash** | Zero Trust representation of `tipo_doc-num_doc` combining partial masking (`CC-****5120`) and truncated `SHA-256` hash. | Plaintext PII is prohibited in Gold, XREF, and Control outputs. | Security & DGO |

## 4. End-to-End Lineage (Dataset & Column Level)

```mermaid
flowchart LR
    B1["core_clientes.csv (Bronze · Trust 95)"] --> QG["apply_quality_gates() · 6 DAMA Dimensions"]
    B2["crm_clientes.csv (Bronze · Trust 85)"] --> QG
    B3["legado_clientes.csv (Bronze · Trust 50)"] --> QG
    QG -->|"Failed (5)"| Q["cuarentena_rechazos.csv (Masked · MTTR < 24h)"]
    QG -->|"Passed (19)"| MDM["run_mdm_engine() · Match, Merge & Survivorship"]
    MDM -->|"Doc Conflict / 80-91% (3)"| GZ["zona_gris_stewardship.csv (Human Review)"]
    MDM -->|"Certified SSOT (14)"| GR["gold_clientes_golden_record.csv (Masked PII)"]
    MDM -->|"Audit & Unmerge (19)"| XR["gold_clientes_xref.csv (Masked Key + SHA-256)"]
    QG --> SC["scorecard_calidad.md (Executive KPIs)"]
    MDM --> SC
```

### Column-Level Lineage Matrix (Critical Data Elements)

| Source Column (Bronze) | Pipeline Transformation (`run_mdm_pipeline.py`) | Target Column (Gold / Control) | Security & Quality Control |
| :--- | :--- | :--- | :--- |
| `tipo_doc`, `num_doc` | Uppercase trim, domain check (`VALID_DOC_TYPES`), regex accuracy (`DOC_PATTERNS`), `mask_doc()`, `hash_natural_key()` | `num_doc_enmascarado` (Golden), `llave_natural_enmascarada` & `llave_natural_hash` (XREF) | Completeness, Validity, Accuracy, Uniqueness · Zero Trust PII |
| `nombre_completo` | `normalize_text()` (ASCII fold, uppercase) + `SequenceMatcher` similarity; identity winner by highest `Trust Score` | `nombre_legal` (Golden) | Completeness · Survivorship by Trust Score |
| `email`, `telefono`, `direccion` | RFC regex (`EMAIL_REGEX`), numeric phone range (7–15 digits), survivorship by recency, `mask_email()`, `mask_phone()`, `mask_address()` | `email_enmascarado`, `telefono_enmascarado`, `direccion_enmascarada` (Golden) | Validity, Accuracy · Zero Trust PII |
| `fecha_nacimiento`, `fecha_actualizacion` | Date range (`1900..today`), future-date block, `upd_date >= dob`, freshness check (`> 730 days`) | `fecha_nacimiento`, `ultima_actualizacion` (Golden) & `scorecard_calidad.md` | Validity, Accuracy, Timeliness |
| `estado_cliente`, `tiene_producto_activo` | Cross-field consistency gate (`FALLECIDO + SI -> Quarantine`) | `estado_cliente` (Golden) / `cuarentena_rechazos.csv` | Consistency · Blocking Gate |

## 5. Change Impact Analysis Protocol

Lineage turns schema changes from production outages into controlled architectural decisions.

**Real scenario on this PoC:** *What breaks if the Core system introduces a new document type (`PPT`) or changes the digit length of `num_doc`?*
1. **Upstream impact (Quality Gates):** `VALID_DOC_TYPES` and `DOC_PATTERNS` in `apply_quality_gates()` will immediately route incoming records to `cuarentena_rechazos.csv` under `Validez` / `Exactitud`, preventing silent corruption in Gold.
2. **Midstream impact (MDM & XREF):** `llave_natural` changes format, altering `llave_natural_hash` (`SHA-256`) in `gold_clientes_xref.csv`; deterministic matching against historical records requires a documented mapping rule before deployment.
3. **Downstream impact (Consumption):** Executive scorecards, BI dashboards, and AI feature pipelines consuming `gold_clientes_golden_record.csv` remain protected because `num_doc_enmascarado` preserves its output contract.
4. **Governance workflow:** Data Custodian opens a change request → Customer Data Owner approves the new domain value → Steward updates glossary & rules → automated regression test validates zero unintended Quarantine spikes before production release.

⬅ [Back to Layer 3: Centralized Data Governance](../README.md)