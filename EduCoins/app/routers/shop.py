# app/routers/shop.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app import schemas, models, database, oauth2

router = APIRouter(
    prefix="/shop",
    tags=["Shop & Orders"]
)


# --- PRODUCTS ---
@router.get("/products", response_model=List[schemas.ProductShow])
def get_products(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(oauth2.get_current_user)
):
    # Возвращаем только активные товары
    products = db.query(models.Product).filter(models.Product.is_active == True).all()  # noqa: E712
    return products


@router.post("/products", response_model=schemas.ProductShow, status_code=status.HTTP_201_CREATED)
def create_product(
    product: schemas.ProductCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(oauth2.get_current_user)
):
    if current_user.role not in [models.UserRole.MANAGER, models.UserRole.ADMIN]:
        raise HTTPException(status_code=403, detail="Нет прав доступа")

    new_product = models.Product(**product.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product


@router.put("/products/{product_id}", response_model=schemas.ProductShow)
def update_product(
    product_id: int,
    product_update: schemas.ProductUpdate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(oauth2.get_current_user)
):
    if current_user.role not in [models.UserRole.MANAGER, models.UserRole.ADMIN]:
        raise HTTPException(status_code=403, detail="Нет прав доступа")

    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")

    for field, value in product_update.model_dump(exclude_unset=True).items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)
    return product


# --- ORDERS ---
@router.post("/orders", response_model=schemas.OrderShow, status_code=status.HTTP_201_CREATED)
def create_order(
    order: schemas.OrderCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(oauth2.get_current_user)
):
    product = db.query(models.Product).filter(models.Product.id == order.product_id).first()
    if not product or not product.is_active:
        raise HTTPException(status_code=404, detail="Товар не найден или не активен")

    if product.quantity <= 0:
        raise HTTPException(status_code=400, detail="Товар закончился")

    if current_user.wallet_coins < product.price:
        raise HTTPException(status_code=400, detail="Недостаточно коинов")

    # Списываем монеты и уменьшаем остаток
    current_user.wallet_coins -= product.price
    product.quantity -= 1

    new_order = models.Order(user_id=current_user.id, product_id=product.id)
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    return new_order

# 4. СПИСОК ВСЕХ ЗАКАЗОВ (Только Менеджер или Админ)
@router.get("/orders", response_model=List[schemas.OrderShow])
def get_orders(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(oauth2.get_current_user)
):
    if current_user.role not in [models.UserRole.MANAGER, models.UserRole.ADMIN]:
        raise HTTPException(status_code=403, detail="Нет прав доступа")
    
    # Сортируем: сначала новые
    orders = db.query(models.Order).order_by(models.Order.created_at.desc()).all()
    return orders

# 5. ИЗМЕНИТЬ СТАТУС ЗАКАЗА (Выдать товар)
@router.put("/orders/{order_id}")
def update_order_status(
    order_id: int,
    status_update: schemas.OrderUpdate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(oauth2.get_current_user)
):
    if current_user.role not in [models.UserRole.MANAGER, models.UserRole.ADMIN]:
        raise HTTPException(status_code=403, detail="Нет прав доступа")

    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")

    # Если отменяем заказ, вернем остаток и деньги пользователю (один раз)
    if status_update.status == models.OrderStatus.CANCELED and order.status != models.OrderStatus.CANCELED:
        product = db.query(models.Product).filter(models.Product.id == order.product_id).first()
        user = db.query(models.User).filter(models.User.id == order.user_id).first()
        if product:
            product.quantity += 1
        if user:
            user.wallet_coins += product.price if product else 0

    order.status = status_update.status
    db.commit()
    
    return {"message": f"Статус заказа #{order_id} изменен на {status_update.status}"}