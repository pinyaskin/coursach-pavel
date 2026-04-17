"""Initial schema with RBAC, functions, and views

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pathlib import Path

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Read and execute the schema.sql file
    schema_path = Path(__file__).parent.parent.parent / 'schema.sql'
    
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema_sql = f.read()
    
    # Execute the schema
    op.execute(schema_sql)


def downgrade() -> None:
    # Drop all objects in reverse order
    
    # Drop triggers
    op.execute('DROP TRIGGER IF EXISTS trg_update_order_total ON order_items')
    op.execute('DROP TRIGGER IF EXISTS trg_create_inventory ON products')
    
    # Drop functions
    op.execute('DROP FUNCTION IF EXISTS create_customer_user CASCADE')
    op.execute('DROP FUNCTION IF EXISTS create_manager_user CASCADE')
    op.execute('DROP FUNCTION IF EXISTS deliver_order CASCADE')
    op.execute('DROP FUNCTION IF EXISTS update_inventory CASCADE')
    op.execute('DROP FUNCTION IF EXISTS process_payment CASCADE')
    op.execute('DROP FUNCTION IF EXISTS confirm_order CASCADE')
    op.execute('DROP FUNCTION IF EXISTS ship_order CASCADE')
    op.execute('DROP FUNCTION IF EXISTS add_review CASCADE')
    op.execute('DROP FUNCTION IF EXISTS cancel_order CASCADE')
    op.execute('DROP FUNCTION IF EXISTS place_order CASCADE')
    op.execute('DROP FUNCTION IF EXISTS get_current_customer_id CASCADE')
    op.execute('DROP FUNCTION IF EXISTS set_customer_context CASCADE')
    op.execute('DROP FUNCTION IF EXISTS update_order_total CASCADE')
    op.execute('DROP FUNCTION IF EXISTS create_inventory_for_product CASCADE')
    
    # Drop views
    op.execute('DROP VIEW IF EXISTS order_details_view CASCADE')
    op.execute('DROP VIEW IF EXISTS products_available_view CASCADE')
    op.execute('DROP VIEW IF EXISTS customer_orders_view CASCADE')
    
    # Drop tables
    op.execute('DROP TABLE IF EXISTS reviews CASCADE')
    op.execute('DROP TABLE IF EXISTS shipments CASCADE')
    op.execute('DROP TABLE IF EXISTS payments CASCADE')
    op.execute('DROP TABLE IF EXISTS order_items CASCADE')
    op.execute('DROP TABLE IF EXISTS orders CASCADE')
    op.execute('DROP TABLE IF EXISTS inventory_logs CASCADE')
    op.execute('DROP TABLE IF EXISTS inventory CASCADE')
    op.execute('DROP TABLE IF EXISTS products CASCADE')
    op.execute('DROP TABLE IF EXISTS categories CASCADE')
    op.execute('DROP TABLE IF EXISTS suppliers CASCADE')
    op.execute('DROP TABLE IF EXISTS employees CASCADE')
    op.execute('DROP TABLE IF EXISTS addresses CASCADE')
    op.execute('DROP TABLE IF EXISTS customers CASCADE')
    
    # Drop roles
    op.execute('DROP ROLE IF EXISTS shop_customer')
    op.execute('DROP ROLE IF EXISTS shop_manager')
    op.execute('DROP ROLE IF EXISTS shop_admin')
