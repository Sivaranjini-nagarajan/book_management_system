from motor.motor_asyncio import AsyncIOMotorClient
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional

from database import get_database
from services.users import UserService
from utils.depend import get_current_user
from models.pydantics.users_model import UserCreate, UserResponse,UsersResponse, RecentReview, UserLogin
from models.pydantics.auth_model import TokenResponse


user_router = APIRouter(prefix="/users", tags=["Users"])

@user_router.post("/login", response_model=TokenResponse)
async def login(user: UserLogin, db: AsyncIOMotorClient = Depends(get_database)):
    service = UserService(db)
    return await service.login(user)

@user_router.post("/", response_model=UserResponse)
async def create_user(user: UserCreate, db: AsyncIOMotorClient = Depends(get_database)):
    service = UserService(db)
    return await service.create_user(user)

@user_router.get("/", response_model=UsersResponse)
async def get_users(
    limit: int = Query(20, ge=1),
    offset: int = Query(0, ge=0),
    search: Optional[str] = None, 
    db: AsyncIOMotorClient = Depends(get_database),
    current_user = Depends(get_current_user)
    ):
    service = UserService(db)
    return await service.retrieve_users(limit=limit, offset=offset, search=search)

@user_router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int, 
    db: AsyncIOMotorClient = Depends(get_database),
    current_user = Depends(get_current_user)
    ):
    '''if current_user.user_id != user_id:
        raise HTTPException(status_code=404, detail="Not Authorized to access this user")'''
    service = UserService(db)
    return await service.retrieve_user(user_id)

@user_router.put("/{user_id}", response_model=UserCreate)
async def update_user(user_id: int, user: UserCreate, db: AsyncIOMotorClient = Depends(get_database),
                      current_user = Depends(get_current_user)):
    '''if current_user.user_id != user_id:
        raise HTTPException(status_code=404, detail="Not Authorized to access this user")'''
    service = UserService(db)
    return await service.update_user(user_id, user)
