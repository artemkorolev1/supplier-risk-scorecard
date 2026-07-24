# USAspending.gov — Source Reference

## Source
**API**: https://api.usaspending.gov/api/v2  
**Auth**: None  
**Collector**: `USAspendingCollector` in `src/collectors/usa_spending.py`

## What We Collect

### Recipient Info (`raw.recipient`)
| Field | Type | Notes |
|---|---|---|
| `recipient_name` | string | e.g. "LOCKHEED MARTIN CORPORATION" |
| `recipient_level` | string or null | |
| `uei` | string or null | Unique Entity Identifier |
| `duns` | string or null | DUNS number |

### Awards List (`raw.awards`, up to 100)
| Field | Type | Notes |
|---|---|---|
| `Award ID` | string | Unique award identifier |
| `Recipient Name` | string | Award-level recipient entity |
| `Funding Agency` | string | e.g. "Department of Defense" |
| `Awarding Agency` | string | |
| `Total Obligation` | float or null | Dollar amount obligated |
| `naics_code` | string | 6-digit NAICS code |
| `Period of Performance Current End Date` | string or null | ISO date |

## Current Summary Fields
| Field | Type | Derivation |
|---|---|---|
| `total_obligations` | float | Sum of all Total Obligation |
| `contract_count` | int | Count of awards |
| `active_count` | int | Awards with end_date >= now |
| `completed_count` | int | Awards with end_date < now |
| `unique_agencies` | list[string] | Unique Funding Agency values |
| `unique_agency_count` | int | |
| `unique_naics_codes` | list[string] | Unique NAICS codes |
| `unique_naics_count` | int | |

## Scorecard Mapping

| Scorecard Field | Category | Weight | Source Data | Ready? |
|---|---|---|---|---|
| **Federal Contract Value** | Strategic Value | 15% | `total_obligations`, `contract_count` | ✅ Numeric |
| **Federal Price Compliance** | Cost | 15% | `total_obligations` vs NAICS benchmarks | Needs benchmarks |
| **Contract Adherence** | Compliance | 15% | active/completed ratio | ✅ Numeric |

## Strategy

All USAspending data is already structured and numeric. No text analysis, summarization, or NLP needed.

### Federal Contract Value (ready)
**Score**: `total_obligations` normalized across suppliers, or raw dollar amount with percentile ranking.

**Logic**:
- Higher total federal obligations → higher strategic value score
- Can be normalized as: `log(total_obligations) / max(log(obligations)) * 100`

### Contract Adherence (ready)
**Score**: Ratio of completed to total contracts.

**Logic**:
- `adherence_ratio = completed_count / contract_count`
- High ratio (most contracts completed past end date) → positive compliance signal
- Low ratio (many active contracts) → could mean long-running programs, not necessarily bad
- Refine: weight by obligations — large active contracts matter more than small ones

### Federal Price Compliance (needs external benchmarks)
**Goal**: Determine if the supplier's contract pricing is competitive.

**Challenge**: We need industry benchmarks per NAICS code to compare against.

**Approach**:
1. Aggregate `total_obligation` per NAICS code for this supplier
2. Fetch or store historical averages per NAICS (from USAspending aggregate endpoints)
3. Score = how far above/below the NAICS average the supplier's pricing falls
4. Simple version: flag contracts that are >2x the NAICS average

**Not yet implemented**: Relies on Phase 2 data or a separate aggregation step to compute NAICS benchmarks from USAspending's bulk data.

## Tool Summary

| Task | Tool | GPU Needed |
|---|---|---|
| Numeric aggregation | Python built-ins + pandas | No |
| NAICS benchmarking *(future)* | USAspending aggregate API + pandas | No |
| Score calculation | Python math | No |

## Comparison with Other Sources

USAspending is the **only source that needs zero NLP** — all data is numeric or categorical. It feeds 3 scorecard fields directly (1 in Strategic Value, 1 in Cost, 1 in Compliance) with no text transformation step.

Its main limitation is coverage: only works for federal contractors (not private companies or non-US suppliers). For non-federal suppliers, these 3 fields remain empty.
