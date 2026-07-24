from datetime import datetime, timezone

from edgar import Company, find, set_identity

from src.collectors.base import BaseCollector
from src.models import SourceData


class SECEdgarCollector(BaseCollector):
    def __init__(self, company: str, identity: str = "research@supplier-risk-scorecard.local"):
        super().__init__(company)
        self._identity = identity

    @staticmethod
    def _source_name() -> str:
        return "SEC EDGAR"

    def _collect(self) -> SourceData:
        set_identity(self._identity)

        matches = find(self.company)
        if not matches:
            return SourceData(
                source_name=self._source_name(),
                company=self.company,
                collected_at=datetime.now(timezone.utc),
                raw={},
                summary={},
                error=f"Company '{self.company}' not found on SEC EDGAR",
            )

        company = matches[0]
        tenk = company.latest_tenk
        if not tenk:
            return SourceData(
                source_name=self._source_name(),
                company=self.company,
                collected_at=datetime.now(timezone.utc),
                raw={},
                summary={},
                error=f"No 10-K filing found for {self.company}",
            )

        revenue = None
        net_income = None
        financials = tenk.financials
        if financials:
            try:
                revenue = financials.get_revenue()
            except Exception:
                revenue = None
            try:
                net_income = financials.get_net_income()
            except Exception:
                net_income = None

        risk_factors = tenk.risk_factors if hasattr(tenk, "risk_factors") else None
        risk_factors_excerpt = risk_factors[:1000] if risk_factors else None

        business = tenk.business if hasattr(tenk, "business") else None
        business_description_excerpt = business[:1000] if business else None

        legal_text = None
        try:
            item3 = tenk.sections.get("part_i_item_3")
            if item3:
                legal_text = item3.text()
        except Exception:
            pass

        legal_case_count = 0
        if legal_text:
            for marker in ("v.", "vs.", "versus"):
                legal_case_count += legal_text.count(marker)
            if legal_case_count == 0:
                legal_case_count = 1

        return SourceData(
            source_name=self._source_name(),
            company=self.company,
            collected_at=datetime.now(timezone.utc),
            raw={
                "cik": company.cik,
                "company_name": company.name,
                "tickers": company.tickers if hasattr(company, "tickers") else None,
                "sic": company.sic if hasattr(company, "sic") else None,
                "industry": company.industry if hasattr(company, "industry") else None,
                "filing_date": str(tenk.filing_date),
                "period_of_report": str(tenk.period_of_report),
                "risk_factors": risk_factors,
                "business_description": business,
                "legal_proceedings": legal_text,
                "items": tenk.items if hasattr(tenk, "items") else None,
            },
            summary={
                "revenue": revenue,
                "net_income": net_income,
                "filing_date": str(tenk.filing_date),
                "legal_case_count": legal_case_count,
                "risk_factors_excerpt": risk_factors_excerpt,
                "business_description_excerpt": business_description_excerpt,
            },
        )
