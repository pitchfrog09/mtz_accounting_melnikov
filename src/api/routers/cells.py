from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.adapters.postgres.database import get_session
from src.adapters.postgres.models import StockModel
from src.adapters.postgres.repositories import PostgresCellRepository
from src.api.dependencies import require_roles
from src.api.schemas import CellCreate, CellUpdate, CellResponse
from src.domain.entities import Cell

router = APIRouter(prefix="/cells", tags=["cells"])

ALL_ROLES = ("Admin", "Worker", "Analyst")


@router.get("", response_model=List[CellResponse])
async def list_cells(
    session: AsyncSession = Depends(get_session),
    _=Depends(require_roles(*ALL_ROLES)),
):
    repo = PostgresCellRepository(session)
    return await repo.list_all()


@router.get("/{cell_id}", response_model=CellResponse)
async def get_cell(
    cell_id: int,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_roles(*ALL_ROLES)),
):
    repo = PostgresCellRepository(session)
    cell = await repo.get_by_id(cell_id)
    if not cell:
        raise HTTPException(status_code=404, detail="Cell not found")
    return cell


@router.post("", response_model=CellResponse, status_code=201)
async def create_cell(
    data: CellCreate,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_roles("Admin")),
):
    repo = PostgresCellRepository(session)
    cell = Cell(
        id=None,
        code=data.code,
        max_capacity_volume=data.max_capacity_volume,
        current_occupied_volume=0.0,
    )
    return await repo.add(cell)


@router.put("/{cell_id}", response_model=CellResponse)
async def update_cell(
    cell_id: int,
    data: CellUpdate,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_roles("Admin")),
):
    repo = PostgresCellRepository(session)
    existing = await repo.get_by_id(cell_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Cell not found")

    code = data.code if data.code is not None else existing.code
    max_capacity = (
        data.max_capacity_volume
        if data.max_capacity_volume is not None
        else existing.max_capacity_volume
    )
    updated = Cell(
        id=cell_id,
        code=code,
        max_capacity_volume=max_capacity,
        current_occupied_volume=existing.current_occupied_volume,
    )
    return await repo.update(updated)


@router.delete("/{cell_id}", status_code=204)
async def delete_cell(
    cell_id: int,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_roles("Admin")),
):
    repo = PostgresCellRepository(session)
    existing = await repo.get_by_id(cell_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Cell not found")

    total = await session.scalar(
        select(func.coalesce(func.sum(StockModel.quantity), 0)).where(
            StockModel.location_id == cell_id
        )
    )
    if total and float(total) > 0:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete cell with non-zero stock",
        )

    try:
        await repo.delete(cell_id)
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cannot delete cell with related records",
        )