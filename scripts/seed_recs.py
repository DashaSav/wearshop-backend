"""Простой скрипт для заполнения демонстрационных данных:
создание пользователей, товаров и реалистичных взаимодействий.

Запуск (в корне проекта):
    python scripts/seed_recs.py
"""
import os
import sys
import random
from datetime import datetime, timedelta

# Убедиться, что корень проекта в `sys.path`, чтобы импорты вида `from app...` работали
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.core.database import SessionLocal
from app.models.user import User
from app.models.product import Product
from app.models.interaction import UserProductInteraction
from passlib.hash import pbkdf2_sha256


NUM_USERS = 50
NUM_PRODUCTS = 200
NUM_INTERACTIONS = 5000
MAX_DAYS_HISTORY = 180  # генерировать взаимодействия за последние N дней


def create_sample_users(db):
    """Создаёт пользователей до NUM_USERS; если в БД уже есть пользователи,
    дополняет до нужного количества.
    """
    existing = db.query(User).all()
    created = []
    if existing:
        created.extend(existing)

    start_index = len(existing) + 1
    for i in range(start_index, NUM_USERS + 1):
        username = f"user{i}"
        email = f"{username}@example.com"
        pwd = "password123"
        hashed = pbkdf2_sha256.hash(pwd)
        user = User(email=email, username=username, hashed_password=hashed, first_name=f"User{i}")
        db.add(user)
        created.append(user)

    db.commit()
    for u in created:
        db.refresh(u)
    print(f"Users in DB: {len(created)}")
    return created


def create_sample_products(db):
    """Создаёт товары до NUM_PRODUCTS; использует логнормальное распределение цены
    и набор реалистичных категорий/брендов/цветов/размеров.
    """
    existing = db.query(Product).all()
    created = []
    if existing:
        created.extend(existing)

    categories = ["одежда", "обувь", "аксессуары", "нижнее белье", "спорт"]
    brands = [f"Brand{chr(65+i)}" for i in range(12)]
    colors = ["red", "blue", "black", "white", "green", "yellow", "brown", "gray"]
    sizes_general = ["XS", "S", "M", "L", "XL", "XXL"]

    start_index = len(existing) + 1
    for i in range(start_index, NUM_PRODUCTS + 1):
        cat = random.choice(categories)
        brand = random.choice(brands)
        color = random.choice(colors)
        if cat == "обувь":
            size = str(random.choice([36,37,38,39,40,41,42,43,44]))
        elif cat == "аксессуары":
            size = "One Size"
        else:
            size = random.choice(sizes_general)

        price = float(max(50, min(20000, random.lognormvariate(6.0, 0.9))))
        name = f"{brand} {cat} {i}"
        desc = f"{name} - тестовое описание товара."

        prod = Product(name=name, description=desc, price=round(price, 2), category=cat, brand=brand, size=size, color=color)
        db.add(prod)
        created.append(prod)

    db.commit()
    for p in created:
        db.refresh(p)
    print(f"Products in DB: {len(created)}")
    return created


def seed(n_interactions: int = NUM_INTERACTIONS):
    db = SessionLocal()
    try:
        users = create_sample_users(db)
        products = create_sample_products(db)

        if not users or not products:
            print("nothing to seed")
            return

        event_types = ["view", "cart", "purchase"]
        weights = (80, 15, 5)

        now = datetime.utcnow()
        batch = []
        for idx in range(n_interactions):
            u = random.choice(users)
            p = random.choice(products)
            evt = random.choices(event_types, weights=weights, k=1)[0]

            days_ago = random.randint(0, MAX_DAYS_HISTORY)
            seconds_offset = random.randint(0, 24 * 3600 - 1)
            created_at = now - timedelta(days=days_ago, seconds=seconds_offset)

            inter = UserProductInteraction(user_id=u.id, product_id=p.id, event_type=evt, created_at=created_at)
            batch.append(inter)

            if len(batch) >= 500:
                db.bulk_save_objects(batch)
                db.commit()
                batch = []

        if batch:
            db.bulk_save_objects(batch)
            db.commit()

        print(f"Inserted ~{n_interactions} interactions")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
