import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# Configuration
# --------------------------------------------------

rng = np.random.default_rng(42)

BASE_DIR = Path("data")
RAW_DIR = BASE_DIR / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 1. Categories
# --------------------------------------------------

categories = pd.DataFrame({
    "CategoryID": [
        "CAT001",
        "CAT002",
        "CAT003",
        "CAT004",
        "CAT005"
    ],
    "CategoryName": [
        "Electronics",
        "Home & Kitchen",
        "Fashion",
        "Sports",
        "Beauty"
    ]
})


# --------------------------------------------------
# 2. Products
# --------------------------------------------------

product_specs = [
    ("P001", "Wireless Headphones", "CAT001", "SoundMax", 28, 59),
    ("P002", "Bluetooth Speaker", "CAT001", "SoundMax", 22, 49),
    ("P003", "Smart Watch", "CAT001", "TechFit", 55, 119),
    ("P004", "USB-C Hub", "CAT001", "ConnectPro", 12, 29),
    ("P005", "Mechanical Keyboard", "CAT001", "KeyWorks", 38, 89),

    ("P006", "Coffee Maker", "CAT002", "BrewHome", 35, 79),
    ("P007", "Air Fryer", "CAT002", "KitchenPro", 48, 109),
    ("P008", "Blender", "CAT002", "KitchenPro", 27, 65),
    ("P009", "Desk Lamp", "CAT002", "HomeGlow", 15, 39),
    ("P010", "Storage Organizer", "CAT002", "HomeGlow", 9, 24),

    ("P011", "Running Shoes", "CAT003", "MoveFit", 42, 95),
    ("P012", "Casual Jacket", "CAT003", "UrbanWear", 38, 89),
    ("P013", "T-Shirt", "CAT003", "UrbanWear", 10, 29),
    ("P014", "Backpack", "CAT003", "TrailPack", 25, 59),
    ("P015", "Yoga Pants", "CAT003", "MoveFit", 18, 49),

    ("P016", "Yoga Mat", "CAT004", "MoveFit", 14, 35),
    ("P017", "Dumbbell Set", "CAT004", "IronCore", 32, 75),
    ("P018", "Resistance Bands", "CAT004", "IronCore", 8, 22),
    ("P019", "Protein Shaker", "CAT004", "FitGear", 5, 15),
    ("P020", "Fitness Tracker", "CAT004", "TechFit", 42, 99),

    ("P021", "Face Cleanser", "CAT005", "PureSkin", 8, 22),
    ("P022", "Moisturizer", "CAT005", "PureSkin", 11, 29),
    ("P023", "Sunscreen", "CAT005", "SunGuard", 7, 19),
    ("P024", "Hair Dryer", "CAT005", "StylePro", 24, 55),
    ("P025", "Makeup Brush Set", "CAT005", "BeautyKit", 12, 32),
]

products = pd.DataFrame(
    product_specs,
    columns=[
        "ProductID",
        "ProductName",
        "CategoryID",
        "Brand",
        "UnitCost",
        "ListPrice"
    ]
)


# --------------------------------------------------
# 3. Customers
# --------------------------------------------------

n_customers = 2500

regions = [
    "West",
    "Central",
    "East",
    "South"
]

channels = [
    "Organic Search",
    "Paid Ads",
    "Social Media",
    "Referral",
    "Email"
]

customers = pd.DataFrame({
    "CustomerID": [
        f"CUST{i:05d}"
        for i in range(1, n_customers + 1)
    ],

    "CustomerName": [
        f"Customer {i:05d}"
        for i in range(1, n_customers + 1)
    ],

    "Gender": rng.choice(
        ["Male", "Female", "Other"],
        n_customers,
        p=[0.48, 0.49, 0.03]
    ),

    "Age": rng.integers(
        18,
        70,
        n_customers
    ),

    "Region": rng.choice(
        regions,
        n_customers,
        p=[0.28, 0.30, 0.22, 0.20]
    ),

    "AcquisitionChannel": rng.choice(
        channels,
        n_customers,
        p=[0.28, 0.25, 0.18, 0.14, 0.15]
    ),

    "SignupDate": pd.to_datetime(
        rng.integers(
            pd.Timestamp("2023-01-01").value // 10**9,
            pd.Timestamp("2025-12-31").value // 10**9,
            n_customers
        ),
        unit="s"
    )
})


# --------------------------------------------------
# 4. Orders
# --------------------------------------------------

n_orders = 18000

order_dates = pd.to_datetime(
    rng.integers(
        pd.Timestamp("2025-01-01").value // 10**9,
        pd.Timestamp("2025-12-31").value // 10**9,
        n_orders
    ),
    unit="s"
)

orders = pd.DataFrame({
    "OrderID": [
        f"ORD{i:06d}"
        for i in range(1, n_orders + 1)
    ],

    "CustomerID": rng.choice(
        customers["CustomerID"],
        n_orders
    ),

    "OrderDate": order_dates,

    "PaymentMethod": rng.choice(
        [
            "Credit Card",
            "Debit Card",
            "Bank Transfer",
            "E-Wallet"
        ],
        n_orders,
        p=[0.38, 0.22, 0.15, 0.25]
    ),

    "OrderStatus": rng.choice(
        [
            "Completed",
            "Cancelled",
            "Returned"
        ],
        n_orders,
        p=[0.90, 0.05, 0.05]
    )
})


shipping_days = rng.integers(
    1,
    8,
    n_orders
)

orders["ShippingDate"] = (
    orders["OrderDate"]
    + pd.to_timedelta(
        shipping_days,
        unit="D"
    )
)


# Assign region based on customer
customer_region = customers.set_index(
    "CustomerID"
)["Region"]

orders["Region"] = orders["CustomerID"].map(
    customer_region
)


# --------------------------------------------------
# 5. Order Items
# --------------------------------------------------

line_counts = rng.choice(
    [1, 2, 3, 4],
    n_orders,
    p=[0.48, 0.32, 0.15, 0.05]
)

order_item_rows = []

item_counter = 1

for order_id, line_count in zip(
    orders["OrderID"],
    line_counts
):

    selected_products = rng.choice(
        products["ProductID"],
        size=line_count,
        replace=False
    )

    for product_id in selected_products:

        order_item_rows.append([
            f"ITEM{item_counter:07d}",
            order_id,
            product_id
        ])

        item_counter += 1


order_items = pd.DataFrame(
    order_item_rows,
    columns=[
        "OrderItemID",
        "OrderID",
        "ProductID"
    ]
)


product_lookup = products.set_index(
    "ProductID"
)

order_items["Quantity"] = rng.choice(
    [1, 2, 3, 4],
    len(order_items),
    p=[0.62, 0.25, 0.10, 0.03]
)

order_items["UnitPrice"] = (
    order_items["ProductID"]
    .map(product_lookup["ListPrice"])
    .astype(float)
)

order_items["UnitCost"] = (
    order_items["ProductID"]
    .map(product_lookup["UnitCost"])
    .astype(float)
)


order_items["Discount"] = rng.choice(
    [0.00, 0.05, 0.10, 0.15, 0.20, 0.25],
    len(order_items),
    p=[0.20, 0.25, 0.25, 0.15, 0.10, 0.05]
)


# --------------------------------------------------
# 6. Introduce Data Quality Problems
# --------------------------------------------------

# Duplicate customer
duplicate_customer = customers.iloc[[100]].copy()

customers = pd.concat(
    [customers, duplicate_customer],
    ignore_index=True
)


# Missing customer values
missing_indices = rng.choice(
    customers.index,
    12,
    replace=False
)

customers.loc[
    missing_indices[:6],
    "Age"
] = np.nan

customers.loc[
    missing_indices[6:],
    "AcquisitionChannel"
] = np.nan


# Inconsistent brand naming
products.loc[
    products["Brand"] == "KitchenPro",
    "Brand"
] = "Kitchen Pro"


# Missing shipping dates
missing_shipping = rng.choice(
    orders.index,
    20,
    replace=False
)

orders.loc[
    missing_shipping,
    "ShippingDate"
] = pd.NaT


# Duplicate order item
duplicate_item = order_items.iloc[[50]].copy()

order_items = pd.concat(
    [order_items, duplicate_item],
    ignore_index=True
)


# Missing prices and costs
for column in ["UnitPrice", "UnitCost"]:

    missing_price_indices = rng.choice(
        order_items.index,
        15,
        replace=False
    )

    order_items.loc[
        missing_price_indices,
        column
    ] = np.nan


# Invalid discounts
invalid_discount_indices = rng.choice(
    order_items.index,
    8,
    replace=False
)

order_items.loc[
    invalid_discount_indices[:4],
    "Discount"
] = 0.35

order_items.loc[
    invalid_discount_indices[4:],
    "Discount"
] = -0.05


# --------------------------------------------------
# 7. Save CSV files
# --------------------------------------------------

categories.to_csv(
    RAW_DIR / "categories.csv",
    index=False
)

products.to_csv(
    RAW_DIR / "products.csv",
    index=False
)

customers.to_csv(
    RAW_DIR / "customers.csv",
    index=False
)

orders.to_csv(
    RAW_DIR / "orders.csv",
    index=False
)

order_items.to_csv(
    RAW_DIR / "order_items.csv",
    index=False
)


# --------------------------------------------------
# 8. Summary
# --------------------------------------------------

print("\nNovaMart dataset generated successfully!\n")

print(f"Customers:    {len(customers):,}")
print(f"Orders:       {len(orders):,}")
print(f"Order Items:  {len(order_items):,}")
print(f"Products:     {len(products):,}")
print(f"Categories:   {len(categories):,}")

print("\nFiles created:")

for file in RAW_DIR.glob("*.csv"):
    print(f"  - {file}")

print("\nDone.")