from src.collectors.usa_spending import USAspendingCollector
from src.collectors.sec_edgar import SECEdgarCollector
from src.collectors.google_news import GoogleNewsCollector


def run_pipeline(company: str) -> dict:
    results = {}
    for collector_cls in [USAspendingCollector, SECEdgarCollector, GoogleNewsCollector]:
        collector = collector_cls(company)
        results[collector_cls.__name__] = collector.collect()
    return {"company": company, "sources": results}
