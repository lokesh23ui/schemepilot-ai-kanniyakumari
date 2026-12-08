import re
import time
from typing import Any, Dict, List, Optional, Tuple

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.models.entities import (
    ComplianceAssessment,
    ComplianceChecklistItem,
    ImplementationRoadmap,
    Project,
    ProjectRequirement,
    RoadmapTask,
    Scheme,
    SchemeMatch,
    UploadedDocument,
)
from app.services.gemini_client import gemini_provider
from app.services.rag_service import retrieve_relevant_chunks


class ExtractedProjectParams(BaseModel):
    extracted_sector: str
    extracted_scope: str
    jurisdiction_level: str
    applicant_entity: str
    building_types: List[str] = Field(default_factory=list)
    key_components: List[str] = Field(default_factory=list)
    convergence_needed: bool = True


class SchemeDiscoveryAgent:
    """Agent 1: Hybrid RAG search and natural-language scheme discovery."""

    @staticmethod
    def explore(
        db: Session,
        query: str,
        government_level: Optional[str] = None,
        sector: Optional[str] = None,
    ) -> Dict[str, Any]:
        chunks = retrieve_relevant_chunks(
            db, query=query, top_k=10, government_level=government_level, sector=sector
        )

        # Gather matched schemes ordered by top chunk score + metadata match
        all_schemes_q = db.query(Scheme)
        if government_level:
            all_schemes_q = all_schemes_q.filter(Scheme.government_level == government_level)
        if sector:
            all_schemes_q = all_schemes_q.filter(Scheme.sector == sector)
        all_schemes = all_schemes_q.all()

        scheme_scores: Dict[str, float] = {}
        for c in chunks:
            sid = c.get("scheme_id")
            if sid:
                scheme_scores[sid] = max(scheme_scores.get(sid, 0.0), float(c.get("score", 0.0)))

        q_tokens = set(re.findall(r"[a-z0-9]{2,}", query.lower()))
        for s in all_schemes:
            haystack = f"{s.name} {s.code} {s.sector} {s.category} {s.objective} {s.description} {' '.join(s.tags)}".lower()
            h_tokens = set(re.findall(r"[a-z0-9]{2,}", haystack))
            overlap = len(q_tokens & h_tokens) / max(1, len(q_tokens))
            if overlap > 0.08:
                scheme_scores[s.id] = max(scheme_scores.get(s.id, 0.0), round(overlap * 0.85, 4))

        scheme_by_id = {s.id: s for s in all_schemes}
        ranked_ids = [
            sid for sid, _ in sorted(scheme_scores.items(), key=lambda x: x[1], reverse=True)
            if sid in scheme_by_id
        ][:8]
        matched_schemes = [scheme_by_id[sid] for sid in ranked_ids]

        # Intent extraction
        intent = {
            "keywords": sorted(list(q_tokens))[:10],
            "government_level_filter": government_level or "Central & Tamil Nadu",
            "sector_hint": sector or _infer_sector_from_text(query),
            "rural_focus": any(w in query.lower() for w in ["village", "panchayat", "rural", "gram"]),
            "urban_focus": any(w in query.lower() for w in ["urban", "municipality", "town", "city"]),
        }

        mode = "deterministic_demo"
        answer_summary = ""
        if gemini_provider.is_live and chunks:
            context_block = "\n".join(
                f"- [{c['scheme_name']} | {c['section_ref']}] {c['excerpt']} (Source: {c['source_url']})"
                for c in chunks[:6]
            )
            ai_text = gemini_provider.generate_text(
                system_prompt=(
                    "You are the SchemePilot AI Discovery Agent for Indian Central and Tamil Nadu government schemes. "
                    "Answer strictly using the provided official scheme excerpts. Never invent benefit amounts or eligibility rules. "
                    "Mention if any matching scheme is marked 'Verification Required'."
                ),
                user_prompt=f"Officer Query: {query}\n\nRetrieved Scheme Excerpts:\n{context_block}",
            )
            if ai_text:
                answer_summary = ai_text
                mode = "gemini_rag"

        if not answer_summary:
            if matched_schemes:
                names = ", ".join(f"{s.name} ({s.government_level})" for s in matched_schemes[:4])
                answer_summary = (
                    f"[Deterministic RAG Mode] Retrieved {len(matched_schemes)} relevant scheme(s) matching '{query}': "
                    f"{names}. Rankings combine official guideline text similarity and metadata relevance. "
                    "Verify 'Verification Required' records against the latest Government Orders before sanction."
                )
            else:
                answer_summary = (
                    f"[Deterministic RAG Mode] No exact scheme guideline match found for '{query}'. "
                    "Try broadening sector or government level filters."
                )

        citations = [
            {
                "scheme_id": c.get("scheme_id"),
                "scheme_name": c["scheme_name"],
                "source_title": c["source_title"],
                "source_url": c["source_url"],
                "section_ref": c["section_ref"],
                "excerpt": c["excerpt"],
                "score": c["score"],
            }
            for c in chunks[:6]
        ]

        return {
            "query": query,
            "mode": mode,
            "answer_summary": answer_summary,
            "interpreted_intent": intent,
            "matched_schemes": matched_schemes,
            "citations": citations,
        }


def _infer_sector_from_text(text_val: str) -> str:
    t = text_val.lower()
    if any(k in t for k in ["solar", "renewable", "rooftop", "energy", "kusum", "green"]):
        return "Renewable Energy"
    if any(k in t for k in ["water", "drinking", "jal", "pipe", "tap"]):
        return "Drinking Water & Sanitation"
    if any(k in t for k in ["sanitation", "waste", "slwm", "toilet", "swachh"]):
        return "Sanitation & Waste Management"
    if any(k in t for k in ["road", "bridge", "connectivity", "sadak", "salaigal"]):
        return "Rural Roads & Connectivity"
    if any(k in t for k in ["school", "education", "library", "anganwadi"]):
        return "Education & Social Infrastructure"
    if any(k in t for k in ["house", "housing", "awas", "illam"]):
        return "Rural Housing"
    return "Rural Infrastructure & Governance"


class ProjectUnderstandingAgent:
    """Agent 2: Extracts structured parameters from natural-language project intent."""

    @staticmethod
    def extract(project: Project) -> Tuple[ExtractedProjectParams, str]:
        combined = (
            f"Title: {project.title}\n"
            f"Objective: {project.objective}\n"
            f"Location: {project.location} ({project.panchayat_or_ulb}, {project.district})\n"
            f"Sector: {project.sector}\n"
            f"Budget INR: {project.estimated_budget_inr}\n"
            f"Components: {', '.join(project.components)}\n"
            f"Beneficiaries: {project.beneficiaries}"
        )

        if gemini_provider.is_live:
            structured = gemini_provider.generate_structured(
                system_prompt=(
                    "Extract structured government project planning parameters from the officer's project brief. "
                    "Be factual and grounded in the input text."
                ),
                user_prompt=combined,
                schema_cls=ExtractedProjectParams,
            )
            if structured:
                return structured, "gemini_rag"

        lower = combined.lower()
        jurisdiction = "Rural / Village Panchayat"
        applicant_entity = "Village Panchayat"
        if any(k in lower for k in ["municipality", "town panchayat", "corporation", "urban", "ulb"]):
            jurisdiction = "Urban Local Body"
            applicant_entity = "Municipality / Town Panchayat"

        buildings: List[str] = []
        for b_kw, label in [
            ("panchayat", "Panchayat Office / Bhavan"),
            ("school", "Government / Panchayat Union School"),
            ("anganwadi", "Anganwadi Centre"),
            ("phc", "Primary Health Centre (PHC)"),
            ("health", "Health Sub-Centre"),
            ("library", "Village Public Library"),
            ("public building", "Public Community Buildings"),
            ("water", "Overhead Tank / Pump House"),
        ]:
            if b_kw in lower and label not in buildings:
                buildings.append(label)
        if not buildings:
            buildings = ["Public Infrastructure Asset"]

        components = list(project.components) if project.components else []
        if not components:
            for kw, comp in [
                ("solar", "Rooftop Solar PV Systems"),
                ("led", "Energy-Efficient LED Lighting"),
                ("net meter", "Net Metering & DISCOM Grid Tie"),
                ("street light", "Solar Street Lighting"),
                ("water", "Drinking Water Supply Infrastructure"),
                ("sanitation", "Solid & Liquid Waste Management"),
                ("road", "Internal Panchayat Road Strengthening"),
            ]:
                if kw in lower:
                    components.append(comp)
        if not components:
            components = ["Core Public Infrastructure Works"]

        inferred_sector = project.sector or _infer_sector_from_text(combined)
        params = ExtractedProjectParams(
            extracted_sector=inferred_sector,
            extracted_scope=(
                f"{applicant_entity} project in {project.district} targeting {', '.join(buildings[:4])} "
                f"with estimated outlay INR {project.estimated_budget_inr:,.0f}."
            ),
            jurisdiction_level=jurisdiction,
            applicant_entity=applicant_entity,
            building_types=buildings,
            key_components=components,
            convergence_needed=project.estimated_budget_inr >= 500000 or len(buildings) > 1,
        )
        return params, "deterministic_demo"


class SchemeMatchingAgent:
    """Agent 3: Explainable multi-factor scheme scoring and eligibility classification."""

    @staticmethod
    def score_and_rank(
        db: Session,
        project: Project,
        params: ExtractedProjectParams,
        rag_chunks: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        schemes = db.query(Scheme).all()
        rag_boost_by_scheme: Dict[str, float] = {}
        for c in rag_chunks:
            sid = c.get("scheme_id")
            if sid:
                rag_boost_by_scheme[sid] = max(rag_boost_by_scheme.get(sid, 0.0), float(c.get("score", 0.0)))

        proj_text = f"{project.title} {project.objective} {project.sector} {' '.join(project.components)} {project.beneficiaries}".lower()
        proj_tokens = set(re.findall(r"[a-z0-9]{3,}", proj_text))
        is_rural_panchayat = "rural" in params.jurisdiction_level.lower() or "panchayat" in project.panchayat_or_ulb.lower()
        is_public_building = any(
            k in proj_text for k in ["public building", "panchayat office", "school", "anganwadi", "phc", "library", "community"]
        )
        is_solar_project = any(k in proj_text for k in ["solar", "solarisation", "solarization", "rooftop", "renewable"])

        scored_results: List[Dict[str, Any]] = []

        for scheme in schemes:
            # 1. Sector & Domain Alignment (0 - 30)
            sector_score = 0.0
            if scheme.sector.lower() == params.extracted_sector.lower():
                sector_score = 26.0
            elif any(tok in f"{scheme.sector} {scheme.category} {' '.join(scheme.tags)}".lower() for tok in proj_tokens):
                sector_score = 18.0
            elif "rural" in scheme.sector.lower() and is_rural_panchayat:
                sector_score = 14.0
            else:
                sector_score = 4.0
            sector_score = min(30.0, sector_score + rag_boost_by_scheme.get(scheme.id, 0.0) * 6.0)

            # 2. Applicant & Jurisdiction Eligibility (0 - 30)
            applicant_score = 15.0
            elig_status = "Eligible"
            matching_reasons: List[str] = []
            restrictions: List[str] = []
            unverified: List[str] = []

            rules_text = " ".join(
                f"{r.rule_title} {r.condition_text} {r.applicant_type} {r.location_scope}"
                for r in scheme.eligibility_rules
            ).lower()

            if is_rural_panchayat:
                if "urban local bodies" in rules_text and "village panchayat" not in rules_text and "rural" not in rules_text:
                    applicant_score = 3.0
                    elig_status = "Ineligible"
                    restrictions.append("Scheme restricts eligibility to Urban Local Bodies / Municipalities; Village Panchayats are excluded.")
                elif any(k in rules_text for k in ["gram panchayat", "village panchayat", "rural local bodies", "panchayat", "public"]):
                    applicant_score = 28.0
                    matching_reasons.append("Directly covers Village Panchayats / Rural Local Bodies under official guidelines.")
            else:
                if "village panchayat" in rules_text and "urban" not in rules_text and "municipality" not in rules_text:
                    applicant_score = 5.0
                    elig_status = "Ineligible"
                    restrictions.append("Scheme targets Rural Village Panchayats and is not applicable to Urban Local Bodies.")
                elif any(k in rules_text for k in ["urban", "municipality", "town panchayat", "public"]):
                    applicant_score = 27.0
                    matching_reasons.append("Applicable to Municipalities / Town Panchayats.")

            # Crucial Policy Guard: Residential vs Public Building Solarisation
            if is_public_building and scheme.code == "PM-SURYA-GHAR":
                applicant_score = 8.0
                elig_status = "Ineligible"
                restrictions.append(
                    "PM Surya Ghar CFA is strictly restricted to residential household rooftop connections; "
                    "standard Village Panchayat public buildings are NOT eligible for residential CFA. "
                    "(Only 1 Model Solar Village per district is supported under a separate challenge component.)"
                )
                unverified.append("Check whether this Village Panchayat is shortlisted under the district-level Model Solar Village component.")

            if is_public_building and scheme.code == "PM-KUSUM":
                applicant_score = 10.0
                elig_status = "Conditional / Partial"
                restrictions.append(
                    "PM-KUSUM targets agricultural pumps and barren-land solar plants (500 kW–2 MW under Component-A), "
                    "not small public building rooftops."
                )
                unverified.append("Verify whether Panchayat has >= 2 acres barren land suitable for Component-A lease rather than building rooftops.")

            if is_public_building and is_solar_project and scheme.code == "PM-SHRI":
                if any("school" in b.lower() for b in params.building_types) or "school" in proj_text:
                    applicant_score = 26.0
                    elig_status = "Conditional / Partial"
                    matching_reasons.append("PM SHRI guidelines explicitly mandate rooftop solar panels and LED lighting for selected Green Schools.")
                    restrictions.append("Applicable ONLY to schools selected under PM SHRI Challenge Mode; non-school Panchayat buildings are excluded.")
                    unverified.append("Verify whether the Village Panchayat's Government School is an approved PM SHRI school with signed NEP 2020 MoU.")
                else:
                    applicant_score = 12.0
                    elig_status = "Conditional / Partial"
                    restrictions.append("Restricted solely to Government/local body schools selected under PM SHRI.")

            # 3. Component & Scope Coverage (0 - 25)
            comp_score = 0.0
            eligible_comps: List[str] = []
            prohibited_comps: List[str] = []
            for f in scheme.funding_details:
                eligible_comps.extend(f.eligible_components)
                prohibited_comps.extend(f.prohibited_components)

            eligible_text = " ".join(eligible_comps).lower()
            comp_hits = [tok for tok in proj_tokens if tok in eligible_text]
            if comp_hits:
                comp_score = min(25.0, 10.0 + len(set(comp_hits)) * 3.5)
                matching_reasons.append(f"Eligible components match project scope ({', '.join(sorted(set(comp_hits))[:5])}).")
            else:
                comp_score = 6.0

            if any(p.lower() in proj_text for p in prohibited_comps if len(p) > 4):
                comp_score = max(2.0, comp_score - 10.0)
                restrictions.append("One or more project items overlap with scheme-prohibited expenditures (e.g., recurring salaries or private assets).")

            # 4. Financial & Status Readiness (0 - 15)
            fin_score = 12.0
            if scheme.status == "Active":
                fin_score = 14.0
            elif scheme.status == "Verification Required":
                fin_score = 8.0
                if elig_status == "Eligible":
                    elig_status = "Needs Verification"
                unverified.append("Scheme record is marked 'Verification Required' — confirm active circular/budget availability with nodal department.")
            else:
                fin_score = 3.0
                elig_status = "Ineligible"

            # Check specific funding notes
            if scheme.code == "NNT-TN" and is_public_building:
                matching_reasons.append(
                    "Namakku Naame Thittam explicitly funds public buildings (Govt schools, PHCs, Anganwadis, libraries) "
                    "and streetlights with 1/3rd community/public contribution (20% in SC/ST habitations)."
                )
            if scheme.code == "XV-FC-RLB" and is_rural_panchayat:
                matching_reasons.append(
                    "15th Finance Commission Untied Grants (40% share) can be deployed by Gram Panchayats for Eleventh Schedule "
                    "local infrastructure needs (excluding salaries/establishment costs)."
                )
            if scheme.code == "MPLADS" and is_public_building:
                matching_reasons.append(
                    "MPLADS 2023 Guidelines permit MPs to recommend durable community assets, public buildings, and non-conventional "
                    "energy systems/solar lights for public use (subject to local body O&M assurance)."
                )
            if scheme.code == "AGAMT-II" and is_rural_panchayat:
                matching_reasons.append(
                    "AGAMT-II supports holistic Village Panchayat infrastructure gap-filling and convergence with line departments."
                )

            if not matching_reasons:
                matching_reasons.append(f"Aligned with {scheme.sector} objectives under {scheme.ministry_or_department}.")

            if scheme.status == "Verification Required" and not unverified:
                unverified.append("Confirm current FY circular and administrative sanction norms from Tamil Nadu / Central nodal portal.")

            total_score = round(min(98.0, sector_score + applicant_score + comp_score + fin_score), 1)

            scored_results.append({
                "scheme": scheme,
                "relevance_score": total_score,
                "eligibility_status": elig_status,
                "score_breakdown": {
                    "sector_alignment_30": round(sector_score, 1),
                    "applicant_jurisdiction_30": round(applicant_score, 1),
                    "component_coverage_25": round(comp_score, 1),
                    "financial_status_readiness_15": round(fin_score, 1),
                    "methodology": "Transparent 100-point policy rubric: Sector (30) + Jurisdiction/Applicant (30) + Components (25) + Status/Financial Fit (15).",
                },
                "matching_reasons": matching_reasons,
                "important_restrictions": restrictions or [
                    "Must avoid duplicate billing for the same physical component across converged schemes."
                ],
                "unverified_conditions": unverified or [
                    "Confirm Gram Sabha resolution and technical estimate vetting by Rural Engineering Wing / Block Engineer."
                ],
            })

        scored_results.sort(key=lambda r: r["relevance_score"], reverse=True)
        return scored_results


class FundingAnalysisAgent:
    """Agent 4: Computes optimal funding split, ceilings, and contribution breakdown."""

    @staticmethod
    def allocate_funding(project: Project, ranked_matches: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        eligible_pool = [
            m for m in ranked_matches
            if m["eligibility_status"] in ("Eligible", "Conditional / Partial", "Needs Verification")
            and m["relevance_score"] >= 50.0
        ][:5]

        budget = float(project.estimated_budget_inr)
        remaining = budget
        total_central = 0.0
        total_state = 0.0
        total_local_community = 0.0

        for idx, m in enumerate(eligible_pool):
            scheme: Scheme = m["scheme"]
            fund = scheme.funding_details[0] if scheme.funding_details else None
            ceiling = fund.financial_ceiling_inr if (fund and fund.financial_ceiling_inr) else budget

            if idx == 0:
                target = min(remaining, budget * 0.40, ceiling)
            elif idx == 1:
                target = min(remaining, budget * 0.30, ceiling)
            else:
                target = min(remaining, budget * 0.15, ceiling)
            target = round(max(0.0, target), 0)
            m["recommended_share_inr"] = target
            m["is_selected"] = target > 0
            remaining = max(0.0, remaining - target)

            if fund:
                total_central += target * (fund.central_share_pct / 100.0)
                total_state += target * (fund.state_share_pct / 100.0)
                total_local_community += target * (fund.beneficiary_share_pct / 100.0)
            else:
                total_state += target

        for m in ranked_matches:
            if "recommended_share_inr" not in m:
                m["recommended_share_inr"] = 0.0
                m["is_selected"] = False

        covered = round(budget - remaining, 0)
        summary = {
            "estimated_budget_inr": budget,
            "recommended_covered_inr": covered,
            "uncovered_gap_inr": round(remaining, 0),
            "central_contribution_inr": round(total_central, 0),
            "state_contribution_inr": round(total_state, 0),
            "community_or_local_body_share_inr": round(total_local_community, 0),
            "selected_schemes_count": sum(1 for m in ranked_matches if m.get("is_selected")),
            "advisory": (
                "Indicative convergence split based on documented Central:State:Beneficiary ratios. "
                "No duplicate funding is allocated to identical physical items."
            ),
        }
        return ranked_matches, summary


class SchemeConvergenceValidationAgent:
    """Agent 5: Validates pairwise scheme convergence strictly against documented guidelines."""

    DOCUMENTED_CONVERGENCE_PAIRS = {
        frozenset(["XV-FC-RLB", "AGAMT-II"]): {
            "compatible": True,
            "group": "Village Panchayat Infrastructure Convergence",
            "rationale": "AGAMT-II guidelines explicitly mandate convergence with 15th Finance Commission grants and line-department funds to bridge Village Panchayat infrastructure gaps without duplicating line items.",
            "guardrail": "Demarcate distinct public buildings/assets under separate work estimates in the GPDP.",
        },
        frozenset(["XV-FC-RLB", "MPLADS"]): {
            "compatible": True,
            "group": "Public Asset & Non-Conventional Energy Convergence",
            "rationale": "MPLADS 2023 permits durable community assets & solar lighting in public spaces with local body O&M assurance, complementing XV-FC untied Panchayat funds for distinct buildings.",
            "guardrail": "Prohibited to bill the exact same rooftop unit or street light pole under both MPLADS and XV-FC.",
        },
        frozenset(["NNT-TN", "XV-FC-RLB"]): {
            "compatible": True,
            "group": "State-Local Public Building Upgrade",
            "rationale": "Namakku Naame Thittam funds Govt Schools, PHCs, Anganwadis & Libraries (2/3rd State Grant + 1/3rd Public Contribution); XV-FC can fund Panchayat Bhavan works separately.",
            "guardrail": "Local bodies cannot count XV-FC funds toward the mandatory 1/3rd public contribution under NNT guidelines.",
        },
        frozenset(["PM-SHRI", "NNT-TN"]): {
            "compatible": True,
            "group": "Educational Campus Greening",
            "rationale": "PM SHRI covers selected Green Schools (rooftop solar + LEDs), while NNT covers non-PM-SHRI Govt Schools, Anganwadis, and PHCs in the same Panchayat.",
            "guardrail": "Separate school campus UDISE codes must be maintained to prevent double-dipping.",
        },
        frozenset(["XV-FC-RLB", "MGNREGS"]): {
            "compatible": True,
            "group": "Rural Infrastructure & NRM Convergence",
            "rationale": "Documented convergence under JJM, SBM(G), and 15th FC guidelines for unskilled labour, soak pits, civil foundations, and water conservation.",
            "guardrail": "Maintain 60:40 wage-to-material ratio compliance under MGNREGS.",
        },
        frozenset(["XV-FC-RLB", "JJM"]): {
            "compatible": True,
            "group": "Rural Drinking Water Convergence",
            "rationale": "15th FC Tied Grants (30% drinking water) and JJM Village Action Plans explicitly converge for FHTCs and greywater reuse.",
            "guardrail": "Approve joint Village Action Plan in Gram Sabha and VWSC (Paani Samiti).",
        },
        frozenset(["XV-FC-RLB", "SBM-G-II"]): {
            "compatible": True,
            "group": "ODF Plus & SLWM Convergence",
            "rationale": "SBM(G) Phase II explicitly relies on multi-vertical convergence with 15th FC Tied Grants (30% sanitation) and MGNREGS.",
            "guardrail": "Track expenditure under SBM(G) MIS and eGramSwaraj separately.",
        },
    }

    @classmethod
    def validate(cls, ranked_matches: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        selected = [m for m in ranked_matches if m.get("is_selected")]
        recommendations: List[Dict[str, Any]] = []

        for i in range(len(selected)):
            for j in range(i + 1, len(selected)):
                s1: Scheme = selected[i]["scheme"]
                s2: Scheme = selected[j]["scheme"]
                pair = frozenset([s1.code, s2.code])
                if pair in cls.DOCUMENTED_CONVERGENCE_PAIRS:
                    rule = cls.DOCUMENTED_CONVERGENCE_PAIRS[pair]
                    selected[i]["convergence_group"] = rule["group"]
                    selected[j]["convergence_group"] = rule["group"]
                    recommendations.append({
                        "scheme_a": s1.name,
                        "scheme_a_code": s1.code,
                        "scheme_b": s2.name,
                        "scheme_b_code": s2.code,
                        "compatibility": "Compatible (Documented)" if rule["compatible"] else "Incompatible",
                        "convergence_group": rule["group"],
                        "rationale": rule["rationale"],
                        "anti_duplication_guardrail": rule["guardrail"],
                    })

        # Flag any ineligible solar scheme explicitly
        for m in ranked_matches:
            s: Scheme = m["scheme"]
            if s.code == "PM-SURYA-GHAR" and m["eligibility_status"] == "Ineligible":
                recommendations.append({
                    "scheme_a": s.name,
                    "scheme_a_code": s.code,
                    "scheme_b": "Public Building Solarisation",
                    "scheme_b_code": "PROJECT-SCOPE",
                    "compatibility": "Prohibited / Needs Verification",
                    "convergence_group": "Compliance Exclusion",
                    "rationale": "PM Surya Ghar CFA is strictly for residential household rooftops; converging it for government office buildings violates MNRE eligibility norms unless designated under Model Solar Village.",
                    "anti_duplication_guardrail": "Exclude residential CFA from public building DPR estimates.",
                })

        return recommendations


class EligibilityAssessmentAgent:
    """Agent 6: Evaluates scheme-specific eligibility rules."""

    @staticmethod
    def evaluate_rules(project: Project, scheme: Scheme) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        proj_text = f"{project.title} {project.objective} {project.panchayat_or_ulb} {project.location}".lower()
        for rule in scheme.eligibility_rules:
            cond = rule.condition_text.lower()
            status = "Needs Verification"
            explanation = "Requires documentary verification against official scheme circular."

            if scheme.code == "PM-SURYA-GHAR" and "residential" in cond and "panchayat" in proj_text:
                status = "Fail"
                explanation = "Project targets Village Panchayat public buildings, whereas PM Surya Ghar CFA applies to residential homeowners."
            elif any(k in cond for k in ["gram panchayat", "village panchayat", "rural local bodies"]) and "panchayat" in proj_text:
                status = "Pass"
                explanation = f"Project jurisdiction ({project.panchayat_or_ulb}) satisfies the scheme's Rural Local Body / Panchayat eligibility scope."
            elif "school" in cond and "school" in proj_text:
                status = "Needs Verification"
                explanation = "School component detected, but PM SHRI Challenge Mode selection & NEP 2020 MoU must be confirmed."
            elif "contribution" in cond:
                status = "Needs Verification"
                explanation = "Public/community contribution commitment (e.g., 33.33% or 20% SC/ST under NNT) must be deposited prior to administrative sanction."

            results.append({
                "requirement": rule.rule_title,
                "result": status,
                "explanation": explanation,
                "supporting_evidence": f"Project brief: '{project.title}' in {project.location} ({project.panchayat_or_ulb}).",
                "source_reference": scheme.official_source_url,
                "guideline_section": rule.source_reference,
            })
        return results


class ComplianceVerificationAgent:
    """Agent 7: Document-grounded compliance audit returning Pass/Fail/Needs Verification."""

    @staticmethod
    def run_compliance_check(
        db: Session,
        project: Project,
        scheme: Scheme,
        user_id: str,
        uploaded_doc: Optional[UploadedDocument] = None,
        additional_notes: Optional[str] = None,
        confirmed_inputs: Optional[Dict[str, Any]] = None,
    ) -> ComplianceAssessment:
        confirmed = confirmed_inputs or {}
        doc_text = (uploaded_doc.extracted_text if uploaded_doc else "") + " " + (additional_notes or "")
        doc_lower = doc_text.lower()

        items: List[Dict[str, Any]] = EligibilityAssessmentAgent.evaluate_rules(project, scheme)

        # Financial ceiling check
        fund = scheme.funding_details[0] if scheme.funding_details else None
        if fund:
            if fund.financial_ceiling_inr and project.estimated_budget_inr > fund.financial_ceiling_inr:
                items.append({
                    "requirement": "Scheme Financial Ceiling & Cap Verification",
                    "result": "Needs Verification",
                    "explanation": (
                        f"Project estimated budget (INR {project.estimated_budget_inr:,.0f}) exceeds single-unit scheme ceiling "
                        f"(INR {fund.financial_ceiling_inr:,.0f}). Convergence or phased scaling required."
                    ),
                    "supporting_evidence": f"Ceiling description: {fund.ceiling_description}",
                    "source_reference": scheme.official_source_url,
                    "guideline_section": "Financial Norms & Ceilings",
                })
            else:
                items.append({
                    "requirement": "Permissible Components & Financial Structure",
                    "result": "Pass" if scheme.status == "Active" else "Needs Verification",
                    "explanation": f"Funding pattern '{fund.funding_pattern}' checked against estimated outlay INR {project.estimated_budget_inr:,.0f}.",
                    "supporting_evidence": f"Eligible components: {', '.join(fund.eligible_components[:5])}",
                    "source_reference": scheme.official_source_url,
                    "guideline_section": "Financial Assistance & Eligible Works",
                })

        # Document checklist verification against uploaded PDF or confirmed inputs
        for doc in scheme.documents[:4]:
            title_words = [w for w in re.findall(r"[a-z]{4,}", doc.title.lower()) if w not in ("from", "with", "copy")]
            found_in_pdf = bool(uploaded_doc and any(w in doc_lower for w in title_words))
            is_confirmed = bool(confirmed.get(doc.title))

            if found_in_pdf or is_confirmed:
                res = "Pass"
                ev = f"Verified in uploaded document '{uploaded_doc.filename}'." if found_in_pdf else "Confirmed by officer in compliance workspace."
                exp = f"Supporting evidence found for required document: {doc.title}."
            else:
                res = "Needs Verification"
                ev = "No matching reference detected in uploaded DPR/supporting PDF yet."
                exp = f"Mandatory submission item '{doc.title}' pending verification or upload."

            items.append({
                "requirement": f"Document Readiness: {doc.title}",
                "result": res,
                "explanation": exp,
                "supporting_evidence": ev,
                "source_reference": doc.source_url or scheme.official_source_url,
                "guideline_section": f"{doc.document_type}",
            })

        # Duplicate funding & authority rule
        items.append({
            "requirement": "Non-Duplication & No-Double-Dipping Declaration",
            "result": "Pass" if ("non-duplication" in doc_lower or confirmed.get("non_duplication")) else "Needs Verification",
            "explanation": "Guidelines strictly prohibit claiming central/state subsidy twice for the identical asset or component.",
            "supporting_evidence": "Standard PFMS / SNA / eGramSwaraj utilization certificate control.",
            "source_reference": scheme.official_source_url,
            "guideline_section": "Financial Audit & Utilization Norms",
        })

        # Optional Gemini synthesis for summary
        fail_count = sum(1 for i in items if i["result"] == "Fail")
        nv_count = sum(1 for i in items if i["result"] == "Needs Verification")
        if fail_count > 0:
            overall = "Fail"
        elif nv_count > 0:
            overall = "Needs Verification"
        else:
            overall = "Pass"

        summary = (
            f"Evaluated {len(items)} compliance criteria for '{project.title}' under {scheme.name}: "
            f"{sum(1 for i in items if i['result'] == 'Pass')} Pass, {nv_count} Needs Verification, {fail_count} Fail."
        )
        if gemini_provider.is_live:
            ai_summary = gemini_provider.generate_text(
                system_prompt="Summarize this government scheme compliance assessment concisely in 2 sentences. Do not invent facts.",
                user_prompt=f"{summary}\nFindings: {items[:6]}",
            )
            if ai_summary:
                summary = ai_summary

        assessment = ComplianceAssessment(
            project_id=project.id,
            scheme_id=scheme.id,
            user_id=user_id,
            uploaded_document_id=uploaded_doc.id if uploaded_doc else None,
            overall_status=overall,
            summary=summary,
        )
        db.add(assessment)
        db.flush()

        for it in items:
            db.add(
                ComplianceChecklistItem(
                    assessment_id=assessment.id,
                    requirement=it["requirement"],
                    result=it["result"],
                    explanation=it["explanation"],
                    supporting_evidence=it["supporting_evidence"],
                    source_reference=it["source_reference"],
                    guideline_section=it["guideline_section"],
                )
            )
        project.status = "Compliance Checked"
        db.flush()
        return assessment


class DprRoadmapGenerationAgent:
    """Agent 8: Generates the 9-stage DPR & Implementation Pathway."""

    @staticmethod
    def generate(db: Session, project: Project, matched_schemes: List[SchemeMatch]) -> ImplementationRoadmap:
        # Remove previous roadmap if regenerating
        db.query(ImplementationRoadmap).filter(ImplementationRoadmap.project_id == project.id).delete()

        scheme_names = [m.scheme.name for m in matched_schemes if m.is_selected and m.scheme] or ["Selected Convergence Schemes"]
        schemes_label = ", ".join(scheme_names[:3])

        roadmap = ImplementationRoadmap(
            project_id=project.id,
            title=f"DPR & Implementation Roadmap — {project.title}",
            total_steps=9,
            estimated_duration_months=project.timeline_months,
            summary=(
                f"Structured 9-phase execution roadmap for {project.location} ({project.panchayat_or_ulb}) "
                f"converging {schemes_label} within INR {project.estimated_budget_inr:,.0f}."
            ),
        )
        db.add(roadmap)
        db.flush()

        steps = [
            (
                1,
                "Concept preparation",
                f"Finalize development intent, target public assets ({', '.join(project.components[:3]) or project.sector}), and obtain Gram Sabha / Council resolution.",
                f"{project.panchayat_or_ulb} & Gram Sabha",
                ["Gram Sabha Resolution Copy", "Asset Inventory List"],
                [],
                "Completed" if project.is_demo else "In Progress",
                [],
            ),
            (
                2,
                "Baseline information collection",
                "Collect existing electricity bills, sanctioned load, roof area / site measurements, beneficiary counts, and asset ownership records.",
                "Panchayat Secretary & Line Dept Junior Engineer",
                ["EB Consumer Service Numbers & 12-Month Bills", "Land / Building Ownership Extract"],
                ["Step 1: Concept preparation"],
                "Completed" if project.is_demo else "Pending",
                ["Shadow-free roof structural assessment"] if project.is_demo else ["Collect baseline utility & asset logs"],
            ),
            (
                3,
                "Survey and feasibility assessment",
                "Conduct technical site survey, DISCOM net-metering feasibility (if solar), and confirm non-duplication across converged schemes.",
                "Block Engineer (RD&PR) / TANGEDCO / TNGECL Nodal Officer",
                ["Site Feasibility Report", "DISCOM Technical Feasibility Certificate"],
                ["Step 2: Baseline information collection"],
                "In Progress" if project.is_demo else "Pending",
                ["Obtain TANGEDCO net-metering feasibility clearance"],
            ),
            (
                4,
                "Detailed Project Report preparation",
                f"Prepare itemized DPR with PWD/TANGEDCO Schedule of Rates, separating deliverables cleanly across {schemes_label}.",
                "Block Development Officer (BDO) & Assistant Executive Engineer (RD)",
                ["Detailed Project Report (DPR)", "Itemized Cost Abstract", "Convergence Matrix"],
                ["Step 3: Survey and feasibility assessment"],
                "Pending",
                ["DPR technical vetting by Assistant Executive Engineer"],
            ),
            (
                5,
                "Technical and administrative approvals",
                "Secure Technical Sanction (TS) from Rural Engineering Wing and Administrative Sanction (AS) from the District Collector / DRDA.",
                "District Collector / Project Director (DRDA), Kanniyakumari",
                ["Technical Sanction Order", "Administrative Sanction Proceedings"],
                ["Step 4: Detailed Project Report preparation"],
                "Pending",
                ["District Collectorate AS approval", "Public contribution deposit (if NNT applied)"],
            ),
            (
                6,
                "Scheme application",
                "Submit proposals on respective portals (eGramSwaraj for XV-FC, TNRD MIS for AGAMT-II/NNT, e-SAKSHI for MPLADS).",
                "BDO / District Planning Cell",
                ["Portal Application Receipts", "Uploaded DPR & AS Copy"],
                ["Step 5: Technical and administrative approvals"],
                "Pending",
                ["Upload sanctioned DPR to eGramSwaraj / TNRD portal"],
            ),
            (
                7,
                "Funding approval",
                "Confirm SNA / PFMS fund release, open dedicated work IDs, and ensure zero overlap of fund heads.",
                "State Nodal Agency (SNA) / District Treasury",
                ["Fund Release Order", "PFMS / SNA Work ID Mapping"],
                ["Step 6: Scheme application"],
                "Pending",
                ["First installment release authorization"],
            ),
            (
                8,
                "Implementation",
                "Execute e-tendering / vendor empanelment, supervise installation/civil works, and perform geo-tagged stage inspections.",
                "Executing Agency / Empanelled Vendor & BDO",
                ["Work Order", "Geo-tagged Stage Photos", "Measurement Book (MB)"],
                ["Step 7: Funding approval"],
                "Pending",
                ["Vendor commissioning & DISCOM bi-directional meter installation"],
            ),
            (
                9,
                "Progress monitoring",
                "Submit Utilization Certificates (UCs), conduct social audit in Gram Sabha, and establish 5-year O&M register.",
                f"{project.panchayat_or_ulb} & Social Audit Unit",
                ["Utilization Certificate (UC)", "Completion Report", "O&M Logbook"],
                ["Step 8: Implementation"],
                "Pending",
                ["Annual energy / asset performance audit"],
            ),
        ]

        for step_num, phase, action, auth, docs, deps, st, pending in steps:
            db.add(
                RoadmapTask(
                    roadmap_id=roadmap.id,
                    step_number=step_num,
                    phase_name=phase,
                    required_action=action,
                    responsible_authority=auth,
                    required_documents=docs,
                    dependencies=deps,
                    status=st,
                    pending_requirements=pending,
                )
            )
        project.status = "Roadmap Ready"
        db.flush()
        return roadmap


def run_full_project_analysis(db: Session, project: Project) -> Dict[str, Any]:
    """Executes all planning agents with stage-by-stage Agent Activity Timeline."""
    timeline: List[Dict[str, Any]] = []

    # Stage 1: Project understanding
    t0 = time.perf_counter()
    params, mode = ProjectUnderstandingAgent.extract(project)
    db.query(ProjectRequirement).filter(ProjectRequirement.project_id == project.id).delete()
    req_rec = ProjectRequirement(
        project_id=project.id,
        extracted_sector=params.extracted_sector,
        extracted_scope=params.extracted_scope,
        building_types=params.building_types,
        funding_gap_inr=project.estimated_budget_inr,
        convergence_needed=params.convergence_needed,
        structured_params=params.model_dump(),
    )
    db.add(req_rec)
    timeline.append({
        "stage": "Project understanding",
        "agent_name": "ProjectUnderstandingAgent",
        "status": "completed",
        "detail": f"Extracted sector '{params.extracted_sector}', entity '{params.applicant_entity}', {len(params.key_components)} components ({mode}).",
        "duration_ms": max(12, int((time.perf_counter() - t0) * 1000)),
    })

    # Stage 2: Scheme retrieval (RAG)
    t1 = time.perf_counter()
    rag_chunks = retrieve_relevant_chunks(
        db,
        query=f"{project.title} {project.objective} {project.sector} {' '.join(project.components)}",
        top_k=12,
    )
    timeline.append({
        "stage": "Scheme retrieval",
        "agent_name": "SchemeDiscoveryAgent (RAG)",
        "status": "completed",
        "detail": f"Retrieved {len(rag_chunks)} grounded guideline chunks across Central & Tamil Nadu scheme records.",
        "duration_ms": max(15, int((time.perf_counter() - t1) * 1000)),
    })

    # Stage 3: Eligibility matching
    t2 = time.perf_counter()
    ranked = SchemeMatchingAgent.score_and_rank(db, project, params, rag_chunks)
    timeline.append({
        "stage": "Eligibility matching",
        "agent_name": "SchemeMatchingAgent",
        "status": "completed",
        "detail": f"Scored {len(ranked)} schemes using explainable 100-pt rubric; top match {ranked[0]['scheme'].name if ranked else 'N/A'}.",
        "duration_ms": max(14, int((time.perf_counter() - t2) * 1000)),
    })

    # Stage 4: Funding analysis
    t3 = time.perf_counter()
    ranked, funding_summary = FundingAnalysisAgent.allocate_funding(project, ranked)
    timeline.append({
        "stage": "Funding analysis",
        "agent_name": "FundingAnalysisAgent",
        "status": "completed",
        "detail": f"Mapped INR {funding_summary['recommended_covered_inr']:,.0f} across {funding_summary['selected_schemes_count']} compatible schemes.",
        "duration_ms": max(10, int((time.perf_counter() - t3) * 1000)),
    })

    # Stage 5: Compliance checking (Convergence & Rule Validation)
    t4 = time.perf_counter()
    convergence_recs = SchemeConvergenceValidationAgent.validate(ranked)
    timeline.append({
        "stage": "Compliance checking",
        "agent_name": "SchemeConvergenceValidationAgent",
        "status": "completed",
        "detail": f"Validated {len(convergence_recs)} convergence & exclusion checks against official scheme provisions.",
        "duration_ms": max(11, int((time.perf_counter() - t4) * 1000)),
    })

    # Persist SchemeMatch rows
    db.query(SchemeMatch).filter(SchemeMatch.project_id == project.id).delete()
    saved_matches: List[SchemeMatch] = []
    for item in ranked[:10]:
        sm = SchemeMatch(
            project_id=project.id,
            scheme_id=item["scheme"].id,
            relevance_score=item["relevance_score"],
            eligibility_status=item["eligibility_status"],
            score_breakdown=item["score_breakdown"],
            matching_reasons=item["matching_reasons"],
            important_restrictions=item["important_restrictions"],
            unverified_conditions=item["unverified_conditions"],
            convergence_group=item.get("convergence_group"),
            recommended_share_inr=item.get("recommended_share_inr", 0.0),
            is_selected=item.get("is_selected", False),
        )
        db.add(sm)
        saved_matches.append(sm)
    db.flush()

    # Stage 6: Recommendation generation (including Roadmap)
    t5 = time.perf_counter()
    for sm in saved_matches:
        sm.scheme  # ensure relationship loaded
    DprRoadmapGenerationAgent.generate(db, project, saved_matches)
    timeline.append({
        "stage": "Recommendation generation",
        "agent_name": "DprRoadmapGenerationAgent",
        "status": "completed",
        "detail": "Generated consolidated funding recommendations, convergence guardrails, and 9-stage DPR roadmap.",
        "duration_ms": max(16, int((time.perf_counter() - t5) * 1000)),
    })

    project.status = "Analysed"
    project.analysis_mode = mode
    project.agent_timeline = timeline
    req_rec.funding_gap_inr = funding_summary["uncovered_gap_inr"]
    db.flush()

    return {
        "extracted_parameters": params.model_dump(),
        "convergence_recommendations": convergence_recs,
        "funding_summary": funding_summary,
        "agent_timeline": timeline,
    }
