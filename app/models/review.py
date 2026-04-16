"""
Модель отзыва (Review)
"""

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, CheckConstraint, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Review(Base):
    """Отзыв о товаре"""
    
    __tablename__ = "reviews"
    
    review_id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.product_id"), nullable=False, index=True)
    customer_id = Column(Integer, ForeignKey("customers.customer_id"), nullable=False, index=True)
    rating = Column(Integer, nullable=False)  # 1-5
    review_text = Column(Text)
    review_date = Column(DateTime(timezone=True), server_default=func.now())
    
    # Связи
    product = relationship("Product", back_populates="reviews")
    customer = relationship("Customer", back_populates="reviews")
    
    # Проверка рейтинга
    __table_args__ = (
        CheckConstraint("rating BETWEEN 1 AND 5", name="check_rating"),
    )
    
    def __repr__(self):
        return f"<Review(id={self.review_id}, rating={self.rating})>"
