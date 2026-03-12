from pydantic import BaseModel, EmailStr

from .books import ReturnedBook

__all__ = [
    "IncomingSeller",
    "UpdateSeller",
    "ReturnedSeller",
    "ReturnedAllSellers",
    "SellerWithBooks",
]


class BaseSeller(BaseModel):
    first_name: str
    last_name: str
    e_mail: EmailStr


class IncomingSeller(BaseSeller):
    password: str


class UpdateSeller(BaseSeller):
    pass


class ReturnedSeller(BaseSeller):
    id: int


class SellerWithBooks(ReturnedSeller):
    books: list[ReturnedBook]


class ReturnedAllSellers(BaseModel):
    sellers: list[ReturnedSeller]

