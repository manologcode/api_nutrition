from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Dish(Base):
    __tablename__ = "dishes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    servings_base = Column(Integer, default=1)
    difficulty = Column(String(50))
    prep_time_minutes = Column(Integer)
    cook_time_minutes = Column(Integer)
    dish_type = Column(String(100), index=True)  # "main", "appetizer", "dessert", "breakfast"
    
    # Season
    season = Column(String(50), default="todas")
    
    # Image
    image_url = Column(String(500), nullable=True)
    
    # Nutritional totals
    calories_total = Column(Float, default=0.0)
    proteins_total = Column(Float, default=0.0)
    fats_total = Column(Float, default=0.0)
    carbs_total = Column(Float, default=0.0)
    
    instructions = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    ingredients = relationship("DishIngredient", back_populates="dish", cascade="all, delete-orphan")
    steps = relationship("DishStep", back_populates="dish", cascade="all, delete-orphan")
