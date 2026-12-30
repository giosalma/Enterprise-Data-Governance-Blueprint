# Enterprise Data Governance & Architecture Portfolio (English)

[⬅️ Repository Home](../README.md) | [🇪🇸 Leer en Español](../es/README.md)

## 1. Executive Summary

Modern enterprises struggle with fragmented architectures, transactional silos, and weak governance over critical information assets. This portfolio delivers a white-label blueprint combining **TOGAF 10** and **DAMA-DMBOK2** to transform operational silos into trustworthy, traceable data assets ready for Advanced Analytics, Artificial Intelligence, and executive decision-making.

## 2. Reference Architecture: Data Governance & MDM Ecosystem

![Reference Architecture: Data Governance & MDM Ecosystem](./assets/Data_Governance_Anim_EN.drawio.svg)

## 3. Architecture Layers & Artifacts (Aligned 1-to-1 with the Diagram)

| Layer | Module | Status |
| :--- | :--- | :--- |
| **00. Cross-Cutting** | [Corporate Governance Framework (Policies, Councils, RACI & Zero Trust)](./00-corporate-governance-framework/README.md) | ✅ Published |
| **01. Layer 1** | Core Systems & Data Contracts (Original Silos & Interoperability) | ⏳ Planned |
| **02. Layer 2** | Integration & Data Processing (Data Fabric) | ⏳ Planned |
| **03. Layer 3** | [Centralized Data Governance (DAMA-DMBOK)](./03-centralized-data-governance/README.md) | ✅ Published (Catalog, MDM, Quality & PoC) |
| └─ **3.1** | [Data Catalog & Lineage](./03-centralized-data-governance/01-data-catalog-lineage/README.md) | ✅ Published |
| └─ **3.2** | [Master Data Management (MDM) Repository](./03-centralized-data-governance/02-master-data-management/README.md) | ✅ Published |
| └─ **3.3** | [Data Quality & Cleansing Engine](./03-centralized-data-governance/03-data-quality-cleansing/README.md) | ✅ Published |
| └─ **PoC** | [Executable Quality + MDM PoC (Python + BigQuery Sandbox)](./03-centralized-data-governance/poc-mdm-quality/README_POC.md) | ✅ Published |
| **04. Layer 4** | Analytics, AI & Regulatory Consumption (Azure) | ⏳ Planned |

## 4. Related Portfolio

Explore the full portfolio and other published case studies in the main index:

⬅ [Back to Portfolio Index](https://github.com/giosalma/giosalma/blob/main/en/README.md)
