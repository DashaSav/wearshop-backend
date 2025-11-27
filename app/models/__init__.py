"""
Импорт всех моделей для Alembic.
"""

from app.models.user import User
from app.models.product import Product
from app.models.interaction import UserProductInteraction

__all__ = ["User", "Product", "UserProductInteraction"]
