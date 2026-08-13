import pandas as pd
from pathlib import Path


# ----------------------------------------
# Configuration
# ----------------------------------------

RAW_DIR = Path("data/cleaned")


# ----------------------------------------
# Load datasets
# ----------------------------------------

customers = pd.read_csv(
    RAW_DIR / "customers.csv",
    parse_dates=["SignupDate"]
)

orders = pd.read_csv(
    RAW_DIR / "orders.csv",
    parse_dates=["OrderDate", "ShippingDate"]
)
order_items = pd.read_csv(RAW_DIR / "order_items.csv")
products = pd.read_csv(RAW_DIR / "products.csv")
categories = pd.read_csv(RAW_DIR / "categories.csv")


# ----------------------------------------
# Basic dataset overview
# ----------------------------------------

datasets = {
    "customers": customers,
    "orders": orders,
    "order_items": order_items,
    "products": products,
    "categories": categories,
}


print("\n========== DATASET OVERVIEW ==========\n")

for name, df in datasets.items():

    print(f"{name}")
    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print(f"Column names: {list(df.columns)}")
    print("-" * 60)

print("\n========== DATA TYPES ==========\n")

for name, df in datasets.items():

    print(f"\n--- {name} ---")

    print(df.dtypes)

print("\n========== MISSING VALUES ==========\n")

for name, df in datasets.items():

    print(f"\n--- {name} ---")

    missing = df.isna().sum()

    print(missing[missing > 0])

print("\n========== DUPLICATES ==========\n")

for name, df in datasets.items():

    duplicate_count = df.duplicated().sum()

    print(
        f"{name}: "
        f"{duplicate_count:,} duplicate rows"
    )

print("\n========== CATEGORICAL VALUES ==========\n")

categorical_columns = {
    "customers": [
        "Gender",
        "Region",
        "AcquisitionChannel"
    ],

    "orders": [
        "PaymentMethod",
        "OrderStatus",
        "Region"
    ],

    "products": [
        "Brand",
        "CategoryID"
    ]
}


for dataset_name, columns in categorical_columns.items():

    df = datasets[dataset_name]

    print(f"\n--- {dataset_name} ---")

    for column in columns:

        print(f"\n{column}")

        print(
            df[column]
            .value_counts(dropna=False)
        )

    print("\n========== RELATIONSHIP VALIDATION ==========\n")


# Orders → Customers

invalid_customers = (
    ~orders["CustomerID"]
    .isin(customers["CustomerID"])
)

print(
    "Orders with invalid CustomerID:",
    invalid_customers.sum()
)


# Order Items → Orders

invalid_orders = (
    ~order_items["OrderID"]
    .isin(orders["OrderID"])
)

print(
    "Order items with invalid OrderID:",
    invalid_orders.sum()
)


# Order Items → Products

invalid_products = (
    ~order_items["ProductID"]
    .isin(products["ProductID"])
)

print(
    "Order items with invalid ProductID:",
    invalid_products.sum()
)


# Products → Categories

invalid_categories = (
    ~products["CategoryID"]
    .isin(categories["CategoryID"])
)

print(
    "Products with invalid CategoryID:",
    invalid_categories.sum()
)

print("\n========== BUSINESS RULE VALIDATION ==========\n")


# Invalid discounts

invalid_discount = (
    (order_items["Discount"] < 0) |
    (order_items["Discount"] > 0.30)
)

print(
    "Invalid discount records:",
    invalid_discount.sum()
)


# Invalid quantities

invalid_quantity = (
    order_items["Quantity"] <= 0
)

print(
    "Invalid quantity records:",
    invalid_quantity.sum()
)


# Invalid prices

invalid_price = (
    (order_items["UnitPrice"] <= 0) |
    (order_items["UnitCost"] <= 0)
)

print(
    "Invalid price/cost records:",
    invalid_price.sum()
)

# ----------------------------------------
# Missing vs invalid numeric values
# ----------------------------------------

print("\n========== NUMERIC DATA QUALITY ==========\n")


missing_unit_price = order_items["UnitPrice"].isna().sum()
missing_unit_cost = order_items["UnitCost"].isna().sum()

invalid_unit_price = (
    order_items["UnitPrice"].notna()
    & (order_items["UnitPrice"] <= 0)
).sum()

invalid_unit_cost = (
    order_items["UnitCost"].notna()
    & (order_items["UnitCost"] <= 0)
).sum()


print(
    "Missing UnitPrice:",
    missing_unit_price
)

print(
    "Missing UnitCost:",
    missing_unit_cost
)

print(
    "Invalid UnitPrice:",
    invalid_unit_price
)

print(
    "Invalid UnitCost:",
    invalid_unit_cost
)

print("\n========== SHIPPING DATE ANALYSIS ==========\n")

print(
    orders.groupby("OrderStatus")["ShippingDate"]
    .apply(lambda x: x.isna().sum())
)

print("\n========== MISSING COST ANALYSIS ==========\n")

missing_cost = order_items[
    order_items["UnitCost"].isna()
]

print(
    missing_cost[
        [
            "OrderItemID",
            "OrderID",
            "ProductID",
            "Quantity",
            "UnitPrice",
            "UnitCost"
        ]
    ]
)

print("\n========== DATA PROFILING COMPLETE ==========\n")

print("Profiling checks performed:")
print("1. Dataset structure")
print("2. Data types")
print("3. Missing values")
print("4. Duplicate records")
print("5. Categorical consistency")
print("6. Referential integrity")
print("7. Business rule validation")

print("\n========== CLEANED DATA SUMMARY ==========\n")

print(
    "Unique customers:",
    customers["CustomerID"].nunique()
)

print(
    "Unique orders:",
    orders["OrderID"].nunique()
)

print(
    "Unique order items:",
    order_items["OrderItemID"].nunique()
)

print(
    "Unique products:",
    products["ProductID"].nunique()
)

print(
    "Unique categories:",
    categories["CategoryID"].nunique()
)