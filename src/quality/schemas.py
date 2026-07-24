from pandera.extensions import register_check_method
from pandera.pandas import DataFrameModel, Field


@register_check_method(statistics=["min_value"])
def min_length(series, *, min_value):
    return series.str.len() >= min_value


class USAwardSchema(DataFrameModel):
    award_id: str = Field(nullable=True)
    recipient_name: str = Field(nullable=True)
    funding_agency: str = Field(nullable=True)
    awarding_agency: str = Field(nullable=True)
    total_obligation: float = Field(nullable=True, ge=0)
    naics_code: str = Field(nullable=True)
    end_date: str = Field(nullable=True)

    class Config:
        coerce = True


class SECFilingSchema(DataFrameModel):
    cik: int = Field()
    company_name: str = Field()
    tickers: str = Field(nullable=True)
    sic: int = Field(nullable=True)
    industry: str = Field(nullable=True)
    filing_date: str = Field()
    period_of_report: str = Field(nullable=True)
    revenue: float = Field(nullable=True, ge=0)
    net_income: float = Field(nullable=True)
    risk_factors: str = Field(nullable=True, min_length=1)
    business_description: str = Field(nullable=True)
    legal_proceedings: str = Field(nullable=True)
    legal_case_count: int = Field(ge=0)

    class Config:
        coerce = True


class GoogleArticleSchema(DataFrameModel):
    title: str = Field()
    source: str = Field(nullable=True)
    published: str = Field(nullable=True)
    link: str = Field(nullable=True)
    snippet: str = Field(nullable=True)

    class Config:
        coerce = True
