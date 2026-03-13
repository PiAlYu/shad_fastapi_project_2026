from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models.sellers import Seller
from src.schemas.sellers import IncomingSeller, SellerWithBooks, UpdateSeller

__all__ = ["SellerEmailConflictError", "SellerService"]


class SellerEmailConflictError(Exception):
    pass


class SellerService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_seller(self, seller_data: IncomingSeller) -> Seller:
        if await self._email_taken(seller_data.e_mail):
            raise SellerEmailConflictError("Seller with this e_mail already exists")

        seller = Seller(
            first_name=seller_data.first_name,
            last_name=seller_data.last_name,
            e_mail=seller_data.e_mail,
            password=seller_data.password,
        )

        self.session.add(seller)
        await self.session.flush()

        return seller

    async def get_all_sellers(self) -> list[Seller]:
        query = select(Seller)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_seller_with_books(self, seller_id: int) -> SellerWithBooks | None:
        query = (
            select(Seller)
            .options(selectinload(Seller.books))
            .where(Seller.id == seller_id)
        )
        result = await self.session.execute(query)
        seller = result.scalar_one_or_none()
        return seller

    async def update_seller(self, seller_id: int, new_data: UpdateSeller) -> Seller | None:
        seller = await self.session.get(Seller, seller_id)
        if not seller:
            return None

        if await self._email_taken(new_data.e_mail, excluded_seller_id=seller_id):
            raise SellerEmailConflictError("Seller with this e_mail already exists")

        seller.first_name = new_data.first_name
        seller.last_name = new_data.last_name
        seller.e_mail = new_data.e_mail

        await self.session.flush()
        return seller

    async def delete_seller(self, seller_id: int) -> bool:
        seller = await self.session.get(Seller, seller_id)
        if not seller:
            return False

        await self.session.delete(seller)
        await self.session.flush()
        return True

    async def _email_taken(self, e_mail: str, excluded_seller_id: int | None = None) -> bool:
        query = select(Seller.id).where(Seller.e_mail == e_mail)
        if excluded_seller_id is not None:
            query = query.where(Seller.id != excluded_seller_id)

        result = await self.session.execute(query.limit(1))
        return result.scalar_one_or_none() is not None

