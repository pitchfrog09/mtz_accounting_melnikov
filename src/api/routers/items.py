from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.adapters.postgres.database import get_session
from src.adapters.postgres.repositories import PostgresItemRepository
from src.api.dependencies import require_roles
from src.api.schemas import ItemCreate, ItemUpdate, ItemResponse
from src.domain.entities import Item

router = APIRouter(prefix="/items", tags=["items"])

ALL_ROLES = ("Admin", "Worker", "Analyst")


@router.get("", response_model=List[ItemResponse])
async def list_items(
    session: AsyncSession = Depends(get_session),
    _=Depends(require_roles(*ALL_ROLES)),
):
    repo = PostgresItemRepository(session)
    return await repo.list_all()


@router.get("/{item_id}", response_model=ItemResponse)
async def get_item(
    item_id: int,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_roles(*ALL_ROLES)),
):
    repo = PostgresItemRepository(session)
    item = await repo.get_by_id(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.post("", response_model=ItemResponse, status_code=201)
async def create_item(
    data: ItemCreate,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_roles("Admin")),
):
    repo = PostgresItemRepository(session)
    if await repo.get_by_code(data.code):
        raise HTTPException(status_code=409, detail="Item code already exists")

    item = Item(
        id=None,
        code=data.code,
        title=data.title,
        unit=data.unit,
        volume_per_unit=data.volume_per_unit,
    )
    return await repo.add(item)


@router.put("/{item_id}", response_model=ItemResponse)
async def update_item(
    item_id: int,
    data: ItemUpdate,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_roles("Admin")),
):
    repo = PostgresItemRepository(session)
    existing = await repo.get_by_id(item_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Item not found")

    code = data.code if data.code is not None else existing.code
    title = data.title if data.title is not None else existing.title
    unit = data.unit if data.unit is not None else existing.unit
    volume = (
        data.volume_per_unit
        if data.volume_per_unit is not None
        else existing.volume_per_unit
    )

    if code != existing.code:
        other = await repo.get_by_code(code)
        if other and other.id != item_id:
            raise HTTPException(status_code=409, detail="Item code already exists")

    updated = Item(
        id=item_id,
        code=code,
        title=title,
        unit=unit,
        volume_per_unit=volume,
    )
    return await repo.update(updated)


@router.delete("/{item_id}", status_code=204)
async def delete_item(
    item_id: int,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_roles("Admin")),
):
    repo = PostgresItemRepository(session)
    existing = await repo.get_by_id(item_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Item not found")

    try:
        await repo.delete(item_id)
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cannot delete item with related records",
        )