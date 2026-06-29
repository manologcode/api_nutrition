from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.dish import Dish
from app.models.dish_ingredient import DishIngredient
from app.models.dish_step import DishStep
from app.schemas.dish import (
    DishCreate,
    DishResponse,
    DishUpdate,
    DishNutritionResponse,
    DishFilters,
    CompleteDishCreate,
)
from app.services.nutrition_service import NutritionService

router = APIRouter(prefix="/api/v1/dishes", tags=["dishes"])


@router.post("", response_model=DishResponse)
def create_dish(dish: DishCreate, db: Session = Depends(get_db)):
    """Create a new dish with ingredients and steps."""
    db_dish = Dish(**dish.model_dump(exclude={"ingredients", "steps"}))
    db.add(db_dish)
    db.flush()  # Flush to get the dish ID
    
    # Add ingredients
    if dish.ingredients:
        for ing in dish.ingredients:
            db_ingredient = DishIngredient(**ing.model_dump(), dish_id=db_dish.id)
            db.add(db_ingredient)
    
    # Add steps
    if dish.steps:
        for step in dish.steps:
            db_step = DishStep(**step.model_dump(), dish_id=db_dish.id)
            db.add(db_step)
    
    db.commit()
    db.refresh(db_dish)
    
    # Calculate nutrition for all ingredients
    NutritionService.calculate_dish_nutrition(db, db_dish.id)
    
    db.refresh(db_dish)
    return db_dish


@router.post("/complete", response_model=DishResponse)
def create_complete_dish(dish_data: CompleteDishCreate, db: Session = Depends(get_db)):
    """Create a complete dish with ingredients and steps in one request.
    
    This endpoint allows you to create a dish with ingredients and steps by providing:
    - Basic dish information (name, description, etc.)
    - Ingredients list with name_ini (ingredient name) and quantity
    - Steps list with instruction, step_order, and other optional fields
    
    Args:
        dish_data: Complete dish creation data with ingredients and steps
        db: Database session
        
    Returns:
        Created dish with all ingredients, steps, and calculated nutrition values
    """
    # Create the dish
    db_dish = Dish(
        name=dish_data.name,
        description=dish_data.description,
        servings_base=dish_data.servings_base,
        difficulty=dish_data.difficulty,
        prep_time_minutes=dish_data.prep_time_minutes,
        cook_time_minutes=dish_data.cook_time_minutes,
        dish_type=dish_data.dish_type,
        season=dish_data.season,
        image_url=dish_data.image_url,
        instructions=dish_data.instructions,
    )
    db.add(db_dish)
    db.flush()  # Flush to get the dish ID
    
    # Add ingredients
    if dish_data.ingredients:
        for ing in dish_data.ingredients:
            db_ingredient = DishIngredient(
                dish_id=db_dish.id,
                name_ini=ing.name_ini,
                quantity=ing.quantity,
                unit=ing.unit,
            )
            db.add(db_ingredient)
    
    # Add steps
    if dish_data.steps:
        for step in dish_data.steps:
            db_step = DishStep(
                dish_id=db_dish.id,
                step_order=step.step_order,
                instruction=step.instruction,
                time_minutes=step.time_minutes,
                cooking_type=step.cooking_type,
                is_critical=step.is_critical,
            )
            db.add(db_step)
    
    db.commit()
    db.refresh(db_dish)
    
    # Calculate nutrition for all ingredients (if they have quantity)
    NutritionService.calculate_dish_nutrition(db, db_dish.id)
    
    db.refresh(db_dish)
    return db_dish


@router.get("", response_model=list[DishResponse])
def list_dishes(
    dish_type: str = Query(None),
    season: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """List dishes with optional filtering by type and season."""
    query = db.query(Dish)
    
    if dish_type:
        query = query.filter(Dish.dish_type == dish_type)
    
    if season:
        season_lower = season.lower()
        valid_seasons = ["verano", "invierno", "todas"]
        if season_lower in valid_seasons:
            query = query.filter(Dish.season == season_lower)
    
    return query.offset(skip).limit(limit).all()


@router.get("/{dish_id}", response_model=DishResponse)
def get_dish(dish_id: int, db: Session = Depends(get_db)):
    """Get a specific dish by ID with all details."""
    dish = db.query(Dish).filter(Dish.id == dish_id).first()
    if not dish:
        raise HTTPException(status_code=404, detail="Dish not found")
    return dish


@router.put("/{dish_id}", response_model=DishResponse)
def update_dish(
    dish_id: int,
    dish_update: DishUpdate,
    db: Session = Depends(get_db),
):
    """Update a dish."""
    db_dish = db.query(Dish).filter(Dish.id == dish_id).first()
    if not db_dish:
        raise HTTPException(status_code=404, detail="Dish not found")
    
    update_data = dish_update.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(db_dish, field, value)
    
    db.commit()
    db.refresh(db_dish)
    return db_dish


@router.delete("/{dish_id}")
def delete_dish(dish_id: int, db: Session = Depends(get_db)):
    """Delete a dish and all its ingredients and steps."""
    db_dish = db.query(Dish).filter(Dish.id == dish_id).first()
    if not db_dish:
        raise HTTPException(status_code=404, detail="Dish not found")
    
    db.delete(db_dish)
    db.commit()
    return {"message": "Dish deleted successfully"}


@router.get("/{dish_id}/nutrition", response_model=DishNutritionResponse)
def get_dish_nutrition(dish_id: int, db: Session = Depends(get_db)):
    """Calculate and return nutritional information for a dish."""
    nutrition = NutritionService.calculate_dish_nutrition(db, dish_id)
    
    if not nutrition:
        raise HTTPException(status_code=404, detail="Dish not found")
    
    return nutrition


@router.post("/{dish_id}/recalculate-nutrition")
def recalculate_dish_nutrition(dish_id: int, db: Session = Depends(get_db)):
    """Recalculate nutritional values for a dish."""
    nutrition = NutritionService.calculate_dish_nutrition(db, dish_id)
    
    if not nutrition:
        raise HTTPException(status_code=404, detail="Dish not found")
    
    return nutrition
