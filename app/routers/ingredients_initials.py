"""
Router for IngredientsInitials with semantic search capabilities
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
import time
import logging
from typing import List

from app.database import get_db
from app.models.ingredients_initials import IngredientsInitials
from app.schemas.ingredients_initials import (
    IngredientsInitialsCreate,
    IngredientsInitialsResponse,
    IngredientsInitialsUpdate,
    SemanticSearchRequest,
    SemanticSearchResponse,
    SemanticSearchResultItem,
    SemanticSearchStatsResponse,
)
from app.services.local_embedding_service import LocalEmbeddingService

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/ingredients-initials",
    tags=["ingredients_initials"],
    dependencies=[]
)


def get_embedding_service() -> LocalEmbeddingService:
    """Get the LocalEmbeddingService singleton instance."""
    return LocalEmbeddingService.get_instance()


@router.post("", response_model=IngredientsInitialsResponse)
def create_ingredient_initial(
    ingredient: IngredientsInitialsCreate,
    db: Session = Depends(get_db),
    embedding_service: LocalEmbeddingService = Depends(get_embedding_service),
):
    """
    Create a new ingredient in ingredients_initials.
    
    Automatically generates embedding for the ingredient name using LocalEmbeddingService.
    """
    # Check if ingredient already exists
    existing = db.query(IngredientsInitials).filter(
        IngredientsInitials.name == ingredient.name
    ).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Ingredient '{ingredient.name}' already exists"
        )
    
    # Generate embedding
    embedding = embedding_service.generate_embedding(ingredient.name)
    if embedding is None:
        raise HTTPException(
            status_code=500,
            detail="Failed to generate embedding for ingredient name"
        )
    
    # Create ingredient
    db_ingredient = IngredientsInitials(
        **ingredient.model_dump(),
        name_embedding=embedding
    )
    db.add(db_ingredient)
    db.commit()
    db.refresh(db_ingredient)
    
    logger.info(f"Created ingredient: {ingredient.name} (id: {db_ingredient.id})")
    return db_ingredient


@router.get("", response_model=List[IngredientsInitialsResponse])
def list_ingredients_initials(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(50, ge=1, le=1000, description="Maximum records to return"),
    category: str = Query(None, description="Filter by category"),
    origin: str = Query(None, description="Filter by origin"),
    db: Session = Depends(get_db),
):
    """
    List ingredients from ingredients_initials with optional filtering.
    """
    query = db.query(IngredientsInitials)
    
    if category:
        query = query.filter(IngredientsInitials.category == category)
    
    if origin:
        query = query.filter(IngredientsInitials.origin == origin)
    
    return query.offset(skip).limit(limit).all()


@router.get("/{ingredient_id}", response_model=IngredientsInitialsResponse)
def get_ingredient_initial(
    ingredient_id: int,
    db: Session = Depends(get_db),
):
    """Get a specific ingredient by ID."""
    ingredient = db.query(IngredientsInitials).filter(
        IngredientsInitials.id == ingredient_id
    ).first()
    
    if not ingredient:
        raise HTTPException(
            status_code=404,
            detail=f"Ingredient with id {ingredient_id} not found"
        )
    
    return ingredient


@router.put("/{ingredient_id}", response_model=IngredientsInitialsResponse)
def update_ingredient_initial(
    ingredient_id: int,
    ingredient_update: IngredientsInitialsUpdate,
    db: Session = Depends(get_db),
    embedding_service: LocalEmbeddingService = Depends(get_embedding_service),
):
    """
    Update an ingredient. If name is updated, embedding is regenerated.
    """
    db_ingredient = db.query(IngredientsInitials).filter(
        IngredientsInitials.id == ingredient_id
    ).first()
    
    if not db_ingredient:
        raise HTTPException(
            status_code=404,
            detail=f"Ingredient with id {ingredient_id} not found"
        )
    
    update_data = ingredient_update.model_dump(exclude_unset=True)
    
    # If name is updated, regenerate embedding
    if "name" in update_data:
        embedding = embedding_service.generate_embedding(update_data["name"])
        if embedding is None:
            raise HTTPException(
                status_code=500,
                detail="Failed to generate embedding for new ingredient name"
            )
        update_data["name_embedding"] = embedding
    
    for field, value in update_data.items():
        setattr(db_ingredient, field, value)
    
    db.commit()
    db.refresh(db_ingredient)
    
    logger.info(f"Updated ingredient id: {ingredient_id}")
    return db_ingredient


@router.delete("/{ingredient_id}")
def delete_ingredient_initial(
    ingredient_id: int,
    db: Session = Depends(get_db),
):
    """Delete an ingredient."""
    db_ingredient = db.query(IngredientsInitials).filter(
        IngredientsInitials.id == ingredient_id
    ).first()
    
    if not db_ingredient:
        raise HTTPException(
            status_code=404,
            detail=f"Ingredient with id {ingredient_id} not found"
        )
    
    db.delete(db_ingredient)
    db.commit()
    
    logger.info(f"Deleted ingredient id: {ingredient_id}")
    return {"message": f"Ingredient {ingredient_id} deleted successfully"}


@router.post("/search/semantic", response_model=SemanticSearchResponse)
def semantic_search_ingredients(
    search_request: SemanticSearchRequest,
    db: Session = Depends(get_db),
    embedding_service: LocalEmbeddingService = Depends(get_embedding_service),
):
    """
    Perform semantic search in ingredients_initials using local embeddings.
    
    This endpoint:
    1. Generates embedding for the search query using LocalEmbeddingService
    2. Uses pgvector to find similar ingredients based on embeddings
    3. Returns results ordered by similarity score
    
    Args:
        search_request: SemanticSearchRequest with query, limit, and min_similarity
        
    Returns:
        SemanticSearchResponse with results ordered by similarity
        
    Example:
        POST /api/v1/ingredients-initials/search/semantic
        {
            "query": "Pollo fresco",
            "limit": 10,
            "min_similarity": 0.5
        }
    """
    start_time = time.time()
    
    try:
        # Generate embedding for the query
        logger.info(f"Generating embedding for query: {search_request.query}")
        query_embedding = embedding_service.generate_embedding_numpy(search_request.query)
        
        if query_embedding is None:
            raise HTTPException(
                status_code=500,
                detail="Failed to generate embedding for search query"
            )
        
        # Convert numpy array to list for SQL
        query_embedding_list = query_embedding.tolist()
        
        # Convert list to string format for pgvector: '[1.2, 3.4, ...]'
        embedding_str = '[' + ','.join(str(x) for x in query_embedding_list) + ']'
        
        # Use raw psycopg2 connection for pgvector SQL
        # Get the underlying raw connection
        raw_connection = db.connection().connection
        cursor = raw_connection.cursor()
        
        try:
            # Use psycopg2 parameter placeholders (%s)
            sql = """
                SELECT 
                    id,
                    name,
                    category,
                    calories_per_100g,
                    proteins_per_100g,
                    fats_per_100g,
                    carbs_per_100g,
                    fiber_per_100g,
                    unit,
                    origin,
                    code_origin,
                    created_at,
                    1 - (name_embedding <=> %s::vector) AS similarity
                FROM ingredients_initials
                WHERE 1 - (name_embedding <=> %s::vector) >= %s
                ORDER BY similarity DESC
                LIMIT %s
            """
            
            cursor.execute(sql, [embedding_str, embedding_str, 0.0, search_request.limit * 2])
            results = cursor.fetchall()
        finally:
            cursor.close()
        
        # Filter by minimum similarity threshold
        filtered_results = [
            {
                'id': r[0],
                'name': r[1],
                'category': r[2],
                'calories_per_100g': r[3],
                'proteins_per_100g': r[4],
                'fats_per_100g': r[5],
                'carbs_per_100g': r[6],
                'fiber_per_100g': r[7],
                'unit': r[8],
                'origin': r[9],
                'code_origin': r[10],
                'created_at': r[11],
                'similarity': max(0.0, float(r[12]))
            }
            for r in results
            if r[12] >= search_request.min_similarity
        ][:search_request.limit]
        
        processing_time_ms = (time.time() - start_time) * 1000
        
        # Build response items
        response_items = []
        for result in filtered_results:
            response_items.append(
                SemanticSearchResultItem(
                    id=result['id'],
                    name=result['name'],
                    category=result['category'],
                    calories_per_100g=result['calories_per_100g'],
                    proteins_per_100g=result['proteins_per_100g'],
                    fats_per_100g=result['fats_per_100g'],
                    carbs_per_100g=result['carbs_per_100g'],
                    fiber_per_100g=result['fiber_per_100g'],
                    unit=result['unit'],
                    origin=result['origin'],
                    code_origin=result['code_origin'],
                    created_at=result['created_at'],
                    similarity=result['similarity']
                )
            )
        
        logger.info(
            f"Semantic search completed: query='{search_request.query}', "
            f"results={len(response_items)}, time={processing_time_ms:.2f}ms"
        )
        
        return SemanticSearchResponse(
            query=search_request.query,
            results_count=len(response_items),
            results=response_items,
            total_available=len(filtered_results),
        )
        
    except Exception as e:
        logger.error(f"Error in semantic search: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Semantic search failed: {str(e)}"
        )


@router.get("/search/stats", response_model=SemanticSearchStatsResponse)
def get_search_statistics(
    query: str = Query(..., min_length=1, max_length=255, description="Search query"),
    db: Session = Depends(get_db),
    embedding_service: LocalEmbeddingService = Depends(get_embedding_service),
):
    """
    Get statistics about a semantic search without returning full results.
    
    Useful for understanding search performance and distribution of similarities.
    """
    start_time = time.time()
    
    try:
        query_embedding = embedding_service.generate_embedding_numpy(query)
        
        if query_embedding is None:
            raise HTTPException(
                status_code=500,
                detail="Failed to generate embedding for query"
            )
        
        query_embedding_list = query_embedding.tolist()
        
        # Convert list to string format for pgvector
        embedding_str = '[' + ','.join(str(x) for x in query_embedding_list) + ']'
        
        # Use raw psycopg2 connection for pgvector SQL
        raw_connection = db.connection().connection
        cursor = raw_connection.cursor()
        
        try:
            sql = """
                SELECT 1 - (name_embedding <=> %s::vector) AS similarity
                FROM ingredients_initials
            """
            cursor.execute(sql, [embedding_str])
            results = cursor.fetchall()
        finally:
            cursor.close()
        
        if not results:
            raise HTTPException(
                status_code=404,
                detail="No ingredients found in database"
            )
        
        similarities = [max(0.0, float(r[0])) for r in results]
        
        processing_time_ms = (time.time() - start_time) * 1000
        
        return SemanticSearchStatsResponse(
            query=query,
            embedding_dimension=embedding_service.embedding_dim,
            total_ingredients=len(similarities),
            results_found=len([s for s in similarities if s > 0.5]),
            avg_similarity=float(sum(similarities) / len(similarities)),
            max_similarity=float(max(similarities)),
            min_similarity=float(min(similarities)),
            processing_time_ms=processing_time_ms
        )
        
    except Exception as e:
        logger.error(f"Error getting search statistics: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get statistics: {str(e)}"
        )


@router.get("/search/categories", response_model=dict)
def get_available_categories(db: Session = Depends(get_db)):
    """Get list of all available categories with ingredient counts."""
    categories = db.query(
        IngredientsInitials.category,
        func.count(IngredientsInitials.id).label('count')
    ).filter(
        IngredientsInitials.category.isnot(None)
    ).group_by(
        IngredientsInitials.category
    ).order_by(
        IngredientsInitials.category
    ).all()
    
    return {
        "categories": [
            {
                "name": cat,
                "count": count
            }
            for cat, count in categories
        ],
        "total_categories": len(categories)
    }
