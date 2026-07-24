# Supplier External Risk Scorecard

## The Problem

Supply chain risk management is dominated by expensive enterprise platforms
that cost $50K–$500K per year — Resilinc, Interos, Everstream, D&B. Small
and mid-size companies can't afford them, so they either rely on manual
spreadsheet tracking or blind trust in suppliers.

Even the paid platforms are black boxes — you get a score with no way to
verify it. There's no transparent, low-cost alternative.

## Existing Solutions

| Platform | Price | Our Take |
|----------|-------|----------|
| Resilinc | $50–250K/yr | Expensive, proprietary data |
| Interos | $100–500K/yr | Black-box scoring |
| Everstream | $75–300K/yr | No transparency into methodology |
| D&B Supplier Risk | $15–100K/yr | Limited free tier |
| Spreadsheets | Free | Manual, stale, error-prone |

None of them let you drill into a score and see the exact public-data
source it came from.

## What We're Building

A tool that produces a **supplier risk scorecard using only free public
government APIs**. No paid subscriptions, no internal ERP data. Type a
supplier name and get a structured risk profile across 6 categories —
Delivery, Quality, Cost, Compliance, Responsiveness, and Strategic Value —
with every score backed by a live data source URL.

Target users: supply chain managers at mid-market companies, procurement
teams, and anyone who needs quick supplier vetting without a budget for
enterprise tools.

## Phased Approach

### Phase 1 — Core (3 sources)
Prove the concept with three high-signal government/news sources. Build
collectors, extract relevant fields, and produce a scorecard output.

**Sources:** USAspending.gov, SEC EDGAR (10-K full-text search), Google News RSS

### Phase 2 — Expand Coverage
Add economic indicators and company intelligence sources to fill gaps
in the Delivery and Cost categories.

**Sources (not final):** Wikidata, Wikipedia, GDELT, World Bank, FRED,
BLS, Census Bureau, Open-Meteo, NOAA, Eurostat

### Phase 3 — Production
Hardening, user interface, scheduled reports, deployments.

## Tech Stack

- **Language**: Python 3
- **Core libraries**: httpx (API calls), spaCy (entity/keyword extraction), pandas (data shaping)
- **Storage**: TBD during Phase 1 (likely PostgreSQL)
- **Interface**: TBD (Streamlit, web UI, or API-first)
- **Deployment**: TBD

Stack decisions are evolutionary — we start with scripts and add
infrastructure as the shape of the tool becomes clear.

## Competitive Angle

**Free + transparent.** Every score in our report links to the exact public
data source it came from. No black box, no license fees.

## Scorecard Overview

Each supplier gets scored 0-100 in 6 weighted categories:

| Category | Weight | Phase 1 Coverage |
|----------|--------|-----------------|
| Quality | 20% | 3 of 4 fields (recalls, sentiment, 10-K concerns) |
| Compliance | 15% | 2 of 4 (contract adherence, legal/regulatory) |
| Responsiveness | 15% | 2 of 3 (news sentiment, dispute signals) |
| Strategic Value | 15% | 3 of 4 (revenue, fed contract value, R&D) |
| Cost | 15% | 1 of 4 (fed price compliance) |
| Delivery | 20% | 0 of 4 (needs economic indicators) |

Phase 1 fills **11 of 24 fields (46%)** with these 3 sources alone.
Additional sources in Phase 2 push coverage toward 65%+.
