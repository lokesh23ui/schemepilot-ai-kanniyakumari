export interface Role {
  id: string;
  name: "admin" | "officer" | "evaluator" | string;
  description: string;
  permissions: string[];
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  designation: string;
  department: string;
  district: string;
  is_active: boolean;
  is_demo: boolean;
  role: Role;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface SchemeEligibilityRule {
  id: string;
  rule_title: string;
  rule_type: string;
  condition_text: string;
  income_limit?: string | null;
  age_limit?: string | null;
  location_scope: string;
  applicant_type: string;
  is_mandatory: boolean;
  source_reference: string;
}

export interface SchemeFundingDetail {
  id: string;
  assistance_type: string;
  funding_pattern: string;
  central_share_pct: number;
  state_share_pct: number;
  beneficiary_share_pct: number;
  financial_ceiling_inr?: number | null;
  ceiling_description: string;
  eligible_components: string[];
  prohibited_components: string[];
  convergence_notes: string;
}

export interface SchemeDocument {
  id: string;
  title: string;
  document_type: string;
  is_required: boolean;
  source_url?: string | null;
  notes?: string | null;
}

export interface SchemeSource {
  id: string;
  source_name: string;
  source_url: string;
  circular_number?: string | null;
  published_date?: string | null;
  verified_by: string;
  verified_at: string;
}

export interface SchemeVerificationHistory {
  id: string;
  previous_status: string;
  new_status: string;
  verified_by_user_id?: string | null;
  notes: string;
  source_url?: string | null;
  created_at: string;
}

export interface SchemeSummary {
  id: string;
  code: string;
  name: string;
  government_level: "Central" | "Tamil Nadu" | string;
  ministry_or_department: string;
  sector: string;
  category: string;
  objective: string;
  description: string;
  beneficiaries: string;
  application_process: string;
  application_url: string;
  official_source_url: string;
  status: "Active" | "Closed" | "Under Revision" | "Verification Required" | string;
  last_verified_at: string;
  is_illustrative: boolean;
  tags: string[];
  is_bookmarked: boolean;
  funding_details: SchemeFundingDetail[];
}

export interface SchemeDetail extends SchemeSummary {
  eligibility_rules: SchemeEligibilityRule[];
  documents: SchemeDocument[];
  sources: SchemeSource[];
  verification_history: SchemeVerificationHistory[];
  related_schemes: SchemeSummary[];
}

export interface RAGCitation {
  scheme_id?: string | null;
  scheme_name: string;
  source_title: string;
  source_url: string;
  section_ref: string;
  excerpt: string;
  score: number;
}

export interface SchemeExplorerResponse {
  query: string;
  mode: string;
  answer_summary: string;
  interpreted_intent: Record<string, unknown>;
  matched_schemes: SchemeSummary[];
  citations: RAGCitation[];
}

export interface AgentStageStatus {
  stage: string;
  agent_name: string;
  status: string;
  detail: string;
  duration_ms: number;
}

export interface Project {
  id: string;
  title: string;
  objective: string;
  location: string;
  district: string;
  panchayat_or_ulb: string;
  sector: string;
  estimated_budget_inr: number;
  beneficiaries: string;
  components: string[];
  timeline_months: number;
  requirements_notes?: string | null;
  status: string;
  analysis_mode: string;
  is_demo: boolean;
  agent_timeline: AgentStageStatus[];
  created_at: string;
  updated_at: string;
}

export interface SchemeMatch {
  id: string;
  scheme_id: string;
  scheme_name: string;
  scheme_code: string;
  government_level: string;
  ministry_or_department: string;
  sector: string;
  status: string;
  official_source_url: string;
  relevance_score: number;
  eligibility_status: string;
  score_breakdown: Record<string, unknown>;
  matching_reasons: string[];
  important_restrictions: string[];
  unverified_conditions: string[];
  convergence_group?: string | null;
  recommended_share_inr: number;
  is_selected: boolean;
  funding_details: SchemeFundingDetail[];
  required_documents: SchemeDocument[];
}

export interface ConvergenceRecommendation {
  scheme_a: string;
  scheme_a_code: string;
  scheme_b: string;
  scheme_b_code: string;
  compatibility: string;
  convergence_group: string;
  rationale: string;
  anti_duplication_guardrail: string;
}

export interface FundingSummary {
  estimated_budget_inr: number;
  recommended_covered_inr: number;
  uncovered_gap_inr: number;
  central_contribution_inr: number;
  state_contribution_inr: number;
  community_or_local_body_share_inr: number;
  selected_schemes_count: number;
  advisory: string;
}

export interface ProjectAnalysis {
  project: Project;
  extracted_parameters: Record<string, unknown>;
  matches: SchemeMatch[];
  convergence_recommendations: ConvergenceRecommendation[];
  funding_summary: FundingSummary;
}

export interface ComplianceChecklistItem {
  id: string;
  requirement: string;
  result: "Pass" | "Fail" | "Needs Verification" | string;
  explanation: string;
  supporting_evidence: string;
  source_reference: string;
  guideline_section: string;
}

export interface ComplianceAssessment {
  id: string;
  project_id: string;
  scheme_id: string;
  scheme_name?: string | null;
  uploaded_document_id?: string | null;
  overall_status: string;
  summary: string;
  authority_notice: string;
  created_at: string;
  checklist_items: ComplianceChecklistItem[];
}

export interface UploadedDocument {
  id: string;
  project_id?: string | null;
  scheme_id?: string | null;
  filename: string;
  content_type: string;
  file_size_bytes: number;
  page_count: number;
  extracted_preview: string;
  created_at: string;
}

export interface RoadmapTask {
  id: string;
  step_number: number;
  phase_name: string;
  required_action: string;
  responsible_authority: string;
  required_documents: string[];
  dependencies: string[];
  status: "Completed" | "In Progress" | "Pending" | "Blocked" | string;
  pending_requirements: string[];
}

export interface ImplementationRoadmap {
  id: string;
  project_id: string;
  title: string;
  total_steps: number;
  estimated_duration_months: number;
  summary: string;
  created_at: string;
  tasks: RoadmapTask[];
}

export interface ReportRecord {
  id: string;
  project_id: string;
  report_type: string;
  title: string;
  summary_json: Record<string, unknown>;
  created_at: string;
}

export interface AuditLog {
  id: string;
  user_email: string;
  action: string;
  resource_type: string;
  resource_id?: string | null;
  details: Record<string, unknown>;
  ip_address: string;
  created_at: string;
}

export interface DashboardAnalytics {
  total_schemes: number;
  central_schemes: number;
  state_schemes: number;
  verification_required_schemes: number;
  projects_analysed: number;
  recommended_funding_opportunities: number;
  compliance_assessments: number;
  pending_approvals: number;
  scheme_distribution_by_level: { level: string; count: number }[];
  sector_distribution: { sector: string; count: number }[];
  compliance_status_distribution: { status: string; count: number }[];
  funding_opportunity_analysis: { scheme: string; allocated_inr: number }[];
  recent_projects: {
    id: string;
    title: string;
    location: string;
    sector: string;
    estimated_budget_inr: number;
    status: string;
    is_demo: boolean;
    updated_at: string;
  }[];
  recent_activity: AuditLog[];
  data_label: string;
}
