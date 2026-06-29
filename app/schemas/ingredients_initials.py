from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class IngredientsInitialsBase(BaseModel):
    name: str
    calories_per_100g: float
    proteins_per_100g: float
    fats_per_100g: float
    carbs_per_100g: float
    fiber_per_100g: Optional[float] = None
    category: Optional[str] = None
    unit: str = "g"
    origin: Optional[str] = None
    code_origin: Optional[str] = None


class IngredientsInitialsCreate(IngredientsInitialsBase):
    pass


class IngredientsInitialsUpdate(BaseModel):
    name: Optional[str] = None
    calories_per_100g: Optional[float] = None
    proteins_per_100g: Optional[float] = None
    fats_per_100g: Optional[float] = None
    carbs_per_100g: Optional[float] = None
    fiber_per_100g: Optional[float] = None
    category: Optional[str] = None
    unit: Optional[str] = None
    origin: Optional[str] = None
    code_origin: Optional[str] = None


class IngredientsInitialsResponse(IngredientsInitialsBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class SemanticSearchRequest(BaseModel):
    """Request model for semantic search"""
    query: str = Field(..., min_length=1, max_length=255, description="Text to search for")
    limit: int = Field(default=10, ge=1, le=100, description="Maximum results to return")
    min_similarity: float = Field(
        default=0.5, 
        ge=0.0, 
        le=1.0, 
        description="Minimum similarity score (0-1)"
    )


class SemanticSearchResultItem(IngredientsInitialsResponse):
    """Single result item from semantic search"""
    similarity: float = Field(..., ge=0.0, le=1.0, description="Similarity score (0-1)")


class SemanticSearchResponse(BaseModel):
    """Response model for semantic search"""
    query: str = Field(..., description="Original search query")
    results_count: int = Field(..., ge=0, description="Number of results returned")
    results: List[SemanticSearchResultItem] = Field(default_factory=list, description="Search results")
    total_available: int = Field(..., ge=0, description="Total available results above threshold")
    
    class Config:
        from_attributes = True


class SemanticSearchStatsResponse(BaseModel):
    """Statistics about semantic search"""
    query: str
    embedding_dimension: int
    total_ingredients: int
    results_found: int
    avg_similarity: float
    max_similarity: float
    min_similarity: float
    processing_time_ms: float
