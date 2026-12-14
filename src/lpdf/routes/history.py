from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from lpdf.database.models import History, User
from lpdf.database.session import get_session
from lpdf.schemas.history import HistoryItemResponse
from lpdf.security.jwt import current_user

router = APIRouter(tags=["История"])


@router.get("/history", response_model=list[HistoryItemResponse])
async def get_history(
    session: Annotated[AsyncSession, Depends(get_session)],
    user: Annotated[User, Depends(current_user)],
    borough: Annotated[str | None, Query(min_length=1)] = None,  # можно не указывать
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    query = select(History).where(History.user_id == user.id)

    if borough is not None:
        query = query.where(History.borough == borough)

    query = (
        query.order_by(History.id.desc())  # сначала новые записи
        .limit(limit)
        .offset(offset)
    )

    result = await session.scalars(query)
    return result.all()


@router.get("/history/{history_id}", response_model=HistoryItemResponse)
async def get_history_item(
    history_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
    user: Annotated[User, Depends(current_user)],
):
    history = await session.scalar(
        select(History).where(
            History.id == history_id,
            History.user_id == user.id,
        )
    )

    if history is None:
        raise HTTPException(
            status_code=404,
            detail="Запись истории не найдена",
        )

    return history


@router.delete("/history/{history_id}", status_code=204)
async def delete_history(
    history_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
    user: Annotated[User, Depends(current_user)],
):
    history = await session.scalar(
        select(History).where(
            History.id == history_id,
            History.user_id == user.id,
        )
    )

    if history is None:
        raise HTTPException(
            status_code=404,
            detail="Запись истории не найдена",
        )

    await session.delete(history)
    await session.commit()

    return Response(status_code=204)
