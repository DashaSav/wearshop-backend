from sqlalchemy import Column, Integer, ForeignKey, String, DateTime
from sqlalchemy.sql import func
from app.core.database import Base


class UserProductInteraction(Base):
    __tablename__ = "user_product_interactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    event_type = Column(String, nullable=False, default="view")  # view, cart, purchase
    created_at = Column(DateTime(timezone=True), server_default=func.now())
