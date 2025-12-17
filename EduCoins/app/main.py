# app/main.py
import os
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware # <--- Импорт
from sqlalchemy.orm import Session
from app.database import engine, get_db
from app import models
from app.routers import auth, users, transactions, shop

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="EduCoins System")

# --- CORS ---
cors_origins = os.getenv("CORS_ORIGINS")
if cors_origins:
    origins = [o.strip() for o in cors_origins.split(",") if o.strip()]
else:
    origins = [
        "http://localhost:3000",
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


@app.get("/health")
def healthcheck(db: Session = Depends(get_db)):
    # Простая проверка соединения с БД
    db.execute("SELECT 1")
    return {"status": "ok"}