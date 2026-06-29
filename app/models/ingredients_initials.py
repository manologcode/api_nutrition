from sqlalchemy import Column, Integer, String, Float, DateTime, Index
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from datetime import datetime
from app.database import Base


class IngredientsInitials(Base):
    __tablename__ = "ingredients_initials"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    calories_per_100g = Column(Float, nullable=False)
    proteins_per_100g = Column(Float, nullable=False)
    fats_per_100g = Column(Float, nullable=False)
    carbs_per_100g = Column(Float, nullable=False)
    fiber_per_100g = Column(Float)
    category = Column(String(100), index=True)
    unit = Column(String(20), default="g")
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # pgvector for semantic search
    name_embedding = Column(Vector(768))
    
    # New fields
    origin = Column(String(255), nullable=True)
    code_origin = Column(String(100), nullable=True, index=True)
    
    __table_args__ = (
        Index('idx_ingredients_initials_name_embedding', 'name_embedding', postgresql_using='ivfflat'),
    )
