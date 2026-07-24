# SEC EDGAR — Reference Card

## 1. Goal

We are a supply chain management team building a Supplier External Risk Scorecard. Our job is to assess potential and existing suppliers using only free public data — no paid subscriptions, no internal ERP access.

This card documents what the **SEC EDGAR** source (10-K annual filings) tells us about a supplier and how it helps identify risks before they become problems.

### Supplier Problems We Care About

See [SUPPLIER-RISKS.md](../research/SUPPLIER-RISKS.md) for full definitions and research sources.

| # | Risk Category | Core Problem |
|---|---|---|
| R1 | **Financial** | Supplier insolvency, distress, missed payments — jeopardizes supply continuity |
| R2 | **Operational** | Late shipments, quality defects, capacity gaps, workforce instability |
| R3 | **Concentration / Capacity** | Overreliance on single supplier, product, or region — amplifies all other risks |
| R4 | **Geopolitical / Environmental** | Trade restrictions, sanctions, political instability, natural disasters |
| R5 | **Compliance / Legal** | Regulatory violations, lawsuits, environmental penalties — buyer liable by association |
| R6 | **Reputational** | Supplier scandal, ethics failure, labor abuse — damages your brand |
| R7 | **Cybersecurity / Data** | Breaches, weak access controls — supplier becomes entry point into your network |
| R8 | **Contractual / Strategic** | Unfavorable terms, misaligned relationship, innovation stagnation |

---

## 2. Source Overview

### What It Provides

| Aspect | Detail |
|---|---|
| **Data type** | Annual regulatory filings (10-K) submitted to the SEC |
| **Companies covered** | All publicly traded US companies |
| **Update frequency** | Annual (10-K) — typically filed within 60-90 days of fiscal year end |
| **History** | Back to 1994 |
| **Cost** | Free (via `edgartools` Python library) |
| **Auth** | Email identity string only — no API key |
| **Library** | `edgartools` v5.43+ — typed Python objects, XBRL financials, section extraction |

### Key Limitations

- **Backward-looking** — 10-K reports past performance, not current conditions. A filing from January may already be stale by June
- **Annual only** — 10-Qs (quarterly) are available but we don't collect them yet. Major events between filings go unseen
- **Only public companies** — privately held suppliers have no SEC filings. You'll need other sources
- **Boilerplate-heavy** — Legal and risk sections often contain standardized language that dilutes signal
- **Proxy references** — Items 10-14 often defer to the proxy statement (filed separately), not included in the 10-K text

---

## 3. Available Data

### Metadata (Identifiers & Filing Info)

| Field | Type | Source in API | Description |
|---|---|---|---|
| `cik` | int | `company.cik` | SEC Central Index Key — permanent company identifier |
| `company_name` | str | `company.name` | Legal name as registered with SEC |
| `tickers` | list[str] | `company.tickers` | Stock ticker symbols |
| `sic` | str | `company.sic` | Standard Industrial Classification code |
| `industry` | str | `company.industry` | Industry description |
| `filing_date` | date | `tenk.filing_date` | When the 10-K was filed with SEC |
| `period_of_report` | str | `tenk.period_of_report` | Fiscal year end date |
| `form` | str | `tenk.form` | Always "10-K" |
| `items` | list[str] | `tenk.items` | All item headers present in this filing |

### Data Fields (Arranged by Risk Value, Highest First)

**HIGH value** — Address multiple problems or provide critical signal for 1-2

| # | Field | Source in API | Type | Risks Addressed | Value | Effort |
|---|---|---|---|---|---|---|---|
| F1 | **Full Income Statement** | `tenk.income_statement` → DataFrame | 3-year XBRL | R1 Financial, R2 Operational, R3 Concentration | **HIGH** (3 risks) | Low |
| F2 | **Full Balance Sheet** | `tenk.balance_sheet` → DataFrame | 2-year XBRL | R1 Financial, R2 Operational | **HIGH** (2 risks) | Low |
| F3 | **Full Cash Flow Statement** | `tenk.cash_flow_statement` → DataFrame | 3-year XBRL | R1 Financial, R2 Operational | **HIGH** (2 risks) | Low |
| F4 | **Risk Factors (Item 1A)** | `tenk.risk_factors` | Full text | R1 Financial, R2 Operational, R3 Concentration, R5 Compliance, R7 Cybersecurity | **HIGH** (5 risks) | Medium (NLP) |
| F5 | **MD&A — Management Discussion (Item 7)** | `tenk.management_discussion` | Full text | R1 Financial, R2 Operational, R8 Strategic | **HIGH** (3 risks) | Medium (NLP) |
| F6 | **Legal Proceedings (Item 3)** | `tenk.sections["part_i_item_3"]` | Full text | R5 Compliance, R6 Reputational | **HIGH** (2 risks) | Medium (NLP) |
| F7 | **Cybersecurity (Item 1C)** | `tenk.sections["part_i_item_1c"]` | Full text | R7 Cybersecurity, R5 Compliance | **HIGH** (2 risks) | Medium (NLP) |
| F8 | **Controls & Procedures (Item 9A)** | `tenk.sections["part_ii_item_9a"]` | Full text | R5 Compliance | **HIGH** (1 risk) | Low |

**MEDIUM value** — Address 1-2 problems with useful signal

| # | Field | Source in API | Type | Risks Addressed | Value | Effort |
|---|---|---|---|---|---|---|---|
| F9 | **Business Description (Item 1)** | `tenk.business` | Full text | R8 Strategic, R3 Concentration | **MEDIUM** | Medium (NLP) |
| F10 | **Auditor Info** | `tenk.auditor` | Structured | R5 Compliance | **MEDIUM** | Trivial |
| F11 | **Subsidiaries** | `tenk.subsidiaries` | Structured list | R3 Concentration, R4 Geopolitical | **MEDIUM** | Trivial |
| F12 | **Market Risk (Item 7A)** | `tenk.sections["part_ii_item_7a"]` | Full text | R1 Financial | **MEDIUM** | Medium (NLP) |
| F13 | **Properties (Item 2)** | `tenk.sections["part_i_item_2"]` | Full text | R2 Operational | **MEDIUM** | Medium (NLP) |

**LOW value** — Niche signal or usually empty / proxy reference

| # | Field | Source in API | Type | Risks Addressed | Value | Effort |
|---|---|---|---|---|---|---|---|
| F14 | **Unresolved Staff Comments (Item 1B)** | `tenk.sections["part_i_item_1b"]` | Full text | R5 Compliance | **LOW** | Trivial |
| F15 | **Changes in Accountants (Item 9)** | `tenk.sections["part_ii_item_9"]` | Full text | R5 Compliance | **LOW** | Trivial |
| F16 | **Foreign Jurisdictions (Item 9C)** | `tenk.sections["part_ii_item_9c"]` | Full text | R4 Geopolitical, R3 Concentration | **LOW** | Trivial |
| F17 | **Directors & Governance (Item 10)** | `tenk.sections["part_iii_item_10"]` | Full text | R5 Compliance | **LOW** | Trivial |
| F18 | **Executive Compensation (Item 11)** | `tenk.sections["part_iii_item_11"]` | Full text | R5 Compliance | **LOW** | Trivial |
| F19 | **Related Transactions (Item 13)** | `tenk.sections["part_iii_item_13"]` | Full text | R5 Compliance | **LOW** | Trivial |
| F20 | **10-K Summary (Item 16)** | `tenk.sections["part_iv_item_16"]` | Full text | General overview | **LOW** | Trivial |

### Key Financial Ratios (Derived from F1-F3)

These are not raw fields but computed metrics we get from combining financial statement data:

| Ratio | Formula | Risks | Signal |
|---|---|---|---|---|
| Revenue Growth | (CY - PY) / PY | R1 Financial | Shrinking revenue → distress |
| Gross Margin | Gross Profit / Revenue | R2 Operational | Margin squeeze → quality pressure |
| Operating Margin | Operating Profit / Revenue | R1 Financial | Core business efficiency |
| Current Ratio | Current Assets / Current Liabilities | R1 Financial | <1.0 means can't cover short-term debts |
| Debt-to-Equity | Total Debt / Equity | R1 Financial | High leverage → bankruptcy risk |
| Free Cash Flow | Operating CF - Capex | R1 Financial, R2 Operational | Negative FCF → needs external funding |
| Interest Coverage | Operating Profit / Interest Expense | R1 Financial | Low coverage → debt payment risk |

---

## 4. Risk → Data Mapping

For each supplier risk category, which SEC data fields help identify it and why.

### R1 — Financial Risk

*Can this supplier pay its bills and stay in business?*

| Field | Why It Helps | Value |
|---|---|---|
| F1 — Income Statement | Revenue trend shows growth or decline. Margins show profitability trajectory | HIGH |
| F2 — Balance Sheet | Current ratio detects short-term liquidity risk. Debt-to-equity shows leverage | HIGH |
| F3 — Cash Flow Statement | Operating cash flow shows actual cash generation. Negative FCF = external funding needed | HIGH |
| F5 — MD&A (Item 7) | Management's narrative on liquidity, known trends, forward-looking outlook | HIGH |
| F4 — Risk Factors (Item 1A) | Financial risk factor disclosures — customer losses, funding issues, covenant breaches | HIGH |
| F12 — Market Risk (Item 7A) | Exposure to interest rates, FX, or commodity prices that could swing costs | MEDIUM |
| F20 — 10-K Summary (Item 16) | Condensed overview of key financial highlights | LOW |

### R2 — Operational Risk

*Will the supplier deliver on time with acceptable quality?*

*This covers delivery execution, production capacity, and quality failures.*

| Field | Why It Helps | Value |
|---|---|---|
| F1 — Income Statement | Revenue growth trajectory indicates scaling capacity | HIGH |
| F2 — Balance Sheet | PP&E level suggests production capacity investment | HIGH |
| F3 — Cash Flow Statement | Capex spending shows investment in production capacity | HIGH |
| F4 — Risk Factors (Item 1A) | Quality-related warnings — defects, recalls, warranty costs, manufacturing issues | HIGH |
| F5 — MD&A (Item 7) | Backlog, production constraints, capacity expansion plans | HIGH |
| F13 — Properties (Item 2) | Facilities footprint, single vs multi-location production | MEDIUM |
| F9 — Business Description (Item 1) | Quality management approach, certifications, manufacturing processes | MEDIUM |

### R3 — Concentration / Capacity Risk

*Are they too dependent on one customer, product, or region?*

| Field | Why It Helps | Value |
|---|---|---|
| F1 — Income Statement | Revenue breakdown by segment reveals product/customer concentration | HIGH |
| F4 — Risk Factors (Item 1A) | Customer concentration risk disclosures | HIGH |
| F9 — Business Description (Item 1) | Key customer names, major programs, markets served | MEDIUM |
| F11 — Subsidiaries | Geographic spread of operations | MEDIUM |
| F13 — Properties (Item 2) | Single vs multi-facility operations | MEDIUM |
| F16 — Item 9C | Foreign jurisdiction concentration | LOW |

### R4 — Geopolitical / Environmental Risk

*Is the supplier exposed to political instability, sanctions, or natural disasters?*

| Field | Why It Helps | Value |
|---|---|---|
| F11 — Subsidiaries | Foreign subsidiaries in high-risk jurisdictions = sanctions exposure | MEDIUM |
| F16 — Item 9C | Disclosure of foreign tax and regulatory jurisdictions | LOW |

### R5 — Compliance / Legal Risk

*Is the supplier following the law?*

| Field | Why It Helps | Value |
|---|---|---|
| F6 — Legal Proceedings (Item 3) | Active lawsuits, government investigations, environmental remediation, fines | HIGH |
| F4 — Risk Factors (Item 1A) | Regulatory risk disclosures, compliance cost warnings | HIGH |
| F7 — Cybersecurity (Item 1C) | Cyber risk management gaps suggest regulatory non-compliance | HIGH |
| F8 — Controls (Item 9A) | Internal control weaknesses = SOX compliance risk | HIGH |
| F10 — Auditor | Auditor quality (Big 4 vs non-Big 4). Changes signal accounting disagreements | MEDIUM |
| F14 — Item 1B | SEC staff comments = regulator flagged filing issues | LOW |
| F15 — Item 9 (Accountants) | Auditor change may signal opinion shopping | LOW |
| F17 — Item 10 (Governance) | Board independence, ethics policies (often proxy reference) | LOW |
| F18 — Item 11 (Compensation) | Pay-for-performance alignment (often proxy reference) | LOW |
| F19 — Item 13 (Related Transactions) | Related party deals can signal self-dealing | LOW |

### R6 — Reputational Risk

*Will their problems become our problems?*

| Field | Why It Helps | Value |
|---|---|---|
| F6 — Legal Proceedings (Item 3) | High-profile litigation, environmental disasters, government probes | HIGH |
| F4 — Risk Factors (Item 1A) | Reputational harm risk factors disclosed | MEDIUM |

### R7 — Cybersecurity / Data Risk

*Is our data safe with them?*

| Field | Why It Helps | Value |
|---|---|---|
| F7 — Cybersecurity (Item 1C) | Required SEC disclosure of cyber risk management, strategy, governance, and incidents | HIGH |
| F4 — Risk Factors (Item 1A) | Cyber risk factors — past breaches, threat landscape | HIGH |

### R8 — Contractual / Strategic Risk

*Is the supplier aligned with our long-term needs?*

*This covers innovation stagnation, misaligned strategy, and contract quality.*

| Field | Why It Helps | Value |
|---|---|---|
| F5 — MD&A (Item 7) | R&D spending trends, new product development, technology investments | HIGH |
| F9 — Business Description (Item 1) | Patent portfolio, proprietary technology, R&D programs | MEDIUM |

---

## 5. Processing Strategy

### Phase A — Immediate (No New Dependencies)

| Task | Fields | Effort |
|---|---|---|
| Big 4 auditor flag | F10 — Auditor name check | < 1 hour |
| ICFR attestation flag | F10 — Auditor ICFR field | < 1 hour |
| Subsidiary count + foreign jurisdictions | F11 — Subsidiaries list | < 1 hour |
| Revenue growth, gross margin, operating margin | F1 — Income statement XBRL | < 2 hours |
| Current ratio, debt-to-equity | F2 — Balance sheet XBRL | < 2 hours |
| Free cash flow | F3 — Cash flow XBRL | < 2 hours |

### Phase B — Short-Term (Keyword-Based NLP)

| Task | Fields | Effort |
|---|---|---|
| R&D keyword scoring | F9 — Business Description | 1-2 days |
| Risk factor classification (keyword pass) | F4 — Risk Factors | 1-2 days |
| Legal structural extraction (case counting, monetary amounts) | F6 — Legal Proceedings | 1-2 days |
| Cybersecurity posture keywords | F7 — Cybersecurity (Item 1C) | 1 day |
| Controls weakness detection (keywords) | F8 — Controls (Item 9A) | 1 day |

### Phase C — Medium-Term (ML/AI NLP)

| Task | Fields | Effort |
|---|---|---|
| Zero-shot risk factor classification (BART-MNLI) | F4 — Risk Factors | 3-5 days |
| MD&A sentiment + forward-looking analysis | F5 — MD&A (Item 7) | 3-5 days |
| Train scikit-learn classifier from labeled data | F4 — Risk Factors | 5-10 days (after ~100 labeled examples) |

### Not Recommended for Phase 1

| Field | Reason |
|---|---|
| F14 — Item 1B (Unresolved Staff Comments) | Almost always "None" |
| F17 — Item 10 (Governance) | Usually defers to proxy statement, not in 10-K text |
| F18 — Item 11 (Compensation) | Usually proxy reference |
| F19 — Item 13 (Related Transactions) | Usually proxy reference |
| F20 — Item 16 (10-K Summary) | New requirement, signal value unclear |
| Financial Notes deep-dive | Too complex and unstructured for automated extraction |
