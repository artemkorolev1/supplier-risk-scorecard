# Phase 1 — Scorecard Field Mapping (3 sources)

Which of the 24 scorecard fields can we fill with just USAspending,
SEC EDGAR, and Google News?

## Legend
- ✅ Fillable with this source
- ⚠️ Partial / weak proxy signal
- ❌ No external signal

---

## Category 1: Delivery (20%)

| Field | USAspending | SEC EDGAR | Google News | Result |
|-------|-------------|-----------|-------------|--------|
| On-Time Delivery % | ❌ | ❌ | ❌ | ❌ |
| Lead Time | ❌ | ❌ | ❌ | ❌ |
| Lead Time Variability | ❌ | ❌ | ❌ | ❌ |
| Fill Rate | ❌ | ❌ | ❌ | ❌ |

**Phase 1: 0/4** — Needs economic indicators (Phase 2).

---

## Category 2: Quality (20%)

| Field | USAspending | SEC EDGAR | Google News | Result |
|-------|-------------|-----------|-------------|--------|
| ISO Certifications | ❌ | ❌ | ⚠️ search | ⚠️ Google News can surface cert announcements |
| Recall Events | ❌ | ⚠️ 10-K risk disclosures | ✅ direct search | ✅ |
| Quality Sentiment | ❌ | ⚠️ MD&A tone | ✅ article volume | ✅ |
| 10-K Quality Concerns | ❌ | ✅ Risk Factors, Legal | ❌ | ✅ |

**Phase 1: 3/4**

---

## Category 3: Cost (15%)

| Field | USAspending | SEC EDGAR | Google News | Result |
|-------|-------------|-----------|-------------|--------|
| Industry PPI Trend | ❌ | ❌ | ❌ | ❌ (BLS Phase 2) |
| TCO by Country | ❌ | ❌ | ❌ | ❌ (World Bank Phase 2) |
| Federal Price Compliance | ✅ contract values | ❌ | ❌ | ✅ (fed suppliers only) |
| Payment Terms | ❌ | ❌ | ❌ | ❌ |

**Phase 1: 1/4**

---

## Category 4: Compliance (15%)

| Field | USAspending | SEC EDGAR | Google News | Result |
|-------|-------------|-----------|-------------|--------|
| Contract Adherence | ✅ past performance | ❌ | ❌ | ✅ |
| Sanctions Check | ❌ | ❌ | ⚠️ search | ⚠️ news search for OFAC/sanctions |
| Regulatory / Legal | ❌ | ✅ Legal Proceedings (Item 3) | ⚠️ | ✅ |
| ESG Signals | ❌ | ⚠️ sustainability disclosures | ⚠️ news | ⚠️ weak — better with Wikidata/GDELT |

**Phase 1: 2/4**

---

## Category 5: Responsiveness (15%)

| Field | USAspending | SEC EDGAR | Google News | Result |
|-------|-------------|-----------|-------------|--------|
| News Sentiment | ❌ | ❌ | ✅ | ✅ |
| Dispute / Lawsuit Signal | ❌ | ✅ Legal Proceedings | ✅ | ✅ |
| RFQ Response Time | ❌ | ❌ | ❌ | ❌ |

**Phase 1: 2/3**

---

## Category 6: Strategic Value (15%)

| Field | USAspending | SEC EDGAR | Google News | Result |
|-------|-------------|-----------|-------------|--------|
| Revenue | ❌ | ✅ 10-K (Item 6) | ❌ | ✅ |
| Employees | ❌ | ⚠️ 10-K (Item 1 — sometimes) | ❌ | ⚠️ not all 10-Ks disclose |
| Federal Contract Value | ✅ total obligations | ❌ | ❌ | ✅ |
| R&D / Innovation Signal | ❌ | ✅ Business Description (Item 1) | ❌ | ✅ |

**Phase 1: 3/4**

---

## Summary

| Category | Fields | Fillable | % |
|----------|--------|----------|---|
| 1. Delivery | 4 | 0 | 0% |
| 2. Quality | 4 | 3 | 75% |
| 3. Cost | 4 | 1 | 25% |
| 4. Compliance | 4 | 2 | 50% |
| 5. Responsiveness | 3 | 2 | 67% |
| 6. Strategic Value | 4 | 3 | 75% |
| **Total** | **24** | **11** | **46%** |

11 of 24 fields fillable with just these 3 sources. The remaining 13
need Phase 2 sources or have no external signal at all.
