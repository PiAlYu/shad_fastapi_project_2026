import pytest
from fastapi import status
from sqlalchemy import select

from src.models.books import Book
from src.models.sellers import Seller

API_V1_URL_PREFIX = "/api/v1/seller"


@pytest.mark.asyncio()
async def test_create_seller(async_client):
    payload = {
        "first_name": "Ivan",
        "last_name": "Petrov",
        "e_mail": "ivan.petrov@example.com",
        "password": "secret",
    }

    response = await async_client.post(API_V1_URL_PREFIX, json=payload)

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json() == {
        "id": 1,
        "first_name": "Ivan",
        "last_name": "Petrov",
        "e_mail": "ivan.petrov@example.com",
    }


@pytest.mark.asyncio()
async def test_create_seller_with_existing_email_returns_conflict(async_client):
    payload = {
        "first_name": "Ivan",
        "last_name": "Petrov",
        "e_mail": "same@example.com",
        "password": "secret",
    }

    first_response = await async_client.post(API_V1_URL_PREFIX, json=payload)
    second_response = await async_client.post(API_V1_URL_PREFIX, json=payload)

    assert first_response.status_code == status.HTTP_201_CREATED
    assert second_response.status_code == status.HTTP_409_CONFLICT


@pytest.mark.asyncio()
async def test_get_all_sellers_returns_data_without_password(db_session, async_client):
    seller_1 = Seller(
        first_name="Ivan",
        last_name="Petrov",
        e_mail="ivan@example.com",
        password="one",
    )
    seller_2 = Seller(
        first_name="Petr",
        last_name="Sidorov",
        e_mail="petr@example.com",
        password="two",
    )

    db_session.add_all([seller_1, seller_2])
    await db_session.flush()

    response = await async_client.get(API_V1_URL_PREFIX)

    assert response.status_code == status.HTTP_200_OK
    response_data = response.json()
    assert "sellers" in response_data
    assert len(response_data["sellers"]) == 2
    for seller in response_data["sellers"]:
        assert set(seller.keys()) == {"id", "first_name", "last_name", "e_mail"}
        assert "password" not in seller


@pytest.mark.asyncio()
async def test_get_single_seller_returns_books_without_password(db_session, async_client):
    seller = Seller(
        first_name="Ivan",
        last_name="Petrov",
        e_mail="ivan@example.com",
        password="secret",
    )
    db_session.add(seller)
    await db_session.flush()

    book_1 = Book(
        title="Book 1",
        author="Author 1",
        year=2025,
        pages=100,
        seller_id=seller.id,
    )
    book_2 = Book(
        title="Book 2",
        author="Author 2",
        year=2026,
        pages=200,
        seller_id=seller.id,
    )
    db_session.add_all([book_1, book_2])
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX}/{seller.id}")

    assert response.status_code == status.HTTP_200_OK
    response_data = response.json()
    assert set(response_data.keys()) == {"id", "first_name", "last_name", "e_mail", "books"}
    assert response_data["e_mail"] == "ivan@example.com"
    assert len(response_data["books"]) == 2
    for book in response_data["books"]:
        assert book["seller_id"] == seller.id


@pytest.mark.asyncio()
async def test_update_seller_updates_fields_without_password_change(db_session, async_client):
    seller = Seller(
        first_name="Ivan",
        last_name="Petrov",
        e_mail="ivan@example.com",
        password="secret",
    )
    db_session.add(seller)
    await db_session.flush()

    response = await async_client.put(
        f"{API_V1_URL_PREFIX}/{seller.id}",
        json={
            "first_name": "Petr",
            "last_name": "Sidorov",
            "e_mail": "petr@example.com",
        },
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "id": seller.id,
        "first_name": "Petr",
        "last_name": "Sidorov",
        "e_mail": "petr@example.com",
    }

    updated_seller = await db_session.get(Seller, seller.id)
    assert updated_seller is not None
    assert updated_seller.password == "secret"


@pytest.mark.asyncio()
async def test_update_seller_with_existing_email_returns_conflict(db_session, async_client):
    seller_1 = Seller(
        first_name="Ivan",
        last_name="Petrov",
        e_mail="ivan@example.com",
        password="one",
    )
    seller_2 = Seller(
        first_name="Petr",
        last_name="Sidorov",
        e_mail="petr@example.com",
        password="two",
    )
    db_session.add_all([seller_1, seller_2])
    await db_session.flush()

    response = await async_client.put(
        f"{API_V1_URL_PREFIX}/{seller_1.id}",
        json={
            "first_name": "Ivan",
            "last_name": "Petrov",
            "e_mail": "petr@example.com",
        },
    )

    assert response.status_code == status.HTTP_409_CONFLICT


@pytest.mark.asyncio()
async def test_delete_seller_deletes_related_books(db_session, async_client):
    seller = Seller(
        first_name="Ivan",
        last_name="Petrov",
        e_mail="ivan@example.com",
        password="secret",
    )
    db_session.add(seller)
    await db_session.flush()

    book_1 = Book(
        title="Book 1",
        author="Author 1",
        year=2025,
        pages=100,
        seller_id=seller.id,
    )
    book_2 = Book(
        title="Book 2",
        author="Author 2",
        year=2025,
        pages=200,
        seller_id=seller.id,
    )
    db_session.add_all([book_1, book_2])
    await db_session.flush()

    response = await async_client.delete(f"{API_V1_URL_PREFIX}/{seller.id}")

    assert response.status_code == status.HTTP_204_NO_CONTENT

    sellers_result = await db_session.execute(select(Seller))
    books_result = await db_session.execute(select(Book))
    assert sellers_result.scalars().all() == []
    assert books_result.scalars().all() == []
