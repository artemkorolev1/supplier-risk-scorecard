## Overview

A wide scan of GitHub and adjacent open data ecosystems surfaces a strong toolkit for building a supplier/vendor risk and company-intelligence pipeline entirely from free public data: SEC EDGAR parsers, USAspending API wrappers, sanctions/PEP databases, corporate registry connectors, entity-resolution libraries, credit/bankruptcy scoring models, and news-sentiment pipelines. Below is a structured inventory of what each project does, which sources it wires into, what is reusable, and licensing status (permissive licenses are flagged; AGPL/restrictive ones are noted but generally excluded per the brief).

## Repository & Tool Inventory

| Repo/Tool | What It Does | Sources Used | What We Can Take | License |
|---|---|---|---|---|
| dgunning/edgartools | Python library to read/parse SEC EDGAR filings (10-K, 8-K, XBRL financials, Form 3/4/5, 13F, ADV) into structured data [^1] | SEC EDGAR | Clean XBRL-to-dataframe parsing patterns, filing-type routing logic, financial statement normalization | MIT [^1] |
| sec-edgar/sec-edgar (python) | Downloads all of a company's periodic reports/filings from EDGAR with one command [^2] | SEC EDGAR | Bulk-download and filing-retrieval scaffolding for building a filings collector | Apache-2.0 [^2] |
| areed1192/python-sec | Library for querying SEC site, parsing filings and collecting/querying document data [^3] | SEC EDGAR | Simple request/parse pattern for filing metadata extraction | MIT [^3] |
| ryansmccoy/py-sec-edgar | Downloads, parses and extracts structured/unstructured data from 10-K/10-Q/13-D/S-1/8-K filings with workflow automation [^4] | SEC EDGAR | Workflow-automation architecture for multi-form-type extraction pipelines | Open-source (check repo for terms) [^4] |
| codeforamerica/usa_spending_python | Python wrapper for the USAspending API covering contracts/awards endpoints [^5] | USAspending.gov | API client scaffolding for federal contract/award lookups tied to a supplier's EIN/DUNS | BSD-3-Clause [^5] |
| USAspending public API (api.usaspending.gov) | Official REST API for federal spending, contracts, grants, loans; supports agency, recipient, and award-level queries [^6][^7] | USAspending.gov | Direct query patterns (financial_balances, award search) to score suppliers on government contract dependency/history | Public/free (U.S. government data) [^6] |
| pygleif / domdigby/GLEIF | Python wrappers to query the GLEIF API for Legal Entity Identifier (LEI) records and validate/enrich LEI-BIC mappings [^8][^9] | GLEIF (Global LEI Foundation) | LEI validation and lookup logic — a strong entity-resolution key to unify companies across data sources | MIT [^8] |
| opensanctions/opensanctions | Aggregates and normalizes international sanctions lists, PEP data, and related entities into a unified open database with a data pipeline and matching service [^10][^11] | OFAC, EU, UN, and dozens of national sanctions/PEP sources | Code/pipeline architecture (entity normalization, fuzzy matching service) is MIT; data itself requires attention to licensing for commercial reuse | Code: MIT; Data: CC BY-NC 4.0 (non-commercial only) [^11][^12] |
| bigger312/Sanctions-Lists | Aggregated repository of OFAC and other sanctions/most-wanted lists in multiple formats [^13] | OFAC and other national sanctions bodies | Ready-made normalized sanctions list formats for a screening module | Open repository (verify license before commercial use) [^13] |
| ICIJ/offshoreleaks-data-packages | Tooling to produce and consume the ICIJ Offshore Leaks database (Panama/Pandora/Paradise Papers, Bahamas Leaks) covering 810,000+ offshore entities [^14][^15] | ICIJ leaks investigations | Data model/schema for offshore-entity ownership graphs, useful for beneficial-ownership risk signals | Open Database License (data), CC BY-SA (content) [^15] |
| skickar/OpenCorporatesCLI / pjryan126/opyncorporates | CLI and Python wrapper tools for querying the OpenCorporates company registry API across 170+ jurisdictions [^16][^17] | OpenCorporates | Registry-search query patterns and pagination/rate-limit handling for entity verification | Open-source wrapper (OpenCorporates API itself requires a license for commercial use) [^16][^18] |
| euranova/wikidata_property_extraction | Extracts entities and multilingual labels from Wikidata by property, supporting cross-source entity translation [^19] | Wikidata | Property-based extraction approach for pulling company attributes (industry, HQ, subsidiaries) from Wikidata | Open-source [^19] |
| Wikidata-Toolkit/Wikidata-Toolkit | Java library for accessing Wikidata/Wikibase, supports bots, data extraction, and large-scale SPARQL-beyond analyses [^20] | Wikidata | Large-scale dump-processing architecture for building a company knowledge graph | Apache-2.0 [^20]|
| armanobosyan/FRED-API-ID-Fetcher | Script to fetch, save and manage FRED economic data categories and series [^21] | FRED (Federal Reserve Economic Data) | Category/series-fetch pattern for macro indicators to contextualize supplier country/sector risk | Open-source [^21] |
| PublicDataReader (Korean origin, wraps FRED) | Unified Python interface to query FRED and other public economic data sources by series search [^22] | FRED | Series-search-then-fetch pattern generalizable to BLS/Census/World Bank | Open-source [^22] |
| shweta-29/Companies_ESG_Scraper (ESGScraper) | Scrapes and aggregates ESG/CSR metrics from S&P Global, MSCI, Yahoo Finance, CSRHub, SustainAlytics into a unified CSV/SQL dataset [^23] | Yahoo Finance + multiple ESG data providers | Multi-source scraping-and-merge architecture; SQL loading pattern for ESG scoring inputs | MIT [^23] |
| databricks-industry-solutions/esg-scoring | Combines NLP and news analytics to extract ESG strategic initiatives and score corporate responsibility commitments [^24] | News/text sources, company disclosures | NLP-based ESG signal-extraction methodology and scoring pipeline design | Open-source solution accelerator (review Databricks terms) [^24] |
| nikwilms/ESG-Score-Prediction-from-Sustainability-Reports (SustainSight) | BERT-based NLP tool predicting ESG scores from uploaded sustainability reports and Yahoo ESG data [^25] | Yahoo ESG API, sustainability/CSR reports | NLP scoring methodology for turning unstructured disclosure text into a numeric ESG score | MIT [^25] |
| RoobiyaKhan / allanssematimba / harshalpweb bankruptcy-prediction repos | ML models (logistic regression, trees, ensembles) predicting company bankruptcy from financial ratios | Public financial-ratio datasets (e.g., UCI/Kaggle bankruptcy sets) | Feature-engineering approach (liquidity, leverage, profitability ratios) and model-training pipeline adaptable to a "financial distress score" for suppliers [^26][^27][^28] | MIT (allanssematimba) [^27]; others open, verify |
| robcamp-code/Financial-News-Sentiment-Analysis | Implements bag-of-words and other NLP approaches to classify financial news sentiment as positive/neutral/negative [^29] | Financial news text | Reusable sentiment-classification pipeline pattern to feed a supplier "news risk" signal | Open-source [^29] |
| sandesha21/Stock-Market-News-Sentiment-Analysis-and-Summarization | NLP pipeline classifying financial news sentiment and generating weekly summaries of market-moving events [^30] | Financial news feeds | Weekly-summary generation pattern useful for a recurring vendor-monitoring digest | MIT [^30] |
| walfaelschung/GDELT_flow | Step-by-step GDELT data collection, processing, and analysis pipeline used in published research [^31] | GDELT global event/news database | End-to-end ETL pipeline structure (collect → process → analyze) transferable to supplier-related event monitoring | Open-source [^31] |
| datavimmer/gdelt-analytics | Processes and visualizes GDELT 2.0 event data to analyze diplomatic exchange, conflict, and cooperation signals [^32] | GDELT | Event-decoding and visualization approach for geopolitical/country-risk overlays on supplier locations | Open-source [^32] |
| Splink / dedupe / Python Record Linkage Toolkit (entity-resolution family) | Probabilistic and ML-based fuzzy matching, deduplication, and entity resolution across structured records [^33][^34] | Any structured entity data (names, addresses) | Core entity-resolution logic essential for merging SEC, OpenCorporates, sanctions, and Wikidata records into one master company ID | Open-source, permissive (verify per-library) [^33] |
| ossf/scorecard | Automated tool that scores open-source projects on security-practice heuristics (branch protection, code review, dependency update cadence) [^35] | GitHub repo metadata | Directly adaptable scoring architecture — a rubric of weighted, automatable checks producing a single risk score, transferable to a supplier-scoring rubric | Apache-2.0 [^35] |
| cossacklabs/repometascore | Analyzes repository metadata and contributor history to output a risk level for open-source dependencies [^36] | GitHub metadata | Contributor/metadata-based risk-level output logic, a template for translating multiple weak signals into a categorical risk rating | Open-source [^36] |
| open-risk/openRiskScore | Python framework supporting both expert-based and statistical risk scoring/rating model development [^37] | Generic financial risk inputs | Generalized scoring-model framework (rules + statistical blend) directly reusable as the scoring engine core | Open-source [^37] |
| open-risk/Open_Risk_API | Open API for interconnected financial risk models supporting distributed development and deployment [^38] | Financial risk model definitions | API architecture for serving risk model outputs as a service | Open-source [^38] |
| woe-credit-scoring (PyPI) | Toolkit implementing Weight-of-Evidence transformation and logistic regression for credit scorecards [^39] | Generic credit/financial features | WoE-binning methodology, a standard, interpretable scorecard-building technique used across credit risk | GPL-3.0 (restrictive — reference methodology only, do not embed code) [^39] |
| sboysel/awesome-oss-research-data | Curated list of empirical research datasets in the open-source software space [^40] | Aggregated OSS research datasets | Dataset-discovery reference list | Open-source list |
| bureado/awesome-software-supply-chain-security | Curated compilation of software supply-chain-security resources, including a dataset/dashboard of 250+ documented supply-chain attacks [^41][^42] | Aggregated public disclosures | Categorized resource map and the attack-disclosure dataset as an incident-history signal source | Open-source list [^42] |

## Data Sources Confirmed Free & API-Accessible

The following sources have official free APIs or bulk-download access confirmed during the scan, all suitable as direct collector targets:

- USAspending.gov REST API for contracts, grants, loans and agency-level award data[^6][^43]
- SEC EDGAR / data.sec.gov RESTful APIs for company submissions and XBRL financial facts[^44]
- GLEIF public API for Legal Entity Identifiers, useful as a cross-source join key[^45][^8]
- OpenCorporates registry API covering 170+ jurisdictions, free for non-commercial "Permitted Users" (journalists, NGOs, academics); commercial use requires a paid plan[^18]
- Wikidata SPARQL endpoint and dump files for structured company attributes[^46][^20]
- GDELT global event and news database, freely queryable for event-based risk signals[^31][^32]
- OpenSanctions consolidated sanctions/PEP database, code MIT-licensed, data free for non-commercial use under CC BY-NC 4.0[^11][^12]
- ICIJ Offshore Leaks Database, downloadable in bulk under Open Database License[^15]
- FRED API for macroeconomic indicators (rates, inflation, employment), free with an API key[^22][^21]

## Architecture & Pipeline Patterns Worth Adopting

Several projects demonstrate transferable system designs rather than just data access:

- **Collector-then-normalize pattern**: ESGScraper and edgartools both separate a raw-fetch layer from a normalization layer that outputs clean tabular/SQL records, a pattern worth replicating per data source before merging.[^23][^1]
- **Entity-resolution backbone**: Because supplier records will originate from SEC, OpenCorporates, GLEIF, and sanctions lists with inconsistent names, a Splink- or dedupe-style probabilistic matching layer should sit between raw collectors and the scoring engine.[^33]
- **Weighted-heuristic scorecard**: OpenSSF Scorecard's approach of converting many binary/graded checks into a single weighted score is directly portable to a vendor-risk rubric spanning financial health, sanctions exposure, news sentiment, and government-contract history.[^35]
- **NLP signal extraction from unstructured text**: The ESG-scoring and financial-news-sentiment repos show a consistent structure — scrape/collect text, run a classifier or BERT-based extractor, and output a numeric feature — usable for turning 10-K risk-factor sections or news coverage into structured risk features.[^24][^25][^29]
- **Event-database ETL for geopolitical context**: The GDELT pipelines model a collect → process → visualize flow that can feed country/region-level risk overlays onto supplier location data.[^32][^31]

## Licensing Notes and Exclusions

Per the exclusion criteria, note that `stefanoamorelli/sec-edgar-mcp` and `sec-edgar-agentkit` are AGPL-3.0 licensed and should be treated as reference-only architecture (not code to embed). The `woe-credit-scoring` package is GPL-3.0, so its scorecard methodology can inform a from-scratch reimplementation but the code itself should not be directly incorporated. OpenSanctions' code is MIT, but its bulk data is CC BY-NC 4.0, meaning the *data* requires a commercial license for for-profit use even though the *pipeline software* is free to reuse. OpenCorporates' API itself is commercial-license-gated beyond "Permitted User" categories, so its value here is mainly the wrapper code patterns and data-mapping conventions, not free bulk access at scale.[^39][^47][^12][^48][^18][^11]

---

## References

1. [dgunning/edgartools: Read and analyze SEC EDGAR ...](https://github.com/dgunning/edgartools) - EdgarTools is a Python library for accessing SEC EDGAR filings as structured data. Parse financial s...

2. [Sec-edgar](https://github.com/sec-edgar/sec-edgar) - You can download all of a company's periodic reports, filings and forms from the EDGAR database with...

3. [areed1192/python-sec: A simple python library that ...](https://github.com/areed1192/python-sec) - A simple python library that allows for easy access of the SEC website so that someone can parse fil...

4. [ryansmccoy/py-sec-edgar: Python application used ...](https://github.com/ryansmccoy/py-sec-edgar) - A powerful, modern Python application for downloading, processing, and analyzing SEC EDGAR filings w...

5. [Python wrapper for the USA Spending API · ...](https://github.com/codeforamerica/usa_spending_python) - USA Spending Python API. Python API for the numerous APIs available through USA Spending. Usage >>> ...

6. [USAspending API](https://api.usaspending.gov/) - The USAspending API (Application Programming Interface) allows the public to access comprehensive U....

7. [Using Python with usaspending.gov API to submit an ...](https://stackoverflow.com/questions/67681273/using-python-with-usaspending-gov-api-to-submit-an-advanced-filtered-query-crite) - I'm a beginner programmer and I'm using the following python code to access usaspending.gov data. I ...

8. [ggravlingen/pygleif: Query the API of GLEIF.org using Python.](https://github.com/ggravlingen/pygleif) - This library uses Python to query the GLEIF.org's API. Documentation. Full documentation, including ...

9. [domdigby/GLEIF](https://github.com/domdigby/GLEIF) - Python utilities for Legal Entity Identifiers (LEI). Includes method for validating a LEI including ...

10. [An open database of international sanctions data, persons ...](https://github.com/opensanctions/opensanctions) - OpenSanctions aggregates and provides a comprehensive open-source database of sanctions data, politi...

11. [Open source software components](https://www.opensanctions.org/docs/opensource/) - OpenSanctions is free for non-commercial users. Businesses must acquire a data license to use the da...

12. [Data licensing](https://www.opensanctions.org/licensing/) - We offer the only fully open-source sanctions & PEP data collection. Every stated value is linked to...

13. [bigger312/Sanctions-Lists: List of Sanctions and Most wanted](https://github.com/bigger312/Sanctions-Lists) - Open Source Respository/ Database for International Sanctions list. USA Office of Foreign Assets Con...

14. [ICIJ/offshoreleaks-data-packages: Tools to produce and ...](https://github.com/ICIJ/offshoreleaks-data-packages) - The Offshore Leaks Database and guide from the International Consortium of Investigative Journalists...

15. [How to download this database](https://offshoreleaks.icij.org/pages/database) - This GitHub repository show you how import the dump file. This ICIJ database contains information on...

16. [skickar/OpenCorporatesCLI: Business search, fun with rate ...](https://github.com/skickar/OpenCorporatesCLI) - This tool will search OpenCorporates to discover businesses with a matching name, then run a new sea...

17. [A Python package for accessing the OpenCorporates API · ...](https://github.com/pjryan126/opyncorporates) - opyncorporates is a Python wrapper for the OpenCorporates API. It allows a user to create an Engine ...

18. [OpenCorporates | Bellingcat's Online Investigation Toolkit](https://bellingcat.gitbook.io/toolkit/more/all-tools/opencorporates) - OpenCorporates provides a unified search of corporate and legal entity-level data across 170+ jurisd...

19. [Python package to extract entities from Wikidata ...](https://github.com/euranova/wikidata_property_extraction) - The idea here is to use the multilinguality of Wikidata via the labels, to extract translations of t...

20. [Wikidata-Toolkit](https://github.com/Wikidata-Toolkit/Wikidata-Toolkit) - Toolkit is a Java library for accessing Wikidata and other Wikibase installations. It can be used to...

21. [armanobosyan/FRED-API-ID-Fetcher: This Python code for ...](https://github.com/armanobosyan/FRED-API-ID-Fetcher) - This Python script is designed to interact with the Federal Reserve Economic Data (FRED) API to fetc...

22. [Python for FRED: Exploring Economic Data](https://wooiljeong.github.io/python/pdr-fred-en/) - Using the Python PublicDataReader library, you can easily query the economy data provided by FRED. P...

23. [Companies ESG Scraper](https://github.com/shweta-29/Companies_ESG_Scraper) - This repository is created to build a dataset of companies' financial metrics and its corresponding ...

24. [databricks-industry-solutions/esg-scoring: In this ...](https://github.com/databricks-industry-solutions/esg-scoring) - In this solution, we offer a novel approach to sustainable finance by combining NLP techniques and n...

25. [nikwilms/ESG-Score-Prediction-from-Sustainability-Reports](https://github.com/nikwilms/ESG-Score-Prediction-from-Sustainability-Reports) - Our tool is tailored for researchers, investors, and sustainability professionals who need a reliabl...

26. [RoobiyaKhan/Bankruptcy-Prediction-using-Machine ...](https://github.com/RoobiyaKhan/Bankruptcy-Prediction-using-Machine-Learning-Algorithms-in-Python) - Predicting Bankruptcy - Machine Learning Algorithms Gathered financial data of companies across seve...

27. [Company Bankruptcy Prediction ML Project](https://github.com/allanssematimba/company-bankruptcy-prediction) - This project provides a framework for predicting the bankruptcy of a company using machine learning ...

28. [harshalpweb/Bankruptcy-Prediction: In this project we used ...](https://github.com/harshalpweb/Bankruptcy-Prediction) - In this project we used different machine learning techniques to train a model to predict bankruptcy...

29. [robcamp-code/Financial-News-Sentiment-Analysis](https://github.com/robcamp-code/Financial-News-Sentiment-Analysis) - There are three approaches to financial news sentiment analysis that I cover in this repository. The...

30. [Stock-Market-News-Sentiment-Analysis-and-Summarization](https://github.com/sandesha21/Stock-Market-News-Sentiment-Analysis-and-Summarization) - This project focuses on applying Natural Language Processing (NLP) and AI techniques to analyze fina...

31. [walfaelschung/GDELT_flow: GDELT data collection and ...](https://github.com/walfaelschung/GDELT_flow) - It lays out a step-by-step guideline of data collection, processing, and analysis as conducted by th...

32. [GDELT 2.0 Events data processing and visualization](https://github.com/datavimmer/gdelt-analytics) - This project aims to decode these interactions by analyzing data on diplomatic exchanges, conflicts,...

33. [Best Open Source Entity Resolution and Record Linkage Libraries](https://tilores.io/content/best-open-source-entity-resolution-and-record-linkage-libraries-splink-zingg-dedupe-and-when-to-move-beyond-them/) - GitHub README describes a Python library that uses machine learning for fuzzy matching, deduplicatio...

34. [entity-resolution · GitHub Topics](https://github.com/topics/entity-resolution) - A python library for accurate and scalable fuzzy matching, record deduplication and entity-resolutio...

35. [OpenSSF Scorecard - Security health metrics for Open ...](https://github.com/ossf/scorecard) - Scorecard to help open source maintainers improve their security best practices. Scorecard is an aut...

36. [repometascore (aka repository metadata scoring) analyzes ...](https://github.com/cossacklabs/repometascore) - repometascore (aka repository metadata scoring) analyzes metadata of the given repository, collects ...

37. [open-risk/openRiskScore: A python framework ...](https://github.com/open-risk/openRiskScore) - openRiskScore aims to support the development of both expert based and statistical risk scoring and ...

38. [open-risk/Open_Risk_API: An API for interconnected ...](https://github.com/open-risk/Open_Risk_API) - The Open Risk API is an open source application programming interface (API) that allows for the dist...

39. [woe-credit-scoring](https://pypi.org/project/woe-credit-scoring/) - A toolkit for Credit Scoring using Weight of Evidence (WoE) and Logistic Regression.

40. [Awesome Open Source Software Research Data - GitHub](https://github.com/sboysel/awesome-oss-research-data) - A (curated) list of empirical research and datasets in the space of Open Source Software - sboysel/a...

41. [GitHub - bureado/awesome-software-supply-chain-security: A compilation of resources in the software supply chain security domain, with emphasis on open source](http://github.com/bureado/awesome-software-supply-chain-security) - A compilation of resources in the software supply chain security domain, with emphasis on open sourc...

42. [bureado/awesome-software-supply-chain-security - GitHub](https://github.com/bureado/awesome-software-supply-chain-security) - A compilation of resources in the software supply chain security domain, with emphasis on open sourc...

43. [USAspending: Government Spending Open Data](https://www.usaspending.gov/) - USAspending is the official open data source of federal spending information, including information ...

44. [Developer Resources](https://www.sec.gov/about/developer-resources) - Welcome to the SEC's developer page. Data APIs Now Available. Submissions by company and extracted X...

45. [Python Wrapper for GLEIF Public API](https://emredjan.xyz/blog/2018/04/13/python-gleif-api/) - GLEIF API has a limit of 200 LEIs per request, my wrapper handles that for you, you can provide more...

46. [Wikidata](https://github.com/wikidata) - Tools related to the Wikidata project. An intelligent reading agent that understands text and transl...

47. [stefanoamorelli/sec-edgar-mcp](https://github.com/stefanoamorelli/sec-edgar-mcp) - A SEC EDGAR MCP. Connects AI assistants to company filings, financial statements, and insider tradin...

48. [stefanoamorelli/sec-edgar-agentkit: AI agent toolkit ...](https://github.com/stefanoamorelli/sec-edgar-agentkit) - A multi-framework monorepo toolkit for building AI agents and applications that can access and analy...

