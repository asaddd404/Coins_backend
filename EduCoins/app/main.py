# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware # <--- Импорт
from app.database import engine
from app import models
from app.routers import auth, users, transactions, shop

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="EduCoins System")

# --- ДОБАВЛЯЕМ ЭТОТ БЛОК ---
origins = [
    "http://localhost:3000", # Адрес фронтенда (React/Vue)
    "http://localhost:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins, # Или ["*"] чтобы разрешить всем
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ---------------------------

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(transactions.router)
app.include_router(shop.router)

@app.get("/")
def read_root():
    return {"message": "System is running!"}