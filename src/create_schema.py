from config import get_db_connection


connection = get_db_connection()


with connection.cursor() as cursor:

    # ----------------------------------------
    # Categories
    # ----------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analytics.categories (
            CategoryID VARCHAR(20) PRIMARY KEY,
            CategoryName VARCHAR(100) NOT NULL
        );
    """)


    # ----------------------------------------
    # Products
    # ----------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analytics.products (
            ProductID VARCHAR(20) PRIMARY KEY,
            ProductName VARCHAR(150) NOT NULL,
            CategoryID VARCHAR(20) NOT NULL,
            Brand VARCHAR(100) NOT NULL,
            UnitCost NUMERIC(10,2) NOT NULL,
            ListPrice NUMERIC(10,2) NOT NULL,

            CONSTRAINT fk_products_category
                FOREIGN KEY (CategoryID)
                REFERENCES analytics.categories(CategoryID),

            CONSTRAINT chk_products_cost
                CHECK (UnitCost >= 0),

            CONSTRAINT chk_products_price
                CHECK (ListPrice >= 0)
        );
    """)


    # ----------------------------------------
    # Customers
    # ----------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analytics.customers (
            CustomerID VARCHAR(20) PRIMARY KEY,
            CustomerName VARCHAR(150) NOT NULL,
            Gender VARCHAR(20),
            Age NUMERIC(5,2),
            Region VARCHAR(50),
            AcquisitionChannel VARCHAR(100),
            SignupDate DATE,

            CONSTRAINT chk_customer_age
                CHECK (Age IS NULL OR Age >= 0)
        );
    """)


    # ----------------------------------------
    # Orders
    # ----------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analytics.orders (
            OrderID VARCHAR(20) PRIMARY KEY,
            CustomerID VARCHAR(20) NOT NULL,
            OrderDate DATE NOT NULL,
            PaymentMethod VARCHAR(50),
            OrderStatus VARCHAR(30) NOT NULL,
            ShippingDate DATE,
            Region VARCHAR(50),

            CONSTRAINT fk_orders_customer
                FOREIGN KEY (CustomerID)
                REFERENCES analytics.customers(CustomerID)
        );
    """)


    # ----------------------------------------
    # Order Items
    # ----------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analytics.order_items (
            OrderItemID VARCHAR(20) PRIMARY KEY,
            OrderID VARCHAR(20) NOT NULL,
            ProductID VARCHAR(20) NOT NULL,
            Quantity INTEGER NOT NULL,
            UnitPrice NUMERIC(10,2) NOT NULL,
            UnitCost NUMERIC(10,2) NOT NULL,
            Discount NUMERIC(10,4),

            CONSTRAINT fk_order_items_order
                FOREIGN KEY (OrderID)
                REFERENCES analytics.orders(OrderID),

            CONSTRAINT fk_order_items_product
                FOREIGN KEY (ProductID)
                REFERENCES analytics.products(ProductID),

            CONSTRAINT chk_order_items_quantity
                CHECK (Quantity > 0),

            CONSTRAINT chk_order_items_price
                CHECK (UnitPrice >= 0),

            CONSTRAINT chk_order_items_cost
                CHECK (UnitCost >= 0),

            CONSTRAINT chk_order_items_discount
                CHECK (
                    Discount IS NULL
                    OR Discount BETWEEN 0 AND 1
                )
        );
    """)


connection.commit()
connection.close()

print("PostgreSQL schema created successfully!")