-- ============================================================================
-- ShopEasy E-commerce Database Schema with RBAC
-- PostgreSQL 15+
-- ============================================================================

-- ============================================================================
-- SCHEMA: Tables
-- ============================================================================

-- Покупатели
CREATE TABLE IF NOT EXISTS customers (
    customer_id SERIAL PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20),
    password_hash VARCHAR(255) NOT NULL,
    registration_date TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE
);

-- Адреса покупателей
CREATE TABLE IF NOT EXISTS addresses (
    address_id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
    country VARCHAR(100),
    city VARCHAR(100) NOT NULL,
    street VARCHAR(255) NOT NULL,
    house VARCHAR(20) NOT NULL,
    apartment VARCHAR(20),
    postal_code VARCHAR(20),
    address_type VARCHAR(20) CHECK (address_type IN ('delivery', 'payment'))
);

-- Сотрудники
CREATE TABLE IF NOT EXISTS employees (
    employee_id SERIAL PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL,
    email VARCHAR(255) UNIQUE,
    phone VARCHAR(20),
    department VARCHAR(100),
    hire_date DATE
);

-- Поставщики
CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    contact_info VARCHAR(255)
);

-- Категории товаров
CREATE TABLE IF NOT EXISTS categories (
    category_id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    parent_category_id INTEGER REFERENCES categories(category_id)
);

-- Товары
CREATE TABLE IF NOT EXISTS products (
    product_id SERIAL PRIMARY KEY,
    sku VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    weight DECIMAL(8,3),
    brand VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    supplier_id INTEGER REFERENCES suppliers(supplier_id),
    category_id INTEGER REFERENCES categories(category_id)
);

-- Складские остатки
CREATE TABLE IF NOT EXISTS inventory (
    inventory_id SERIAL PRIMARY KEY,
    product_id INTEGER UNIQUE NOT NULL REFERENCES products(product_id),
    quantity INTEGER DEFAULT 0 NOT NULL,
    warehouse_location VARCHAR(100)
);

-- Журнал движения товаров
CREATE TABLE IF NOT EXISTS inventory_logs (
    log_id SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    employee_id INTEGER REFERENCES employees(employee_id),
    change_type VARCHAR(50) NOT NULL,
    quantity_change INTEGER NOT NULL,
    event_date TIMESTAMP DEFAULT NOW(),
    reference VARCHAR(255),
    responsible_employee_id INTEGER REFERENCES employees(employee_id)
);

-- Заказы
CREATE TABLE IF NOT EXISTS orders (
    order_id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date TIMESTAMP DEFAULT NOW(),
    order_status VARCHAR(50) DEFAULT 'pending',
    total_amount DECIMAL(10,2),
    notes TEXT
);

-- Позиции заказа
CREATE TABLE IF NOT EXISTS order_items (
    order_item_id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    quantity INTEGER NOT NULL,
    price_per_unit DECIMAL(10,2) NOT NULL
);

-- Платежи
CREATE TABLE IF NOT EXISTS payments (
    payment_id SERIAL PRIMARY KEY,
    order_id INTEGER UNIQUE NOT NULL REFERENCES orders(order_id),
    payment_method VARCHAR(50) NOT NULL,
    payment_status VARCHAR(50) DEFAULT 'pending',
    payment_date TIMESTAMP,
    amount DECIMAL(10,2) NOT NULL
);

-- Отгрузки
CREATE TABLE IF NOT EXISTS shipments (
    shipment_id SERIAL PRIMARY KEY,
    order_id INTEGER UNIQUE NOT NULL REFERENCES orders(order_id),
    employee_id INTEGER REFERENCES employees(employee_id),
    carrier VARCHAR(100),
    tracking_number VARCHAR(100),
    status VARCHAR(50) DEFAULT 'pending',
    shipped_date TIMESTAMP,
    estimated_delivery TIMESTAMP,
    actual_delivery TIMESTAMP
);

-- Отзывы
CREATE TABLE IF NOT EXISTS reviews (
    review_id SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    review_text TEXT,
    review_date TIMESTAMP DEFAULT NOW()
);

-- ============================================================================
-- SCHEMA: Indexes
-- ============================================================================

CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(order_status);
CREATE INDEX IF NOT EXISTS idx_order_items_order ON order_items(order_id);
CREATE INDEX IF NOT EXISTS idx_order_items_product ON order_items(product_id);
CREATE INDEX IF NOT EXISTS idx_products_category ON products(category_id);
CREATE INDEX IF NOT EXISTS idx_products_supplier ON products(supplier_id);
CREATE INDEX IF NOT EXISTS idx_inventory_product ON inventory(product_id);
CREATE INDEX IF NOT EXISTS idx_reviews_product ON reviews(product_id);
CREATE INDEX IF NOT EXISTS idx_inventory_logs_product ON inventory_logs(product_id);
CREATE INDEX IF NOT EXISTS idx_addresses_customer ON addresses(customer_id);
CREATE INDEX IF NOT EXISTS idx_payments_order ON payments(order_id);
CREATE INDEX IF NOT EXISTS idx_shipments_order ON shipments(order_id);

-- ============================================================================
-- RBAC: Roles and Users
-- ============================================================================

-- Create roles (if not exist)
DO $$
BEGIN
    -- Admin role - full access
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'shop_admin') THEN
        CREATE ROLE shop_admin WITH LOGIN PASSWORD 'admin_password';
    END IF;
    
    -- Manager role - read mostly, limited write
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'shop_manager') THEN
        CREATE ROLE shop_manager WITH LOGIN PASSWORD 'manager_password';
    END IF;
    
    -- Customer role - own data only
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'shop_customer') THEN
        CREATE ROLE shop_customer WITH LOGIN PASSWORD 'customer_password';
    END IF;
END
$$;

-- Grant basic connect privileges
GRANT CONNECT ON DATABASE shopdb TO shop_admin, shop_manager, shop_customer;
GRANT USAGE ON SCHEMA public TO shop_admin, shop_manager, shop_customer;

-- ============================================================================
-- RBAC: Table Permissions
-- ============================================================================

-- ADMIN: Full access to everything
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO shop_admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO shop_admin;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO shop_admin;

-- MANAGER: Read access to most tables, limited write
GRANT SELECT ON customers, addresses, employees, suppliers, categories, products, 
              inventory, inventory_logs, orders, order_items, payments, 
              shipments, reviews TO shop_manager;
GRANT SELECT ON ALL SEQUENCES IN SCHEMA public TO shop_manager;

-- Manager can update inventory and shipments (operational tasks)
GRANT UPDATE ON inventory, shipments TO shop_manager;
GRANT INSERT ON inventory_logs TO shop_manager;

-- CUSTOMER: Very limited access - only through functions and views
GRANT SELECT ON products, categories, inventory TO shop_customer;
GRANT SELECT ON ALL SEQUENCES IN SCHEMA public TO shop_customer;

-- ============================================================================
-- RBAC: Row Level Security for Customers
-- ============================================================================

-- Enable RLS on customer-specific tables
ALTER TABLE customers ENABLE ROW LEVEL SECURITY;
ALTER TABLE addresses ENABLE ROW LEVEL SECURITY;
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE order_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE payments ENABLE ROW LEVEL SECURITY;
ALTER TABLE reviews ENABLE ROW LEVEL SECURITY;

-- Create customer context variable setter
CREATE OR REPLACE FUNCTION set_customer_context(p_customer_id INTEGER)
RETURNS VOID AS $$
BEGIN
    PERFORM set_config('app.current_customer_id', p_customer_id::TEXT, FALSE);
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Helper function to get current customer ID
CREATE OR REPLACE FUNCTION get_current_customer_id()
RETURNS INTEGER AS $$
BEGIN
    RETURN NULLIF(current_setting('app.current_customer_id', TRUE), '')::INTEGER;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- RLS Policies for customers table
CREATE POLICY customers_isolation_policy ON customers
    FOR ALL
    TO shop_customer
    USING (customer_id = get_current_customer_id())
    WITH CHECK (customer_id = get_current_customer_id());

-- RLS Policies for addresses table
CREATE POLICY addresses_isolation_policy ON addresses
    FOR ALL
    TO shop_customer
    USING (customer_id = get_current_customer_id())
    WITH CHECK (customer_id = get_current_customer_id());

-- RLS Policies for orders table
CREATE POLICY orders_isolation_policy ON orders
    FOR ALL
    TO shop_customer
    USING (customer_id = get_current_customer_id())
    WITH CHECK (customer_id = get_current_customer_id());

-- RLS Policies for order_items (through orders)
CREATE POLICY order_items_isolation_policy ON order_items
    FOR ALL
    TO shop_customer
    USING (
        order_id IN (
            SELECT order_id FROM orders WHERE customer_id = get_current_customer_id()
        )
    )
    WITH CHECK (
        order_id IN (
            SELECT order_id FROM orders WHERE customer_id = get_current_customer_id()
        )
    );

-- RLS Policies for payments (through orders)
CREATE POLICY payments_isolation_policy ON payments
    FOR ALL
    TO shop_customer
    USING (
        order_id IN (
            SELECT order_id FROM orders WHERE customer_id = get_current_customer_id()
        )
    )
    WITH CHECK (
        order_id IN (
            SELECT order_id FROM orders WHERE customer_id = get_current_customer_id()
        )
    );

-- RLS Policies for reviews
CREATE POLICY reviews_isolation_policy ON reviews
    FOR ALL
    TO shop_customer
    USING (customer_id = get_current_customer_id())
    WITH CHECK (customer_id = get_current_customer_id());

-- ============================================================================
-- FUNCTIONS: Customer Operations
-- ============================================================================

-- Function: Place an order (customer)
CREATE OR REPLACE FUNCTION place_order(
    p_customer_id INTEGER,
    p_items JSONB,  -- [{"product_id": 1, "quantity": 2}, ...]
    p_delivery_address_id INTEGER,
    p_payment_method VARCHAR(50),
    p_notes TEXT DEFAULT NULL
) RETURNS INTEGER AS $$
DECLARE
    v_order_id INTEGER;
    v_total_amount DECIMAL(10,2) := 0;
    v_item JSONB;
    v_product_price DECIMAL(10,2);
    v_available_quantity INTEGER;
BEGIN
    -- Verify customer exists and is active
    IF NOT EXISTS (SELECT 1 FROM customers WHERE customer_id = p_customer_id AND is_active = TRUE) THEN
        RAISE EXCEPTION 'Customer not found or inactive';
    END IF;
    
    -- Create the order
    INSERT INTO orders (customer_id, order_status, notes)
    VALUES (p_customer_id, 'pending', p_notes)
    RETURNING order_id INTO v_order_id;
    
    -- Process each item
    FOR v_item IN SELECT * FROM jsonb_array_elements(p_items)
    LOOP
        -- Get product price and check availability
        SELECT price INTO v_product_price FROM products WHERE product_id = (v_item->>'product_id')::INTEGER;
        SELECT quantity INTO v_available_quantity FROM inventory WHERE product_id = (v_item->>'product_id')::INTEGER;
        
        IF v_product_price IS NULL THEN
            RAISE EXCEPTION 'Product % not found', (v_item->>'product_id');
        END IF;
        
        IF v_available_quantity < (v_item->>'quantity')::INTEGER THEN
            RAISE EXCEPTION 'Insufficient stock for product %', (v_item->>'product_id');
        END IF;
        
        -- Add order item
        INSERT INTO order_items (order_id, product_id, quantity, price_per_unit)
        VALUES (v_order_id, (v_item->>'product_id')::INTEGER, (v_item->>'quantity')::INTEGER, v_product_price);
        
        -- Update total
        v_total_amount := v_total_amount + (v_product_price * (v_item->>'quantity')::INTEGER);
        
        -- Update inventory
        UPDATE inventory 
        SET quantity = quantity - (v_item->>'quantity')::INTEGER
        WHERE product_id = (v_item->>'product_id')::INTEGER;
        
        -- Log inventory change
        INSERT INTO inventory_logs (product_id, change_type, quantity_change, reference)
        VALUES ((v_item->>'product_id')::INTEGER, 'order_reserved', -(v_item->>'quantity')::INTEGER, 
                'Order #' || v_order_id);
    END LOOP;
    
    -- Update order total
    UPDATE orders SET total_amount = v_total_amount WHERE order_id = v_order_id;
    
    -- Create payment record
    INSERT INTO payments (order_id, payment_method, payment_status, amount)
    VALUES (v_order_id, p_payment_method, 'pending', v_total_amount);
    
    -- Create shipment record
    INSERT INTO shipments (order_id, status)
    VALUES (v_order_id, 'pending');
    
    RETURN v_order_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function: Cancel order (customer)
CREATE OR REPLACE FUNCTION cancel_order(
    p_order_id INTEGER,
    p_customer_id INTEGER
) RETURNS VOID AS $$
DECLARE
    v_order_status VARCHAR(50);
    v_item RECORD;
BEGIN
    -- Verify order belongs to customer
    SELECT order_status INTO v_order_status 
    FROM orders 
    WHERE order_id = p_order_id AND customer_id = p_customer_id;
    
    IF v_order_status IS NULL THEN
        RAISE EXCEPTION 'Order not found or access denied';
    END IF;
    
    IF v_order_status NOT IN ('pending', 'confirmed') THEN
        RAISE EXCEPTION 'Cannot cancel order with status: %', v_order_status;
    END IF;
    
    -- Return items to inventory
    FOR v_item IN SELECT * FROM order_items WHERE order_id = p_order_id
    LOOP
        UPDATE inventory 
        SET quantity = quantity + v_item.quantity
        WHERE product_id = v_item.product_id;
        
        INSERT INTO inventory_logs (product_id, change_type, quantity_change, reference)
        VALUES (v_item.product_id, 'order_cancelled', v_item.quantity, 'Order #' || p_order_id);
    END LOOP;
    
    -- Update order status
    UPDATE orders SET order_status = 'cancelled' WHERE order_id = p_order_id;
    
    -- Update payment status
    UPDATE payments SET payment_status = 'cancelled' WHERE order_id = p_order_id;
    
    -- Update shipment status
    UPDATE shipments SET status = 'cancelled' WHERE order_id = p_order_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function: Add review (customer)
CREATE OR REPLACE FUNCTION add_review(
    p_customer_id INTEGER,
    p_product_id INTEGER,
    p_rating INTEGER,
    p_review_text TEXT DEFAULT NULL
) RETURNS INTEGER AS $$
DECLARE
    v_review_id INTEGER;
BEGIN
    -- Verify customer has purchased this product
    IF NOT EXISTS (
        SELECT 1 FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        WHERE oi.product_id = p_product_id 
        AND o.customer_id = p_customer_id
        AND o.order_status = 'completed'
    ) THEN
        RAISE EXCEPTION 'Can only review products you have purchased and received';
    END IF;
    
    INSERT INTO reviews (customer_id, product_id, rating, review_text)
    VALUES (p_customer_id, p_product_id, p_rating, p_review_text)
    RETURNING review_id INTO v_review_id;
    
    RETURN v_review_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ============================================================================
-- FUNCTIONS: Manager Operations
-- ============================================================================

-- Function: Mark order as shipped (manager)
CREATE OR REPLACE FUNCTION ship_order(
    p_order_id INTEGER,
    p_employee_id INTEGER,
    p_carrier VARCHAR(100),
    p_tracking_number VARCHAR(100),
    p_estimated_delivery TIMESTAMP
) RETURNS VOID AS $$
DECLARE
    v_order_status VARCHAR(50);
BEGIN
    -- Check order status
    SELECT order_status INTO v_order_status FROM orders WHERE order_id = p_order_id;
    
    IF v_order_status IS NULL THEN
        RAISE EXCEPTION 'Order not found';
    END IF;
    
    IF v_order_status NOT IN ('confirmed', 'paid') THEN
        RAISE EXCEPTION 'Cannot ship order with status: %', v_order_status;
    END IF;
    
    -- Update shipment
    UPDATE shipments 
    SET employee_id = p_employee_id,
        carrier = p_carrier,
        tracking_number = p_tracking_number,
        estimated_delivery = p_estimated_delivery,
        status = 'shipped',
        shipped_date = NOW()
    WHERE order_id = p_order_id;
    
    -- Update order status
    UPDATE orders SET order_status = 'shipped' WHERE order_id = p_order_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function: Confirm order (manager)
CREATE OR REPLACE FUNCTION confirm_order(
    p_order_id INTEGER,
    p_employee_id INTEGER
) RETURNS VOID AS $$
DECLARE
    v_order_status VARCHAR(50);
BEGIN
    SELECT order_status INTO v_order_status FROM orders WHERE order_id = p_order_id;
    
    IF v_order_status IS NULL THEN
        RAISE EXCEPTION 'Order not found';
    END IF;
    
    IF v_order_status != 'pending' THEN
        RAISE EXCEPTION 'Can only confirm pending orders. Current status: %', v_order_status;
    END IF;
    
    -- Update order status
    UPDATE orders SET order_status = 'confirmed' WHERE order_id = p_order_id;
    
    -- Log the action
    INSERT INTO inventory_logs (product_id, employee_id, change_type, quantity_change, reference)
    SELECT oi.product_id, p_employee_id, 'order_confirmed', 0, 'Order #' || p_order_id
    FROM order_items oi WHERE oi.order_id = p_order_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function: Process payment (manager)
CREATE OR REPLACE FUNCTION process_payment(
    p_order_id INTEGER,
    p_employee_id INTEGER
) RETURNS VOID AS $$
DECLARE
    v_payment_status VARCHAR(50);
    v_order_status VARCHAR(50);
BEGIN
    SELECT payment_status, order_status 
    INTO v_payment_status, v_order_status
    FROM payments p JOIN orders o ON p.order_id = o.order_id
    WHERE p.order_id = p_order_id;
    
    IF v_payment_status IS NULL THEN
        RAISE EXCEPTION 'Payment record not found';
    END IF;
    
    IF v_payment_status != 'pending' THEN
        RAISE EXCEPTION 'Payment already processed. Status: %', v_payment_status;
    END IF;
    
    -- Update payment
    UPDATE payments 
    SET payment_status = 'completed',
        payment_date = NOW()
    WHERE order_id = p_order_id;
    
    -- Update order if it was confirmed
    IF v_order_status = 'confirmed' THEN
        UPDATE orders SET order_status = 'paid' WHERE order_id = p_order_id;
    END IF;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function: Update inventory (manager)
CREATE OR REPLACE FUNCTION update_inventory(
    p_product_id INTEGER,
    p_quantity_change INTEGER,
    p_employee_id INTEGER,
    p_change_type VARCHAR(50),
    p_reference VARCHAR(255) DEFAULT NULL
) RETURNS INTEGER AS $$
DECLARE
    v_new_quantity INTEGER;
BEGIN
    -- Update inventory
    UPDATE inventory 
    SET quantity = quantity + p_quantity_change
    WHERE product_id = p_product_id
    RETURNING quantity INTO v_new_quantity;
    
    IF v_new_quantity IS NULL THEN
        RAISE EXCEPTION 'Product not found in inventory';
    END IF;
    
    -- Log the change
    INSERT INTO inventory_logs (product_id, employee_id, change_type, quantity_change, reference)
    VALUES (p_product_id, p_employee_id, p_change_type, p_quantity_change, p_reference);
    
    RETURN v_new_quantity;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function: Mark order as delivered (manager)
CREATE OR REPLACE FUNCTION deliver_order(
    p_order_id INTEGER,
    p_employee_id INTEGER
) RETURNS VOID AS $$
DECLARE
    v_shipment_status VARCHAR(50);
BEGIN
    SELECT status INTO v_shipment_status FROM shipments WHERE order_id = p_order_id;
    
    IF v_shipment_status IS NULL THEN
        RAISE EXCEPTION 'Shipment not found';
    END IF;
    
    IF v_shipment_status != 'shipped' THEN
        RAISE EXCEPTION 'Can only deliver shipped orders. Status: %', v_shipment_status;
    END IF;
    
    -- Update shipment
    UPDATE shipments 
    SET status = 'delivered',
        actual_delivery = NOW()
    WHERE order_id = p_order_id;
    
    -- Update order
    UPDATE orders SET order_status = 'completed' WHERE order_id = p_order_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ============================================================================
-- FUNCTIONS: Admin Operations
-- ============================================================================

-- Function: Create customer user (admin)
CREATE OR REPLACE FUNCTION create_customer_user(
    p_full_name VARCHAR(255),
    p_email VARCHAR(255),
    p_password_hash VARCHAR(255),
    p_phone VARCHAR(20) DEFAULT NULL
) RETURNS INTEGER AS $$
DECLARE
    v_customer_id INTEGER;
    v_username VARCHAR(100);
BEGIN
    -- Create customer record
    INSERT INTO customers (full_name, email, phone, password_hash)
    VALUES (p_full_name, p_email, p_phone, p_password_hash)
    RETURNING customer_id INTO v_customer_id;
    
    -- Create database user
    v_username := 'customer_' || v_customer_id;
    EXECUTE format('CREATE USER %I WITH LOGIN PASSWORD %L', v_username, 'customer_' || v_customer_id);
    EXECUTE format('GRANT shop_customer TO %I', v_username);
    
    -- Set customer context for this user
    EXECUTE format('ALTER USER %I SET app.current_customer_id = %L', v_username, v_customer_id);
    
    RETURN v_customer_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function: Create manager user (admin)
CREATE OR REPLACE FUNCTION create_manager_user(
    p_full_name VARCHAR(255),
    p_email VARCHAR(255),
    p_phone VARCHAR(20) DEFAULT NULL,
    p_department VARCHAR(100) DEFAULT 'Sales'
) RETURNS INTEGER AS $$
DECLARE
    v_employee_id INTEGER;
    v_username VARCHAR(100);
BEGIN
    -- Create employee record
    INSERT INTO employees (full_name, email, phone, role, department, hire_date)
    VALUES (p_full_name, p_email, p_phone, 'manager', p_department, CURRENT_DATE)
    RETURNING employee_id INTO v_employee_id;
    
    -- Create database user
    v_username := 'manager_' || v_employee_id;
    EXECUTE format('CREATE USER %I WITH LOGIN PASSWORD %L', v_username, 'manager_' || v_employee_id);
    EXECUTE format('GRANT shop_manager TO %I', v_username);
    
    RETURN v_employee_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ============================================================================
-- VIEWS: For easier access
-- ============================================================================

-- Customer orders view
CREATE OR REPLACE VIEW customer_orders_view AS
SELECT 
    o.order_id,
    o.order_date,
    o.order_status,
    o.total_amount,
    o.notes,
    COUNT(oi.order_item_id) as items_count
FROM orders o
LEFT JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY o.order_id, o.order_date, o.order_status, o.total_amount, o.notes;

-- Product availability view
CREATE OR REPLACE VIEW products_available_view AS
SELECT 
    p.product_id,
    p.sku,
    p.name,
    p.description,
    p.price,
    p.brand,
    c.name as category_name,
    i.quantity as stock_quantity,
    i.warehouse_location,
    CASE WHEN i.quantity > 0 THEN true ELSE false END as is_available
FROM products p
LEFT JOIN categories c ON p.category_id = c.category_id
LEFT JOIN inventory i ON p.product_id = i.product_id
WHERE p.is_active = TRUE;

-- Order details view (for managers)
CREATE OR REPLACE VIEW order_details_view AS
SELECT 
    o.order_id,
    o.customer_id,
    c.full_name as customer_name,
    c.email as customer_email,
    o.order_date,
    o.order_status,
    o.total_amount,
    oi.product_id,
    p.name as product_name,
    oi.quantity,
    oi.price_per_unit,
    (oi.quantity * oi.price_per_unit) as line_total,
    s.status as shipment_status,
    s.tracking_number
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
LEFT JOIN shipments s ON o.order_id = s.order_id;

-- ============================================================================
-- TRIGGERS: Automatic operations
-- ============================================================================

-- Auto-create inventory entry when product is created
CREATE OR REPLACE FUNCTION create_inventory_for_product()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO inventory (product_id, quantity, warehouse_location)
    VALUES (NEW.product_id, 0, 'A-01');
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_create_inventory
    AFTER INSERT ON products
    FOR EACH ROW
    EXECUTE FUNCTION create_inventory_for_product();

-- Auto-update order total when items change
CREATE OR REPLACE FUNCTION update_order_total()
RETURNS TRIGGER AS $$
DECLARE
    v_order_id INTEGER;
BEGIN
    IF TG_OP = 'DELETE' THEN
        v_order_id := OLD.order_id;
    ELSE
        v_order_id := NEW.order_id;
    END IF;
    
    UPDATE orders 
    SET total_amount = (
        SELECT COALESCE(SUM(quantity * price_per_unit), 0)
        FROM order_items WHERE order_id = v_order_id
    )
    WHERE order_id = v_order_id;
    
    IF TG_OP = 'DELETE' THEN
        RETURN OLD;
    ELSE
        RETURN NEW;
    END IF;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_update_order_total
    AFTER INSERT OR UPDATE OR DELETE ON order_items
    FOR EACH ROW
    EXECUTE FUNCTION update_order_total();

-- ============================================================================
-- DEFAULT DATA: For development/testing
-- ============================================================================

-- Default admin user (change password in production!)
-- This is handled by the init script in Docker

-- ----------------------------------------------------------------------------
-- Покупатели
-- ----------------------------------------------------------------------------
INSERT INTO customers (full_name, email, phone, password_hash, is_active) VALUES
('Тестовый Покупатель', 'customer@test.ru', '+79991234567', 'password123', TRUE),
('Иванов Иван', 'ivanov@example.com', '+79991112233', 'pass123', TRUE),
('Петрова Мария', 'petrova@example.com', '+79994445566', 'pass123', TRUE),
('Сидоров Алексей', 'sidorov@example.com', '+79997778899', 'pass123', TRUE),
('Смирнова Елена', 'smirnova@example.com', '+79990001122', 'pass123', FALSE)
ON CONFLICT (email) DO NOTHING;

-- ----------------------------------------------------------------------------
-- Адреса
-- ----------------------------------------------------------------------------
INSERT INTO addresses (customer_id, country, city, street, house, apartment, postal_code, address_type) VALUES
(1, 'Россия', 'Москва', 'ул. Ленина', '10', '25', '101000', 'delivery'),
(1, 'Россия', 'Москва', 'ул. Пушкина', '5', '10', '101000', 'payment'),
(2, 'Россия', 'Санкт-Петербург', 'Невский проспект', '100', '42', '190000', 'delivery'),
(3, 'Россия', 'Казань', 'ул. Баумана', '15', '8', '420000', 'delivery'),
(4, 'Россия', 'Екатеринбург', 'пр. Ленина', '50', '120', '620000', 'delivery')
ON CONFLICT DO NOTHING;

-- ----------------------------------------------------------------------------
-- Сотрудники
-- ----------------------------------------------------------------------------
INSERT INTO employees (full_name, email, phone, role, department, hire_date) VALUES
('Администратор Системный', 'admin@shopeasy.com', '+79990000001', 'admin', 'IT', '2024-01-01'),
('Менеджер Петров', 'manager1@shopeasy.com', '+79990000002', 'manager', 'Sales', '2024-01-15'),
('Менеджер Сидорова', 'manager2@shopeasy.com', '+79990000003', 'manager', 'Sales', '2024-02-01'),
('Кладовщик Иванов', 'warehouse1@shopeasy.com', '+79990000004', 'warehouse', 'Warehouse', '2024-01-20'),
('Менеджер по закупкам', 'purchasing@shopeasy.com', '+79990000005', 'purchasing', 'Purchasing', '2024-03-01')
ON CONFLICT (email) DO NOTHING;

-- ----------------------------------------------------------------------------
-- Поставщики
-- ----------------------------------------------------------------------------
INSERT INTO suppliers (name, contact_info) VALUES
('ООО "ТехноПоставка"', 'supply@techno.ru, +74951234567'),
('ИП Смирнов А.В.', 'smirnov@mail.ru, +79991234567'),
('Zhejiang Electronics Co.', 'sales@zjelectronics.cn, +86-571-12345678'),
('ООО "Книжный Мир"', 'books@knigimir.ru, +74959876543'),
('Текстиль-Опт', 'textile@opt.ru, +78125551234')
ON CONFLICT DO NOTHING;

-- ----------------------------------------------------------------------------
-- Категории
-- ----------------------------------------------------------------------------
INSERT INTO categories (name, description, parent_category_id) VALUES
('Электроника', 'Электронные устройства и аксессуары', NULL),
('Смартфоны', 'Мобильные телефоны и смартфоны', 1),
('Планшеты', 'Планшетные компьютеры', 1),
('Ноутбуки', 'Ноутбуки и ультрабуки', 1),
('Одежда', 'Одежда и аксессуары', NULL),
('Мужская одежда', 'Одежда для мужчин', 5),
('Женская одежда', 'Одежда для женщин', 5),
('Книги', 'Книги различных жанров', NULL),
('Техническая литература', 'Книги по программированию и технике', 8),
('Художественная литература', 'Художественные книги', 8),
('Дом и сад', 'Товары для дома и дачи', NULL),
('Мебель', 'Домашняя мебель', 11)
ON CONFLICT DO NOTHING;

-- ----------------------------------------------------------------------------
-- Товары
-- ----------------------------------------------------------------------------
INSERT INTO products (sku, name, description, price, weight, brand, is_active, supplier_id, category_id) VALUES
-- Смартфоны
('SKU001', 'Смартфон XYZ Pro', 'Современный смартфон с AMOLED экраном', 29999.00, 0.180, 'TechBrand', TRUE, 1, 2),
('SKU002', 'Смартфон ABC Lite', 'Бюджетный смартфон для повседневных задач', 14999.00, 0.165, 'ABC Mobile', TRUE, 1, 2),
('SKU003', 'Смартфон Ultra Max', 'Флагманский смартфон с камерой 108Мп', 79999.00, 0.210, 'UltraPhone', TRUE, 3, 2),
-- Планшеты
('SKU004', 'Планшет Tab 10', '10-дюймовый планшет для работы и развлечений', 24999.00, 0.450, 'TechBrand', TRUE, 1, 3),
('SKU005', 'Планшет Mini 8', 'Компактный 8-дюймовый планшет', 17999.00, 0.320, 'TechBrand', TRUE, 1, 3),
-- Ноутбуки
('SKU006', 'Ноутбук WorkPro 15', '15-дюймовый ноутбук для работы', 54999.00, 1.800, 'WorkPro', TRUE, 3, 4),
('SKU007', 'Ноутбuk GameX 17', 'Игровой ноутбук с RTX 4060', 129999.00, 2.500, 'GameX', TRUE, 3, 4),
-- Одежда
('SKU008', 'Футболка Basic White', 'Базовая белая футболка, 100% хлопок', 999.00, 0.200, 'ClothCo', TRUE, 5, 6),
('SKU009', 'Футболка Basic Black', 'Базовая чёрная футболка, 100% хлопок', 999.00, 0.200, 'ClothCo', TRUE, 5, 6),
('SKU010', 'Джинсы Classic Blue', 'Классические синие джинсы', 3499.00, 0.600, 'DenimCo', TRUE, 5, 6),
('SKU011', 'Платье Летнее', 'Лёгкое летнее платье', 2999.00, 0.350, 'FashionStyle', TRUE, 5, 7),
('SKU012', 'Куртка Осенняя', 'Демисезонная куртка', 5999.00, 0.800, 'WarmWear', TRUE, 5, 7),
-- Книги
('SKU013', 'Книга по PostgreSQL', 'Изучение баз данных PostgreSQL', 1499.00, 0.500, 'TechBooks', TRUE, 4, 9),
('SKU014', 'Python для начинающих', 'Введение в программирование на Python', 899.00, 0.450, 'TechBooks', TRUE, 4, 9),
('SKU015', 'Алгоритмы и структуры данных', 'Классика по алгоритмам', 1299.00, 0.600, 'TechBooks', TRUE, 4, 9),
('SKU016', 'Мастер и Маргарита', 'Роман Михаила Булгакова', 599.00, 0.400, 'ClassicBooks', TRUE, 4, 10),
-- Дом и сад
('SKU017', 'Стул офисный', 'Эргономичный офисный стул', 4999.00, 8.500, 'HomeComfort', TRUE, 5, 12),
('SKU018', 'Стол письменный', 'Письменный стол с ящиками', 12999.00, 25.000, 'HomeComfort', TRUE, 5, 12),
('SKU019', 'Лампа настольная', 'Светодиодная настольная лампа', 1499.00, 0.800, 'LightHome', TRUE, 5, 11),
-- Неактивные товары
('SKU020', 'Смартфон Old Model', 'Устаревшая модель, снята с продажи', 9999.00, 0.170, 'OldTech', FALSE, 1, 2)
ON CONFLICT (sku) DO NOTHING;

-- ----------------------------------------------------------------------------
-- Складские остатки
-- ----------------------------------------------------------------------------
-- Trigger создаёт записи при вставке товаров, обновляем количества
UPDATE inventory SET quantity = 50, warehouse_location = 'A-01' WHERE product_id = 1;
UPDATE inventory SET quantity = 100, warehouse_location = 'A-02' WHERE product_id = 2;
UPDATE inventory SET quantity = 25, warehouse_location = 'A-03' WHERE product_id = 3;
UPDATE inventory SET quantity = 40, warehouse_location = 'B-01' WHERE product_id = 4;
UPDATE inventory SET quantity = 60, warehouse_location = 'B-02' WHERE product_id = 5;
UPDATE inventory SET quantity = 15, warehouse_location = 'C-01' WHERE product_id = 6;
UPDATE inventory SET quantity = 8, warehouse_location = 'C-02' WHERE product_id = 7;
UPDATE inventory SET quantity = 200, warehouse_location = 'D-01' WHERE product_id = 8;
UPDATE inventory SET quantity = 200, warehouse_location = 'D-01' WHERE product_id = 9;
UPDATE inventory SET quantity = 80, warehouse_location = 'D-02' WHERE product_id = 10;
UPDATE inventory SET quantity = 45, warehouse_location = 'D-03' WHERE product_id = 11;
UPDATE inventory SET quantity = 35, warehouse_location = 'D-04' WHERE product_id = 12;
UPDATE inventory SET quantity = 30, warehouse_location = 'E-01' WHERE product_id = 13;
UPDATE inventory SET quantity = 50, warehouse_location = 'E-02' WHERE product_id = 14;
UPDATE inventory SET quantity = 40, warehouse_location = 'E-03' WHERE product_id = 15;
UPDATE inventory SET quantity = 25, warehouse_location = 'E-04' WHERE product_id = 16;
UPDATE inventory SET quantity = 20, warehouse_location = 'F-01' WHERE product_id = 17;
UPDATE inventory SET quantity = 12, warehouse_location = 'F-02' WHERE product_id = 18;
UPDATE inventory SET quantity = 55, warehouse_location = 'F-03' WHERE product_id = 19;
UPDATE inventory SET quantity = 0, warehouse_location = 'A-04' WHERE product_id = 20;

-- ----------------------------------------------------------------------------
-- Заказы (тестовые)
-- ----------------------------------------------------------------------------
INSERT INTO orders (customer_id, order_date, order_status, total_amount, notes) VALUES
(1, '2024-10-01 10:30:00', 'completed', 30998.00, 'Доставить до 18:00'),
(1, '2024-10-15 14:20:00', 'completed', 1998.00, NULL),
(2, '2024-10-20 09:00:00', 'shipped', 54999.00, 'Звонить за час до доставки'),
(3, '2024-10-25 16:45:00', 'paid', 4498.00, NULL),
(4, '2024-10-28 11:30:00', 'confirmed', 129999.00, 'Подарочная упаковка'),
(2, '2024-11-01 13:00:00', 'pending', 2999.00, NULL),
(3, '2024-11-02 10:00:00', 'cancelled', 1499.00, 'Клиент отменил')
ON CONFLICT DO NOTHING;

-- ----------------------------------------------------------------------------
-- Позиции заказов
-- ----------------------------------------------------------------------------
INSERT INTO order_items (order_id, product_id, quantity, price_per_unit) VALUES
-- Заказ 1 (completed)
(1, 1, 1, 29999.00),
(1, 8, 1, 999.00),
-- Заказ 2 (completed)
(2, 9, 2, 999.00),
-- Заказ 3 (shipped)
(3, 6, 1, 54999.00),
-- Заказ 4 (paid)
(4, 10, 1, 3499.00),
(4, 8, 1, 999.00),
-- Заказ 5 (confirmed)
(5, 7, 1, 129999.00),
-- Заказ 6 (pending)
(6, 11, 1, 2999.00),
-- Заказ 7 (cancelled)
(7, 13, 1, 1499.00)
ON CONFLICT DO NOTHING;

-- ----------------------------------------------------------------------------
-- Платежи
-- ----------------------------------------------------------------------------
INSERT INTO payments (order_id, payment_method, payment_status, payment_date, amount) VALUES
(1, 'card', 'completed', '2024-10-01 10:35:00', 30998.00),
(2, 'card', 'completed', '2024-10-15 14:25:00', 1998.00),
(3, 'card', 'completed', '2024-10-20 09:10:00', 54999.00),
(4, 'cash', 'completed', '2024-10-25 17:00:00', 4498.00),
(5, 'card', 'pending', NULL, 129999.00),
(6, 'card', 'pending', NULL, 2999.00),
(7, 'card', 'cancelled', NULL, 1499.00)
ON CONFLICT DO NOTHING;

-- ----------------------------------------------------------------------------
-- Отгрузки
-- ----------------------------------------------------------------------------
INSERT INTO shipments (order_id, employee_id, carrier, tracking_number, status, shipped_date, estimated_delivery, actual_delivery) VALUES
(1, 4, 'CDEK', 'CDEK123456789', 'delivered', '2024-10-02 10:00:00', '2024-10-04 18:00:00', '2024-10-04 16:30:00'),
(2, 4, 'Почта России', 'PO987654321', 'delivered', '2024-10-16 09:00:00', '2024-10-18 18:00:00', '2024-10-17 14:00:00'),
(3, 4, 'CDEK', 'CDEK555666777', 'shipped', '2024-10-21 11:00:00', '2024-10-25 18:00:00', NULL),
(4, 5, 'Boxberry', 'BX111222333', 'pending', NULL, NULL, NULL),
(5, 4, 'DHL', 'DHL999888777', 'pending', NULL, NULL, NULL),
(6, NULL, NULL, NULL, 'pending', NULL, NULL, NULL),
(7, NULL, NULL, NULL, 'cancelled', NULL, NULL, NULL)
ON CONFLICT DO NOTHING;

-- ----------------------------------------------------------------------------
-- Отзывы
-- ----------------------------------------------------------------------------
INSERT INTO reviews (product_id, customer_id, rating, review_text, review_date) VALUES
(1, 1, 5, 'Отличный смартфон! Быстрый, красивый экран.', '2024-10-05 12:00:00'),
(8, 1, 4, 'Хорошая футболка, но немного велика.', '2024-10-05 12:05:00'),
(9, 1, 5, 'Качественная базовая футболка, беру уже третью.', '2024-10-20 09:30:00'),
(6, 2, 5, 'Прекрасный ноутбук для работы, очень доволен!', '2024-10-28 18:00:00'),
(10, 3, 3, 'Джинсы нормальные, но размер маломерит.', '2024-10-30 14:00:00')
ON CONFLICT DO NOTHING;

-- ----------------------------------------------------------------------------
-- Журнал движения товаров
-- ----------------------------------------------------------------------------
INSERT INTO inventory_logs (product_id, employee_id, change_type, quantity_change, event_date, reference) VALUES
(1, 5, 'receipt', 100, '2024-09-01 10:00:00', 'Накладная №001'),
(2, 5, 'receipt', 200, '2024-09-01 10:00:00', 'Накладная №001'),
(3, 5, 'receipt', 50, '2024-09-01 10:00:00', 'Накладная №001'),
(8, 5, 'receipt', 300, '2024-09-05 11:00:00', 'Накладная №002'),
(9, 5, 'receipt', 300, '2024-09-05 11:00:00', 'Накладная №002'),
(1, 1, 'order_reserved', -1, '2024-10-01 10:30:00', 'Order #1'),
(8, 1, 'order_reserved', -1, '2024-10-01 10:30:00', 'Order #1'),
(9, 1, 'order_reserved', -2, '2024-10-15 14:20:00', 'Order #2'),
(6, 1, 'order_reserved', -1, '2024-10-20 09:00:00', 'Order #3'),
(10, 1, 'order_reserved', -1, '2024-10-25 16:45:00', 'Order #4'),
(8, 1, 'order_reserved', -1, '2024-10-25 16:45:00', 'Order #4'),
(7, 1, 'order_reserved', -1, '2024-10-28 11:30:00', 'Order #5'),
(11, 1, 'order_reserved', -1, '2024-11-01 13:00:00', 'Order #6'),
(13, 1, 'order_cancelled', 1, '2024-11-02 10:05:00', 'Order #7')
ON CONFLICT DO NOTHING;
