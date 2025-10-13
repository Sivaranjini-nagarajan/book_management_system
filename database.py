import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

def get_database():
    try:
        client = AsyncIOMotorClient(os.getenv("DB_URL"))
        yield client["book_management"]
    
    except Exception as e:
        raise e

