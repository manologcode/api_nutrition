from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.database import get_db
from app.models.ingredient import Ingredient
from app.schemas.ingredient import (
    IngredientCreate,
    IngredientResponse,
    IngredientUpdate,
    SemanticSearchQuery,
)
from app.services.embedding_service import get_embedding_service

router = APIRouter(prefix="/api/v1/ingredients", tags=["ingredients"])


@router.post("", response_model=IngredientResponse)
def create_ingredient(ingredient: IngredientCreate, db: Session = Depends(get_db)):
    """Create a new ingredient."""
    # Check if ingredient already exists
    existing = db.query(Ingredient).filter(Ingredient.name == ingredient.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Ingredient already exists")
    
    # Generate embedding for the ingredient name
    embedding_service = get_embedding_service()
    embedding = embedding_service.generate_embedding(ingredient.name)
    
    db_ingredient = Ingredient(
        **ingredient.model_dump(),
        name_embedding=embedding
    )
    db.add(db_ingredient)
    db.commit()
    db.refresh(db_ingredient)
    return db_ingredient


@router.get("", response_model=list[IngredientResponse])
def list_ingredients(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
    category: str = Query(None),
    db: Session = Depends(get_db),
):
    """List all ingredients with optional filtering."""
    query = db.query(Ingredient)
    
    if category:
        query = query.filter(Ingredient.category == category)
    
    return query.offset(skip).limit(limit).all()


@router.get("/{ingredient_id}", response_model=IngredientResponse)
def get_ingredient(ingredient_id: int, db: Session = Depends(get_db)):
    """Get a specific ingredient by ID."""
    ingredient = db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
    if not ingredient:
        raise HTTPException(status_code=404, detail="Ingredient not found")
    return ingredient


@router.put("/{ingredient_id}", response_model=IngredientResponse)
def update_ingredient(
    ingredient_id: int,
    ingredient_update: IngredientUpdate,
    db: Session = Depends(get_db),
):
    """Update an ingredient."""
    db_ingredient = db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
    if not db_ingredient:
        raise HTTPException(status_code=404, detail="Ingredient not found")
    
    update_data = ingredient_update.model_dump(exclude_unset=True)
    
    # If name is being updated, regenerate embedding
    if "name" in update_data:
        embedding_service = get_embedding_service()
        embedding = embedding_service.generate_embedding(update_data["name"])
        update_data["name_embedding"] = embedding
    
    for field, value in update_data.items():
        setattr(db_ingredient, field, value)
    
    db.commit()
    db.refresh(db_ingredient)
    return db_ingredient


@router.delete("/{ingredient_id}")
def delete_ingredient(ingredient_id: int, db: Session = Depends(get_db)):
    """Delete an ingredient."""
    db_ingredient = db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
    if not db_ingredient:
        raise HTTPException(status_code=404, detail="Ingredient not found")
    
    db.delete(db_ingredient)
    db.commit()
    return {"message": "Ingredient deleted successfully"}


@router.post("/search-semantic", response_model=list[IngredientResponse])
def search_ingredients_semantic(
    search: SemanticSearchQuery,
    db: Session = Depends(get_db),
):
    """Search ingredients by semantic similarity of names."""
    # Generate embedding for the query
    embedding_service = get_embedding_service()
    query_embedding = embedding_service.generate_embedding(search.query)
    
    if not query_embedding:
        raise HTTPException(status_code=400, detail="Invalid search query")
    
    # Get all ingredients
    all_ingredients = db.query(Ingredient).all()
    
    # Calculate similarity scores
    results = []
    for ingredient in all_ingredients:
        if ingredient.name_embedding:
            similarity = embedding_service.cosine_similarity(
                query_embedding,
                ingredient.name_embedding
            )
            
            if similarity >= search.threshold:
                results.append((ingredient, similarity))
    
    # Sort by similarity score descending
    results.sort(key=lambda x: x[1], reverse=True)
    
    # Return top N results
    return [item[0] for item in results[:search.limit]]
