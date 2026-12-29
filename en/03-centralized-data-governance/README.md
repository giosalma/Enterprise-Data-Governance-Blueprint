# 03. Centralized Data Governance Layer (DAMA-DMBOK)

[⬅️ Back to English Portfolio](../README.md) | [🇪🇸 Ver en Español](../../es/03-gobierno-datos-centralizado/README.md)

## 1. Purpose of Layer 3

The **Centralized Data Governance Layer** is the trust engine of the enterprise ecosystem. It receives standardized feeds from the Integration Layer (*Data Fabric*), enforces automated quality gates and master data consolidation, tracks metadata and lineage, and publishes **Trusted Data (*Golden Records*)** back for analytical and regulatory consumption.

This directory mirrors 1-to-1 the **three core blocks** in the reference architecture diagram:

| Diagram Block | Submodule | Status |
| :--- | :--- | :--- |
| **3.1 Data Catalog & Lineage** | `01-data-catalog-lineage/` | ⏳ Planned |
| **3.2 Master Data Management (MDM) Repository** | [`02-master-data-management/`](./02-master-data-management/README.md) | ✅ Published |
| **3.3 Data Quality & Cleansing Engine** | [`03-data-quality-cleansing/`](./03-data-quality-cleansing/README.md) | ✅ Published |
| **Executable Integrated PoC ($0 USD)** | [`poc-mdm-quality/`](./poc-mdm-quality/README_POC.md) | ✅ Published |

## 2. Agnostic 6-Plane Architecture & GCP Solution Blueprint

### Agnostic Reference Architecture (DAMA-DMBOK2 & MDM)

<img src="./assets/mdm-agnostic-architecture.svg" alt="Agnostic Reference Architecture — Data Quality and MDM">

### Reference Cloud Implementation (Google Cloud Platform)

<img src="./assets/gcp-solution-architecture.svg" alt="GCP Solution Architecture — Data Quality and MDM">


| Capability | Google Cloud (Primary Solution) | Azure Equivalent | AWS Equivalent |
| :--- | :--- | :--- | :--- |
| **Raw / Medallion Storage** | Cloud Storage + BigQuery | ADLS Gen2 + Microsoft Fabric / Synapse | Amazon S3 + Redshift / Glue |
| **Quality, Catalog & Lineage** | Dataplex + Data Catalog | Microsoft Purview | AWS Glue Data Quality + DataZone |
| **Orchestration & Pipelines** | Cloud Composer / Dataform | Azure Data Factory / Synapse Pipelines | AWS Step Functions / MWAA |
| **Quality Scorecard BI** | Looker Studio | Power BI | Amazon QuickSight |
