# Supplier External Risk Scorecard — Project Handoff

## Concept

A cloud-deployed tool that aggregates **free public APIs** to produce a supplier risk scorecard using **only external data** — no internal ERP, no paid subscriptions. A supply chain manager types a supplier name and gets a structured risk portfolio with scores across 6 categories, each score backed by a live public data source URL.

## 13 Confirmed-Working External APIs

| # | Source | Auth | What It Gives | Best For |
|---|--------|------|---------------|----------|
| 1 | **USAspending.gov** | None | Federal contract awards, obligations, NAICS codes, agency breakdown | Contract dependency, financial risk |
| 2 | **SEC EDGAR EFTS** | None (User-Agent required) | 10-K full-text search — risk disclosures, legal proceedings, R&D | Disclosure risk, regulatory |
| 3 | **Google News RSS** | None | 100 articles/query on any supplier | Real-time events, recalls, sentiment |
| 4 | **GDELT Project** | None | Global news events with geo-tags, tone scores, severity | Disruption monitoring, sentiment |
| 5 | **Wikidata** | None | Revenue (P2139), employees (P1128), industry (P452), HQ (P159), certifications (P1454), sanctions (P2445) | Strategic value, company profile |
| 6 | **Wikipedia** | None | Full company text summaries, infobox data | Company background |
| 7 | **Open-Meteo** | None | 7-day forecast, precipitation, temperature at any lat/lng | Weather risk |
| 8 | **NOAA/NWS** | None | Severe weather alerts, hurricane warnings | Weather risk |
| 9 | **World Bank** | None | LPI (logistics performance), GDP, trade indicators by country | Country-level risk |
| 10 | **FRED (St. Louis Fed)** | Optional key | CPI, industrial production, capacity utilization | Macro economic risk |
| 11 | **BLS** | Free key required | PPI by industry, employment, wages | Cost trend, labor risk |
| 12 | **Census Bureau** | Free key required | Manufacturing shipments, retail sales, inventories | Industry health |
| 13 | **Eurostat** | None | EU consumer confidence, economic indicators | EU supplier context |

## Scorecard Template — External Fields Only

### Category 1: Delivery (20%)
- ❌ On-Time Delivery % — *no external signal*
- ❌ Lead Time — *no external signal*
- ❌ Lead Time Variability — *no external signal*
- ❌ Fill Rate — *no external signal*
- ⚠️ Proxy signals available (FRED industrial production, BLS PPI volatility, Census shipments-to-inventory)

### Category 2: Quality (20%)
- ✅ ISO Certifications — Wikidata property P1454
- ✅ Recall Events — Google News search
- ✅ Quality News Sentiment — GDELT AvgTone + Google News
- ✅ 10-K Quality Concerns — SEC EDGAR

### Category 3: Cost (15%)
- ✅ Industry PPI Trend — BLS PPI
- ✅ TCO by Country — FRED CPI + World Bank LPI
- ✅ Federal Price Compliance — USAspending (fed contractors only)
- ❌ Payment Terms — *no external signal*

### Category 4: Compliance (15%)
- ✅ Contract Adherence — USAspending (fed contractors)
- ✅ Sanctions Check — Wikidata + OFAC
- ✅ Regulatory/Legal — SEC EDGAR 10-K
- ✅ ESG Signals — Wikidata + GDELT
- ❌ SLA Adherence — *no external signal*

### Category 5: Responsiveness (15%)
- ✅ News Sentiment — GDELT AvgTone + Google News
- ✅ Dispute/Lawsuit Signal — Google News + SEC EDGAR
- ❌ RFQ Response Time — *no external signal*

### Category 6: Strategic Value (15%)
- ✅ Revenue — Wikidata P2139
- ✅ Employees — Wikidata P1128 + Wikipedia
- ✅ Federal Contract Value — USAspending
- ✅ R&D/Innovation Signal — SEC EDGAR 10-K

**Weighted fill rate: ~65%** (17 of 24 fields, 3 more with weak proxies)

## Architecture (from research worker)

```
13 APIs → Dagster Collectors → Normalizers → PostgreSQL → FastAPI → Streamlit Dashboard
                                               ↓
                                        LangGraph Scoring Engine
                                        (weighted category scores 0-100)
                                               ↓
                                        JSON output per supplier
                                        + evidence trail per field
```

## Recommended Tech Stack
- **Orchestration**: Dagster (asset-based, one asset per API)
- **Scoring agent**: LangGraph (conditional branching, tool-calling per category)
- **Backend**: FastAPI
- **Storage**: PostgreSQL + pgvector
- **Dashboard**: Streamlit
- **Deployment**: GCP Cloud Run (serverless)
- **NLP**: spaCy (keyword extraction), optional BERT for sentiment

## Build Phases

| Phase | What | Sources | Time |
|-------|------|---------|------|
| **1** | MVP+: collectors + normalizers + DB + dashboard | 6 sources: USAspending, SEC EDGAR, Google News, Wikidata, Wikipedia, GDELT | 2 weeks |
| **2** | Economic indicators | Add Open-Meteo, NOAA, World Bank, FRED, BLS, Census, Eurostat | 1 week |
| **3** | LangGraph scoring + NLP upgrades | Replace manual scoring with agent pipeline | 1 week |
| **4** | Production | Monitoring, auto-discovery, scheduled reports, open-source | 1 week |

## Competitive Landscape

| Platform | Price | Our Angle |
|----------|-------|-----------|
| Resilinc | $50-250K/yr | We're free, transparent |
| Interos | $100-500K/yr | We're free, every score links to source |
| Everstream | $75-300K/yr | We're free, no black-box |
| D&B | $15-100K/yr | We're free, broader coverage |
| **Our tool** | **$0** | **Only zero-cost external scorecard** |

## Open Questions for Next Chat
1. Should we use Streamlit or build a React frontend?
2. Host on GCP vs Fly.io vs Railway vs local-first?
3. Open-source from day 1 or build privately first?
4. Name the tool?
5. Should MVP be 6 sources or can we start with 3 and add fast?
