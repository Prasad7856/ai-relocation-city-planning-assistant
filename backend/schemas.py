from typing import Optional

from pydantic import BaseModel, Field


class RecommendationRequest(BaseModel):
    user_query: str = Field(..., min_length=1)

    user_id: Optional[str] = "web-user"


class ApprovalRequest(BaseModel):
    thread_id: str = Field(..., min_length=1)

    approved: bool

    feedback: Optional[str] = ""


# ============================================================
# STRUCTURED RECOMMENDATION MODELS
# ============================================================

class TopArea(BaseModel):
    name: str = ""
    reason: str = ""


class MonthlyBudget(BaseModel):
    estimated_range: str = ""
    budget_status: str = ""


class Commute(BaseModel):
    best_option: str = ""
    summary: str = ""


class Lifestyle(BaseModel):
    best_fit: str = ""
    summary: str = ""


class RelocationPlan(BaseModel):
    target_city: str = ""
    overall_assessment: str = ""

    top_areas: list[TopArea] = []

    monthly_budget: MonthlyBudget = MonthlyBudget()

    commute: Commute = Commute()

    lifestyle: Lifestyle = Lifestyle()

    key_risks: list[str] = []

    recommendation: str = ""


class ApprovalRequestResponse(BaseModel):
    type: str = "relocation_recommendation"

    message: str = ""

    draft_plan: Optional[RelocationPlan] = None


# ============================================================
# API RESPONSE
# ============================================================

class RecommendationResponse(BaseModel):
    status: str

    thread_id: str

    selected_agents: list[str] = []

    supervisor_reasoning: str = ""

    relocation_plan: Optional[RelocationPlan] = None

    final_response: Optional[RelocationPlan] = None

    approval_required: bool = False

    approval_request: Optional[ApprovalRequestResponse] = None
    
class HistoryItem(BaseModel):

    id: int

    thread_id: str

    user_id: str

    user_query: str

    selected_agents: list[str] = []

    relocation_plan: dict | None = None

    final_response: dict | None = None

    approved: bool = False

    created_at: str


class HistoryDetail(HistoryItem):
    pass