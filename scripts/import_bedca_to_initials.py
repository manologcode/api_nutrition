"""
Script para importar datos desde bedca_flat.db a la tabla ingredients_initials
con generación de embeddings usando LocalEmbeddingService
"""

import sqlite3
import logging
from typing import List, Tuple, Optional
from tqdm import tqdm
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
import sys
import os

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.ingredients_initials import IngredientsInitials
from app.services.local_embedding_service import LocalEmbeddingService
from app.config import settings

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BedcaImporter:
    """Importador de datos BEDCA a ingredients_initials"""
    
    def __init__(
        self, 
        sqlite_path: str = "data_ini/bedca_flat.db",
        batch_size: int = 50
    ):
        """
        Inicializar el importador.
        
        Args:
            sqlite_path: Ruta a la base de datos SQLite
            batch_size: Tamaño de lotes para procesar embeddings
        """
        self.sqlite_path = sqlite_path
        self.batch_size = batch_size
        self.embedding_service = LocalEmbeddingService.get_instance()
        
        # Configurar conexión a PostgreSQL
        database_url = settings.database_url
        self.engine = create_engine(database_url, echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
        
        logger.info(f"Inicializador configurado: batch_size={batch_size}")
    
    def read_foods_from_sqlite(self) -> List[Tuple]:
        """
        Leer todos los alimentos desde la base de datos SQLite.
        
        Returns:
            Lista de tuplas con datos de alimentos
        """
        try:
            conn = sqlite3.connect(self.sqlite_path)
            cursor = conn.cursor()
            
            query = """
                SELECT 
                    code,
                    product_name_es,
                    group_name_es,
                    energy_kcal_100g,
                    protein_100g,
                    fat_100g,
                    carbohydrates_100g,
                    fiber_100g
                FROM foods
                WHERE product_name_es IS NOT NULL 
                    AND product_name_es != ''
                ORDER BY code
            """
            
            cursor.execute(query)
            foods = cursor.fetchall()
            conn.close()
            
            logger.info(f"Se leyeron {len(foods)} alimentos de SQLite")
            return foods
            
        except Exception as e:
            logger.error(f"Error leyendo datos de SQLite: {e}")
            raise
    
    def prepare_ingredients_data(self, foods: List[Tuple]) -> List[dict]:
        """
        Preparar datos de ingredientes para inserción.
        
        Args:
            foods: Lista de tuplas con datos de alimentos
            
        Returns:
            Lista de diccionarios con datos preparados
        """
        ingredients_data = []
        
        for code, name, category, calories, proteins, fats, carbs, fiber in foods:
            # Validar que los valores nutricionales sean números
            try:
                calories = float(calories) if calories else 0.0
                proteins = float(proteins) if proteins else 0.0
                fats = float(fats) if fats else 0.0
                carbs = float(carbs) if carbs else 0.0
                fiber = float(fiber) if fiber else None
            except (ValueError, TypeError):
                logger.warning(f"Datos nutricionales inválidos para {name}, saltando...")
                continue
            
            ingredients_data.append({
                'name': name.strip(),
                'category': category.strip() if category else None,
                'calories_per_100g': calories,
                'proteins_per_100g': proteins,
                'fats_per_100g': fats,
                'carbs_per_100g': carbs,
                'fiber_per_100g': fiber,
                'unit': 'g',
                'origin': 'BEDCA',
                'code_origin': str(code).strip() if code else None,
                'created_at': datetime.utcnow()
            })
        
        logger.info(f"Se prepararon {len(ingredients_data)} ingredientes")
        return ingredients_data
    
    def generate_embeddings_for_batch(self, ingredients: List[dict]) -> List[dict]:
        """
        Generar embeddings para un lote de ingredientes.
        
        Args:
            ingredients: Lista de diccionarios con datos de ingredientes
            
        Returns:
            Lista de diccionarios con embeddings agregados
        """
        # Extraer nombres para embeddings
        names = [ing['name'] for ing in ingredients]
        
        logger.info(f"Generando {len(names)} embeddings...")
        embeddings = self.embedding_service.generate_embeddings_batch(names)
        
        if embeddings is None or len(embeddings) != len(ingredients):
            logger.error("Error generando embeddings")
            return None
        
        # Agregar embeddings a los datos
        for ing, emb in zip(ingredients, embeddings):
            ing['name_embedding'] = emb
        
        return ingredients
    
    def insert_ingredients_to_db(self, ingredients: List[dict], db: Session):
        """
        Insertar ingredientes a la base de datos.
        
        Args:
            ingredients: Lista de diccionarios con datos de ingredientes
            db: Sesión de SQLAlchemy
        """
        try:
            for ing_data in ingredients:
                ingredient = IngredientsInitials(
                    name=ing_data['name'],
                    category=ing_data['category'],
                    calories_per_100g=ing_data['calories_per_100g'],
                    proteins_per_100g=ing_data['proteins_per_100g'],
                    fats_per_100g=ing_data['fats_per_100g'],
                    carbs_per_100g=ing_data['carbs_per_100g'],
                    fiber_per_100g=ing_data['fiber_per_100g'],
                    unit=ing_data['unit'],
                    name_embedding=ing_data['name_embedding'],
                    origin=ing_data['origin'],
                    code_origin=ing_data['code_origin'],
                    created_at=ing_data['created_at']
                )
                db.add(ingredient)
            
            db.commit()
            logger.info(f"Se insertaron {len(ingredients)} ingredientes en la BD")
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error insertando datos: {e}")
            raise
    
    def run(self) -> bool:
        """
        Ejecutar el proceso de importación completo.
        
        Returns:
            True si tuvo éxito, False en caso contrario
        """
        try:
            logger.info("=" * 60)
            logger.info("INICIANDO IMPORTACIÓN BEDCA -> INGREDIENTS_INITIALS")
            logger.info("=" * 60)
            
            # 1. Leer datos de SQLite
            foods = self.read_foods_from_sqlite()
            
            if not foods:
                logger.warning("No se encontraron alimentos para importar")
                return False
            
            # 2. Preparar datos
            ingredients_data = self.prepare_ingredients_data(foods)
            
            if not ingredients_data:
                logger.error("No se pudieron preparar datos de ingredientes")
                return False
            
            # 3. Procesar en lotes
            db = self.SessionLocal()
            total_imported = 0
            
            logger.info(f"Procesando {len(ingredients_data)} ingredientes en lotes de {self.batch_size}...")
            
            for i in tqdm(range(0, len(ingredients_data), self.batch_size), 
                         desc="Lotes procesados"):
                batch = ingredients_data[i:i + self.batch_size]
                
                # Generar embeddings
                batch_with_embeddings = self.generate_embeddings_for_batch(batch)
                
                if batch_with_embeddings is None:
                    logger.error(f"Error procesando lote {i//self.batch_size + 1}")
                    continue
                
                # Insertar en BD
                self.insert_ingredients_to_db(batch_with_embeddings, db)
                total_imported += len(batch_with_embeddings)
            
            db.close()
            
            logger.info("=" * 60)
            logger.info(f"✅ IMPORTACIÓN COMPLETADA")
            logger.info(f"   Total importado: {total_imported} ingredientes")
            logger.info("=" * 60)
            
            return True
            
        except Exception as e:
            logger.error(f"Error en la importación: {e}", exc_info=True)
            return False


def main():
    """Punto de entrada del script"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Importar datos BEDCA a ingredients_initials con embeddings locales"
    )
    parser.add_argument(
        "--sqlite",
        default="data_ini/bedca_flat.db",
        help="Ruta a la base de datos SQLite (default: data_ini/bedca_flat.db)"
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=50,
        help="Tamaño de lotes para procesar embeddings (default: 50)"
    )
    
    args = parser.parse_args()
    
    importer = BedcaImporter(
        sqlite_path=args.sqlite,
        batch_size=args.batch_size
    )
    
    success = importer.run()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
