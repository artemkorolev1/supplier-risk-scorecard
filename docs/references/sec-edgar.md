# SEC EDGAR — Source Reference

## Source
**Library**: `edgar` Python package (uses SEC EDGAR full-text search)  
**Auth**: User-Agent identity string  
**Collector**: `SECEdgarCollector` in `src/collectors/sec_edgar.py`

## What We Collect

### Raw Fields (`raw`)
| Field | Type | Source |
|---|---|---|
| `cik` | int | Central Index Key |
| `company_name` | string | |
| `tickers` | list[string] or null | Stock ticker symbols |
| `sic` | string or null | Standard Industrial Classification |
| `industry` | string or null | Industry description |
| `filing_date` | string | 10-K filing date |
| `period_of_report` | string | Fiscal year end date |
| `risk_factors` | string or null | Full text of Item 1A (Risk Factors) |
| `business_description` | string or null | Full text of Item 1 (Business) |
| `legal_proceedings` | string or null | Full text of Item 3 (Legal Proceedings) |
| `items` | list[string] | All item headers in the filing |

### Summary Fields (`summary`)
| Field | Type | Derivation |
|---|---|---|
| `revenue` | float or null | Extracted from financials |
| `net_income` | float or null | Extracted from financials |
| `filing_date` | string | |
| `legal_case_count` | int | Count of "v." / "vs." / "versus" markers in legal text |
| `risk_factors` | string or null | Full text |
| `business_description` | string or null | Full text |
| `legal_proceedings` | string or null | Full text |

## Scorecard Mapping

| Scorecard Field | Category | Weight | Source Data | Ready? |
|---|---|---|---|---|
| **Revenue** | Strategic Value | 15% | `summary.revenue` | ✅ Numeric |
| **R&D / Innovation Signal** | Strategic Value | 15% | `raw.business_description` | Needs extraction |
| **10-K Quality Concerns** | Quality | 20% | `raw.risk_factors` | Needs summarization |
| **Regulatory / Legal** | Compliance | 15% | `raw.legal_proceedings`, `legal_case_count` | Needs NLP |
| **Dispute / Lawsuit Signal** | Responsiveness | 15% | `raw.legal_proceedings` | Overlaps with Legal |

## Strategy

### 1. R&D / Innovation Signal — from `business_description` (Item 1)

**Goal**: Score how much the supplier invests in R&D and innovation.

**Approach: keyword extraction + sentence-level scoring**
1. Define keyword groups with weights:
   - R&D spend: `"research and development"`, `"R&D"`, `"capitalized software"` → high weight
   - Innovation: `"patent"`, `"proprietary technology"`, `"innovation"` → medium weight
   - Product: `"new product"`, `"next generation"`, `"advanced"` → low weight
2. Scan `business_description` for sentences containing these keywords
3. Score = weighted count normalized by text length, mapped to 0-100

**Tools**: Python `re` for keywords (no ML needed), optionally **KeyBERT** for discovering emergent keywords beyond the predefined list

**Why not Sumy**: We need detection of specific concepts, not a general summary.

---

### 2. 10-K Quality Concerns — from `risk_factors` (Item 1A)

**Goal**: Identify and quantify quality-related risks in the disclosure.

**Approach: extractive summarization + classification (hybrid)**

**Phase A — Lightweight (Sumy)**
1. Run Sumy LexRank or LSA on `risk_factors` to produce a 5-sentence extractive summary
2. Store summary alongside full text for human review
3. Score quality concern level based on keyword density in top-ranked sentences

**Why Sumy here**: `risk_factors` can be 5000+ words of dense legal prose. An extractive summary surfaces the key topics without losing fidelity (unlike abstractive models that might hallucinate). LexRank is deterministic and needs no GPU.

**Phase B — Classification (zero-shot → scikit-learn)**
1. Use zero-shot classifier (`facebook/bart-large-mnli`) to label each sentence or paragraph as:
   - `quality / manufacturing / product safety`
   - `financial / accounting`
   - `regulatory / compliance`
   - `competitive / market`
   - `geopolitical / supply chain`
   - `other`
2. **Quality Concern score** = fraction of text classified as quality/manufacturing/safety + keyword frequency for defect/recall/warranty terms
3. Over time, collect labeled sentences → train a **scikit-learn TF-IDF + SVM** classifier for faster/cheaper inference

**Why zero-shot first**: No labeled data needed. BART-MNLI handles text up to 1024 tokens — chunk risk factors into paragraphs and aggregate.

**Why scikit-learn later**: Once ~100 labeled examples per class exist, TF-IDF + LinearSVC gives ~85-90% F1 at near-zero inference cost.

---

### 3. Regulatory / Legal + Dispute Signal — from `legal_proceedings` (Item 3)

**Goal**: Determine legal exposure level and dispute frequency.

**Challenge**: Legal text is structured differently from narrative text. Extractive summarization (Sumy) loses meaning because:
- Individual sentences lack context (who is suing whom, for what)
- Boilerplate language ("we are a party to litigation...") dominates
- Key details are scattered across multiple paragraphs

**Multi-approach strategy:**

**A. Structural extraction (primary)**
Parse the legal section for structured fields:
- Count case mentions by pattern: `"v."`, `"vs."`, `"versus"`, `"In re"`, `"matter of"`
- Extract monetary amounts near legal keywords: `$X million`, `$X billion`, `damages`, `fine`, `penalty`
- Detect remedy type: `"monetary"`, `"injunctive"`, `"remediation"`, `"compliance"`

**B. Abstractive summarization (experimental)**
Use **LED (Longformer-Encoder-Decoder, `allenai/led-base-16384`)** for abstractive summarization:
- Handles 16K tokens natively — enough for most Item 3 sections
- Generates a concise narrative summary of legal exposure
- **Caveat**: Requires GPU for inference, not deterministic (beam search sampling)

**C. Extractive fallback (always available)**
If no GPU available, use **Sumy LexRank** as a fallback with the understanding that:
- Output will be dominated by boilerplate
- Post-process to filter out sentences containing known boilerplate phrases
- Combine with keyword density for scoring

**Scoring:**
- **Legal severity score 0-100**: weighted combination of case_count + monetary_amount_max + remedy_type_weight
- **Dispute signal**: boolean — any active litigation beyond routine

---

## Tool Recommendation Summary

| Task | Primary Tool | Fallback | GPU Needed |
|---|---|---|---|
| R&D keyword detection | Python `re` + KeyBERT | — | No |
| Risk factor summary | Sumy (LexRank/LSA) | — | No |
| Risk factor classification | zero-shot BART-MNLI → scikit-learn SVM | Keywords only | For BART only |
| Legal structural extraction | Python `re` patterns | — | No |
| Legal abstractive summary | LED (Longformer) | Sumy LexRank | Yes (for LED) |

## Future Considerations
- Fine-tune a legal-domain LED on ~500 SEC filing summaries for better abstractive quality
- Train a multi-label classifier once 200+ labeled news articles exist
- Replace Sumy with LED for all summarization if GPU becomes available in pipeline
