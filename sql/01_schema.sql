-- Stage 04: central database. Run through `python run_pipeline.py`.
CREATE TABLE IF NOT EXISTS Customers (
    customer_id       VARCHAR(20) PRIMARY KEY,
    customer_name     VARCHAR(120) NOT NULL,
    email             VARCHAR(160),
    mobile_number     CHAR(10),
    city              VARCHAR(60),
    registration_date DATE,
    INDEX idx_customers_mobile (mobile_number),
    INDEX idx_customers_city (city)
);

-- Every source customer_id points at exactly one central customer.
CREATE TABLE IF NOT EXISTS Customer_Alias (
    source_customer_id VARCHAR(20) PRIMARY KEY,
    customer_id        VARCHAR(20) NOT NULL,
    match_rule         VARCHAR(40) NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES Customers (customer_id)
);

CREATE TABLE IF NOT EXISTS Products (
    product_id     VARCHAR(20) PRIMARY KEY,
    product_name   VARCHAR(120) NOT NULL,
    category       VARCHAR(60) NOT NULL,
    brand          VARCHAR(60),
    unit_price     DECIMAL(12,2),
    stock_quantity INT,
    INDEX idx_products_category (category)
);

CREATE TABLE IF NOT EXISTS Product_Mapping (
    item_code  VARCHAR(20) PRIMARY KEY,
    product_id VARCHAR(20) NOT NULL,
    FOREIGN KEY (product_id) REFERENCES Products (product_id)
);

CREATE TABLE IF NOT EXISTS Orders (
    order_id            VARCHAR(30) PRIMARY KEY,
    source_system       ENUM('WEBSITE','MOBILE_APP') NOT NULL,
    source_order_id     VARCHAR(20) NOT NULL,
    customer_id         VARCHAR(20),
    source_customer_ref VARCHAR(30),
    order_date          DATE,
    order_status        VARCHAR(20) NOT NULL,
    UNIQUE KEY uq_orders_source (source_system, source_order_id),
    INDEX idx_orders_ref (source_order_id),
    INDEX idx_orders_date (order_date),
    INDEX idx_orders_status (order_status),
    FOREIGN KEY (customer_id) REFERENCES Customers (customer_id)
);

CREATE TABLE IF NOT EXISTS Order_Items (
    order_id     VARCHAR(30) NOT NULL,
    product_id   VARCHAR(20) NOT NULL,
    source_code  VARCHAR(20) NOT NULL,
    quantity     INT,
    unit_price   DECIMAL(12,2),
    line_amount  DECIMAL(14,2) AS (quantity * unit_price) STORED,
    PRIMARY KEY (order_id, source_code),
    INDEX idx_items_product (product_id),
    FOREIGN KEY (order_id) REFERENCES Orders (order_id),
    FOREIGN KEY (product_id) REFERENCES Products (product_id)
);

-- order_id stays NULL when no order matches order_reference.
CREATE TABLE IF NOT EXISTS Payments (
    payment_id      VARCHAR(20) PRIMARY KEY,
    order_id        VARCHAR(30),
    order_reference VARCHAR(20) NOT NULL,
    payment_date    DATE,
    payment_method  VARCHAR(30),
    payment_amount  DECIMAL(12,2),
    payment_status  VARCHAR(20) NOT NULL,
    INDEX idx_payments_ref (order_reference),
    INDEX idx_payments_status (payment_status),
    FOREIGN KEY (order_id) REFERENCES Orders (order_id)
);

CREATE TABLE IF NOT EXISTS Deliveries (
    delivery_id     VARCHAR(20) PRIMARY KEY,
    order_id        VARCHAR(30),
    order_reference VARCHAR(20) NOT NULL,
    courier_partner VARCHAR(60),
    dispatch_date   DATE,
    delivery_date   DATE,
    delivery_status VARCHAR(20) NOT NULL,
    INDEX idx_deliveries_ref (order_reference),
    INDEX idx_deliveries_status (delivery_status),
    FOREIGN KEY (order_id) REFERENCES Orders (order_id)
);

-- Incremental loading: a source row is processed once; a changed row has a new hash.
CREATE TABLE IF NOT EXISTS Etl_Row_Hash (
    source     VARCHAR(30) NOT NULL,
    record_key VARCHAR(80) NOT NULL,
    row_hash   CHAR(64) NOT NULL,
    loaded_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (source, record_key)
);

CREATE TABLE IF NOT EXISTS Etl_Load_Log (
    load_id   INT AUTO_INCREMENT PRIMARY KEY,
    folder    VARCHAR(255) NOT NULL,
    source    VARCHAR(30) NOT NULL,
    rows_read INT NOT NULL,
    rows_new_or_changed INT NOT NULL,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS Data_Quality_Issues (
    issue_key  CHAR(64) PRIMARY KEY,
    source     VARCHAR(30) NOT NULL,
    record_key VARCHAR(60) NOT NULL,
    issue      VARCHAR(60) NOT NULL,
    detail     VARCHAR(255)
);
