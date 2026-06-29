#!/usr/bin/env python3
"""
Generic script to import commercial products from SQLite to PostgreSQL.

This script is flexible and can be used for any supermarket database with products.

Usage:
    python scripts/import_from_sqlite.py --sqlite-path path/to/db.db \\
        --supermarket "Mercadona" \\
        --product-table products \\
        --dry-run
"""

import sqlite3
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
import logging
import json

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.services.embedding_service import get_embedding_service
from app.models.commercial_product import CommercialProduct

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class GenericSQLiteImporter:
    """Generic importer for any SQLite products database."""
    
    def __init__(
        self,
        sqlite_path: str,
        supermarket: str,
        product_table: str = 'products',
        batch_size: int = 100,
    ):
        """
        Initialize the importer.
        
        Args:
            sqlite_path: Path to SQLite database
            supermarket: Supermarket name
            product_table: Name of products table in SQLite
            batch_size: Number of records to process per batch
        """
        self.sqlite_path = sqlite_path
        self.supermarket = supermarket
        self.product_table = product_table
        self.batch_size = batch_size
        
        # Setup PostgreSQL connection
        engine = create_engine(settings.database_url, echo=False)
        self.Session = sessionmaker(bind=engine)
        
        # Verify SQLite database exists
        if not os.path.exists(self.sqlite_path):
            raise FileNotFoundError(f"SQLite database not found at {self.sqlite_path}")
        
        logger.info(f"Initialized importer for {self.supermarket}")
        logger.info(f"SQLite database: {self.sqlite_path}")
        logger.info(f"Product table: {self.product_table}")
    
    def get_sqlite_columns(self) -> List[str]:
        """Get column names from SQLite products table."""
        try:
            conn = sqlite3.connect(self.sqlite_path)
            cursor = conn.cursor()
            cursor.execute(f"PRAGMA table_info({self.product_table})")
            columns = [row[1] for row in cursor.fetchall()]
            conn.close()
            return columns
        except sqlite3.Error as e:
            logger.error(f"Error reading columns: {e}")
            return []
    
    def preview_products(self, limit: int = 3) -> List[Dict]:
        """Preview sample products from SQLite."""
        products = []
        try:
            conn = sqlite3.connect(self.sqlite_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute(f"SELECT * FROM {self.product_table} LIMIT {limit}")
            rows = cursor.fetchall()
            
            for row in rows:
                products.append(dict(row))
            
            conn.close()
        except sqlite3.Error as e:
            logger.error(f"Error previewing products: {e}")
        
        return products
    
    def get_sqlite_products_custom(
        self,
        name_column: str,
        calories_column: Optional[str] = None,
        proteins_column: Optional[str] = None,
        fats_column: Optional[str] = None,
        carbs_column: Optional[str] = None,
        brand_column: Optional[str] = None,
        ean_column: Optional[str] = None,
        image_column: Optional[str] = None,
    ) -> List[Dict]:
        """
        Read products from SQLite with custom column mapping.
        
        Args:
            name_column: Column name for product name
            calories_column: Column name for calories per 100g
            proteins_column: Column name for proteins per 100g
            fats_column: Column name for fats per 100g
            carbs_column: Column name for carbs per 100g
            brand_column: Column name for brand
            ean_column: Column name for EAN/product code
            image_column: Column name for image URL
            
        Returns:
            List of product dictionaries
        """
        products = []
        
        try:
            conn = sqlite3.connect(self.sqlite_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = f"SELECT * FROM {self.product_table} WHERE {name_column} IS NOT NULL"
            cursor.execute(query)
            rows = cursor.fetchall()
            
            for row in rows:
                product = {
                    'name': row[name_column],
                    'calories_per_100g': row[calories_column] if calories_column else None,
                    'proteins_per_100g': row[proteins_column] if proteins_column else None,
                    'fats_per_100g': row[fats_column] if fats_column else None,
                    'carbs_per_100g': row[carbs_column] if carbs_column else None,
                    'brand': row[brand_column] if brand_column else None,
                    'ean_code': row[ean_column] if ean_column else None,
                    'image_url': row[image_column] if image_column else None,
                }
                
                if product['name']:
                    products.append(product)
            
            conn.close()
            logger.info(f"Read {len(products)} products from SQLite")
            
        except sqlite3.Error as e:
            logger.error(f"SQLite error: {e}")
            raise
        
        return products
    
    def product_exists(self, db_session, ean_code: Optional[str], name: str) -> bool:
        """Check if product already exists."""
        try:
            if ean_code:
                result = db_session.query(CommercialProduct).filter(
                    CommercialProduct.ean_code == ean_code,
                    CommercialProduct.supermarket == self.supermarket
                ).first()
                if result:
                    return True
            
            # Also check by name+supermarket
            result = db_session.query(CommercialProduct).filter(
                CommercialProduct.name == name,
                CommercialProduct.supermarket == self.supermarket
            ).first()
            return result is not None
        except Exception as e:
            logger.error(f"Error checking product existence: {e}")
            return False
    
    def import_products(
        self,
        products: List[Dict],
        dry_run: bool = False
    ) -> Dict:
        """
        Import products to PostgreSQL.
        
        Args:
            products: List of product dictionaries
            dry_run: If True, don't save to database
            
        Returns:
            Import statistics
        """
        stats = {
            'total': len(products),
            'imported': 0,
            'skipped': 0,
            'errors': 0,
            'already_exists': 0,
        }
        
        db_session = self.Session()
        
        try:
            logger.info(f"Starting import of {stats['total']} products...")
            
            for i in range(0, len(products), self.batch_size):
                batch = products[i:i + self.batch_size]
                logger.info(f"Processing batch {i // self.batch_size + 1} ({len(batch)} products)...")
                
                for product_data in batch:
                    try:
                        # Validate minimum required fields
                        if not product_data.get('name'):
                            stats['skipped'] += 1
                            continue
                        
                        # Check if already exists
                        if self.product_exists(
                            db_session,
                            product_data.get('ean_code'),
                            product_data['name']
                        ):
                            logger.debug(f"Product already exists: {product_data['name']}")
                            stats['already_exists'] += 1
                            continue
                        
                        # Generate embedding
                        embedding_service = get_embedding_service()
                        embedding = embedding_service.generate_embedding(product_data['name'])
                        
                        # Create product
                        db_product = CommercialProduct(
                            ean_code=product_data.get('ean_code'),
                            name=product_data['name'],
                            brand=product_data.get('brand'),
                            supermarket=self.supermarket,
                            calories_per_100g=product_data.get('calories_per_100g'),
                            proteins_per_100g=product_data.get('proteins_per_100g'),
                            fats_per_100g=product_data.get('fats_per_100g'),
                            carbs_per_100g=product_data.get('carbs_per_100g'),
                            image_url=product_data.get('image_url'),
                            name_embedding=embedding,
                            created_at=datetime.utcnow(),
                            last_updated=datetime.utcnow(),
                        )
                        
                        if not dry_run:
                            db_session.add(db_product)
                        
                        stats['imported'] += 1
                        
                        if stats['imported'] % 100 == 0:
                            logger.info(f"Progress: {stats['imported']} products imported")
                    
                    except Exception as e:
                        logger.error(f"Error importing product: {e}")
                        stats['errors'] += 1
                
                # Commit batch
                if not dry_run:
                    try:
                        db_session.commit()
                    except Exception as e:
                        logger.error(f"Error committing batch: {e}")
                        db_session.rollback()
                        stats['errors'] += len(batch)
        
        finally:
            db_session.close()
        
        return stats
    
    def print_summary(self, stats: Dict, dry_run: bool = False):
        """Print import summary."""
        mode = "DRY RUN - " if dry_run else ""
        print("\n" + "=" * 60)
        print(f"{mode}IMPORT SUMMARY".center(60))
        print("=" * 60)
        print(f"Total products:             {stats['total']:>5}")
        print(f"Successfully imported:      {stats['imported']:>5}")
        print(f"Already existed:            {stats['already_exists']:>5}")
        print(f"Skipped:                    {stats['skipped']:>5}")
        print(f"Errors:                     {stats['errors']:>5}")
        print("=" * 60)
        print(f"Supermarket: {self.supermarket}")
        print("=" * 60 + "\n")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Import products from SQLite to PostgreSQL'
    )
    
    # Database arguments
    parser.add_argument('--sqlite-path', required=True, help='Path to SQLite database')
    parser.add_argument('--supermarket', required=True, help='Supermarket name')
    parser.add_argument('--product-table', default='products', help='Table name in SQLite')
    
    # Column mapping arguments
    parser.add_argument('--name-column', required=True, help='Column name for product name')
    parser.add_argument('--calories-column', help='Column name for calories per 100g')
    parser.add_argument('--proteins-column', help='Column name for proteins per 100g')
    parser.add_argument('--fats-column', help='Column name for fats per 100g')
    parser.add_argument('--carbs-column', help='Column name for carbs per 100g')
    parser.add_argument('--brand-column', help='Column name for brand')
    parser.add_argument('--ean-column', help='Column name for EAN code')
    parser.add_argument('--image-column', help='Column name for image URL')
    
    # Operation arguments
    parser.add_argument('--preview', action='store_true', help='Preview sample products')
    parser.add_argument('--dry-run', action='store_true', help='Dry run mode')
    parser.add_argument('--batch-size', type=int, default=100, help='Batch size')
    parser.add_argument('--list-columns', action='store_true', help='List available columns')
    
    args = parser.parse_args()
    
    try:
        importer = GenericSQLiteImporter(
            sqlite_path=args.sqlite_path,
            supermarket=args.supermarket,
            product_table=args.product_table,
            batch_size=args.batch_size,
        )
        
        # List columns
        if args.list_columns:
            columns = importer.get_sqlite_columns()
            print("\nAvailable columns:")
            for col in columns:
                print(f"  - {col}")
            return
        
        # Preview data
        if args.preview:
            samples = importer.preview_products()
            print("\nSample products:")
            for sample in samples:
                print(json.dumps(dict(sample), indent=2, default=str))
            return
        
        # Import products
        products = importer.get_sqlite_products_custom(
            name_column=args.name_column,
            calories_column=args.calories_column,
            proteins_column=args.proteins_column,
            fats_column=args.fats_column,
            carbs_column=args.carbs_column,
            brand_column=args.brand_column,
            ean_column=args.ean_column,
            image_column=args.image_column,
        )
        
        stats = importer.import_products(products, dry_run=args.dry_run)
        importer.print_summary(stats, dry_run=args.dry_run)
        
        if stats['errors'] > 0:
            sys.exit(1)
    
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
