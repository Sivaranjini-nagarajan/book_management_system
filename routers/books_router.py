from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorClient
from fastapi import APIRouter, Depends, HTTPException, Query

from database import get_database
from utils.depend import get_current_user
from models.pydantics.auth_model import TokenPayload
from services.books import BookService
from models.pydantics.books_model import BookCreate, BookUpdate, BookResponse,BooksResponse

book_router = APIRouter(prefix='/books', tags=['Books'])

@book_router.get('/', response_model=BooksResponse)
async def retrieve_all_books(
    limit: int = Query(20, ge=1),
    offset: int = Query(0, ge=0),
    author_id: Optional[int] = None,
    category_id: Optional[int] = None,
    db: AsyncIOMotorClient = Depends(get_database)
):
    service = BookService(db)
    return await service.retrieve_books(limit=limit, offset=offset, author_id=author_id, category_id=category_id)


@book_router.post('/', response_model=BookResponse, status_code=201)
async def create_book(
    book: BookCreate,
    db: AsyncIOMotorClient = Depends(get_database),
    current_user: TokenPayload = Depends(get_current_user)
):
    service = BookService(db)
    return await service.create_book(book)


@book_router.get('/{book_id}', response_model=BookResponse)
async def retrieve_book(
    book_id: int,
    db: AsyncIOMotorClient = Depends(get_database)
):
    service = BookService(db)
    try:
        return await service.retrieve_book(book_id)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


@book_router.put('/{book_id}', response_model=BookResponse)
async def update_book(
    book_id: int,
    book: BookUpdate,
    db: AsyncIOMotorClient = Depends(get_database),
    current_user: TokenPayload = Depends(get_current_user)
):
    service = BookService(db)
    try:
        return await service.update_book(book_id, book)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))
