import pandas as pd
from pathlib import Path


# ----------------------------------------
# Configuration
# ----------------------------------------

RAW_DIR = Path("data/raw")
CLEAN_DIR = Path("data/cleaned")

CLEAN_DIR.mkdir(parents=True, exist_ok=True)


# ----------------------------------------
# Load raw data
# ----------------------------------------

customers = pd.read_csv(
    RAW_DIR / "customers.csv"
)

orders = pd.read_csv(
    RAW_DIR / "orders.csv"
)

order_items = pd.read_csv(
    RAW_DIR / "order_items.csv"
)

products = pd.read_csv(
    RAW_DIR / "products.csv"
)

categories = pd.read_csv(
    RAW_DIR / "categories.csv"
)


print("\n========== STARTING DATA CLEANING ==========\n")


# ----------------------------------------
# 1. Remove exact duplicates
# ----------------------------------------

customers = customers.drop_duplicates()

order_items = order_items.drop_duplicates()

print(
    f"Customers after duplicate removal: "
    f"{len(customers):,}"
)

print(
    f"Order items after duplicate removal: "
    f"{len(order_items):,}"
)


# ----------------------------------------
# 2. Handle customer missing values
# ----------------------------------------

customers["AcquisitionChannel"] = (
    customers["AcquisitionChannel"]
    .fillna("Unknown")
)


# Age remains missing intentionally.


# ----------------------------------------
# 3. Convert date columns
# ----------------------------------------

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


# ----------------------------------------
# 4. Recover missing UnitPrice
# ----------------------------------------

price_lookup = products.set_index(
    "ProductID"
)["ListPrice"]

missing_price = order_items["UnitPrice"].isna()

order_items.loc[
    missing_price,
    "UnitPrice"
] = (
    order_items.loc[
        missing_price,
        "ProductID"
    ].map(price_lookup)
)


# ----------------------------------------
# 5. Recover missing UnitCost
# ----------------------------------------

cost_lookup = products.set_index(
    "ProductID"
)["UnitCost"]

missing_cost = order_items["UnitCost"].isna()

order_items.loc[
    missing_cost,
    "UnitCost"
] = (
    order_items.loc[
        missing_cost,
        "ProductID"
    ].map(cost_lookup)
)


# ----------------------------------------
# 6. Handle invalid discounts
# ----------------------------------------

invalid_discount = (
    (order_items["Discount"] < 0)
    |
    (order_items["Discount"] > 0.30)
)

invalid_discount_count = invalid_discount.sum()

order_items.loc[
    invalid_discount,
    "Discount"
] = pd.NA


# ----------------------------------------
# 7. Save cleaned datasets
# ----------------------------------------

customers.to_csv(
    CLEAN_DIR / "customers.csv",
    index=False
)

orders.to_csv(
    CLEAN_DIR / "orders.csv",
    index=False
)

order_items.to_csv(
    CLEAN_DIR / "order_items.csv",
    index=False
)

products.to_csv(
    CLEAN_DIR / "products.csv",
    index=False
)

categories.to_csv(
    CLEAN_DIR / "categories.csv",
    index=False
)


# ----------------------------------------
# Cleaning summary
# ----------------------------------------

print("\n========== CLEANING SUMMARY ==========\n")

print(
    "Customers:",
    f"{len(customers):,}"
)

print(
    "Orders:",
    f"{len(orders):,}"
)

print(
    "Order Items:",
    f"{len(order_items):,}"
)

print(
    "Products:",
    f"{len(products):,}"
)

print(
    "Categories:",
    f"{len(categories):,}"
)

print(
    "Invalid discounts handled:",
    invalid_discount_count
)

print(
    "\nCleaned data saved to:",
    CLEAN_DIR
)

print("\n========== CLEANING COMPLETE ==========\n")