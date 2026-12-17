"""Pydantic models = the structured output contract for every agent.
Money fields are currency-agnostic: the Financial agent chooses the founder's currency (e.g. PKR)."""
from pydantic import BaseModel, Field


class Source(BaseModel):
    title: str
    url: str


class Scores(BaseModel):
    market_demand: float = Field(description="0-100")
    feasibility: float = Field(description="0-100")
    differentiation: float = Field(description="0-100")
    monetization: float = Field(description="0-100")
    execution_risk: float = Field(description="0-100, higher = riskier")


class Risk(BaseModel):
    risk: str
    severity: str = Field(description="low, medium or high")
    mitigation: str


class IdeaValidation(BaseModel):
    one_liner: str = Field(description="One sentence pitch")
    idea_summary: str
    target_audience: list[str]
    problem_statement: str
    improvements: list[str]
    feasibility_notes: str
    scores: Scores
    risks: list[Risk]


class MarketResearch(BaseModel):
    market_size_usd_billion: float = Field(description="Total addressable market in USD billions")
    growth_rate_pct: float
    tam: str = Field(description="Value plus short reasoning, e.g. '$18.5B - global ...'")
    sam: str
    som: str
    trends: list[str]
    customer_needs: list[str]
    opportunities: list[str]
    sources: list[Source] = Field(default_factory=list, description="Leave empty - filled by the system")


class Competitor(BaseModel):
    name: str
    website: str = Field(default="", description="Domain only if you are sure, else empty")
    type: str = Field(description="direct or indirect")
    key_features: list[str]
    strengths: list[str]
    weaknesses: list[str]


class CompetitorAnalysis(BaseModel):
    competitors: list[Competitor]
    differentiation_strategies: list[str]
    sources: list[Source] = Field(default_factory=list, description="Leave empty - filled by the system")


class PricingTier(BaseModel):
    name: str
    price_month: float = Field(description="In the founder's local currency")
    features: list[str]


class BusinessModelOut(BaseModel):
    recommended_model: str
    revenue_streams: list[str]
    pricing: list[PricingTier]
    acquisition_channels: list[str]


class CostItem(BaseModel):
    item: str
    amount: float


class FinancialAssumptions(BaseModel):
    currency: str = Field(description="ISO code of the founder's local currency, e.g. PKR, USD")
    currency_symbol: str = Field(description="e.g. Rs, $, EUR")
    startup_costs: list[CostItem]
    monthly_fixed_costs: float
    variable_cost_per_customer: float
    price_per_customer_monthly: float
    initial_customers: float
    monthly_growth_rate: float = Field(description="0.15 means 15% per month")
    notes: str


class SWOT(BaseModel):
    strengths: list[str]
    weaknesses: list[str]
    opportunities: list[str]
    threats: list[str]


class Canvas(BaseModel):
    key_partners: list[str]
    key_activities: list[str]
    key_resources: list[str]
    value_propositions: list[str]
    customer_relationships: list[str]
    channels: list[str]
    customer_segments: list[str]
    cost_structure: list[str]
    revenue_streams: list[str]


class Strategy(BaseModel):
    swot: SWOT
    canvas: Canvas


class Slide(BaseModel):
    title: str
    bullets: list[str]


class InvestorPitch(BaseModel):
    executive_summary: str
    value_proposition: str
    business_strategy: str
    go_to_market: str
    funding_recommendation: str
    funding_ask: float = Field(description="In the founder's local currency")
    deck: list[Slide]


class NameIdea(BaseModel):
    name: str
    tagline: str
    rationale: str


class NameIdeas(BaseModel):
    names: list[NameIdea]


class Phase(BaseModel):
    phase: str
    timeframe: str
    goals: list[str]
    milestones: list[str]


class Roadmap(BaseModel):
    phases: list[Phase]
