"""Unified schema - Complete initial migration

Revision ID: 001_unified_schema
Revises: 
Create Date: 2026-06-27 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector


# revision identifiers, used by Alembic.
revision = '001_unified_schema'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Enable pgvector extension
    op.execute('CREATE EXTENSION IF NOT EXISTS vector')
    
    # Create ingredients table
    op.create_table(
        'ingredients',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('calories_per_100g', sa.Float(), nullable=False),
        sa.Column('proteins_per_100g', sa.Float(), nullable=False),
        sa.Column('fats_per_100g', sa.Float(), nullable=False),
        sa.Column('carbs_per_100g', sa.Float(), nullable=False),
        sa.Column('fiber_per_100g', sa.Float(), nullable=True),
        sa.Column('category', sa.String(length=100), nullable=True),
        sa.Column('unit', sa.String(length=20), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('name_embedding', Vector(768), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )
    op.create_index('ix_ingredients_id', 'ingredients', ['id'], unique=False)
    op.create_index('ix_ingredients_name', 'ingredients', ['name'], unique=False)
    op.create_index('ix_ingredients_category', 'ingredients', ['category'], unique=False)
    op.create_index('ix_ingredients_created_at', 'ingredients', ['created_at'], unique=False)
    
    # Create commercial_products table
    op.create_table(
        'commercial_products',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('ean_code', sa.String(length=20), nullable=True),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('brand', sa.String(length=255), nullable=True),
        sa.Column('supermarket', sa.String(length=100), nullable=False),
        sa.Column('category', sa.String(length=100), nullable=True),
        sa.Column('price_eur', sa.Float(), nullable=True),
        sa.Column('image_url', sa.String(length=500), nullable=True),
        sa.Column('calories_per_100g', sa.Float(), nullable=True),
        sa.Column('proteins_per_100g', sa.Float(), nullable=True),
        sa.Column('fats_per_100g', sa.Float(), nullable=True),
        sa.Column('carbs_per_100g', sa.Float(), nullable=True),
        sa.Column('last_updated', sa.DateTime(), nullable=True),
        sa.Column('source_url', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('name_embedding', Vector(768), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('ean_code')
    )
    op.create_index('ix_commercial_products_id', 'commercial_products', ['id'], unique=False)
    op.create_index('ix_commercial_products_ean_code', 'commercial_products', ['ean_code'], unique=False)
    op.create_index('ix_commercial_products_name', 'commercial_products', ['name'], unique=False)
    op.create_index('ix_commercial_products_supermarket', 'commercial_products', ['supermarket'], unique=False)
    op.create_index('ix_commercial_products_category', 'commercial_products', ['category'], unique=False)
    op.create_index('ix_commercial_products_created_at', 'commercial_products', ['created_at'], unique=False)
    
    # Create dishes table with final schema
    op.create_table(
        'dishes',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('servings_base', sa.Integer(), nullable=True, server_default='1'),
        sa.Column('difficulty', sa.String(length=50), nullable=True),
        sa.Column('prep_time_minutes', sa.Integer(), nullable=True),
        sa.Column('cook_time_minutes', sa.Integer(), nullable=True),
        sa.Column('dish_type', sa.String(length=100), nullable=True),
        sa.Column('season', sa.String(length=50), nullable=True),
        sa.Column('image_url', sa.String(length=500), nullable=True),
        sa.Column('calories_total', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('proteins_total', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('fats_total', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('carbs_total', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('instructions', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_dishes_id', 'dishes', ['id'], unique=False)
    op.create_index('ix_dishes_name', 'dishes', ['name'], unique=False)
    op.create_index('ix_dishes_dish_type', 'dishes', ['dish_type'], unique=False)
    op.create_index('ix_dishes_created_at', 'dishes', ['created_at'], unique=False)
    
    # Create dish_ingredients table with final schema
    op.create_table(
        'dish_ingredients',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('dish_id', sa.Integer(), nullable=False),
        sa.Column('ingredient_id', sa.Integer(), nullable=True),
        sa.Column('commercial_product_id', sa.Integer(), nullable=True),
        sa.Column('quantity', sa.Float(), nullable=True),
        sa.Column('unit', sa.String(length=20), nullable=True),
        sa.Column('cooking_method', sa.String(length=100), nullable=True),
        sa.Column('name_ini', sa.String(length=255), nullable=False),
        sa.ForeignKeyConstraint(['dish_id'], ['dishes.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['ingredient_id'], ['ingredients.id']),
        sa.ForeignKeyConstraint(['commercial_product_id'], ['commercial_products.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_dish_ingredients_dish_id', 'dish_ingredients', ['dish_id'], unique=False)
    
    # Create dish_steps table
    op.create_table(
        'dish_steps',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('dish_id', sa.Integer(), nullable=False),
        sa.Column('step_order', sa.Integer(), nullable=False),
        sa.Column('instruction', sa.Text(), nullable=False),
        sa.Column('time_minutes', sa.Integer(), nullable=True),
        sa.Column('cooking_type', sa.String(length=50), nullable=True),
        sa.Column('is_critical', sa.Boolean(), nullable=True, server_default='false'),
        sa.ForeignKeyConstraint(['dish_id'], ['dishes.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_dish_steps_dish_id', 'dish_steps', ['dish_id'], unique=False)
    
    # Create ingredients_initials table
    op.create_table(
        'ingredients_initials',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('calories_per_100g', sa.Float(), nullable=False),
        sa.Column('proteins_per_100g', sa.Float(), nullable=False),
        sa.Column('fats_per_100g', sa.Float(), nullable=False),
        sa.Column('carbs_per_100g', sa.Float(), nullable=False),
        sa.Column('fiber_per_100g', sa.Float(), nullable=True),
        sa.Column('category', sa.String(length=100), nullable=True),
        sa.Column('unit', sa.String(length=20), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('name_embedding', Vector(768), nullable=True),
        sa.Column('origin', sa.String(length=255), nullable=True),
        sa.Column('code_origin', sa.String(length=100), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_ingredients_initials_id', 'ingredients_initials', ['id'], unique=False)
    op.create_index('ix_ingredients_initials_name', 'ingredients_initials', ['name'], unique=False)
    op.create_index('ix_ingredients_initials_category', 'ingredients_initials', ['category'], unique=False)
    op.create_index('ix_ingredients_initials_created_at', 'ingredients_initials', ['created_at'], unique=False)
    op.create_index('ix_ingredients_initials_code_origin', 'ingredients_initials', ['code_origin'], unique=False)


def downgrade() -> None:
    # Drop indices
    op.drop_index('ix_ingredients_initials_code_origin', table_name='ingredients_initials')
    op.drop_index('ix_ingredients_initials_created_at', table_name='ingredients_initials')
    op.drop_index('ix_ingredients_initials_category', table_name='ingredients_initials')
    op.drop_index('ix_ingredients_initials_name', table_name='ingredients_initials')
    op.drop_index('ix_ingredients_initials_id', table_name='ingredients_initials')
    op.drop_index('ix_dish_steps_dish_id', table_name='dish_steps')
    op.drop_index('ix_dish_ingredients_dish_id', table_name='dish_ingredients')
    op.drop_index('ix_dishes_created_at', table_name='dishes')
    op.drop_index('ix_dishes_dish_type', table_name='dishes')
    op.drop_index('ix_dishes_name', table_name='dishes')
    op.drop_index('ix_dishes_id', table_name='dishes')
    op.drop_index('ix_commercial_products_created_at', table_name='commercial_products')
    op.drop_index('ix_commercial_products_category', table_name='commercial_products')
    op.drop_index('ix_commercial_products_supermarket', table_name='commercial_products')
    op.drop_index('ix_commercial_products_name', table_name='commercial_products')
    op.drop_index('ix_commercial_products_ean_code', table_name='commercial_products')
    op.drop_index('ix_commercial_products_id', table_name='commercial_products')
    op.drop_index('ix_ingredients_created_at', table_name='ingredients')
    op.drop_index('ix_ingredients_category', table_name='ingredients')
    op.drop_index('ix_ingredients_name', table_name='ingredients')
    op.drop_index('ix_ingredients_id', table_name='ingredients')
    
    # Drop tables
    op.drop_table('ingredients_initials')
    op.drop_table('dish_steps')
    op.drop_table('dish_ingredients')
    op.drop_table('dishes')
    op.drop_table('commercial_products')
    op.drop_table('ingredients')
