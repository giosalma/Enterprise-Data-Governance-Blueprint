# Scorecard Automático de Calidad de Datos y MDM

**Fecha de ejecución:** 2026-12-29 17:19:39  
**Pipeline:** `run_mdm_pipeline.py` (Arquitectura Medallion: Bronze -> Quality Gates [6 Dimensiones DAMA] -> Silver MDM -> Gold Zero Trust)

## 1. Resumen Ejecutivo de Ejecución

| Métrica Clave | Valor Obtenido | Observación |
| :--- | :---: | :--- |
| **Registros ingresados (Bronze)** | **24** | Core (10), CRM (8), Legado (6) |
| **Registros aprobados (Quality Gates)** | **19** | Índice de Calidad Global: **79.17%** |
| **Registros enviados a Cuarentena** | **5** | Bloqueados antes de contaminar Silver/Gold |
| **Alertas de Oportunidad (> 730 días)** | **2** | Registros antiguos monitoreados sin pérdida de linaje |
| **Golden Records generados (Gold)** | **14** | Vista Única de Cliente certificada |
| **Duplicados consolidados (Match & Merge)** | **5** | Fusiones determinísticas seguras (sin conflicto de ID) |
| **Casos en Zona Gris (Stewardship)** | **3** | Conflictos de documento distinto o similitud 80%–91% |

## 2. Cumplimiento de Calidad por Sistema Origen

| Sistema Origen | Total Bronze | Aprobados | En Cuarentena | % Calidad |
| :--- | :---: | :---: | :---: | :---: |
| `CORE_TRANSACCIONAL` | 10 | 9 | 1 | **90.0%** |
| `CRM_COMERCIAL` | 8 | 6 | 2 | **75.0%** |
| `SISTEMA_LEGADO` | 6 | 4 | 2 | **66.67%** |

## 3. Cobertura de las 6 Dimensiones DAMA-DMBOK y Seguridad Zero Trust
* **6 Dimensiones activas en código:** Completitud, Validez, Consistencia, Exactitud (patrones de documento/teléfono), Oportunidad (fechas futuras y frescura > 730 días) y Unicidad (control intra-sistema + consolidación MDM inter-sistemas).
* **PII protegido (*Zero Trust*):** `num_doc`, `email`, `telefono` y `direccion` salen enmascarados en `gold_clientes_golden_record.csv` y `cuarentena_rechazos.csv`; `gold_clientes_xref.csv` almacena únicamente `llave_natural_enmascarada` y `llave_natural_hash` (SHA-256).
* **Bloqueo de fusión por documento distinto:** Ningún par con documento de identidad diferente se fusiona automáticamente; todos escalan a `zona_gris_stewardship.csv` para decisión de Data Steward.
