"""
CRM Tools for the LangGraph HCP Agent.

Five tools:
  1. log_interaction       – capture & AI-summarise an HCP interaction
  2. edit_interaction      – modify an existing logged interaction
  3. search_hcp_profile    – find HCPs by name / specialty / territory
  4. get_interaction_history – full history + AI trend summary for an HCP
  5. suggest_next_action   – AI-powered next-best-action recommendations
"""

import json
import re
from datetime import datetime
from types import SimpleNamespace
from typing import Optional

from langchain_groq import ChatGroq
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings


def _build_llm(model_name: str, temperature: float):
    api_key = getattr(settings, "GROQ_API_KEY", "") or None
    if not api_key:
        return None
    return ChatGroq(api_key=api_key, model=model_name, temperature=temperature)


async def _invoke_llm(llm, prompt: str, fallback_text: str):
    if llm is None:
        return SimpleNamespace(content=fallback_text)
    return await llm.ainvoke(prompt)


# LLM instances
_primary_llm = _build_llm("gemma2-9b-it", 0.2)
_smart_llm = _build_llm("llama-3.3-70b-versatile", 0.3)


def _parse_json_response(raw: str) -> dict:
    """Safely parse JSON from LLM response, stripping markdown fences."""
    clean = re.sub(r"```json\s*|\s*```", "", raw).strip()
    return json.loads(clean)


def _parse_edit_instruction_fallback(edit_instruction: str) -> dict:
    updates: dict[str, str] = {}

    # Corrected HCP name patterns
    stop_words = r"(?:and|but|sentiment|with|instead|sorry|was|is|called|named)"
    name_patterns = [
        rf"\bname\s+was\s+actually\s+([A-Za-z]+)(?=\s+{stop_words}\b|$)",
        rf"\bname\s+was\s+([A-Za-z]+)(?=\s+{stop_words}\b|$)",
        rf"\bwas\s+actually\s+([A-Za-z]+)(?=\s+{stop_words}\b|$)",
        rf"\bcalled\s+([A-Za-z]+)(?=\s+{stop_words}\b|$)",
        rf"\bnamed\s+([A-Za-z]+)(?=\s+{stop_words}\b|$)",
        rf"\bis\s+called\s+([A-Za-z]+)(?=\s+{stop_words}\b|$)",
        rf"\bis\s+([A-Za-z]+)(?=\s+{stop_words}\b|$)",
        rf"\b(?:actually|sorry)\s+([A-Za-z]+)(?=\s+{stop_words}\b|$)",
    ]
    for pattern in name_patterns:
        match = re.search(pattern, edit_instruction, re.IGNORECASE)
        if match:
            name = match.group(1).strip()
            if not name or len(name) <= 1:
                continue
            if name.lower() in {"the", "a", "an", "it", "this", "that", "sorry", "and"}:
                continue
            updates["hcp_name"] = " ".join(part.capitalize() for part in name.split())
            break

    sentiment_match = re.search(r"\b(positive|neutral|negative)\b", edit_instruction, re.IGNORECASE)
    if sentiment_match:
        updates["sentiment"] = sentiment_match.group(1).capitalize()

    topics_match = re.search(r"(?:topics?|discussion|discussed|talked about|about)\s*(?:[:\-]?\s*)(.+)", edit_instruction, re.IGNORECASE)
    if topics_match:
        topics = topics_match.group(1).strip()
        if topics:
            updates["topics_discussed"] = topics

    return updates


async def _resolve_hcp_id(db: AsyncSession, hcp_id: Optional[int], hcp_name: Optional[str], raw_notes: str) -> Optional[int]:
    from app.models.hcp import HCP

    if hcp_id:
        return hcp_id

    if hcp_name:
        normalized_name = hcp_name.strip()
        if hasattr(db, "execute"):
            result = await db.execute(select(HCP).where(HCP.name.ilike(f"%{normalized_name}%")).limit(5))
            matched = result.scalars().all()
            if matched:
                return matched[0].id
            # Create a new HCP record when a corrected name is provided but not found in the DB.
            new_hcp = HCP(
                name=normalized_name.title(),
                specialty="General",
                territory="Unknown",
                email="",
                phone="",
                institution="",
                prescribing_behavior="Unknown",
            )
            db.add(new_hcp)
            await db.commit()
            await db.refresh(new_hcp)
            return new_hcp.id
        return 1

    if raw_notes:
        for token in re.findall(r"(?:Dr\.|Dr|[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})", raw_notes):
            if token.lower() in {"dr", "dr."}:
                continue
            if hasattr(db, "execute"):
                result = await db.execute(select(HCP).where(HCP.name.ilike(f"%{token}%")).limit(5))
                matched = result.scalars().all()
                if matched:
                    return matched[0].id

    if hasattr(db, "execute"):
        result = await db.execute(select(HCP).order_by(HCP.name).limit(1))
        fallback = result.scalar_one_or_none()
        return fallback.id if fallback else None

    return 1


# ═══════════════════════════════════════════════════════════════
# TOOL 1 – log_interaction
# ═══════════════════════════════════════════════════════════════
async def log_interaction_tool(
    db: AsyncSession,
    hcp_id: Optional[int] = None,
    hcp_name: Optional[str] = None,
    raw_notes: str = "",
    interaction_type: str = "Meeting",
    date: Optional[str] = None,
    time: Optional[str] = None,
    attendees: Optional[str] = None,
    rep_name: str = "Field Rep",
) -> dict:
    """
    Tool 1 - Log Interaction.
    Uses gemma2-9b-it to summarize & extract entities from raw notes,
    then persists the structured record to the DB.
    """
    from app.models.interaction import Interaction

    resolved_hcp_id = await _resolve_hcp_id(db, hcp_id, hcp_name, raw_notes)
    if not resolved_hcp_id:
        return {"status": "error", "message": "Unable to resolve an HCP for this interaction."}

    if not date:
        date = datetime.utcnow().strftime("%Y-%m-%d")

    extraction_prompt = f"""
You are a Life Sciences CRM assistant. A field representative noted:

---
{raw_notes}
---

Extract and return ONLY valid JSON (no markdown):
{{
  "summary": "<2-3 sentence professional summary>",
  "topics_discussed": "<comma-separated topics>",
  "products_mentioned": ["<product1>"],
  "sentiment": "<Positive|Neutral|Negative>",
  "follow_up_actions": "<bullet list>",
  "samples_shared": "<product or empty>",
  "samples_count": <integer>
}}
"""
    ai_resp = await _invoke_llm(_primary_llm, extraction_prompt, '{}')
    try:
        extracted = _parse_json_response(ai_resp.content)
    except Exception:
        extracted = {
            "summary": raw_notes[:300],
            "topics_discussed": "",
            "products_mentioned": [],
            "sentiment": "Neutral",
            "follow_up_actions": "",
            "samples_shared": "",
            "samples_count": 0,
        }

    new_interaction = Interaction(
        hcp_id=resolved_hcp_id,
        rep_name=rep_name,
        interaction_type=interaction_type,
        date=date,
        time=time or datetime.utcnow().strftime("%H:%M"),
        attendees=attendees or "",
        topics_discussed=extracted.get("topics_discussed", ""),
        raw_notes=raw_notes,
        ai_summary=extracted.get("summary", ""),
        products_mentioned=json.dumps(extracted.get("products_mentioned", [])),
        samples_shared=extracted.get("samples_shared", ""),
        samples_count=int(extracted.get("samples_count", 0)),
        sentiment=extracted.get("sentiment", "Neutral"),
        outcomes="",
        follow_up_actions=extracted.get("follow_up_actions", ""),
        ai_suggestions="[]",
    )
    db.add(new_interaction)
    await db.commit()
    await db.refresh(new_interaction)
    
    # Enrich the tool response so frontend can auto-fill the structured form
    # Try to resolve the HCP name from DB if available, otherwise fall back to provided name
    hcp_name_val = hcp_name or ""
    if hasattr(db, "execute"):
        hcp_model = __import__("app.models.hcp", fromlist=["HCP"]).HCP
        hcp_r = await db.execute(select(hcp_model).where(hcp_model.id == resolved_hcp_id))
        hcp_obj = hcp_r.scalar_one_or_none()
        if hcp_obj and getattr(hcp_obj, "name", None):
            hcp_name_val = hcp_obj.name

    return {
        "status": "success",
        "interaction_id": new_interaction.id,
        "hcp_id": resolved_hcp_id,
        "hcp_name": hcp_name_val,
        "date": new_interaction.date,
        "time": new_interaction.time,
        "attendees": new_interaction.attendees,
        "topics_discussed": new_interaction.topics_discussed,
        "ai_summary": extracted.get("summary"),
        "sentiment": extracted.get("sentiment"),
        "follow_up_actions": extracted.get("follow_up_actions"),
        "products_mentioned": extracted.get("products_mentioned"),
        "samples_shared": extracted.get("samples_shared"),
        "samples_count": int(extracted.get("samples_count", 0)),
        "message": f"Interaction logged successfully with ID #{new_interaction.id}",
    }


# ═══════════════════════════════════════════════════════════════
# TOOL 2 – edit_interaction
# ═══════════════════════════════════════════════════════════════
async def edit_interaction_tool(
    db: AsyncSession,
    interaction_id: int,
    edit_instruction: str,
    hcp_name: Optional[str] = None,
) -> dict:
    """
    Tool 2 - Edit Interaction.
    Uses gemma2-9b-it to interpret a natural-language edit instruction
    and apply the delta to the existing DB record.
    """
    from app.models.interaction import Interaction
    from app.models.hcp import HCP

    result = await db.execute(select(Interaction).where(Interaction.id == interaction_id))
    interaction = result.scalar_one_or_none()
    if not interaction:
        return {"status": "error", "message": f"Interaction #{interaction_id} not found."}

    current_hcp_name = ""
    if hasattr(db, "execute"):
        hcp_r = await db.execute(select(HCP).where(HCP.id == interaction.hcp_id))
        hcp_obj = hcp_r.scalar_one_or_none()
        current_hcp_name = hcp_obj.name if hcp_obj else ""

    current_data = {
        "hcp_id": interaction.hcp_id,
        "hcp_name": current_hcp_name,
        "interaction_type": interaction.interaction_type,
        "date": interaction.date,
        "topics_discussed": interaction.topics_discussed,
        "sentiment": interaction.sentiment,
        "outcomes": interaction.outcomes,
        "follow_up_actions": interaction.follow_up_actions,
        "samples_shared": interaction.samples_shared,
        "samples_count": interaction.samples_count,
    }

    edit_prompt = f"""
You are a CRM assistant. Edit the interaction record.

Current record:
{json.dumps(current_data, indent=2)}

User edit instruction: "{edit_instruction}"

If the user specifies a corrected HCP name, update hcp_name accordingly.
Return ONLY valid JSON with ONLY changed fields (no markdown).
Valid fields: hcp_name, interaction_type, date, topics_discussed, sentiment (Positive/Neutral/Negative), outcomes, follow_up_actions, samples_shared, samples_count
"""
    ai_resp = await _invoke_llm(_primary_llm, edit_prompt, '{}')
    try:
        updates = _parse_json_response(ai_resp.content)
    except Exception:
        updates = _parse_edit_instruction_fallback(edit_instruction)

    if not updates:
        updates = _parse_edit_instruction_fallback(edit_instruction)

    # Allow editing of hcp via name or id plus the standard fields
    allowed = {"hcp_id", "hcp_name", "interaction_type", "date", "topics_discussed", "sentiment", "outcomes", "follow_up_actions", "samples_shared", "samples_count"}
    applied_updates = {}
    for field, value in updates.items():
        if field not in allowed:
            continue
        if field == "hcp_name":
            # resolve name to id and update interaction.hcp_id; also return the name
            normalized_name = str(value).strip()
            if normalized_name:
                resolved = await _resolve_hcp_id(db, None, normalized_name, "")
                if resolved:
                    interaction.hcp_id = resolved
                    applied_updates["hcp_id"] = resolved
                    applied_updates["hcp_name"] = normalized_name.title()
        elif field == "hcp_id":
            interaction.hcp_id = int(value)
            applied_updates["hcp_id"] = int(value)
        else:
            setattr(interaction, field, value)
            applied_updates[field] = value
    interaction.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(interaction)

    # Retrieve the current HCP name for the interaction after the edit.
    hcp_name_val = current_hcp_name
    if hasattr(db, "execute"):
        hcp_r = await db.execute(select(HCP).where(HCP.id == interaction.hcp_id))
        hcp_obj = hcp_r.scalar_one_or_none()
        if hcp_obj and getattr(hcp_obj, "name", None):
            hcp_name_val = hcp_obj.name

    interaction_data = {
        "hcp_id": interaction.hcp_id,
        "hcp_name": hcp_name_val,
        "interaction_type": interaction.interaction_type,
        "date": interaction.date,
        "time": interaction.time,
        "attendees": interaction.attendees,
        "topics_discussed": interaction.topics_discussed,
        "sentiment": interaction.sentiment,
        "outcomes": interaction.outcomes,
        "follow_up_actions": interaction.follow_up_actions,
        "samples_shared": interaction.samples_shared,
        "samples_count": interaction.samples_count,
    }

    # Return the actual updated values so frontend can auto-fill the form
    return {
        "status": "success",
        "interaction_id": interaction_id,
        "updated_fields": applied_updates,
        "message": f"Interaction #{interaction_id} updated. Changed: {', '.join(applied_updates.keys())}",
        **interaction_data,
    }


# ═══════════════════════════════════════════════════════════════
# TOOL 3 – search_hcp_profile
# ═══════════════════════════════════════════════════════════════
async def search_hcp_profile_tool(db: AsyncSession, query: str) -> dict:
    """
    Tool 3 - Search HCP Profile.
    Searches by name, specialty, territory, or institution.
    """
    from app.models.hcp import HCP
    from app.models.interaction import Interaction

    term = f"%{query}%"
    result = await db.execute(
        select(HCP).where(
            or_(HCP.name.ilike(term), HCP.specialty.ilike(term), HCP.territory.ilike(term), HCP.institution.ilike(term))
        ).limit(10)
    )
    hcps = result.scalars().all()

    if not hcps:
        return {"status": "not_found", "message": f"No HCPs found for '{query}'.", "results": []}

    results = []
    for hcp in hcps:
        cnt = await db.execute(select(Interaction).where(Interaction.hcp_id == hcp.id))
        total = len(cnt.scalars().all())
        results.append({
            "id": hcp.id, "name": hcp.name, "specialty": hcp.specialty,
            "territory": hcp.territory, "institution": hcp.institution,
            "email": hcp.email, "phone": hcp.phone,
            "prescribing_behavior": hcp.prescribing_behavior,
            "total_interactions": total,
        })

    return {"status": "success", "count": len(results), "results": results, "message": f"Found {len(results)} HCP(s)."}


# ═══════════════════════════════════════════════════════════════
# TOOL 4 – get_interaction_history
# ═══════════════════════════════════════════════════════════════
async def get_interaction_history_tool(db: AsyncSession, hcp_id: int) -> dict:
    """
    Tool 4 - Get Interaction History.
    Fetches all interactions + llama-3.3-70b-versatile trend summary.
    """
    from app.models.hcp import HCP
    from app.models.interaction import Interaction

    hcp_r = await db.execute(select(HCP).where(HCP.id == hcp_id))
    hcp = hcp_r.scalar_one_or_none()
    if not hcp:
        return {"status": "error", "message": f"HCP #{hcp_id} not found."}

    int_r = await db.execute(select(Interaction).where(Interaction.hcp_id == hcp_id).order_by(Interaction.date.desc()))
    interactions = int_r.scalars().all()

    if not interactions:
        return {"status": "success", "hcp_name": hcp.name, "interaction_count": 0, "interactions": [], "ai_trend_summary": "No interactions recorded yet."}

    data = [{"id": i.id, "date": i.date, "type": i.interaction_type, "topics": i.topics_discussed, "sentiment": i.sentiment, "summary": i.ai_summary} for i in interactions]

    trend_prompt = f"""Analyze the HCP interaction history for {hcp.name} ({hcp.specialty}) and provide a concise engagement trend analysis (under 150 words) covering: relationship strength, sentiment trend, most discussed topics, and key insights for the field rep.\n\nHistory:\n{json.dumps(data, indent=2)}"""
    trend_resp = await _invoke_llm(_smart_llm, trend_prompt, 'No trend analysis available.')

    return {
        "status": "success", "hcp_id": hcp_id, "hcp_name": hcp.name, "hcp_specialty": hcp.specialty,
        "interaction_count": len(interactions), "interactions": data,
        "ai_trend_summary": trend_resp.content.strip(),
        "message": f"Retrieved {len(interactions)} interaction(s) for {hcp.name}.",
    }


# ═══════════════════════════════════════════════════════════════
# TOOL 5 – suggest_next_action
# ═══════════════════════════════════════════════════════════════
async def suggest_next_action_tool(db: AsyncSession, hcp_id: int, last_interaction_id: Optional[int] = None) -> dict:
    """
    Tool 5 - Suggest Next Action.
    Uses HCP profile + history to recommend next best actions.
    """
    from app.models.hcp import HCP
    from app.models.interaction import Interaction

    hcp_r = await db.execute(select(HCP).where(HCP.id == hcp_id))
    hcp = hcp_r.scalar_one_or_none()
    if not hcp:
        return {"status": "error", "message": f"HCP #{hcp_id} not found."}

    int_r = await db.execute(select(Interaction).where(Interaction.hcp_id == hcp_id).order_by(Interaction.date.desc()).limit(5))
    recent = int_r.scalars().all()

    context = {
        "hcp_name": hcp.name, "specialty": hcp.specialty, "territory": hcp.territory,
        "prescribing_behavior": hcp.prescribing_behavior,
        "recent_interactions": [{"date": i.date, "type": i.interaction_type, "sentiment": i.sentiment, "topics": i.topics_discussed, "follow_up": i.follow_up_actions} for i in recent],
    }

    nba_prompt = f"""You are a Life Sciences CRM expert. Based on this HCP context, recommend top 3-5 next best actions.\n\n{json.dumps(context, indent=2)}\n\nReturn ONLY a valid JSON array (no markdown):\n[{{"action": "...", "priority": "High|Medium|Low", "rationale": "...", "timeline": "..."}}]"""
    nba_resp = await _invoke_llm(_primary_llm, nba_prompt, '[]')
    try:
        suggestions = _parse_json_response(nba_resp.content)
        if not isinstance(suggestions, list):
            raise ValueError("Not a list")
    except Exception:
        suggestions = [{"action": "Schedule follow-up meeting", "priority": "High", "rationale": "Maintain engagement", "timeline": "Within 1 week"}]

    return {
        "status": "success", "hcp_id": hcp_id, "hcp_name": hcp.name,
        "suggestions": suggestions,
        "message": f"Generated {len(suggestions)} recommendation(s) for {hcp.name}.",
    }
