from config import get_db_connection
import pandas as pd
from pathlib import Path


# ========================================
# Configuration
# ========================================

CLEAN_DIR = Path("data/cleaned")

# ========================================
# Load CSV files
# ========================================

print("\n========== LOADING CLEANED DATA ==========\n")

categories = pd.read_csv(
    CLEAN_DIR / "categories.csv"
)

products = pd.read_csv(
    CLEAN_DIR / "products.csv"
)

customers = pd.read_csv(
    CLEAN_DIR / "customers.csv"
)

orders = pd.read_csv(
    CLEAN_DIR / "orders.csv"
)

order_items = pd.read_csv(
    CLEAN_DIR / "order_items.csv"
)

# ========================================
# Convert date columns
# ========================================

customers["SignupDate"] = pd.to_datetime(
    customers["SignupDate"],
    errors="coerce"
)

orders["OrderDate"] = pd.to_datetime(
    orders["OrderDate"],
    errors="coerce"
)

orders["ShippingDate"] = pd.to_datetime(
    orders["ShippingDate"],
    errors="coerce"
)


# ========================================
# Convert missing values
# ========================================

categories = categories.where(pd.notna(categories), None)
products = products.where(pd.notna(products), None)
customers = customers.where(pd.notna(customers), None)
orders = orders.where(pd.notna(orders), None)
order_items["Discount"] = order_items["Discount"].where(
    pd.notna(order_items["Discount"]),
    None
)


print(f"Categories:  {len(categories):,}")
print(f"Products:    {len(products):,}")
print(f"Customers:   {len(customers):,}")
print(f"Orders:      {len(orders):,}")
print(f"Order Items: {len(order_items):,}")


# ========================================
# PostgreSQL connection
# ========================================

connection = get_db_connection()

try:

    with connection.cursor() as cursor:

        # ========================================
        # Full refresh
        # ========================================

        print("\n========== CLEARING EXISTING DATA ==========\n")

        cursor.execute("""
            TRUNCATE TABLE
                analytics.order_items,
                analytics.orders,
                analytics.products,
                analytics.customers,
                analytics.categories
            RESTART IDENTITY CASCADE;
        """)

        print("Existing data cleared.")


        # ========================================
        # Categories
        # ========================================

        print("\nLoading categories...")

        for row in categories.itertuples(index=False):

            cursor.execute(
                """
                INSERT INTO analytics.categories (
                    categoryid,
                    categoryname
                )
                VALUES (%s, %s)
                """,
                (
                    row.CategoryID,
                    row.CategoryName
                )
            )

        print(f"Loaded {len(categories):,} categories.")


        # ========================================
        # Products
        # ========================================

        print("Loading products...")

        for row in products.itertuples(index=False):

            cursor.execute(
                """
                INSERT INTO analytics.products (
                    productid,
                    productname,
                    categoryid,
                    brand,
                    unitcost,
                    listprice
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    row.ProductID,
                    row.ProductName,
                    row.CategoryID,
                    row.Brand,
                    row.UnitCost,
                    row.ListPrice
                )
            )

        print(f"Loaded {len(products):,} products.")


        # ========================================
        # Customers
        # ========================================

        print("Loading customers...")

        for row in customers.itertuples(index=False):

            cursor.execute(
                """
                INSERT INTO analytics.customers (
                    customerid,
                    customername,
                    gender,
                    age,
                    region,
                    acquisitionchannel,
                    signupdate
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    row.CustomerID,
                    row.CustomerName,
                    row.Gender,
                    row.Age,
                    row.Region,
                    row.AcquisitionChannel,
                    row.SignupDate.to_pydatetime()
                    if pd.notna(row.SignupDate)
                    else None
                )
            )

        print(f"Loaded {len(customers):,} customers.")


        # ========================================
        # Orders
        # ========================================

        print("Loading orders...")

        for row in orders.itertuples(index=False):

            cursor.execute(
                """
                INSERT INTO analytics.orders (
                    orderid,
                    customerid,
                    orderdate,
                    paymentmethod,
                    orderstatus,
                    shippingdate,
                    region
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    row.OrderID,
                    row.CustomerID,
                    row.OrderDate.to_pydatetime()
                    if pd.notna(row.OrderDate)
                    else None,
                    row.PaymentMethod,
                    row.OrderStatus,
                    row.ShippingDate.to_pydatetime()
                    if pd.notna(row.ShippingDate)
                    else None,
                    row.Region
                )
            )

        print(f"Loaded {len(orders):,} orders.")


        # ========================================
        # Order Items
        # ========================================

        print("Loading order items...")

        for row in order_items.itertuples(index=False):

            cursor.execute(
                """
                INSERT INTO analytics.order_items (
                    orderitemid,
                    orderid,
                    productid,
                    quantity,
                    unitprice,
                    unitcost,
                    discount
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    row.OrderItemID,
                    row.OrderID,
                    row.ProductID,
                    row.Quantity,
                    row.UnitPrice,
                    row.UnitCost,
                    row.Discount if pd.notna(row.Discount) else None
                )
            )

        print(f"Loaded {len(order_items):,} order items.")


    # ========================================
    # Commit transaction
    # ========================================

    connection.commit()

    print("\n========== LOAD COMPLETE ==========\n")
    print("All data successfully committed to PostgreSQL.")


except Exception as error:

    connection.rollback()

    print("\n========== LOAD FAILED ==========\n")
    print("Transaction rolled back.")
    print(f"Error: {error}")

    raise


finally:

    connection.close()