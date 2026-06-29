from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class CommercialProductBase(BaseModel):
    ean_code: Optional[str] = None
    name: str
    brand: Optional[str] = None
    supermarket: str
    category: Optional[str] = None
    price_eur: Optional[float] = None
    image_url: Optional[str] = None
    calories_per_100g: Optional[float] = None
    proteins_per_100g: Optional[float] = None
    fats_per_100g: Optional[float] = None
    carbs_per_100g: Optional[float] = None
    source_url: Optional[str] = None


class CommercialProductCreate(CommercialProductBase):
    pass


class CommercialProductUpdate(BaseModel):
    name: Optional[str] = None
    brand: Optional[str] = None
    supermarket: Optional[str] = None
    category: Optional[str] = None
    price_eur: Optional[float] = None
    image_url: Optional[str] = None
    calories_per_100g: Optional[float] = None
    proteins_per_100g: Optional[float] = None
    fats_per_100g: Optional[float] = None
    carbs_per_100g: Optional[float] = None
    source_url: Optional[str] = None


class CommercialProductResponse(CommercialProductBase):
    id: int
    last_updated: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class CommercialProductSupermarketFilter(BaseModel):
    supermarket: str
    limit: int = Field(default=50, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)


class SemanticSearchQuery(BaseModel):
    query: str
    threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    limit: int = Field(default=50, ge=1, le=1000)
