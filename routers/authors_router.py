from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorClient
from fastapi import APIRouter, Depends, HTTPException, Query

from database import get_database
from utils.depend import get_current_user
from models.pydantics.auth_model import TokenPayload
from services.authors import AuthorService
from models.pydantics.author_model import AuthorResponse, CreateAuthor, UpdateAuthor, AuthorsResponse

author_router = APIRouter(prefix='/authors', tags=["Authors"])

@author_router.get('/', response_model=AuthorsResponse)
async def get_authors(
    limit: int = Query(20, ge=1),
    offset: int = Query(0, ge=0),
    search: Optional[str] = None,
    db: AsyncIOMotorClient = Depends(get_database)
):
    service = AuthorService(db)
    return await service.retrieve_authors(limit=limit, offset=offset, search=search)

@author_router.post('/', response_model=AuthorResponse, status_code=201)
async def create_author(author: CreateAuthor, db: AsyncIOMotorClient = Depends(get_database), current_user: TokenPayload = Depends(get_current_user)):
    service = AuthorService(db)
    return await service.create_author(author)

@author_router.get('/{author_id}', response_model=AuthorResponse)
async def retrieve_author(author_id: int, db: AsyncIOMotorClient = Depends(get_database)):
    service = AuthorService(db)
    try:
        return await service.retrieve_author(author_id)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@author_router.put('/{author_id}', response_model=AuthorResponse)
async def update_author(author_id: int, author: UpdateAuthor, db: AsyncIOMotorClient = Depends(get_database), current_user: TokenPayload = Depends(get_current_user)):
    service = AuthorService(db)
    try:
        return await service.update_author(author_id, author)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))
