import numpy as np
import pandas as pd
from typing import List
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.interaction import UserProductInteraction


def _load_products_df(db: Session) -> pd.DataFrame:
    products = db.query(Product).filter(Product.is_active == True).all()
    if not products:
        return pd.DataFrame()

    rows = []
    for p in products:
        rows.append({
            "id": p.id,
            "name": p.name,
            "category": p.category or "",
            "brand": p.brand or "",
            "size": p.size or "",
            "color": p.color or "",
            "price": p.price or 0.0,
        })

    df = pd.DataFrame(rows).set_index("id")
    return df


def _build_feature_matrix(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df

    # Кодирование категориальных признаков one-hot
    cats = pd.get_dummies(df[["category", "brand", "size", "color"]].fillna(""))
    # Нормализация цены для устранения проблем с масштабом
    price = df[["price"]].copy()
    # Приведение к числовому типу
    price["price"] = pd.to_numeric(price["price"], errors="coerce").fillna(0.0)
    if price["price"].max() > 0:
        price["price"] = (price["price"] - price["price"].mean()) / (price["price"].std() + 1e-9)

    features = pd.concat([cats, price], axis=1)
    # Привести все признаки к числовому типу float (избежать object dtype)
    for col in features.columns:
        features[col] = pd.to_numeric(features[col], errors="coerce").fillna(0.0)

    return features


def _cosine_similarity_matrix(mat: np.ndarray) -> np.ndarray:
    # строки соответствуют товарам
    # приводим матрицу признаков к числовому ndarray (float)
    arr = np.asarray(mat, dtype=float)
    norm = np.linalg.norm(arr, axis=1, keepdims=True)
    normed = arr / (norm + 1e-9)
    sim = np.dot(normed, normed.T)
    return sim


def get_similar_products(product_id: int, db: Session, top_n: int = 5) -> List[Product]:
    """
    Возвращаем топ-N похожих товаров для заданного product_id на основе простых признаков товара.
    """
    df = _load_products_df(db)
    if df.empty or product_id not in df.index:
        return []

    features = _build_feature_matrix(df)
    if features.empty:
        return []

    sim = _cosine_similarity_matrix(features.values)
    ids = list(df.index)
    idx_map = {pid: idx for idx, pid in enumerate(ids)}
    target_idx = idx_map[product_id]
    scores = sim[target_idx]

    order = np.argsort(-scores)
    recs = []
    for i in order:
        if i == target_idx:
            continue
        pid = ids[i]
        recs.append((pid, float(scores[i])))
        if len(recs) >= top_n:
            break

    product_ids = [r[0] for r in recs]
    if not product_ids:
        return []

    products = db.query(Product).filter(Product.id.in_(product_ids)).all()
    products_map = {p.id: p for p in products}
    ordered_products = [products_map.get(pid) for pid in product_ids if pid in products_map]
    return ordered_products


def get_user_recommendations(user_id: int, db: Session, top_n: int = 10) -> List[Product]:
    """
    Рекомендуем товары пользователю на основе его взаимодействий с товарами.
    Если взаимодействий недостаточно, возвращает недавно добавленные/популярные товары.
    """
    interactions = (
        db.query(UserProductInteraction)
        .filter(UserProductInteraction.user_id == user_id)
        .order_by(UserProductInteraction.created_at.desc())
        .all()
    )

    df_products = _load_products_df(db)
    if df_products.empty:
        return []

    candidate_scores = {}

    if interactions:
        seen = set()
        for inter in interactions:
            pid = inter.product_id
            if pid in seen:
                continue
            seen.add(pid)
            sims = get_similar_products(pid, db, top_n=top_n)
            for i, prod in enumerate(sims):
                if not prod:
                    continue
                if prod.id == pid:
                    continue
                candidate_scores[prod.id] = candidate_scores.get(prod.id, 0) + (1.0 / (i + 1))

    if not candidate_scores:
        recent = db.query(Product).filter(Product.is_active == True).order_by(Product.created_at.desc()).limit(top_n).all()
        return recent

    sorted_ids = sorted(candidate_scores.items(), key=lambda x: -x[1])[:top_n]
    product_ids = [pid for pid, _ in sorted_ids]
    products = db.query(Product).filter(Product.id.in_(product_ids)).all()
    products_map = {p.id: p for p in products}
    ordered = [products_map[pid] for pid in product_ids if pid in products_map]
    return ordered
