# Executable PoC: Data Quality & Master Data Management ($0 USD)

[⬅️ Back to Layer 3](../README.md) | [🇪🇸 Ver en Español](../../../es/03-gobierno-datos-centralizado/poc-calidad-mdm/README_POC.md)

## 1. Objective

Zero-cost, reproducible Proof of Concept demonstrating automated **Data Quality Gates**, **Deterministic + Fuzzy MDM Match/Merge**, **Cross-Reference (XREF) lineage**, and **Data Stewardship exception queues** using Python and BigQuery Sandbox.

## 2. Folder Structure

- `data/`: Simulated multi-system customer feeds (`core_clientes.csv`, `crm_clientes.csv`, `legado_clientes.csv`).
- `src/run_mdm_pipeline.py`: End-to-end Python pipeline executing validation, standardization, matching, survivorship, and XREF output generation.
- `src/bigquery_mdm_sql.sql`: Medallion SQL script (Bronze → Silver → Gold + XREF) ready for BigQuery Sandbox.
- `outputs/`: Generated `gold_clientes_golden_record.csv`, `gold_clientes_xref.csv`, `cuarentena_rechazos.csv`, `zona_gris_stewardship.csv`, and `scorecard_calidad.md`.

## 3. Quick Run (Local Python)

> **Data Quality Scope:** Implements all **6 DAMA-DMBOK quality dimensions** in code (Completeness, Validity, Consistency, Accuracy, Timeliness, and Uniqueness), Zero Trust PII masking across all outputs (Golden Record, XREF, Quarantine, and Gray Zone), and blocks auto-merge on conflicting document IDs.

```bash
cd en/03-centralized-data-governance/poc-mdm-quality
pip install -r requirements.txt
python src/run_mdm_pipeline.py
```
