#!/usr/bin/env python3
"""
Script to import Alcampo products from SQLite to PostgreSQL commercial_products table.

Usage:
    python scripts/import_alcampo.py

Environment Variables:
    DATABASE_URL: PostgreSQL connection string (default from .env)
    SQLITE_PATH: Path to Alcampo SQLite database (default: ../../ideas/openclaw3.manolog.es/alcampo_nutricion.db)
    BATCH_SIZE: Number of products to process in each batch (default: 100)
    SUPERMARKET: Supermarket name (default: "Alcampo")
"""

import sqlite3
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
import logging

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.config import settings
from app.services.embedding_service import get_embedding_service
from app.models.commercial_product import CommercialProduct

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
SQLITE_PATH = os.getenv(
    'SQLITE_PATH',
    '../../ideas/openclaw3.manolog.es/alcampo_nutricion.db'
)
BATCH_SIZE = int(os.getenv('BATCH_SIZE', 100))
SUPERMARKET = os.getenv('SUPERMARKET', 'Alcampo')

# Resolve relative path
if SQLITE_PATH.startswith('../../'):
    current_dir = Path(__file__).parent.parent
    SQLITE_PATH = str(current_dir / SQLITE_PATH)


class AlcampoImporter:
    """Import Alcampo products from SQLite to PostgreSQL."""
    
    def __init__(self, sqlite_path: str = None, supermarket: str = None, batch_size: int = None):
        """Initialize the importer."""
        self.sqlite_path = sqlite_path or SQLITE_PATH
        self.supermarket = supermarket or SUPERMARKET
        self.batch_size = batch_size or BATCH_SIZE
        
        # Setup PostgreSQL connection
        engine = create_engine(settings.database_url, echo=False)
        self.Session = sessionmaker(bind=engine)
        
        # Verify SQLite database exists
        if not os.path.exists(self.sqlite_path):
            raise FileNotFoundError(f"SQLite database not found at {self.sqlite_path}")
        
        logger.info(f"Initialized importer for {self.supermarket}")
        logger.info(f"SQLite database: {self.sqlite_path}")
        logger.info(f"Batch size: {self.batch_size}")
    
    def get_sqlite_products(self) -> List[Dict]:
        """
        Read products from SQLite database.
        
        Returns:
            List of product dictionaries from Alcampo SQLite DB
        """
        products = []
        
        try:
            conn = sqlite3.connect(self.sqlite_path)
            conn.row_factory = sqlite3.Row  # Access columns by name
            cursor = conn.cursor()
            
            # Query products
            query = """
            SELECT 
                code,
                product_name,
                brand,
                energy_kcal_100g,
                fat_100g,
                carbohydrates_100g,
                proteins_100g,
                nutriscore,
                image_url
            FROM products
            WHERE code IS NOT NULL 
              AND product_name IS NOT NULL
            ORDER BY code
            """
            
            cursor.execute(query)
            rows = cursor.fetchall()
            
            for row in rows:
                product = {
                    'ean_code': row['code'],
                    'name': row['product_name'].strip() if row['product_name'] else None,
                    'brand': row['brand'].strip() if row['brand'] else None,
                    'calories_per_100g': row['energy_kcal_100g'],
                    'fats_per_100g': row['fat_100g'],
                    'carbs_per_100g': row['carbohydrates_100g'],
                    'proteins_per_100g': row['proteins_100g'],
                    'image_url': row['image_url'],
                    'nutriscore': row['nutriscore'],
                }
                
                # Skip products without name
                if product['name']:
                    products.append(product)
            
            conn.close()
            logger.info(f"Read {len(products)} products from SQLite")
            
        except sqlite3.Error as e:
            logger.error(f"SQLite error: {e}")
            raise
        
        return products
    
    def product_exists(self, db_session, ean_code: str) -> bool:
        """
        Check if product already exists in PostgreSQL.
        
        Args:
            db_session: SQLAlchemy session
            ean_code: EAN code to check
            
        Returns:
            True if product exists
        """
        try:
            result = db_session.query(CommercialProduct).filter(
                CommercialProduct.ean_code == ean_code,
                CommercialProduct.supermarket == self.supermarket
            ).first()
            return result is not None
        except Exception as e:
            logger.error(f"Error checking product existence: {e}")
            return False
    
    def import_products(self, dry_run: bool = False) -> Dict:
        """
        Import products from SQLite to PostgreSQL.
        
        Args:
            dry_run: If True, don't actually save to database
            
        Returns:
            Dictionary with import statistics
        """
        stats = {
            'total': 0,
            'imported': 0,
            'skipped': 0,
            'errors': 0,
            'already_exists': 0,
        }
        
        db_session = self.Session()
        
        try:
            # Get products from SQLite
            sqlite_products = self.get_sqlite_products()
            stats['total'] = len(sqlite_products)
            
            logger.info(f"Starting import of {stats['total']} products...")
            
            # Process in batches
            for i in range(0, len(sqlite_products), self.batch_size):
                batch = sqlite_products[i:i + self.batch_size]
                logger.info(f"Processing batch {i // self.batch_size + 1} ({len(batch)} products)...")
                
                for product_data in batch:
                    try:
                        # Check if product already exists
                        if self.product_exists(db_session, product_data['ean_code']):
                            logger.debug(f"Product {product_data['ean_code']} already exists, skipping")
                            stats['already_exists'] += 1
                            continue
                        
                        # Create product object (WITHOUT embedding - will be generated later)
                        db_product = CommercialProduct(
                            ean_code=product_data['ean_code'],
                            name=product_data['name'],
                            brand=product_data['brand'],
                            supermarket=self.supermarket,
                            category=None,  # Could be enriched later
                            price_eur=None,
                            image_url=product_data['image_url'],
                            calories_per_100g=product_data['calories_per_100g'],
                            proteins_per_100g=product_data['proteins_per_100g'],
                            fats_per_100g=product_data['fats_per_100g'],
                            carbs_per_100g=product_data['carbs_per_100g'],
                            source_url=None,
                            name_embedding=None,  # Embeddings will be generated in separate step
                            created_at=datetime.utcnow(),
                            last_updated=datetime.utcnow(),
                        )
                        
                        if not dry_run:
                            db_session.add(db_product)
                        
                        stats['imported'] += 1
                        
                        if stats['imported'] % 100 == 0:
                            logger.info(f"Progress: {stats['imported']} products imported")
                    
                    except Exception as e:
                        logger.error(f"Error importing product {product_data.get('ean_code')}: {e}")
                        stats['errors'] += 1
                
                # Commit batch
                if not dry_run:
                    try:
                        db_session.commit()
                        logger.info(f"Batch committed successfully")
                    except Exception as e:
                        logger.error(f"Error committing batch: {e}")
                        db_session.rollback()
                        stats['errors'] += len(batch)
            
            stats['skipped'] = stats['total'] - stats['imported'] - stats['already_exists'] - stats['errors']
            
        except Exception as e:
            logger.error(f"Fatal error during import: {e}")
            db_session.rollback()
            raise
        
        finally:
            db_session.close()
        
        return stats
    
    def print_summary(self, stats: Dict, dry_run: bool = False):
        """Print import summary."""
        mode = "DRY RUN - " if dry_run else ""
        
        print("\n" + "=" * 60)
        print(f"{mode}IMPORT SUMMARY - Alcampo to PostgreSQL".center(60))
        print("=" * 60)
        print(f"Total products read:        {stats['total']:>5}")
        print(f"Successfully imported:      {stats['imported']:>5}")
        print(f"Already existed:            {stats['already_exists']:>5}")
        print(f"Skipped:                    {stats['skipped']:>5}")
        print(f"Errors:                     {stats['errors']:>5}")
        print("=" * 60)
        print(f"Supermarket: {self.supermarket}")
        print(f"Database: {self.sqlite_path}")
        print(f"Target: {settings.database_url.split('@')[1] if '@' in settings.database_url else 'PostgreSQL'}")
        print("=" * 60 + "\n")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Import Alcampo products from SQLite to PostgreSQL'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Run in dry-run mode without modifying the database'
    )
    parser.add_argument(
        '--sqlite-path',
        default=SQLITE_PATH,
        help=f'Path to SQLite database (default: {SQLITE_PATH})'
    )
    parser.add_argument(
        '--batch-size',
        type=int,
        default=BATCH_SIZE,
        help=f'Batch size for database commits (default: {BATCH_SIZE})'
    )
    parser.add_argument(
        '--supermarket',
        default=SUPERMARKET,
        help=f'Supermarket name (default: {SUPERMARKET})'
    )
    
    args = parser.parse_args()
    
    try:
        importer = AlcampoImporter(
            sqlite_path=args.sqlite_path,
            supermarket=args.supermarket,
            batch_size=args.batch_size
        )
        stats = importer.import_products(dry_run=args.dry_run)
        importer.print_summary(stats, dry_run=args.dry_run)
        
        if stats['errors'] > 0:
            sys.exit(1)
    
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
