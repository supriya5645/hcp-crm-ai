import asyncio
from types import SimpleNamespace

from app.tools.crm_tools import log_interaction_tool


class FakeLLM:
    async def ainvoke(self, prompt):
        return SimpleNamespace(content='{"summary":"Discussed treatment options.","topics_discussed":"Treatment planning","products_mentioned":["Prodo-X"],"sentiment":"Positive","follow_up_actions":"Schedule follow-up","samples_shared":"","samples_count":0}')


class FakeDB:
    def __init__(self):
        self.added = []

    def add(self, obj):
        self.added.append(obj)

    async def commit(self):
        return None

    async def refresh(self, obj):
        return None


def test_log_interaction_tool_accepts_hcp_name_when_hcp_id_missing(monkeypatch):
    monkeypatch.setattr("app.tools.crm_tools._primary_llm", FakeLLM())

    async def run_case():
        db = FakeDB()
        result = await log_interaction_tool(db=db, hcp_name="Dr. Sarah Mitchell", raw_notes="Met with the HCP to discuss therapy options.")
        return db, result

    db, result = asyncio.run(run_case())

    assert result["status"] == "success"
    assert len(db.added) == 1
    assert db.added[0].hcp_id is not None
