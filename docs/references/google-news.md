# Google News RSS — Source Reference

## Source
**Library**: `pygooglenews` Python package (Google News RSS feed)  
**Auth**: None  
**Collector**: `GoogleNewsCollector` in `src/collectors/google_news.py`  
**Limit**: 20 most recent articles per query

## What We Collect

### Raw Fields (`raw.entries[]`, up to 20)
| Field | Type | Notes |
|---|---|---|
| `title` | string | Article headline |
| `source` | dict | `{ "title": publisher name, "href": publisher URL }` |
| `published` | string | RFC 2822 date |
| `link` | string | Google News redirect URL |
| `summary` | string | HTML snippet (often just related article links, not full text) |

### Summary Fields (`summary`)
| Field | Type | Notes |
|---|---|---|
| `article_count` | int | Number of articles returned |
| `articles[]` | list[dict] | List of {title, source, published, link, snippet} |

## Scorecard Mapping

| Scorecard Field | Category | Weight | Source Data | Ready? |
|---|---|---|---|---|
| **News Sentiment** | Responsiveness | 15% | title + snippet | Needs sentiment scoring |
| **Quality Sentiment** | Quality | 20% | articles filtered for quality keywords | Needs classification + sentiment |
| **Recall Events** | Quality | 20% | articles scanned for recall keywords | Needs keyword detection |
| **ISO Certifications** | Quality | 20% | articles scanned for cert announcements | Needs keyword detection |
| **Sanctions Check** | Compliance | 15% | articles scanned for sanctions keywords | Needs keyword detection |
| **ESG Signals** | Compliance | 15% | articles scanned for ESG keywords | Needs keyword detection |
| **Dispute / Lawsuit Signal** | Responsiveness | 15% | articles scanned for legal keywords | Needs keyword detection |

## Strategy

### Architecture: Two-Stage Pipeline

```
Article title + snippet
        │
        ▼
Stage 1: Topic Classification
  (which scorecard categories apply?)
  ┌──────┬──────┬──────┬──────┬──────┬──────┐
  │Recall│Quality│ Legal│Sanctions│ ESG  │Finance│
  └──────┴──────┴──────┴──────┴──────┴──────┘
        │ (one article can match multiple)
        ▼
Stage 2: Sentiment Scoring
  (positive / negative / neutral per article)
        │
        ▼
Aggregate: category counts + average sentiment per category
```

### Stage 1: Classification

**Limitation**: Google News RSS only returns article title and a short HTML snippet (usually just links to other versions). We don't get full article text. This means classification relies primarily on the **title**.

**Primary approach — keyword-based (deterministic, no ML):**
Define keyword sets per category, score title + snippet:

| Category | Primary Keywords | Secondary Keywords |
|---|---|---|
| **Recall** | recall,召回, defect, contamination, safety, FDA recall, NHTSA | faulty, malfunction, hazard, withdraw |
| **Quality** | quality award, certification, ISO 9001, Six Sigma, TQM | best-in-class, quality metrics |
| **Legal / Dispute** | lawsuit, litigation,settlement, class action, DOJ, SEC, subpoena, fine, penalty | alleged, accused, investigation |
| **Sanctions** | sanction, OFAC, embargo, trade restriction, export control, BIS | sanctioned entity, restricted party |
| **ESG** | ESG, sustainability, carbon, net zero, diversity, DEI, environmental | greenhouse gas, renewable, social responsibility |
| **Financial** | earnings, revenue, profit, contract award, guidance, dividend, share buyback | quarterly results, beating estimates |

**Classification rule**: An article matches a category if title contains ≥1 primary keyword OR ≥2 secondary keywords. Multiple categories allowed per article.

**Why keyword-based first**: Titles are short (5-20 words). Zero-shot classifiers on such short text are unreliable. Keywords give deterministic, auditable results. Upgrade to ML only if we start fetching full article text.

**Upgrade path — zero-shot classification:**
If we add full article text fetching (via newspaper3k or similar):
1. Use `facebook/bart-large-mnli` to classify each article into categories
2. Chunk long articles into 1024-token segments, classify each, aggregate
3. Once 200+ human-labeled articles exist → train **scikit-learn TF-IDF + LinearSVC** for cheaper inference

### Stage 2: Sentiment

**Approach — VADER (deterministic, no GPU):**
- `pip install vaderSentiment`
- Score each article's title + snippet for compound sentiment (-1 to +1)
- Aggregate per category and overall

**Why VADER**: Works well on short social-media-style text (titles, snippets). Fully deterministic. No training data needed.

**Scorecard scoring:**
```
News Sentiment = average(compound_scores) mapped to 0-100
Quality Sentiment = average(compound_scores of articles in "Quality" bucket) mapped to 0-100
```

### Category-Specific Scoring

| Category | Scorecard Field | Scoring Logic |
|---|---|---|
| Recall | Recall Events | Binary: ≥1 recall article → flag + severity from keyword density |
| Quality | Quality Sentiment | VADER sentiment on quality-tagged articles |
| Legal | Dispute/Lawsuit Signal | Binary: ≥1 legal article → flag; severity from keyword strength |
| Sanctions | Sanctions Check | Binary: ≥1 sanctions article → flag |
| ESG | ESG Signals | Volume of ESG articles as % of total → ESG activity score |
| Financial | *(indirect — feeds other categories)* | Used for context, not direct scoring |
| (all) | News Sentiment | VADER aggregate across all articles |

### Tool Summary

| Task | Primary Tool | Fallback | GPU Needed |
|---|---|---|---|
| Topic classification | Keyword matching (deterministic) | zero-shot BART-MNLI | No (for keywords) |
| Sentiment | VADER | TextBlob | No |
| Full article fetch *(future)* | `newspaper3k` or `trafilatura` | — | No |

## Future Considerations
- Add full article text fetching for better classification accuracy
- Replace keyword classifier with zero-shot or TF-IDF once labels exist
- Integrate GDELT Project (Phase 2) for richer news data with built-in tone scores
- Monitor article volume per category over time for trend detection
