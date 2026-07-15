from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from typing import List, Optional
from app.database import get_db
from app.models.hcp import HCP
from app.schemas.hcp import HCPCreate, HCPUpdate, HCPResponse

router = APIRouter(prefix="/api/hcps", tags=["HCPs"])


@router.get("", response_model=List[HCPResponse])
async def list_hcps(search: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    query = select(HCP)
    if search:
        query = query.where(or_(HCP.name.ilike(f"%{search}%"), HCP.specialty.ilike(f"%{search}%")))
    result = await db.execute(query.order_by(HCP.name))
    return result.scalars().all()


@router.post("", response_model=HCPResponse, status_code=201)
async def create_hcp(hcp: HCPCreate, db: AsyncSession = Depends(get_db)):
    db_hcp = HCP(**hcp.model_dump())
    db.add(db_hcp)
    await db.commit()
    await db.refresh(db_hcp)
    return db_hcp


@router.get("/{hcp_id}", response_model=HCPResponse)
async def get_hcp(hcp_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(HCP).where(HCP.id == hcp_id))
    hcp = result.scalar_one_or_none()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    return hcp


@router.put("/{hcp_id}", response_model=HCPResponse)
async def update_hcp(hcp_id: int, data: HCPUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(HCP).where(HCP.id == hcp_id))
    hcp = result.scalar_one_or_none()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(hcp, k, v)
    await db.commit()
    await db.refresh(hcp)
    return hcp


@router.delete("/{hcp_id}", status_code=204)
async def delete_hcp(hcp_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(HCP).where(HCP.id == hcp_id))
    hcp = result.scalar_one_or_none()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    await db.delete(hcp)
    await db.commit()
