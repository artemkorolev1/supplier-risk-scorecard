# USAspending.gov — Reference Card

## 1. Goal

We are a supply chain management team building a Supplier External Risk Scorecard. Our job is to assess potential and existing suppliers using only free public data — no paid subscriptions, no internal ERP access.

This card documents what the **USAspending.gov** API (federal contracting database) tells us about a supplier's real government contract history and how it helps identify risks before they become problems.

### Supplier Risk Categories

Based on procurement literature (CIPS, ASCM/APICS, ISO 31000), supplier risks group into 8 categories:

| # | Risk Category | What It Means |
|---|---|---|
| R1 | **Financial** | Supplier becomes insolvent, distressed, or can't manage costs — jeopardizing delivery |
| R2 | **Operational** | Late shipments, quality defects, capacity gaps, subcontractor failures — execution risk |
| R3 | **Concentration / Capacity** | Overreliance on one customer, one product, or one supplier — single points of failure |
| R4 | **Geopolitical / Environmental** | Sanctions, trade restrictions, political instability, natural disasters — location risk |
| R5 | **Compliance / Legal** | Regulatory violations, labor issues, hidden ownership, misrepresentation — liability by association |
| R6 | **Reputational** | Supplier scandal or ethics failure damages your brand |
| R7 | **Cybersecurity / Data** | Breaches or weak access controls at the supplier become entry points into your network |
| R8 | **Contractual / Strategic** | Unfavorable contract terms, strategic misalignment, sole-source lock-in |

**USAspending can help with:** R1, R2, R3, R4, R5 — partially R8  
**USAspending cannot help with:** R6 (reputation), R7 (cybersecurity) — these need other sources

---

## 2. Source Overview

### What It Provides

| Aspect | Detail |
|---|---|
| **Data type** | Every federal contract, award, modification, and sub-award across all US government agencies |
| **Companies covered** | US federal contractors. Only entities that do business with the US government. |
| **Update frequency** | Daily (obligations updated as payments are processed) |
| **Cost** | Free — no API key |
| **Auth** | None |
| **API base** | `https://api.usaspending.gov/api/v2` |
| **Library** | `requests` (direct HTTP calls) |
| **Current collector** | `USAspendingCollector` in `src/collectors/usa_spending.py` |

### Key Limitations

- **US federal contracts only** — no state/local, commercial, or international contracts. Misses private-sector revenue entirely
- **Only applies to federal contractors** — if the supplier doesn't sell to the US government, this API tells you nothing
- **No real-time data** — there is a lag between contract execution and API availability (typically 2-4 weeks)
- **No quality/performance data** — tells you dollar amounts and dates, not whether the supplier performed well
- **Incomplete for classified contracts** — defense contracts above certain classification levels are excluded
- **Entity resolution can be fuzzy** — the same company can appear under multiple DUNS/names

### Endpoints We Use (and Don't Yet Use)

| Endpoint | Currently Used? | Purpose |
|---|---|---|
| `autocomplete/recipient/` | ✅ Yes | Find recipient by name, get DUNS/UEI |
| `search/spending_by_award/` | ✅ Yes | List of individual contracts with amounts, dates, agencies |
| `recipient/<HASH>/` | ❌ Not yet | Recipient profile — total spend, business types, parent company |
| `recipient/children/<DUNS>/` | ❌ Not yet | Subsidiary list — corporate structure mapping |
| `awards/<ID>/` | ❌ Not yet | Award detail — competition type, pricing type, subcontracting info |
| `subawards/` | ❌ Not yet | Subcontractor details — tier-2 supply chain |
| `search/spending_by_category/` | ❌ Not yet | Aggregated spend grouped by agency, NAICS, country, etc. |

---

## 3. Available Data

### Metadata (Identifiers & Entity Info)

| Field | Endpoint | Description |
|---|---|---|
| `recipient_name` | autocomplete, awards, profile, children | Legal name of the entity receiving funds |
| `duns` | autocomplete, profile, children | Data Universal Numbering System — company identifier |
| `uei` | autocomplete, profile, children | Unique Entity ID — SAM.gov registration identifier (replacing DUNS) |
| `Award ID` / `piid` | awards, award detail | Contract identifier — unique per award |
| `recipient_level` | profile | Parent / child / recipient classification |
| `recipient_id` | profile | Internal USAspending hash ID for the recipient |

### Data Fields (Arranged by Risk Value, Highest First)

**HIGH value** — Address multiple risks or provide critical signal for 1-2

| # | Field | Endpoint | Type | Risk Categories Addressed | Value | Effort |
|---|---|---|---|---|---|---|
| F1 | **Total Obligation** | `search/spending_by_award/` | float | R1 Financial, R3 Concentration | **HIGH** (2 risks) | Low (already collected) |
| F2 | **Award Amount** (Base And All Options) | `search/spending_by_award/` | float | R1 Financial | **HIGH** (1 risk) | Low |
| F3 | **naics_code** | `search/spending_by_award/` | string | R3 Concentration (product), R1 Financial (benchmarking) | **HIGH** (2 risks) | Low (already collected) |
| F4 | **PSC** (Product/Service Code) | `search/spending_by_award/` | string | R3 Concentration (product) | **HIGH** (1 risk) | Low |
| F5 | **Contract Award Type** | `search/spending_by_award/` | string | R1 Financial (cost control signal) | **HIGH** (1 risk) | Low |
| F6 | **Place of Performance Country Code** | `search/spending_by_award/` | string | R4 Geopolitical | **HIGH** (1 risk) | Low |
| F7 | **extent_competed** | `awards/<ID>/` | string | R8 Contractual (sole-source) | **HIGH** (1 risk) | Medium (new endpoint) |
| F8 | **parent_id / parent_name / parent_duns** | `recipient/<HASH>/` | string | R5 Compliance (ownership) | **HIGH** (1 risk) | Low (new endpoint) |
| F9 | **business_types** | `recipient/<HASH>/` | list[str] | R5 Compliance (misrepresentation) | **HIGH** (1 risk) | Low (new endpoint) |
| F10 | **total_transaction_amount** | `recipient/<HASH>/` | float | R1 Financial | **HIGH** (1 risk) | Low (new endpoint) |
| F11 | **total_subaward_amount** | `awards/<ID>/` | float | R2 Operational (subcontractor dependency) | **HIGH** (1 risk) | Medium (new endpoint) |
| F12 | **amount (sub-award)** | `subawards/` | float | R2 Operational (subcontractor dependency) | **HIGH** (1 risk) | Medium (new endpoint) |
| F13 | **recipient_name (sub-awardee)** | `subawards/` | string | R2 Operational (subcontractor dependency) | **HIGH** (1 risk) | Medium (new endpoint) |
| F14 | **name / amount (child)** | `recipient/children/<DUNS>/` | string + float | R5 Compliance (ownership structure) | **HIGH** (1 risk) | Low (new endpoint) |
| F15 | **category: awarding_agency** | `search/spending_by_category/` | dict | R3 Concentration (client) | **HIGH** (1 risk) | Low (new endpoint) |
| F16 | **category: naics** | `search/spending_by_category/` | dict | R3 Concentration (product) | **HIGH** (1 risk) | Low (new endpoint) |
| F17 | **category: psc** | `search/spending_by_category/` | dict | R3 Concentration (product) | **HIGH** (1 risk) | Low (new endpoint) |
| F18 | **category: recipient_parent_duns** | `search/spending_by_category/` | dict | R5 Compliance (ownership) | **HIGH** (1 risk) | Low (new endpoint) |
| F19 | **type_of_contract_pricing** | `awards/<ID>/` | string | R1 Financial (cost control) | **HIGH** (1 risk) | Medium (new endpoint) |

**MEDIUM value** — Address 1 risk or provide supporting signal

| # | Field | Endpoint | Type | Risk Categories | Value | Effort |
|---|---|---|---|---|---|---|
| F20 | **Funding Agency** | `search/spending_by_award/` | string | R3 Concentration (client) | **MEDIUM** | Low (already collected) |
| F21 | **Period of Performance Current End Date** | `search/spending_by_award/` | date | R2 Operational (delivery) | **MEDIUM** | Low (already collected) |
| F22 | **Start Date** | `search/spending_by_award/` | date | R2 Operational (delivery) | **MEDIUM** | Low |
| F23 | **End Date** | `search/spending_by_award/` | date | R2 Operational (delivery) | **MEDIUM** | Low |
| F24 | **Recipient Location** | `search/spending_by_award/` | string | R4 Geopolitical | **MEDIUM** | Low |
| F25 | **Place of Performance State Code** | `search/spending_by_award/` | string | R4 Geopolitical (domestic) | **MEDIUM** | Low |
| F26 | **alternate_names** | `recipient/<HASH>/` | list[str] | R5 Compliance (misrepresentation) | **MEDIUM** | Low (new endpoint) |
| F27 | **total_transactions** | `recipient/<HASH>/` | int | R1 Financial | **MEDIUM** | Low (new endpoint) |
| F28 | **number_of_offers_received** | `awards/<ID>/` | int | R8 Contractual (competition) | **MEDIUM** | Medium (new endpoint) |
| F29 | **location (HQ)** | `recipient/<HASH>/` | dict | R4 Geopolitical | **MEDIUM** | Low (new endpoint) |
| F30 | **state_province (child)** | `recipient/children/<DUNS>/` | string | R4 Geopolitical | **MEDIUM** | Low (new endpoint) |
| F31 | **subcontracting_plan** | `awards/<ID>/` | bool | R2 Operational (subcontractor) | **MEDIUM** | Medium (new endpoint) |
| F32 | **subaward_count** | `awards/<ID>/` | int | R2 Operational (subcontractor) | **MEDIUM** | Medium (new endpoint) |
| F33 | **category: funding_agency** | `search/spending_by_category/` | dict | R3 Concentration (client) | **MEDIUM** | Low (new endpoint) |
| F34 | **category: country** | `search/spending_by_category/` | dict | R4 Geopolitical | **MEDIUM** | Low (new endpoint) |
| F35 | **category: state_territory** | `search/spending_by_category/` | dict | R4 Geopolitical | **MEDIUM** | Low (new endpoint) |
| F36 | **Description (contract)** | `search/spending_by_award/` | string | Context (all risks) | **MEDIUM** | Low |

**LOW value** — Niche, rarely populated, or too granular

| # | Field | Endpoint | Risk Categories | Why Low |
|---|---|---|---|---|
| F37 | **Awarding Agency** | `search/spending_by_award/` | — | Usually overlaps with funding agency |
| F38 | **Place of Performance City Code** | `search/spending_by_award/` | R4 | Too granular for risk scoring |
| F39 | **Place of Performance Zip5** | `search/spending_by_award/` | R4 | Too granular |
| F40 | **Last Modified Date** | `search/spending_by_award/` | — | Data freshness only |
| F41 | **Base Obligation Date** | `search/spending_by_award/` | — | Low signal |
| F42 | **COVID-19 / Infrastructure Obligations** | `search/spending_by_award/` | — | Too narrow |
| F43 | **multi_year_contract** | `awards/<ID>/` | R2 | Weak signal |
| F44 | **consolidated_contract** | `awards/<ID>/` | — | Low signal |
| F45 | **commercial_item_acquisition** | `awards/<ID>/` | — | Low risk signal |
| F46 | **dod_claimant_program** | `awards/<ID>/` | — | DoD-specific, too narrow |
| F47 | **total_face_value_loan_amount** | `recipient/<HASH>/` | R1 | Rarely populated |

---

## 4. Risk → Data Mapping

For each risk category, which data fields help identify it and at what value level.

### R1 — Financial Risk (Supplier Viability)

| Field | Why It Helps | Value |
|---|---|---|
| F1 — Total Obligation | Actual dollars paid per contract. Core financial capacity measure. Low vs industry average flags instability. | HIGH |
| F2 — Award Amount | Total contract ceiling including options. Shows future revenue potential vs what's already obligated. | HIGH |
| F3 — naics_code | Benchmarks obligation amounts against industry peers — is this supplier small or large for their sector? | HIGH |
| F5 — Contract Award Type | Pattern of cost-plus contracts signals poor cost control, which leads to financial distress. | HIGH |
| F10 — total_transaction_amount | Total federal spend across all awards — instant snapshot of financial scale at the entity level. | HIGH |
| F19 — type_of_contract_pricing | Detailed pricing arrangement. Repeated cost-plus = government bears the risk, not the supplier. | HIGH |
| F27 — total_transactions | Number of contracts. Very few contracts = limited experience or capacity. | MEDIUM |
| F47 — total_face_value_loan_amount | Loan exposure. Rarely populated. | LOW |

### R2 — Operational Risk (Delivery & Execution Failures)

| Field | Why It Helps | Value |
|---|---|---|
| F11 — total_subaward_amount | Total subcontracted value. High ratio means they're a coordinator, not a producer — less direct control over quality and delivery. | HIGH |
| F12 — amount (sub-award) | Dollar value per subcontract. Single large sub-award = tier-2 concentration risk. If that subcontractor fails, delivery stops. | HIGH |
| F13 — recipient_name (sub-awardee) | Identity of each subcontractor. Enables tier-2 supply chain mapping — a risky subcontractor cascades to you. | HIGH |
| F21 — Period of Performance End Date | Contract end date. Active vs completed ratio flags late deliveries or incomplete contracts. | MEDIUM |
| F22 — Start Date | When contract began. Enables contract aging analysis — contracts that should have finished but haven't. | MEDIUM |
| F23 — End Date | Alternative end date for cross-reference. | MEDIUM |
| F31 — subcontracting_plan | Whether subcontracting is planned or actual. | MEDIUM |
| F32 — subaward_count | Number of subcontractors. Proxy for supply chain complexity and coordination risk. | MEDIUM |
| F36 — Description (contract) | Free-text contract description. Can sometimes reveal scope or complexity cues. | MEDIUM |
| F43 — multi_year_contract | Whether contract spans multiple years — some stability signal. | LOW |

### R3 — Concentration / Capacity Risk (Single Points of Failure)

| Field | Why It Helps | Value |
|---|---|---|
| F1 — Total Obligation | Summed across agencies — reveals if one agency dominates their revenue. | HIGH |
| F3 — naics_code | Industry classification. All contracts in one NAICS = single-industry dependency. | HIGH |
| F4 — PSC | Product/Service Code — finer-grained than NAICS. All in one PSC = single-product dependency. | HIGH |
| F15 — category: awarding_agency | Spend per awarding agency. One agency >50% = critical client dependency. | HIGH |
| F16 — category: naics | Spend per NAICS. Instant industry concentration view. | HIGH |
| F17 — category: psc | Spend per PSC code. Product-level concentration. | HIGH |
| F20 — Funding Agency | Which agencies fund their contracts. Diversity across agencies = lower risk. | MEDIUM |
| F33 — category: funding_agency | Same as awarding agency from funding perspective — cross-check. | MEDIUM |

### R4 — Geopolitical / Environmental Risk

| Field | Why It Helps | Value |
|---|---|---|
| F6 — Place of Performance Country Code | Where work is actually performed. Foreign country code = direct sanctions and geopolitical risk signal. | HIGH |
| F24 — Recipient Location | HQ address country check — is the supplier based in a high-risk jurisdiction? | MEDIUM |
| F25 — Place of Performance State Code | Where work happens at state level. All work in one state = geographic concentration risk from natural disasters. | MEDIUM |
| F29 — location (HQ) | Full HQ address from profile — country, state, city for sanctions screening. | MEDIUM |
| F30 — state_province (child) | Where subsidiaries operate — geographic spread across the corporate structure. | MEDIUM |
| F34 — category: country | Foreign spend volume per country. | MEDIUM |
| F35 — category: state_territory | Domestic spend per state. | MEDIUM |
| F38 — Place of Performance City Code | Too granular for risk scoring. | LOW |
| F39 — Place of Performance Zip5 | Too granular. | LOW |

### R5 — Compliance / Legal Risk

| Field | Why It Helps | Value |
|---|---|---|
| F8 — parent_id / parent_name / parent_duns | Ultimate corporate parent identity. Critical: a healthy subsidiary can be drained by a distressed parent. Also needed for sanctions screening at ownership level. | HIGH |
| F9 — business_types | Official classification flags: manufacturer, small business, US-owned. Validates what they claim against reality. Misrepresentation creates compliance exposure for you. | HIGH |
| F14 — name / amount (child) | Subsidiary names and their federal revenue. Maps corporate structure. Unexpected entities or large unreported subsidiaries = compliance red flag. | HIGH |
| F18 — category: recipient_parent_duns | Spend aggregated at ultimate parent level. Reveals ownership exposure. | HIGH |
| F26 — alternate_names | All registered DBAs. Can reveal shell companies or undisclosed entities operating under different names. | MEDIUM |

### R6 — Reputational Risk

**USAspending does not provide data for this risk category.**

Reputational risk requires media monitoring, ESG ratings, and news sentiment analysis. See the **Google News** reference card for this.

### R7 — Cybersecurity / Data Risk

**USAspending does not provide data for this risk category.**

Cybersecurity risk requires breach databases, security ratings (e.g. SecurityScorecard, BitSight), and SEC EDGAR Item 1C disclosures. See the **SEC EDGAR** reference card.

### R8 — Contractual / Strategic Risk

| Field | Why It Helps | Value |
|---|---|---|
| F7 — extent_competed | Full competition vs not competed. High sole-source percentage = lock-in risk and limited bargaining power. | HIGH |
| F28 — number_of_offers_received | How many bidders per contract. 1 offer = effective monopoly. 5+ offers = healthy market. | MEDIUM |
| F36 — Description (contract) | Free text description. Can reveal strategic context — is this a critical program or commodity spend? | MEDIUM |

---

## 5. Processing Strategy

### Phase A — Immediate (Expand Existing Award Fields)

| Task | Fields | Effort |
|---|---|---|
| Add `PSC`, `Award Amount`, `Contract Award Type`, `Place of Performance Country/State`, `Start/End Date` to award query | F2, F4, F5, F6, F22, F23 | < 2 hours |
| Add `Description` field to award query | F36 | < 30 min |

### Phase B — Short-Term (New Endpoints)

| Task | Fields | Effort | Endpoint |
|---|---|---|---|
| Add Recipient Profile call | F8, F9, F10, F26, F27, F29 | 1 day | `GET recipient/<HASH>/` |
| Add Recipient Children call | F14, F30 | 1 day | `GET recipient/children/<DUNS>/` |
| Add Spending by Category calls (naics, agency, psc, country) | F15, F16, F17, F18, F33, F34, F35 | 1 day | `search/spending_by_category/` |

### Phase C — Medium-Term (Award Detail + Sub-Awards)

| Task | Fields | Effort | Endpoint |
|---|---|---|---|
| Add Award Detail call for competition/pricing data | F7, F19, F28, F31, F32 | 2-3 days | `GET awards/<ID>/` |
| Add Sub-Awards endpoint | F11, F12, F13 | 2-3 days | `subawards/` |

### Not Recommended for Phase 1

| Field | Reason |
|---|---|
| F37 — Awarding Agency | Redundant with Funding Agency |
| F38-39 — City/Zip | Too granular |
| F42 — COVID-19 / Infrastructure | Too narrow |
| F43-46 — Various award detail | DoD-specific or low signal |
| F47 — Loan Amount | Rarely populated |
