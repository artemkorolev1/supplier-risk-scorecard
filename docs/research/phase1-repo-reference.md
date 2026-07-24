# Open-Source Research — Phase 1 Quick Reference

Key findings from the full research scan relevant to our 3-source MVP.

## USAspending

| Repo | License | What We Take |
|------|---------|-------------|
| [codeforamerica/usa_spending_python](https://github.com/codeforamerica/usa_spending_python) | BSD-3-Clause | Python API wrapper — contract/award lookup scaffolding |

## SEC EDGAR

| Repo | License | What We Take |
|------|---------|-------------|
| [dgunning/edgartools](https://github.com/dgunning/edgartools) | MIT | XBRL-to-dataframe parsing, filing-type routing, revenue extraction |
| [areed1192/python-sec](https://github.com/areed1192/python-sec) | MIT | Simpler query/parse for filing metadata |
| [sec-edgar/sec-edgar](https://github.com/sec-edgar/sec-edgar) | Apache-2.0 | Bulk download patterns (if needed) |

## Google News / Sentiment

| Repo | License | What We Take |
|------|---------|-------------|
| [robcamp-code/Financial-News-Sentiment-Analysis](https://github.com/robcamp-code/Financial-News-Sentiment-Analysis) | Open-source | Bag-of-words sentiment classification pattern |
| [sandesha21/Stock-Market-News-Sentiment-Analysis-and-Summarization](https://github.com/sandesha21/Stock-Market-News-Sentiment-Analysis-and-Summarization) | MIT | News NLP pipeline reference |

## Scoring Engine

| Repo | License | What We Take |
|------|---------|-------------|
| [open-risk/openRiskScore](https://github.com/open-risk/openRiskScore) | Open-source | Python scoring framework with expert rules + stats blend |
| [ossf/scorecard](https://github.com/ossf/scorecard) | Apache-2.0 | Weighted heuristic scoring architecture (conceptual) |

## Entity Resolution (Phase 2)

| Repo | License | What We Take |
|------|---------|-------------|
| [Splink](https://github.com/moj-analytical-services/splink) | MIT | Probabilistic record linkage for multi-source matching |
| [dedupe](https://github.com/dedupeio/dedupe) | MIT | ML-based fuzzy matching |

## Licensing Notes

- **AGPL repos** (sec-edgar-mcp, sec-edgar-agentkit) — reference only, don't embed
- **woe-credit-scoring** — GPL-3.0, methodology reference only
- **OpenSanctions data** — CC BY-NC 4.0 (non-commercial), code is MIT — skip data for MVP
- **OpenCorporates API** — commercial license needed at scale, wrapper patterns are useful
