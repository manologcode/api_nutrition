from sqlalchemy import Column, Integer, String, Float, DateTime, Index
from pgvector.sqlalchemy import Vector
from datetime import datetime
from app.database import Base


class CommercialProduct(Base):
    __tablename__ = "commercial_products"

    id = Column(Integer, primary_key=True, index=True)
    ean_code = Column(String(20), unique=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    brand = Column(String(255))
    supermarket = Column(String(100), nullable=False, index=True)  # Mercadona, Carrefour, etc.
    category = Column(String(100), index=True)
    price_eur = Column(Float)
    image_url = Column(String(500))
    
    # Nutritional values per 100g
    calories_per_100g = Column(Float)
    proteins_per_100g = Column(Float)
    fats_per_100g = Column(Float)
    carbs_per_100g = Column(Float)
    
    # Metadata
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    source_url = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # pgvector for semantic search
    name_embedding = Column(Vector(768))
    
    __table_args__ = (
        Index('idx_commercial_product_name_embedding', 'name_embedding', postgresql_using='ivfflat'),
    )
