# 00. Corporate Data Governance Framework & Operating Model

> ⬅ [Back to English Portfolio](../README.md) | 🇪🇸 [Ver en Español](../../es/00-marco-gobierno-corporativo/README.md)

**Reference standards:** DAMA-DMBOK2 | TOGAF 10 | Zero Trust Security  
**Scope:** Corporate, industry-agnostic (Banking, Insurance, Retail, Technology, Public Sector)

## 1. Implementation Thesis and Pragmatic Approach

Most Data Governance programs fail at two extremes: they are designed as documentary bureaucracy disconnected from operations, or they are reduced to purchasing a catalog tool that nobody maintains.

This framework operationalizes governance as a business enabler. Its purpose is to reduce the cost of poor data quality (operational rework, regulatory penalties, and biased analytical models) without slowing down the *time-to-market* of BI and Artificial Intelligence initiatives.

**Design decision on the operating model:**
* **Organizations with initial maturity (Levels 1 and 2):** Apply a **centralized** model to establish minimum standards, a business glossary, and access control. Attempting a federated *Data Mesh* without a prior culture of ownership multiplies silos instead of resolving them.
* **Organizations with intermediate or high maturity (Level 3+):** Evolve toward a **hybrid federated** model, keeping policies and architecture centralized while business domains execute curation and quality autonomously.

## 2. Governance Structure and Decision-Making

<img src="../../es/00-marco-gobierno-corporativo/modelo-operativo-gobierno-datos.svg" alt="Data Governance Operating Model and Escalation Flow">

Governance requires real authority to arbitrate conflicts between areas (for example, when Commercial and Finance define the concept of "Active Customer" differently). The structure is divided into three levels:

1. **Executive Data Committee (Strategic Level):** Composed of C-Level executives and Domain Directors. Approves investment (ROI/TCO), prioritizes the critical domains to govern, and resolves ownership disputes escalated from operations. Meets quarterly.
2. **Data Governance Office / DGO (Tactical Level):** Led by the Data Governance Director together with Information Architecture and Security. Defines policies, administers the metadata platform, audits compliance, and trains the organization.
3. **Domain Councils (Operational Level):** Permanent cells per critical domain (Customers, Products, Finance, Risk, Operations) composed of *Data Owners*, *Data Stewards*, and *Data Custodians*. They execute quality rules, certify master data (MDM), and manage incidents at the source.

## 3. RACI Responsibility Matrix

**Conventions:** **R** = Responsible for executing | **A** = Final Accountable approver (single per activity) | **C** = Consulted | **I** = Informed

| Critical Governance Activity | Executive Committee | Governance Director (CDO) | Data Owner (Business) | Data Steward (Tactical) | Data Custodian (IT / Eng.) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Approve Corporate Data Policy and budget | **A** | **R** | C | I | I |
| Define Critical Data Elements (CDE) per domain | I | C | **A** | **R** | C |
| Approve Business Glossary definitions and MDM rules | I | C | **A** | **R** | I |
| Implement automated quality rules in pipelines | I | I | I | C | **R / A** |
| Classify data sensitivity (PII, Confidential) | I | C | **A** | **R** | C |
| Approve access requests for restricted data | I | I | **A** | C | **R** |
| Ensure technical lineage and traceability in Data Fabric | I | C | I | C | **R / A** |
| Certify datasets for Analytics and AI models | I | **A** | C | **R** | C |
| Manage remediation at the source for quality failures | I | I | **A** | **R** | **R** |

> **Operating rule:** No IT role (*Data Custodian*) can be a *Data Owner*. IT is the custodian of infrastructure, availability, and security controls, but the business is the sole owner of semantics, validation rules, and access authorization.

## 4. Baseline Corporate Policy (Mandatory Guidelines)

### 4.1 Classification and Security by Design
Every cataloged data asset must be classified into one of four levels before moving to production:
* **Public:** Information approved for external disclosure without restrictions.
* **Internal:** Operational data whose access is limited to authorized employees.
* **Confidential:** Financial, commercial, or strategic information whose exposure impacts competitiveness.
* **Restricted / PII:** Sensitive personal data, regulated financial data, or credentials. Requires encryption in transit and at rest, access under the principle of least privilege (*Zero Trust*), and mandatory masking in development and testing environments.

### 4.2 Integration Governance and Technical Debt Control
* Undocumented point-to-point extractions from *Core* systems to local databases or executive reports are prohibited. All production ingestion must pass through the standardized integration layer (*Data Fabric* / service bus) with lineage recording.
* No Artificial Intelligence model or regulatory report may be deployed to production using sources without an assigned *Data Owner* and without active automated quality controls.

### 4.3 Lifecycle and Retention Management
Each domain defines retention, archiving, and secure purge periods in accordance with applicable local regulations (personal data protection, financial or tax regulations), while simultaneously optimizing cloud storage costs (FinOps).

## 5. KPI Dashboard (Impact and Compliance Measurement)

Governance is sustained by verifiable metrics, not perception. These indicators are reported monthly to the Executive Committee:

| Indicator (KPI) | Formula / Measurement Criterion | Baseline Target (Year 1) | Business Impact |
| :--- | :--- | :---: | :--- |
| **CDE Quality Index** | `% of records without errors in Completeness, Accuracy, and Consistency across Critical Elements` | >= 98% | Reliability in executive and regulatory reports |
| **End-to-End Lineage Coverage** | `(CDEs with documented lineage from origin to consumption / Total CDEs) x 100` | >= 85% | Drastic reduction in audit and impact analysis times |
| **Data Incident MTTR** | `Average time from anomaly detection to remediation at the source` | < 24 hours | Lower operational disruption and elimination of manual rework |
| **Adoption of Certified Assets** | `% of executive dashboards and AI models consuming data from the governed repository` | >= 80% | Elimination of "multiple versions of the truth" |
| **Privacy and Access Compliance** | `% of accesses to PII data reviewed and recertified quarterly` | 100% | Mitigation of regulatory fines and reputational risk |

## 6. Field Notes: Key Implementation Decisions (ADRs)

* **Start with value, not total coverage:** Governing the entire company from day one paralyzes the program. Select a maximum of two domains with clear financial or regulatory pain (typically Customer and Product/Finance) to deliver measurable results within the first 90 days.
* **Processes before licenses:** Acquiring expensive catalog or MDM platforms before formalizing *Data Owners* and business rules creates *shelfware* (underutilized software) and destroys the area's credibility before the board of directors.
* **Automated quality at the source:** Manual cleanups in spreadsheets before delivering a report are unsustainable. Validation rules must be coded into ingestion pipelines to automatically reject or quarantine corrupt records.

⬅ [Back to English Portfolio](../README.md)