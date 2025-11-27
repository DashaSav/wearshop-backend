from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User
from app.schemas.user import UserUpdate, UserResponse
from app.api.auth import get_current_user
from app.services.recommender import get_user_recommendations
from app.schemas.product import ProductResponse
from typing import List

router = APIRouter()


@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    update_data = user_update.dict(exclude_unset=True)

    for field, value in update_data.items():
        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)

    return current_user


@router.delete("/me")
async def deactivate_current_user(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    current_user.is_active = False
    db.commit()

    return {"message": "Account deactivated successfully"}



@router.get("/me/recommendations", response_model=List[ProductResponse])
async def user_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    top_n: int = 10
):
    """Return product recommendations for the current user."""
    recs = get_user_recommendations(current_user.id, db, top_n=top_n)
    return recs
