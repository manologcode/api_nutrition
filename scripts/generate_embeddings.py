"""
Script para generar embeddings de nombres en la base de datos usando Ollama.
Procesa Ingredientes y Productos Comerciales que no tengan embeddings.

Uso:
    python scripts/generate_embeddings.py
    python scripts/generate_embeddings.py --ollama-host http://192.168.1.69:11434
    python scripts/generate_embeddings.py --batch-size 64
"""

import sys
import os
from pathlib import Path
import argparse

# Add the api_comercial directory to the path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import SessionLocal
from app.config import settings
from app.models.ingredient import Ingredient
from app.models.commercial_product import CommercialProduct
from app.services.embedding_service import get_embedding_service


def generate_embeddings(
    ollama_host: str = None,
    ollama_model: str = None,
    batch_size: int = None,
    verbose: bool = True,
    dry_run: bool = False,
) -> None:
    """
    Genera embeddings para nombres en la base de datos usando Ollama.
    
    Args:
        ollama_host: URL del servidor Ollama
        ollama_model: Nombre del modelo Ollama
        batch_size: Tamaño del batch para procesamiento
        verbose: Mostrar información de progreso
        dry_run: Si es True, no guardar los cambios
    """
    
    ollama_host = ollama_host or settings.ollama_host
    ollama_model = ollama_model or settings.ollama_model
    batch_size = batch_size or settings.batch_size
    
    # Inicializar servicio
    if verbose:
        print(f"🔗 Conectando a Ollama: {ollama_host}")
        print(f"📊 Modelo: {ollama_model}")
    
    embedding_service = get_embedding_service(ollama_host, ollama_model)
    
    # Verificar conexión
    if not embedding_service._check_connection():
        print(f"❌ No se puede conectar a Ollama en {ollama_host}", file=sys.stderr)
        sys.exit(1)
    
    if verbose:
        print("✓ Conexión a Ollama exitosa")
    
    # Conectar a la base de datos
    db = SessionLocal()
    
    try:
        # Procesar Ingredientes
        print("\n" + "="*60)
        print("🥕 Procesando INGREDIENTES")
        print("="*60)
        
        ingredients_without_embedding = db.query(Ingredient).filter(
            Ingredient.name_embedding.is_(None)
        ).all()
        
        if ingredients_without_embedding:
            print(f"Encontrados {len(ingredients_without_embedding)} ingredientes sin embedding")
            
            names = [ing.name for ing in ingredients_without_embedding]
            
            # Generar embeddings en batches
            embeddings = []
            for i in range(0, len(names), batch_size):
                batch = names[i:i + batch_size]
                if verbose and i > 0:
                    print(f"  Batch {i // batch_size + 1}/{(len(names) + batch_size - 1) // batch_size}")
                
                batch_embeddings = embedding_service.generate_embeddings_batch(batch)
                embeddings.extend(batch_embeddings)
            
            # Guardar embeddings
            for ingredient, embedding in zip(ingredients_without_embedding, embeddings):
                ingredient.name_embedding = embedding
            
            if not dry_run:
                db.bulk_save_objects(ingredients_without_embedding, update=True)
                db.commit()
            print(f"✓ {len(ingredients_without_embedding)} ingredientes {'actualizarían' if dry_run else 'actualizados'}")
        else:
            print("✓ Todos los ingredientes tienen embeddings")
        
        # Procesar Productos Comerciales
        print("\n" + "="*60)
        print("📦 Procesando PRODUCTOS COMERCIALES")
        print("="*60)
        
        products_without_embedding = db.query(CommercialProduct).filter(
            CommercialProduct.name_embedding.is_(None)
        ).all()
        
        if products_without_embedding:
            print(f"Encontrados {len(products_without_embedding)} productos sin embedding")
            
            names = [prod.name for prod in products_without_embedding]
            
            # Generar embeddings en batches
            embeddings = []
            for i in range(0, len(names), batch_size):
                batch = names[i:i + batch_size]
                if verbose and i > 0:
                    print(f"  Batch {i // batch_size + 1}/{(len(names) + batch_size - 1) // batch_size}")
                
                batch_embeddings = embedding_service.generate_embeddings_batch(batch)
                embeddings.extend(batch_embeddings)
            
            # Guardar embeddings
            for product, embedding in zip(products_without_embedding, embeddings):
                product.name_embedding = embedding
            
            if not dry_run:
                db.bulk_save_objects(products_without_embedding, update=True)
                db.commit()
            print(f"✓ {len(products_without_embedding)} productos {'actualizarían' if dry_run else 'actualizados'}")
        else:
            print("✓ Todos los productos tienen embeddings")
        
        # Resumen final
        print("\n" + "="*60)
        print(f"{'📊 RESUMEN FINAL - DRY RUN' if dry_run else '📊 RESUMEN FINAL'}")
        print("="*60)
        
        total_ingredients = db.query(Ingredient).count()
        ingredients_with_embedding = db.query(Ingredient).filter(
            Ingredient.name_embedding.isnot(None)
        ).count()
        
        total_products = db.query(CommercialProduct).count()
        products_with_embedding = db.query(CommercialProduct).filter(
            CommercialProduct.name_embedding.isnot(None)
        ).count()
        
        print(f"Ingredientes: {ingredients_with_embedding}/{total_ingredients} con embedding")
        print(f"Productos: {products_with_embedding}/{total_products} con embedding")
        print(f"\n{'⚠️  DRY RUN - No se guardaron cambios' if dry_run else '✓ Script completado exitosamente'}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        db.rollback()
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Genera embeddings de nombres en la base de datos usando Ollama"
    )
    parser.add_argument(
        "--ollama-host",
        type=str,
        default=None,
        help=f"URL del servidor Ollama (default: {settings.ollama_host})"
    )
    parser.add_argument(
        "--ollama-model",
        type=str,
        default=None,
        help=f"Modelo de Ollama (default: {settings.ollama_model})"
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=None,
        help=f"Tamaño del batch (default: {settings.batch_size})"
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="No mostrar información de progreso"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run in dry-run mode without modifying the database"
    )
    
    args = parser.parse_args()
    
    generate_embeddings(
        ollama_host=args.ollama_host,
        ollama_model=args.ollama_model,
        batch_size=args.batch_size,
        verbose=not args.quiet,
        dry_run=args.dry_run,
    )
