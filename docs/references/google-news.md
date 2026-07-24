# Google News RSS — Reference Card

## 1. Goal

We are a supply chain management team building a Supplier External Risk Scorecard. Our job is to assess potential and existing suppliers using only free public data — no paid subscriptions, no internal ERP access.

This card documents what the **Google News RSS** feed tells us about what's being said about a supplier in the media and how it helps identify risks before they become problems.

### Supplier Risk Categories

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

**Google News can help with:** R2 (operational — quality/recall), R5 (compliance — sanctions/ESG), R6 (reputation), R7 (cybersecurity — breach news), R8 (strategic — certifications/announcements)
**Google News cannot help with:** R1 (financial depth), R3 (concentration), R4 (geopolitical) — these need structured data sources

---

## 2. Source Overview

### What It Provides

| Aspect | Detail |
|---|---|
| **Data type** | Recent news article headlines, publisher, publication date, and a short HTML snippet |
| **Companies covered** | Any with recent news coverage (no company is too small) |
| **Update frequency** | Real-time (feed returns latest articles at time of query) |
| **History** | Typically last 30 days only — no historical archive access |
| **Cost** | Free (via `pygooglenews` — unofficial Google News RSS wrapper) |
| **Auth** | None — no API key |
| **Library** | `pygooglenews` |
| **Limit** | 20 most recent articles per query (configurable) |
| **Current collector** | `GoogleNewsCollector` in `src/collectors/google_news.py` |

### Key Limitations

- **Titles only, not full articles** — the RSS feed returns a headline and a short HTML snippet (usually just links to other sources, not article body text). Deep analysis is impossible
- **Shallow history** — only ~30 days of articles. No trend analysis or historical comparison
- **Noisy** — irrelevant articles often surface (e.g. a company with a generic name like "Global Tech" returns many false positives)
- **Unofficial API** — `pygooglenews` scrapes Google News RSS. Google could break the format with no notice
- **No sentiment scoring built-in** — raw text only; we must add VADER or similar
- **Not structured** — no dollar amounts, no codes, no dates you can rely on for calculations (dates are in RFC 2822 format)

---

## 3. Available Data

### Metadata

| Field | Source in API | Description |
|---|---|---|
| `title` | `entry.title` | Article headline |
| `published` | `entry.published` | RFC 2822 date string |
| `link` | `entry.link` | Google News redirect URL |
| `source` | `entry.source.title` | Publisher name (e.g. Reuters, Bloomberg, local news) |

### Data Fields

**HIGH value** — Direct signal for critical risk categories

| # | Field | Source in API | Type | Risks Addressed | Value | Effort |
|---|---|---|---|---|---|---|
| G1 | **Title** | `entry.title` | String (headline) | R2 Operational (recalls, quality), R5 Compliance (legal, sanctions), R6 Reputational, R7 Cybersecurity, R8 Strategic | **HIGH** (5 risks) | Medium (NLP) |
| G2 | **Snippet** | `entry.summary` | HTML string | Same as G1 — supplements title with ~50 more characters of context | **MEDIUM** | Medium (NLP) |
| G3 | **Source / Publisher** | `entry.source.title` | String | Determines credibility — major outlets (Reuters, AP) are more reliable than unknown blogs | **LOW** | Low |
| G4 | **Published date** | `entry.published` | RFC 2822 | Recency — older articles may have been resolved. Used for freshness scoring | **LOW** | Low |

### Derived Signals (Computed from G1-G4)

| Signal | Method | Risks | Value |
|---|---|---|---|
| **Recall event flag** | Keyword match on title: "recall", "defect", "safety", "FDA", "NHTSA" | R2 Operational | **HIGH** — binary flag for quality failures |
| **Legal/dispute flag** | Keyword match: "lawsuit", "settlement", "DOJ", "SEC", "subpoena", "fine" | R5 Compliance, R6 Reputational | **HIGH** — direct legal exposure indicator |
| **Sanctions flag** | Keyword match: "sanction", "OFAC", "embargo", "BIS" | R5 Compliance | **HIGH** — regulatory action signal |
| **ESG activity signal** | Keyword match: "ESG", "sustainability", "carbon", "net zero", "DEI" | R5 Compliance, R6 Reputational | **MEDIUM** — shows ESG posture |
| **Cyber breach flag** | Keyword match: "breach", "ransomware", "data leak", "cyberattack" | R7 Cybersecurity | **HIGH** — direct incident reporting |
| **Certification flag** | Keyword match: "ISO 9001", "ISO 27001", "certification", "awarded" | R8 Strategic | **MEDIUM** — quality/system maturity indicator |
| **News sentiment score** | VADER compound score on title + snippet | R6 Reputational | **MEDIUM** — aggregate sentiment trend |
| **Financial context** | Keyword match: "earnings", "revenue", "contract award", "guidance" | R1 Financial (supplementary) | **LOW** — not reliable enough for scoring, but useful context |

---

## 4. Risk → Data Mapping

For each risk category, which Google News data fields and signals help identify it.

### R1 — Financial Risk

**Google News provides weak supplementary signal only.**

| Signal | Why It Helps | Value |
|---|---|---|
| Financial keywords (earnings, revenue, guidance) | Can surface major financial events like profit warnings or contract wins before SEC filings catch up | LOW — too shallow for scoring, use as context flag |

### R2 — Operational Risk

| Signal | Why It Helps | Value |
|---|---|---|
| Recall event flag | A product recall or safety defect is the strongest leading indicator of operational problems | HIGH |
| Quality certification flag | ISO 9001 or industry-specific cert announcements signal process maturity | MEDIUM |
| Quality sentiment | VADER sentiment on articles flagged with quality keywords | MEDIUM |

### R3 — Concentration / Capacity Risk

**Google News does not provide data for this risk category.**

### R4 — Geopolitical / Environmental Risk

**Google News does not provide reliable data for this risk category.** News about plant closures in specific regions can be detected but requires geo-tagging that isn't available from titles alone.

### R5 — Compliance / Legal Risk

| Signal | Why It Helps | Value |
|---|---|---|
| Legal/dispute flag | Lawsuits, regulatory fines, government investigations surfaced in news | HIGH |
| Sanctions flag | OFAC sanctions, export restrictions, BIS entity list additions | HIGH |
| ESG activity flag | Environmental violations, labor practices, diversity controversies | MEDIUM |

### R6 — Reputational Risk

| Signal | Why It Helps | Value |
|---|---|---|
| Legal/dispute flag | High-profile litigation or scandal in news media | HIGH |
| News sentiment score | Aggregate VADER score across all articles. Sustained negative sentiment = reputational damage | MEDIUM |
| ESG activity flag | Negative ESG coverage (pollution, labor abuse) damages brand | MEDIUM |
| Cyber breach flag | Data breaches in the news create reputational damage | MEDIUM |

### R7 — Cybersecurity / Data Risk

| Signal | Why It Helps | Value |
|---|---|---|
| Cyber breach flag | Ransomware attack, data leak, or system compromise reported in news | HIGH — direct evidence of security incidents |
| Recall event flag | Some recalls are due to cybersecurity flaws in connected products | LOW — indirect signal |

### R8 — Contractual / Strategic Risk

| Signal | Why It Helps | Value |
|---|---|---|
| Certification flag | ISO 27001 (security), ISO 9001 (quality), or other certs show strategic maturity | MEDIUM |
| Legal/dispute flag | Contract disputes, termination notices | MEDIUM |
| Financial context | Major contract wins or losses visible in news before earnings reports | LOW |

---

## 5. Processing Strategy

### Phase A — Immediate (Keyword Classification)

| Task | Signals | Effort |
|---|---|---|
| Implement keyword-based topic classifier | All flags (recall, legal, sanctions, ESG, cyber, cert, financial) | 1-2 days |
| Add VADER sentiment scorer | News sentiment score | 1 day |
| Wire into scorecard: binary flags for recall, legal, sanctions, cyber | R2, R5, R6, R7 | 1 day |

### Phase B — Short-Term (Refinements)

| Task | Signals | Effort |
|---|---|---|
| Publisher credibility weighting (major outlets score higher) | G3 — Source | 1 day |
| Dedup similar articles across multiple outlets | Title cosine similarity | 1 day |
| Trend tracking: article volume over time per category | All signals | 1 day |

### Phase C — Medium-Term (Full Article Fetching)

| Task | Signals | Effort |
|---|---|---|
| Add `newspaper3k` or `trafilatura` for full article text | All signals — much better classification | 2-3 days |
| Replace keyword classifier with zero-shot BART-MNLI | All signals — higher accuracy | 3-5 days |
| Train scikit-learn classifier with labeled articles | All signals — cheaper inference | 5-10 days (after ~200 labels) |

### Limitations We Cannot Fix

| Limitation | Why It Won't Change |
|---|---|
| Only 30 days of history | Google News RSS returns recent articles only. For historical data, we'd need GDELT Project (Phase 2) |
| Noisy results | Generic company names will always return irrelevant articles. Title-level filtering is the best we can do |
| No financial depth | Newspaper3k can fetch full articles but most are behind paywalls. Free text is still limited |
