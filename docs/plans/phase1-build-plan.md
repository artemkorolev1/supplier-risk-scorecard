# Phase 1 — Implementation Plan

## Scope

Three data sources → 11 scorecard fields filled → scoring output for a
given supplier name.

## What We're Building

A pipeline that takes a supplier name, collects data from 3 sources,
extracts relevant signals, and produces a structured risk scorecard.

## Build vs Borrow

### USAspending Collector

**What we need:** Query contract awards, obligations, NAICS codes for a
supplier by name or DUNS/EIN.

**Borrow:** [`codeforamerica/usa_spending_python`](https://github.com/codeforamerica/usa_spending_python)
(BSD-3-Clause) — official Python API wrapper. Has client scaffolding for
contract/award lookups. We wrap this in our collector.

**Build ourselves:** The supplier name → DUNS resolution (USAspending
identifies by DUNS, not name, so we need a name-search step), field
extraction logic (pulling obligations, contract counts, agency breakdown),
and caching layer.

---

### SEC EDGAR Collector

**What we need:** Search 10-K filings for a company, extract revenue,
legal proceedings, risk factors, R&D mentions, employee count.

**Borrow:** [`dgunning/edgartools`](https://github.com/dgunning/edgartools)
(MIT) — best option. Parses XBRL financials, filing-type routing,
returns structured dataframes. Can extract revenue (Item 6), business
description (Item 1), legal proceedings (Item 3).

Also: [`areed1192/python-sec`](https://github.com/areed1192/python-sec)
(MIT) — simpler query/parse pattern for filing metadata if edgartools
is overkill.

**Build ourselves:** Keyword extraction from Risk Factors (Item 1A) —
search for quality concerns, legal risk, R&D mentions. Normalize XBRL
revenue figures into a consistent field. Score derivation logic.

---

### Google News Collector

**What we need:** Fetch recent articles about a supplier, extract sentiment
signal, flag recall/legal/disruption events.

**Borrow:** Google News RSS is just an HTTP GET to
`https://news.google.com/rss/search?q=<supplier>`. No library needed.

**Build ourselves:** RSS parser → article text extractor → keyword matcher
for event types (recall, lawsuit, disruption, layoff, etc.). Sentiment
heuristic (positive/negative article count ratio).

---

### Scoring Engine

**What we need:** Combine signals from all 3 collectors into weighted
category scores 0-100, output the scorecard.

**Borrow:** [`open-risk/openRiskScore`](https://github.com/open-risk/openRiskScore)
(open-source) — Python framework for expert-based and statistical risk
scoring. Has rules + stats blend architecture.

**Architecture reference:** [`ossf/scorecard`](https://github.com/ossf/scorecard)
(Apache-2.0) — their approach of converting many binary/graded checks into
a single weighted score is directly portable.

**Build ourselves:** The specific scoring rules per field (how many contract
violations = high risk, what revenue threshold = stable, etc.). The
weighting scheme. The evidence URL linking.

---

### Entity Resolution (Phase 1 minimal, Phase 2 critical)

**What we need:** Match a supplier name across all 3 sources consistently.

**Phase 1:** Manual name matching — we'll handle simple name variants in
code. Good enough for MVP.

**Phase 2 candidate:** [`Splink`](https://github.com/moj-analytical-services/splink)
or `dedupe` for probabilistic matching when we add more sources.

---

## Scorecard Fields Per Source

### USAspending fills:
| Field | Signal | How |
|-------|--------|-----|
| Federal Price Compliance | Contract value vs industry avg | Compare obligations to NAICS peers |
| Contract Adherence | Past performance scores | USAspending performance ratings |
| Federal Contract Value | Total obligations, contract count | Direct query |

### SEC EDGAR fills:
| Field | Signal | How |
|-------|--------|-----|
| Quality Concerns | 10-K Risk Factors section | Keyword search for quality/defect mentions |
| Regulatory/Legal | Item 3 — Legal Proceedings | Extract case counts, materiality |
| Revenue | Item 6 — Selected Financial Data | XBRL parse via edgartools |
| Employees | Item 1 — Business description | Text extraction |
| R&D / Innovation | Item 1 — R&D spending mentions | Keyword + XBRL (R&D expense) |
| Disputes/Lawsuits | Item 3 + Risk Factors | Combined from legal section |

### Google News fills:
| Field | Signal | How |
|-------|--------|-----|
| Recall Events | News article count on recall/disruption | Keyword pattern match |
| Quality Sentiment | Ratio of positive vs negative articles | Heuristic sentiment |
| News Sentiment | Same as quality sentiment | Same pipeline |
| Dispute Signal | Lawsuit/dispute article count | Keyword match |

---

## Build Order

1. **USAspending collector** — simplest API, quick win
2. **SEC EDGAR collector** — most complex, highest signal density
3. **Google News collector** — simple fetch + keyword match
4. **Scoring engine** — combine all 3 into scorecard output
5. **CLI entry point** — `python scorecard.py "Supplier Name"` → JSON scorecard

---

## What Phase 1 Delivers

After this phase: running `python scorecard.py "Lockheed Martin"` produces
a structured risk profile with 11 fields scored, each with an evidence
source URL. Total ~46% scorecard coverage.
