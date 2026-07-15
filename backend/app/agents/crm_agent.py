"""
LangGraph CRM Agent - ReAct pattern with 5 CRM tools.
"""

import json
import re
from typing import Literal

from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END

from app.agents.agent_state import AgentState
from app.config import settings

SESSION_HISTORY: dict[str, list[HumanMessage | AIMessage | ToolMessage]] = {}
SESSION_META: dict[str, dict] = {}

def _is_correction_message(text: str) -> bool:
    return bool(re.search(r"\b(sorry|soory|actually|correction|my mistake|make it|change it|not it|should be|instead)\b", text, re.IGNORECASE))

def _extract_name_from_text(text: str) -> str | None:
    # Try explicit doctor names first
    match = re.search(r"(?:Dr\.?\s*)([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)", text, re.IGNORECASE)
    if match:
        return match.group(1).strip()

    # Support sentences like "name was Shanvi" or "called Shanvi"
    match = re.search(r"\b(?:was|is|called|named|actually)\s+([A-Za-z]+)\b", text, re.IGNORECASE)
    if match:
        return match.group(1).strip()

    # Fallback to any capitalized name-like token
    match = re.search(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b", text)
    if match:
        return match.group(1).strip()
    return None


class FallbackLLM:
    """Simple local fallback when no Groq API key is configured."""

    async def ainvoke(self, messages):
        text_parts = []
        for message in messages:
            content = getattr(message, "content", "")
            if isinstance(content, str):
                text_parts.append(content)
        combined = "\n".join(text_parts).lower()
        if "search" in combined or "find" in combined or "look up" in combined:
            return AIMessage(content='TOOL_CALL: {"tool": "search_hcp_profile", "args": {"query": "Dr. Patel"}}')
        if "log" in combined and "interaction" in combined:
            return AIMessage(content='TOOL_CALL: {"tool": "log_interaction", "args": {"raw_notes": "Meeting logged via local fallback", "interaction_type": "Meeting"}}')
        if "edit" in combined:
            return AIMessage(content='TOOL_CALL: {"tool": "edit_interaction", "args": {"interaction_id": 1, "edit_instruction": "update sentiment to neutral"}}')
        if "history" in combined or "trend" in combined:
            return AIMessage(content='TOOL_CALL: {"tool": "get_interaction_history", "args": {"hcp_id": 1}}')
        if "next" in combined and "action" in combined:
            return AIMessage(content='TOOL_CALL: {"tool": "suggest_next_action", "args": {"hcp_id": 1}}')
        return AIMessage(content='I can help log interactions, search HCP profiles, or summarize engagement history.')

SYSTEM_PROMPT = """You are an AI-powered CRM assistant for Life Sciences field representatives managing HCP interactions.

You have 5 tools available:
1. log_interaction      - Log a new HCP interaction from notes
2. edit_interaction     - Modify an existing interaction record
3. search_hcp_profile   - Search HCPs by name, specialty, or territory
4. get_interaction_history - View all interactions for an HCP with trend analysis
5. suggest_next_action  - Get AI next-best-action recommendations

When calling a tool, respond EXACTLY like this (nothing else on that line):
TOOL_CALL: {"tool": "<tool_name>", "args": {<arguments as JSON>}}

If the user mentions an HCP name, include it in the tool arguments as "hcp_name" when appropriate. If you need to log an interaction but no hcp_id is available, prefer using hcp_name instead."""


class CRMAgent:
    """LangGraph-powered HCP CRM Agent."""

    def __init__(self, db_session):
        self.db = db_session
        api_key = getattr(settings, "GROQ_API_KEY", "") or None
        self.llm = ChatGroq(api_key=api_key, model="gemma2-9b-it", temperature=0.2) if api_key else FallbackLLM()
        self.graph = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(AgentState)
        workflow.add_node("agent", self._agent_node)
        workflow.add_node("tool_executor", self._tool_executor_node)
        workflow.add_node("responder", self._responder_node)
        workflow.set_entry_point("agent")
        workflow.add_conditional_edges("agent", self._should_use_tool, {"tool": "tool_executor", "respond": "responder"})
        workflow.add_edge("tool_executor", "responder")
        workflow.add_edge("responder", END)
        return workflow.compile()

    async def _agent_node(self, state: AgentState) -> dict:
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
        response = await self.llm.ainvoke(messages)
        return {"messages": [response], "last_tool_used": None, "last_tool_result": None}

    def _should_use_tool(self, state: AgentState) -> Literal["tool", "respond"]:
        last = state["messages"][-1]
        content = getattr(last, "content", "")
        return "tool" if "TOOL_CALL:" in content else "respond"

    async def _tool_executor_node(self, state: AgentState) -> dict:
        from app.tools.crm_tools import (
            log_interaction_tool, edit_interaction_tool, search_hcp_profile_tool,
            get_interaction_history_tool, suggest_next_action_tool,
        )
        content = state["messages"][-1].content
        try:
            match = re.search(r"TOOL_CALL:\s*(\{.*\})", content, re.DOTALL)
            tool_call = json.loads(match.group(1))
            tool_name = tool_call["tool"]
            args = tool_call.get("args", {})
        except Exception as e:
            return {"last_tool_result": {"error": str(e)}}

        dispatch = {
            "log_interaction": log_interaction_tool,
            "edit_interaction": edit_interaction_tool,
            "search_hcp_profile": search_hcp_profile_tool,
            "get_interaction_history": get_interaction_history_tool,
            "suggest_next_action": suggest_next_action_tool,
        }
        try:
            fn = dispatch.get(tool_name)
            result = await fn(db=self.db, **args) if fn else {"error": f"Unknown tool: {tool_name}"}
        except Exception as e:
            result = {"error": str(e)}

        return {
            "messages": [ToolMessage(content=json.dumps(result), tool_call_id=tool_name)],
            "last_tool_used": tool_name,
            "last_tool_result": result,
        }

    async def _responder_node(self, state: AgentState) -> dict:
        tool_result = state.get("last_tool_result")
        tool_used = state.get("last_tool_used")
        if tool_result and tool_used:
            synth = f"""Tool '{tool_used}' result:\n{json.dumps(tool_result, indent=2)}\n\nWrite a concise, friendly summary for the field rep. No raw JSON."""
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"] + [HumanMessage(content=synth)]
            response = await self.llm.ainvoke(messages)
            return {
                "messages": [response],
                "last_tool_used": tool_used,
                "last_tool_result": tool_result,
                "hcp_id": state.get("hcp_id"),
                "interaction_id": state.get("interaction_id"),
            }
        return {}

    async def chat(self, user_message: str, session_id: str = "default") -> dict:
        # restore session history so corrections and edits can use prior context
        history = SESSION_HISTORY.setdefault(session_id, [])
        history.append(HumanMessage(content=user_message))
        prior_messages = history.copy()

        state: AgentState = {
            "messages": prior_messages,
            "session_id": session_id,
            "last_tool_used": SESSION_META.get(session_id, {}).get("last_tool_used"),
            "last_tool_result": SESSION_META.get(session_id, {}).get("last_tool_result"),
            "hcp_id": SESSION_META.get(session_id, {}).get("hcp_id"),
            "interaction_id": SESSION_META.get(session_id, {}).get("interaction_id"),
        }

        # For correction messages, force edit flow instead of search
        if _is_correction_message(user_message) and SESSION_META.get(session_id, {}).get("interaction_id"):
            from app.tools.crm_tools import edit_interaction_tool
            interaction_id = SESSION_META[session_id]["interaction_id"]
            hcp_name = _extract_name_from_text(user_message)
            if hcp_name:
                args = {"interaction_id": interaction_id, "edit_instruction": user_message, "hcp_name": hcp_name}
            else:
                args = {"interaction_id": interaction_id, "edit_instruction": user_message}
            fallback = await edit_interaction_tool(db=self.db, **args)
            reply = fallback.get("message", "Interaction updated.")
            return {
                "reply": reply,
                "tool_used": "edit_interaction",
                "data": fallback,
                "session_id": session_id,
            }

        final = await self.graph.ainvoke(state)
        reply = ""
        for msg in reversed(final["messages"]):
            c = getattr(msg, "content", "")
            if c and not isinstance(msg, ToolMessage):
                reply = re.sub(r"TOOL_CALL:.*", "", c, flags=re.DOTALL).strip()
                if reply:
                    break
        tool_used = final.get("last_tool_used")
        data = final.get("last_tool_result")

        # Auto-fallback: if a search_tool was used but nothing was found,
        # try to log the interaction directly using the HCP name in the user message.
        if tool_used == "search_hcp_profile" and isinstance(data, dict) and data.get("status") == "not_found":
            # try to extract an HCP name (e.g., 'Dr. Smith') from the user's message
            m = re.search(r"(Dr\.?\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)", user_message)
            hcp_name = m.group(1) if m else None
            if hcp_name:
                try:
                    from app.tools.crm_tools import log_interaction_tool

                    fallback_result = await log_interaction_tool(db=self.db, hcp_name=hcp_name, raw_notes=user_message)
                    # craft a friendly reply if available
                    friendly = fallback_result.get("ai_summary") or fallback_result.get("message") or "Logged interaction."
                    result = {
                        "reply": friendly,
                        "tool_used": "log_interaction",
                        "data": fallback_result,
                        "session_id": session_id,
                    }
                    SESSION_META[session_id] = {
                        "last_tool_used": result["tool_used"],
                        "last_tool_result": result["data"],
                        "hcp_id": fallback_result.get("hcp_id"),
                        "interaction_id": fallback_result.get("interaction_id"),
                    }
                    return result
                except Exception:
                    # if fallback fails, continue to return original response
                    pass

        result = {
            "reply": reply or "I processed your request.",
            "tool_used": tool_used,
            "data": data,
            "session_id": session_id,
        }

        SESSION_META[session_id] = {
            "last_tool_used": result["tool_used"],
            "last_tool_result": result["data"],
            "hcp_id": (data or {}).get("hcp_id") if isinstance(data, dict) else None,
            "interaction_id": (data or {}).get("interaction_id") if isinstance(data, dict) else None,
        }

        return result
