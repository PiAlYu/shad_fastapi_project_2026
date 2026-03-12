from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.configurations.database import get_async_session
from src.schemas import (
    IncomingSeller,
    ReturnedAllSellers,
    ReturnedSeller,
    SellerWithBooks,
    UpdateSeller,
)
from src.services import SellerEmailConflictError, SellerService

sellers_router = APIRouter(prefix="/seller", tags=["seller"])

DBSession = Annotated[AsyncSession, Depends(get_async_session)]


@sellers_router.post("", response_model=ReturnedSeller, status_code=status.HTTP_201_CREATED)
async def create_seller(seller: IncomingSeller, session: DBSession):
    try:
        new_seller = await SellerService(session).create_seller(seller)
    except SellerEmailConflictError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error

    return new_seller


@sellers_router.get("", response_model=ReturnedAllSellers)
async def get_all_sellers(session: DBSession):
    sellers = await SellerService(session).get_all_sellers()
    return {"sellers": sellers}


@sellers_router.get("/{seller_id}", response_model=SellerWithBooks)
async def get_seller(seller_id: int, session: DBSession):
    seller = await SellerService(session).get_seller_with_books(seller_id)
    if seller is None:
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    return seller


@sellers_router.put("/{seller_id}", response_model=ReturnedSeller)
async def update_seller(seller_id: int, new_data: UpdateSeller, session: DBSession):
    try:
        seller = await SellerService(session).update_seller(seller_id, new_data)
    except SellerEmailConflictError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error

    if seller is None:
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    return seller


@sellers_router.delete("/{seller_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_seller(seller_id: int, session: DBSession):
    deleted = await SellerService(session).delete_seller(seller_id)
    if not deleted:
        return Response(status_code=status.HTTP_404_NOT_FOUND)

