from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class IngredientBase(BaseModel):
    name: str
    calories_per_100g: float
    proteins_per_100g: float
    fats_per_100g: float
    carbs_per_100g: float
    fiber_per_100g: Optional[float] = None
    category: Optional[str] = None
    unit: str = "g"


class IngredientCreate(IngredientBase):
    pass


class IngredientUpdate(BaseModel):
    name: Optional[str] = None
    calories_per_100g: Optional[float] = None
    proteins_per_100g: Optional[float] = None
    fats_per_100g: Optional[float] = None
    carbs_per_100g: Optional[float] = None
    fiber_per_100g: Optional[float] = None
    category: Optional[str] = None
    unit: Optional[str] = None


class IngredientResponse(IngredientBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class SemanticSearchQuery(BaseModel):
    query: str
    limit: int = Field(default=10, ge=1, le=100)
    threshold: Optional[float] = Field(default=0.5, ge=0.0, le=1.0)
