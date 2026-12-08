from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field


class RoleOut(BaseModel):
    id: str
    name: str
    description: str
    permissions: List[str] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class UserOut(BaseModel):
    id: str
    email: str
    full_name: str
    designation: str
    department: str
    district: str
    is_active: bool
    is_demo: bool
    role: RoleOut
    created_at: datetime

    model_config = {"from_attributes": True}


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=4)


class DemoLoginRequest(BaseModel):
    role: str = Field(default="officer", description="officer | admin | evaluator")


class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=150)
    password: str = Field(min_length=6)
    designation: str = "Block Development Officer"
    department: str = "Rural Development & Panchayat Raj"
    district: str = "Kanniyakumari"


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class UserRoleUpdate(BaseModel):
    role_name: str
    is_active: Optional[bool] = None


class SchemeEligibilityRuleIn(BaseModel):
    rule_title: str
    rule_type: str = "applicant"
    condition_text: str
    income_limit: Optional[str] = None
    age_limit: Optional[str] = None
    location_scope: str = "Rural / Urban as specified"
    applicant_type: str = "Local Body / Individual"
    is_mandatory: bool = True
    source_reference: str


class SchemeEligibilityRuleOut(SchemeEligibilityRuleIn):
    id: str

    model_config = {"from_attributes": True}


class SchemeFundingDetailIn(BaseModel):
    assistance_type: str
    funding_pattern: str
    central_share_pct: float = 0.0
    state_share_pct: float = 0.0
    beneficiary_share_pct: float = 0.0
    financial_ceiling_inr: Optional[float] = None
    ceiling_description: str
    eligible_components: List[str] = Field(default_factory=list)
    prohibited_components: List[str] = Field(default_factory=list)
    convergence_notes: str = ""


class SchemeFundingDetailOut(SchemeFundingDetailIn):
    id: str

    model_config = {"from_attributes": True}


class SchemeDocumentIn(BaseModel):
    title: str
    document_type: str = "Required Application Doc"
    is_required: bool = True
    source_url: Optional[str] = None
    notes: Optional[str] = None


class SchemeDocumentOut(SchemeDocumentIn):
    id: str

    model_config = {"from_attributes": True}


class SchemeSourceIn(BaseModel):
    source_name: str
    source_url: str
    circular_number: Optional[str] = None
    published_date: Optional[str] = None
    verified_by: str = "SchemePilot Verification Desk"


class SchemeSourceOut(SchemeSourceIn):
    id: str
    verified_at: datetime

    model_config = {"from_attributes": True}


class SchemeVerificationHistoryOut(BaseModel):
    id: str
    previous_status: str
    new_status: str
    verified_by_user_id: Optional[str] = None
    notes: str
    source_url: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class SchemeBase(BaseModel):
    code: str
    name: str
    government_level: str
    ministry_or_department: str
    sector: str
    category: str
    objective: str
    description: str
    beneficiaries: str
    application_process: str
    application_url: str
    official_source_url: str
    status: str = "Active"
    is_illustrative: bool = False
    tags: List[str] = Field(default_factory=list)


class SchemeCreate(SchemeBase):
    eligibility_rules: List[SchemeEligibilityRuleIn] = Field(default_factory=list)
    funding_details: List[SchemeFundingDetailIn] = Field(default_factory=list)
    documents: List[SchemeDocumentIn] = Field(default_factory=list)
    sources: List[SchemeSourceIn] = Field(default_factory=list)


class SchemeUpdate(BaseModel):
    name: Optional[str] = None
    government_level: Optional[str] = None
    ministry_or_department: Optional[str] = None
    sector: Optional[str] = None
    category: Optional[str] = None
    objective: Optional[str] = None
    description: Optional[str] = None
    beneficiaries: Optional[str] = None
    application_process: Optional[str] = None
    application_url: Optional[str] = None
    official_source_url: Optional[str] = None
    status: Optional[str] = None
    is_illustrative: Optional[bool] = None
    tags: Optional[List[str]] = None
    verification_notes: Optional[str] = None


class SchemeSummaryOut(SchemeBase):
    id: str
    last_verified_at: datetime
    created_at: datetime
    updated_at: datetime
    is_bookmarked: bool = False
    funding_details: List[SchemeFundingDetailOut] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class SchemeDetailOut(SchemeSummaryOut):
    eligibility_rules: List[SchemeEligibilityRuleOut] = Field(default_factory=list)
    documents: List[SchemeDocumentOut] = Field(default_factory=list)
    sources: List[SchemeSourceOut] = Field(default_factory=list)
    verification_history: List[SchemeVerificationHistoryOut] = Field(default_factory=list)
    related_schemes: List[SchemeSummaryOut] = Field(default_factory=list)


class SchemeVerifyRequest(BaseModel):
    status: str = Field(description="Active | Closed | Under Revision | Verification Required")
    notes: str = Field(min_length=3)
    source_url: Optional[str] = None


class SchemeExplorerRequest(BaseModel):
    query: str = Field(min_length=2, max_length=1000)
    government_level: Optional[str] = None
    sector: Optional[str] = None


class RAGCitation(BaseModel):
    scheme_id: Optional[str] = None
    scheme_name: str
    source_title: str
    source_url: str
    section_ref: str
    excerpt: str
    score: float


class SchemeExplorerResponse(BaseModel):
    query: str
    mode: str
    answer_summary: str
    interpreted_intent: Dict[str, Any]
    matched_schemes: List[SchemeSummaryOut]
    citations: List[RAGCitation]


class ProjectCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    objective: str = Field(min_length=10)
    location: str = Field(min_length=2, max_length=255)
    district: str = "Kanniyakumari"
    panchayat_or_ulb: str = "Village Panchayat"
    sector: str = "Renewable Energy"
    estimated_budget_inr: float = Field(gt=0)
    beneficiaries: str = Field(min_length=3)
    components: List[str] = Field(default_factory=list)
    timeline_months: int = Field(default=12, ge=1, le=120)
    requirements_notes: Optional[str] = None


class AgentStageStatus(BaseModel):
    stage: str
    agent_name: str
    status: str  # completed | failed | skipped
    detail: str
    duration_ms: int


class SchemeMatchOut(BaseModel):
    id: str
    scheme_id: str
    scheme_name: str
    scheme_code: str
    government_level: str
    ministry_or_department: str
    sector: str
    status: str
    official_source_url: str
    relevance_score: float
    eligibility_status: str
    score_breakdown: Dict[str, Any]
    matching_reasons: List[str]
    important_restrictions: List[str]
    unverified_conditions: List[str]
    convergence_group: Optional[str] = None
    recommended_share_inr: float
    is_selected: bool
    funding_details: List[SchemeFundingDetailOut] = Field(default_factory=list)
    required_documents: List[SchemeDocumentOut] = Field(default_factory=list)


class ProjectOut(BaseModel):
    id: str
    title: str
    objective: str
    location: str
    district: str
    panchayat_or_ulb: str
    sector: str
    estimated_budget_inr: float
    beneficiaries: str
    components: List[str]
    timeline_months: int
    requirements_notes: Optional[str] = None
    status: str
    analysis_mode: str
    is_demo: bool
    agent_timeline: List[AgentStageStatus] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProjectAnalysisOut(BaseModel):
    project: ProjectOut
    extracted_parameters: Dict[str, Any]
    matches: List[SchemeMatchOut]
    convergence_recommendations: List[Dict[str, Any]]
    funding_summary: Dict[str, Any]


class ComplianceEvaluateRequest(BaseModel):
    project_id: str
    scheme_id: str
    uploaded_document_id: Optional[str] = None
    additional_notes: Optional[str] = None
    confirmed_inputs: Dict[str, Any] = Field(default_factory=dict)


class ComplianceChecklistItemOut(BaseModel):
    id: str
    requirement: str
    result: str
    explanation: str
    supporting_evidence: str
    source_reference: str
    guideline_section: str

    model_config = {"from_attributes": True}


class ComplianceAssessmentOut(BaseModel):
    id: str
    project_id: str
    scheme_id: str
    scheme_name: Optional[str] = None
    uploaded_document_id: Optional[str] = None
    overall_status: str
    summary: str
    authority_notice: str
    created_at: datetime
    checklist_items: List[ComplianceChecklistItemOut] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class UploadedDocumentOut(BaseModel):
    id: str
    project_id: Optional[str] = None
    scheme_id: Optional[str] = None
    filename: str
    content_type: str
    file_size_bytes: int
    page_count: int
    extracted_preview: str
    created_at: datetime


class RoadmapTaskOut(BaseModel):
    id: str
    step_number: int
    phase_name: str
    required_action: str
    responsible_authority: str
    required_documents: List[str]
    dependencies: List[str]
    status: str
    pending_requirements: List[str]

    model_config = {"from_attributes": True}


class ImplementationRoadmapOut(BaseModel):
    id: str
    project_id: str
    title: str
    total_steps: int
    estimated_duration_months: int
    summary: str
    created_at: datetime
    tasks: List[RoadmapTaskOut] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class RoadmapTaskStatusUpdate(BaseModel):
    status: str = Field(description="Completed | In Progress | Pending | Blocked")


class ReportOut(BaseModel):
    id: str
    project_id: str
    report_type: str
    title: str
    summary_json: Dict[str, Any]
    created_at: datetime

    model_config = {"from_attributes": True}


class AuditLogOut(BaseModel):
    id: str
    user_email: str
    action: str
    resource_type: str
    resource_id: Optional[str] = None
    details: Dict[str, Any]
    ip_address: str
    created_at: datetime

    model_config = {"from_attributes": True}


class DashboardAnalyticsOut(BaseModel):
    total_schemes: int
    central_schemes: int
    state_schemes: int
    verification_required_schemes: int
    projects_analysed: int
    recommended_funding_opportunities: int
    compliance_assessments: int
    pending_approvals: int
    scheme_distribution_by_level: List[Dict[str, Any]]
    sector_distribution: List[Dict[str, Any]]
    compliance_status_distribution: List[Dict[str, Any]]
    funding_opportunity_analysis: List[Dict[str, Any]]
    recent_projects: List[Dict[str, Any]]
    recent_activity: List[AuditLogOut]
    data_label: str
