from typing import List
from fastapi import APIRouter, Depends, Query
from motor.motor_asyncio import AsyncIOMotorClient

from database import get_database
from utils.depend import get_current_user
from models.pydantics.auth_model import TokenPayload
from services.categories import CategoryService
from models.pydantics.categories_model import CategoryCreate, CategoryResponse, CategoryUpdate,CategoriesResponse, CategoryUpdateResponse


category_router = APIRouter(prefix='/category', tags=['Categories'])


@category_router.get('/', response_model=CategoriesResponse)
async def retrieve_categories(limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),db: AsyncIOMotorClient = Depends(get_database)):
    service = CategoryService(db)
    return await service.retrieve_categories(limit=limit, offset=offset)


@category_router.post('/', response_model=CategoryResponse)
async def create_category(category: CategoryCreate, db: AsyncIOMotorClient = Depends(get_database), current_user: TokenPayload = Depends(get_current_user)):
    service = CategoryService(db)
    return await service.create_category(category)


@category_router.get('/{category_id}', response_model=CategoryResponse)
async def retrieve_category(category_id: int, db: AsyncIOMotorClient = Depends(get_database)):
    service = CategoryService(db)
    return await service.retrieve_category(category_id)


@category_router.put('/{category_id}', response_model=CategoryUpdateResponse)
async def update_category(category_id: int, category: CategoryUpdate, db: AsyncIOMotorClient = Depends(get_database), current_user: TokenPayload = Depends(get_current_user)):
    service = CategoryService(db)
    return await service.update_category(category_id, category)
