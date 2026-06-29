from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class DishStepBase(BaseModel):
    step_order: int
    instruction: str
    time_minutes: Optional[int] = None
    cooking_type: Optional[str] = None  # "traditional", "thermomix"
    is_critical: bool = False


class DishStepCreate(DishStepBase):
    pass


class DishStepResponse(DishStepBase):
    id: int

    class Config:
        from_attributes = True


class DishIngredientBase(BaseModel):
    name_ini: str  # Initial ingredient name provided by user (REQUIRED)
    ingredient_id: Optional[int] = None
    commercial_product_id: Optional[int] = None
    quantity: Optional[float] = None
    unit: Optional[str] = None
    cooking_method: Optional[str] = None  # "boiled", "fried", "baked", "steamed"


class DishIngredientCreate(DishIngredientBase):
    pass


class DishIngredientResponse(DishIngredientBase):
    id: int

    class Config:
        from_attributes = True


class DishBase(BaseModel):
    name: str
    description: Optional[str] = None
    servings_base: int = 1
    difficulty: Optional[str] = None
    prep_time_minutes: Optional[int] = None
    cook_time_minutes: Optional[int] = None
    dish_type: Optional[str] = None
    season: str = "todas"
    image_url: Optional[str] = None
    calories_total: float = 0.0
    proteins_total: float = 0.0
    fats_total: float = 0.0
    carbs_total: float = 0.0
    instructions: Optional[str] = None


class DishCreate(DishBase):
    ingredients: Optional[List[DishIngredientCreate]] = []
    steps: Optional[List[DishStepCreate]] = []


class DishUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    servings_base: Optional[int] = None
    difficulty: Optional[str] = None
    prep_time_minutes: Optional[int] = None
    cook_time_minutes: Optional[int] = None
    dish_type: Optional[str] = None
    season: Optional[str] = None
    image_url: Optional[str] = None
    calories_total: Optional[float] = None
    proteins_total: Optional[float] = None
    fats_total: Optional[float] = None
    carbs_total: Optional[float] = None
    instructions: Optional[str] = None


class DishResponse(DishBase):
    id: int
    created_at: datetime
    updated_at: datetime
    ingredients: List[DishIngredientResponse] = []
    steps: List[DishStepResponse] = []

    class Config:
        from_attributes = True


class DishNutritionResponse(BaseModel):
    dish_id: int
    dish_name: str
    servings_base: int
    total_calories: float
    total_proteins: float
    total_fats: float
    total_carbs: float
    calories_per_serving: float
    proteins_per_serving: float
    fats_per_serving: float
    carbs_per_serving: float


class DishFilters(BaseModel):
    dish_type: Optional[str] = None
    season: Optional[str] = None  # "verano", "invierno", "todas"
    limit: int = Field(default=50, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)


class SimpleIngredientInput(BaseModel):
    """Simplified ingredient input for complete dish creation"""
    name_ini: str  # Initial ingredient name
    quantity: float
    unit: Optional[str] = None


class SimpleStepInput(BaseModel):
    """Simplified step input for complete dish creation"""
    step_order: int
    instruction: str
    time_minutes: Optional[int] = None
    cooking_type: Optional[str] = None  # "traditional", "thermomix"
    is_critical: bool = False


class CompleteDishCreate(BaseModel):
    """Create a complete dish with ingredients and steps in one request"""
    name: str
    description: Optional[str] = None
    servings_base: int = 1
    difficulty: Optional[str] = None
    prep_time_minutes: Optional[int] = None
    cook_time_minutes: Optional[int] = None
    dish_type: Optional[str] = None
    season: str = "todas"
    image_url: Optional[str] = None
    instructions: Optional[str] = None
    ingredients: List[SimpleIngredientInput]  # List of ingredients with name_ini and quantity
    steps: Optional[List[SimpleStepInput]] = []  # List of cooking steps
