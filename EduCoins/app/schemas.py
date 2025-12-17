# app/schemas.py
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from .models import UserRole, OrderStatus

# --- СХЕМЫ ДЛЯ ТОКЕНА (AUTH) ---
class Token(BaseModel):
    access_token: str
    token_type: str
    role: str # Отдадим роль сразу, чтобы фронт знал, куда редиректить

class TokenData(BaseModel):
    username: Optional[str] = None

# --- СХЕМЫ ДЛЯ ГРУПП ---
class GroupBase(BaseModel):
    name: str

class GroupCreate(GroupBase):
    teacher_id: int

class Group(GroupBase):
    id: int
    teacher_id: int
    
    class Config:
        from_attributes = True # Важная настройка для работы с ORM

# --- СХЕМЫ ДЛЯ ПОЛЬЗОВАТЕЛЕЙ ---
class UserBase(BaseModel):
    username: str
    full_name: str
    role: UserRole = UserRole.STUDENT

class UserCreate(UserBase):
    password: str
    group_id: Optional[int] = None # Учитель может не иметь группы, ученик обязан (но пока optional)

class UserShow(UserBase):
    id: int
    wallet_coins: int
    rating_points: int
    group_id: Optional[int]
    
    # Мы НЕ возвращаем password! Это безопасно.
    class Config:
        from_attributes = True

# --- СХЕМЫ ДЛЯ ТРАНЗАКЦИЙ ---
class TransactionCreate(BaseModel):
    receiver_id: int
    amount: int = Field(..., gt=0)
    message: Optional[str] = "Награда"

class TransactionShow(BaseModel):
    id: int
    amount: int
    message: Optional[str]
    created_at: datetime
    sender_id: int
    receiver_id: int
    
    class Config:
        from_attributes = True

# --- СХЕМЫ ДЛЯ ТОВАРОВ ---
class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: int = Field(..., ge=0)
    quantity: int = Field(..., ge=0)
    image_url: Optional[str] = None

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[int] = Field(None, ge=0)
    quantity: Optional[int] = Field(None, ge=0)
    image_url: Optional[str] = None
    is_active: Optional[bool] = None

class ProductShow(ProductBase):
    id: int
    is_active: bool
    
    class Config:
        from_attributes = True



# --- СХЕМЫ ДЛЯ ЗАКАЗОВ (ORDERS) ---
class OrderShow(BaseModel):
    id: int
    product_id: int
    user_id: int
    status: OrderStatus
    created_at: datetime
    
    # Чтобы видеть имена, а не только ID (опционально, если фронт попросит)
    # user: UserShow 
    # product: ProductShow

    class Config:
        from_attributes = True

class OrderUpdate(BaseModel):
    status: OrderStatus


class OrderCreate(BaseModel):
    product_id: int