from fastapi import FastAPI

from routers.categories_router import category_router
from routers.authors_router import author_router
from routers.books_router import book_router
from routers.users_router import user_router
from routers.reviews_router import review_router

app = FastAPI()

app.include_router(category_router)
app.include_router(author_router)
app.include_router(book_router)
app.include_router(user_router)
app.include_router(review_router)