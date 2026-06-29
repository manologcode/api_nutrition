from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.commercial_product import CommercialProduct
from app.schemas.commercial_product import (
    CommercialProductCreate,
    CommercialProductResponse,
    CommercialProductUpdate,
    SemanticSearchQuery,
)
from app.services.embedding_service import get_embedding_service

router = APIRouter(prefix="/api/v1/commercial-products", tags=["commercial-products"])


@router.post("", response_model=CommercialProductResponse)
def create_commercial_product(
    product: CommercialProductCreate,
    db: Session = Depends(get_db),
):
    """Create a new commercial product."""
    # Check if product already exists (by EAN or name+supermarket)
    if product.ean_code:
        existing = db.query(CommercialProduct).filter(
            CommercialProduct.ean_code == product.ean_code
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="Product with this EAN already exists")
    
    # Generate embedding for the product name
    embedding_service = get_embedding_service()
    embedding = embedding_service.generate_embedding(product.name)
    
    db_product = CommercialProduct(
        **product.model_dump(),
        name_embedding=embedding
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


@router.get("", response_model=list[CommercialProductResponse])
def list_commercial_products(
    supermarket: str = Query(None),
    category: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """List commercial products with optional filtering."""
    query = db.query(CommercialProduct)
    
    if supermarket:
        query = query.filter(CommercialProduct.supermarket == supermarket)
    
    if category:
        query = query.filter(CommercialProduct.category == category)
    
    return query.offset(skip).limit(limit).all()


@router.get("/{product_id}", response_model=CommercialProductResponse)
def get_commercial_product(product_id: int, db: Session = Depends(get_db)):
    """Get a specific commercial product by ID."""
    product = db.query(CommercialProduct).filter(
        CommercialProduct.id == product_id
    ).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.put("/{product_id}", response_model=CommercialProductResponse)
def update_commercial_product(
    product_id: int,
    product_update: CommercialProductUpdate,
    db: Session = Depends(get_db),
):
    """Update a commercial product."""
    db_product = db.query(CommercialProduct).filter(
        CommercialProduct.id == product_id
    ).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    update_data = product_update.model_dump(exclude_unset=True)
    
    # If name is being updated, regenerate embedding
    if "name" in update_data:
        embedding_service = get_embedding_service()
        embedding = embedding_service.generate_embedding(update_data["name"])
        update_data["name_embedding"] = embedding
    
    for field, value in update_data.items():
        setattr(db_product, field, value)
    
    db.commit()
    db.refresh(db_product)
    return db_product


@router.delete("/{product_id}")
def delete_commercial_product(product_id: int, db: Session = Depends(get_db)):
    """Delete a commercial product."""
    db_product = db.query(CommercialProduct).filter(
        CommercialProduct.id == product_id
    ).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db.delete(db_product)
    db.commit()
    return {"message": "Product deleted successfully"}


@router.post("/search-semantic", response_model=list[CommercialProductResponse])
def search_commercial_products_semantic(
    search: SemanticSearchQuery,
    supermarket: str = Query(None),
    db: Session = Depends(get_db),
):
    """Search commercial products by semantic similarity of names."""
    # Generate embedding for the query
    embedding_service = get_embedding_service()
    query_embedding = embedding_service.generate_embedding(search.query)
    
    if not query_embedding:
        raise HTTPException(status_code=400, detail="Invalid search query")
    
    # Get products (optionally filtered by supermarket)
    query = db.query(CommercialProduct)
    if supermarket:
        query = query.filter(CommercialProduct.supermarket == supermarket)
    
    all_products = query.all()
    
    # Calculate similarity scores
    results = []
    for product in all_products:
        if product.name_embedding:
            similarity = embedding_service.cosine_similarity(
                query_embedding,
                product.name_embedding
            )
            
            if similarity >= search.threshold:
                results.append((product, similarity))
    
    # Sort by similarity score descending
    results.sort(key=lambda x: x[1], reverse=True)
    
    # Return top N results
    return [item[0] for item in results[:search.limit]]


@router.get("/supermarkets/list")
def get_supermarkets(db: Session = Depends(get_db)):
    """Get list of all available supermarkets."""
    supermarkets = db.query(CommercialProduct.supermarket).distinct().all()
    return [s[0] for s in supermarkets if s[0]]
