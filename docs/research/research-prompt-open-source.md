Research open-source GitHub repos, tools, and projects related to supplier/vendor
risk assessment, company intelligence, and business scoring using free public data.

Cast a wide net. I want to find anything we can learn from or borrow:

**Data sources to look for:**
- USAspending.gov, SEC EDGAR, SEC filings
- Any free government/business data APIs
- Wikidata, Wikipedia, company registries
- News/sentiment sources (Google News, GDELT, etc.)
- Economic indicators (FRED, BLS, World Bank, Census)
- Open corporate databases, sanctions lists, certification databases
- Any public dataset used for company scoring or risk assessment

**What to capture for each find:**
- Repos: what they do, data sources, what we could borrow (code, approach, data mappings), license
- Tools & scripts: scraping techniques, API wrappers, data extraction patterns
- Architectures: how they structure collectors, storage, scoring logic, dashboards
- Skills/pipelines: any reusable pipeline patterns, normalization approaches, scoring methodologies
- Existing scorecard or risk frameworks we could adapt

**Exclude:** enterprise-only paid products, repos with restrictive licenses (AGPL, proprietary),
pure API wrappers with no analysis/scoring logic.

Output as a structured markdown table with columns:
Repo/Tool | What It Does | Sources Used | What We Can Take | License
