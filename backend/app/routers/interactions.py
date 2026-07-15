from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.database import get_db
from app.models.interaction import Interaction
from app.models.hcp import HCP
from app.schemas.interaction import InteractionCreate, InteractionUpdate, InteractionResponse

router = APIRouter(prefix="/api/interactions", tags=["Interactions"])


async def _enrich(interaction: Interaction, db: AsyncSession) -> dict:
    hcp_r = await db.execute(select(HCP).where(HCP.id == interaction.hcp_id))
    hcp = hcp_r.scalar_one_or_none()
    d = {c.name: getattr(interaction, c.name) for c in interaction.__table__.columns}
    d["hcp_name"] = hcp.name if hcp else None
    return d


@router.get("", response_model=List[InteractionResponse])
async def list_interactions(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Interaction).order_by(Interaction.created_at.desc()))
    interactions = result.scalars().all()
    return [await _enrich(i, db) for i in interactions]


@router.post("", response_model=InteractionResponse, status_code=201)
async def create_interaction(data: InteractionCreate, db: AsyncSession = Depends(get_db)):
    hcp_r = await db.execute(select(HCP).where(HCP.id == data.hcp_id))
    if not hcp_r.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="HCP not found")
    obj = Interaction(**data.model_dump())
    db.add(obj)
    await db.commit()
    await db.refresh(obj)
    return await _enrich(obj, db)


@router.get("/hcp/{hcp_id}", response_model=List[InteractionResponse])
async def get_by_hcp(hcp_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Interaction).where(Interaction.hcp_id == hcp_id).order_by(Interaction.date.desc()))
    return [await _enrich(i, db) for i in result.scalars().all()]


@router.get("/{interaction_id}", response_model=InteractionResponse)
async def get_interaction(interaction_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Interaction).where(Interaction.id == interaction_id))
    obj = result.scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return await _enrich(obj, db)


@router.put("/{interaction_id}", response_model=InteractionResponse)
async def update_interaction(interaction_id: int, data: InteractionUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Interaction).where(Interaction.id == interaction_id))
    obj = result.scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Interaction not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    await db.commit()
    await db.refresh(obj)
    return await _enrich(obj, db)


@router.delete("/{interaction_id}", status_code=204)
async def delete_interaction(interaction_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Interaction).where(Interaction.id == interaction_id))
    obj = result.scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Interaction not found")
    await db.delete(obj)
    await db.commit()
