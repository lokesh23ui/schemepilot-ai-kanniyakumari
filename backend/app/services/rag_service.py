import re
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models.entities import DocumentChunk, Scheme
from app.services.gemini_client import cosine_similarity, deterministic_embedding, gemini_provider


def clean_text(raw: str) -> str:
    text_val = re.sub(r"\r\n?", "\n", raw)
    text_val = re.sub(r"[ \t]+", " ", text_val)
    text_val = re.sub(r"\n{3,}", "\n\n", text_val)
    return text_val.strip()


def chunk_text(text_val: str, max_chars: int = 750, overlap: int = 100) -> List[str]:
    cleaned = clean_text(text_val)
    if not cleaned:
        return []
    paragraphs = [p.strip() for p in cleaned.split("\n\n") if p.strip()]
    chunks: List[str] = []
    current = ""
    for para in paragraphs:
        if len(current) + len(para) + 2 <= max_chars:
            current = f"{current}\n\n{para}".strip()
        else:
            if current:
                chunks.append(current)
            if len(para) <= max_chars:
                current = para
            else:
                start = 0
                while start < len(para):
                    end = min(len(para), start + max_chars)
                    chunks.append(para[start:end].strip())
                    if end == len(para):
                        break
                    start = max(0, end - overlap)
                current = ""
    if current:
        chunks.append(current)
    return chunks


def index_scheme_chunks(db: Session, scheme: Scheme) -> int:
    """Create or refresh RAG chunks for a scheme from its structured knowledge & official references."""
    db.query(DocumentChunk).filter(DocumentChunk.scheme_id == scheme.id).delete()

    sections: List[Tuple[str, str]] = [
        ("Objectives & Scope", f"{scheme.name} ({scheme.code}) — {scheme.government_level} ({scheme.ministry_or_department}). Sector: {scheme.sector}. Objective: {scheme.objective}. Description: {scheme.description}. Beneficiaries: {scheme.beneficiaries}."),
        ("Application & Official Process", f"{scheme.name} application process: {scheme.application_process}. Portal: {scheme.application_url}. Status: {scheme.status}."),
    ]
    for rule in scheme.eligibility_rules:
        sections.append((
            f"Eligibility: {rule.rule_title}",
            f"{scheme.name} eligibility rule ({rule.rule_type}): {rule.condition_text}. Applicant type: {rule.applicant_type}. Location scope: {rule.location_scope}. Source: {rule.source_reference}.",
        ))
    for fund in scheme.funding_details:
        sections.append((
            f"Funding Pattern: {fund.assistance_type}",
            f"{scheme.name} funding pattern: {fund.funding_pattern}. Ceiling: {fund.ceiling_description}. Eligible components: {', '.join(fund.eligible_components)}. Prohibited: {', '.join(fund.prohibited_components)}. Convergence: {fund.convergence_notes}.",
        ))

    created = 0
    idx = 0
    for section_ref, body in sections:
        for part in chunk_text(body):
            emb = gemini_provider.embed_text(part)
            chunk = DocumentChunk(
                scheme_id=scheme.id,
                source_title=f"{scheme.name} Official Guidelines",
                source_url=scheme.official_source_url,
                section_ref=section_ref,
                chunk_index=idx,
                content=part,
                embedding_json=emb,
                token_count=len(part.split()),
            )
            db.add(chunk)
            idx += 1
            created += 1
    return created


def retrieve_relevant_chunks(
    db: Session,
    query: str,
    top_k: int = 8,
    government_level: Optional[str] = None,
    sector: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Hybrid RAG retrieval: PostgreSQL FTS when available + vector/lexical cosine ranking."""
    dialect = db.bind.dialect.name if db.bind else "sqlite"
    fts_scores: Dict[str, float] = {}

    if dialect == "postgresql":
        try:
            rows = db.execute(
                text(
                    "SELECT id, ts_rank(to_tsvector('english', content), plainto_tsquery('english', :q)) AS rank "
                    "FROM document_chunks "
                    "WHERE to_tsvector('english', content) @@ plainto_tsquery('english', :q) "
                    "ORDER BY rank DESC LIMIT 25"
                ),
                {"q": query},
            ).fetchall()
            for r in rows:
                fts_scores[str(r[0])] = float(r[1] or 0.0)
        except Exception:
            pass

    q_emb = gemini_provider.embed_text(query)
    q_det = deterministic_embedding(query)
    q_tokens = set(re.findall(r"[a-z0-9]{2,}", query.lower()))

    chunks_query = db.query(DocumentChunk)
    chunks = chunks_query.all()

    scheme_map: Dict[str, Scheme] = {
        s.id: s for s in db.query(Scheme).all()
    }

    scored: List[Tuple[float, DocumentChunk, Optional[Scheme]]] = []
    for ch in chunks:
        sch = scheme_map.get(ch.scheme_id) if ch.scheme_id else None
        if government_level and sch and sch.government_level.lower() != government_level.lower():
            continue
        if sector and sch and sch.sector.lower() != sector.lower():
            continue

        c_tokens = set(re.findall(r"[a-z0-9]{2,}", ch.content.lower()))
        lexical = (len(q_tokens & c_tokens) / max(1, len(q_tokens))) if q_tokens else 0.0

        emb_score = 0.0
        if ch.embedding_json and len(ch.embedding_json) == len(q_emb):
            emb_score = cosine_similarity(q_emb, ch.embedding_json)
        elif ch.embedding_json and len(ch.embedding_json) == len(q_det):
            emb_score = cosine_similarity(q_det, ch.embedding_json)
        else:
            emb_score = cosine_similarity(q_det, deterministic_embedding(ch.content))

        fts_boost = min(0.35, fts_scores.get(ch.id, 0.0))
        combined = round(0.45 * lexical + 0.45 * emb_score + fts_boost, 4)
        if combined > 0.05:
            scored.append((combined, ch, sch))

    scored.sort(key=lambda item: item[0], reverse=True)
    results: List[Dict[str, Any]] = []
    for score, ch, sch in scored[:top_k]:
        results.append(
            {
                "chunk_id": ch.id,
                "scheme_id": ch.scheme_id,
                "scheme_name": sch.name if sch else ch.source_title,
                "source_title": ch.source_title,
                "source_url": ch.source_url,
                "section_ref": ch.section_ref,
                "excerpt": ch.content[:380],
                "score": score,
            }
        )
    return results
