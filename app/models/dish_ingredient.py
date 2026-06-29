from sqlalchemy import Column, Integer, String, Float, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.database import Base


class DishIngredient(Base):
    __tablename__ = "dish_ingredients"

    id = Column(Integer, primary_key=True, index=True)
    dish_id = Column(Integer, ForeignKey("dishes.id", ondelete="CASCADE"), nullable=False)
    ingredient_id = Column(Integer, ForeignKey("ingredients.id"), nullable=True)
    commercial_product_id = Column(Integer, ForeignKey("commercial_products.id"), nullable=True)
    
    quantity = Column(Float, nullable=True)
    unit = Column(String(20), nullable=True)
    cooking_method = Column(String(100), nullable=True)  # "boiled", "fried", "baked", "steamed"
    name_ini = Column(String(255), nullable=False)  # Initial ingredient name provided by user
    
    # Relationships
    dish = relationship("Dish", back_populates="ingredients")
    ingredient = relationship("Ingredient", back_populates="dish_ingredients")
    
    __table_args__ = (
        Index('idx_dish_ingredients_dish', 'dish_id'),
    )
