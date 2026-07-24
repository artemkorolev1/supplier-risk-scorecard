from src.collectors.usa_spending import USAspendingCollector
from src.collectors.sec_edgar import SECEdgarCollector
from src.collectors.google_news import GoogleNewsCollector
from src.quality import check


def run_pipeline(company: str, validate: bool = False) -> dict:
    results = {}
    for collector_cls in [USAspendingCollector, SECEdgarCollector, GoogleNewsCollector]:
        collector = collector_cls(company)
        results[collector_cls.__name__] = collector.collect()
    output = {"company": company, "sources": results}
    if validate:
        output["quality"] = check(results)
    return output
