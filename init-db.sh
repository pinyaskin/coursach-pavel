#!/bin/bash
set -e

# This script runs after PostgreSQL is initialized but before the schema is loaded

echo "🚀 ShopEasy Database Initialization..."

# Create roles with passwords (these are also created in schema.sql, but we ensure them here)
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    -- Ensure roles exist with proper passwords
    DO \$\$
    BEGIN
        -- Admin role
        IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'shop_admin') THEN
            CREATE ROLE shop_admin WITH LOGIN PASSWORD 'admin_password';
            COMMENT ON ROLE shop_admin IS 'Full administrative access to all database objects';
        END IF;
        
        -- Manager role
        IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'shop_manager') THEN
            CREATE ROLE shop_manager WITH LOGIN PASSWORD 'manager_password';
            COMMENT ON ROLE shop_manager IS 'Manager access - read most data, operational updates';
        END IF;
        
        -- Customer role
        IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'shop_customer') THEN
            CREATE ROLE shop_customer WITH LOGIN PASSWORD 'customer_password';
            COMMENT ON ROLE shop_customer IS 'Customer access - own data only via RLS';
        END IF;
        
        -- Grant connect privilege
        GRANT CONNECT ON DATABASE shopdb TO shop_admin, shop_manager, shop_customer;
    END
    \$\$;

    -- Create default admin user in the application
    INSERT INTO customers (full_name, email, password_hash, is_active)
    VALUES ('System Admin', 'admin@shopeasy.local', 'admin123', TRUE)
    ON CONFLICT (email) DO NOTHING;
    
    -- Create test manager
    INSERT INTO employees (full_name, email, role, department, hire_date)
    VALUES ('Test Manager', 'manager@shopeasy.local', 'manager', 'Sales', CURRENT_DATE)
    ON CONFLICT (email) DO NOTHING;

    -- Grant all privileges to admin role on all objects
    GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO shop_admin;
    GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO shop_admin;
    GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO shop_admin;
    
    -- Grant privileges to manager role
    GRANT SELECT ON customers, addresses, employees, suppliers, categories, products, 
                  inventory, inventory_logs, orders, order_items, payments, 
                  shipments, reviews TO shop_manager;
    GRANT SELECT ON ALL SEQUENCES IN SCHEMA public TO shop_manager;
    GRANT UPDATE ON inventory, shipments TO shop_manager;
    GRANT INSERT ON inventory_logs TO shop_manager;
    
    -- Grant privileges to customer role
    GRANT SELECT ON products, categories, inventory TO shop_customer;
    GRANT SELECT ON ALL SEQUENCES IN SCHEMA public TO shop_customer;

EOSQL

echo "✅ Database initialization complete!"
echo ""
echo "📋 Connection Information:"
echo "   - Host: localhost:15432"
echo "   - Database: shopdb"
echo ""
echo "📋 Default Accounts:"
echo "   - Admin (DB): shop_admin / admin_password"
echo "   - Manager (DB): shop_manager / manager_password"
echo "   - Customer (DB): shop_customer / customer_password"
echo ""
echo "📋 pgAdmin Access:"
echo "   - URL: http://localhost:15050"
echo "   - Email: admin@shopeasy.com"
echo "   - Password: admin_password"
echo ""
