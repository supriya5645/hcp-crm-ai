from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import settings
from app.database import init_db
from app.routers import hcp, interactions, agent


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize DB on startup."""
    await init_db()
    # Seed sample data on first run
    from app.database import AsyncSessionLocal
    from app.models.hcp import HCP
    from sqlalchemy import select
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(HCP).limit(1))
        if not result.scalar_one_or_none():
            sample_hcps = [
                HCP(name="Dr. Sarah Mitchell", specialty="Cardiology", territory="North-East", email="s.mitchell@cityhealth.com", phone="+1-212-555-0101", institution="City Heart Hospital", prescribing_behavior="High"),
                HCP(name="Dr. James Patel", specialty="Oncology", territory="South-West", email="j.patel@cancercare.org", phone="+1-310-555-0202", institution="Westside Cancer Center", prescribing_behavior="Moderate"),
                HCP(name="Dr. Emily Chen", specialty="Neurology", territory="Central", email="e.chen@neuromed.edu", phone="+1-312-555-0303", institution="Central Medical University", prescribing_behavior="High"),
                HCP(name="Dr. Robert Kim", specialty="Endocrinology", territory="North-West", email="r.kim@diabetescare.com", phone="+1-206-555-0404", institution="Northwest Diabetes Clinic", prescribing_behavior="Moderate"),
                HCP(name="Dr. Priya Sharma", specialty="Pulmonology", territory="South-East", email="p.sharma@lunginstitute.org", phone="+1-404-555-0505", institution="Southeast Lung Institute", prescribing_behavior="Low"),
            ]
            db.add_all(sample_hcps)
            await db.commit()
    yield


app = FastAPI(
    title="HCP CRM AI",
    description="AI-First CRM system for Healthcare Professional interaction management powered by LangGraph & Groq",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS + ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(hcp.router)
app.include_router(interactions.router)
app.include_router(agent.router)


@app.get("/")
async def root():
    return {"message": "HCP CRM AI API", "version": "1.0.0", "docs": "/docs"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
