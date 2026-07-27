import pandas as pd
import os
import re

# ============================================================
# CONFIGURATION
# ============================================================

DATA_DIR = "data"
OUTPUT_DIR = "data/cleaned"

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def clean_column_name(column):
    """Convert column names into clean, readable names."""
    column = str(column).strip()
    column = re.sub(r"\s+", " ", column)
    return column


def clean_text(value):
    """Clean text values while preserving missing values."""
    if pd.isna(value):
        return None

    value = str(value).strip()

    if value == "" or value.lower() in [
        "nan",
        "none",
        "null",
        "n/a",
        "na"
    ]:
        return None

    return value


def normalize_text_column(series):
    """Clean whitespace and text values."""
    return series.apply(clean_text)


def normalize_dates(df, date_columns):
    """Convert date columns into YYYY-MM-DD format."""
    for col in date_columns:
        if col in df.columns:
            df[col] = pd.to_datetime(
                df[col],
                errors="coerce"
            ).dt.strftime("%Y-%m-%d")

            # Convert NaN back to empty values
            df[col] = df[col].where(
                df[col].notna(),
                None
            )

    return df


# ============================================================
# 1. CLEAN DEALS DATA
# ============================================================

print("\n" + "=" * 60)
print("CLEANING DEALS DATA")
print("=" * 60)

deals_file = os.path.join(
    DATA_DIR,
    "Deal funnel Data.xlsx"
)

# First row contains column names
deals = pd.read_excel(
    deals_file,
    sheet_name="Deal tracker",
    header=0
)

# Clean column names
deals.columns = [
    clean_column_name(col)
    for col in deals.columns
]

# Clean text columns
deal_text_columns = [
    "Deal Name",
    "Owner code",
    "Client Code",
    "Deal Status",
    "Closure Probability",
    "Deal Stage",
    "Product deal",
    "Sector/service"
]

for col in deal_text_columns:
    if col in deals.columns:
        deals[col] = normalize_text_column(
            deals[col]
        )

# Normalize date columns
deal_date_columns = [
    "Close Date (A)",
    "Tentative Close Date",
    "Created Date"
]

deals = normalize_dates(
    deals,
    deal_date_columns
)

# Convert deal value to numeric
if "Masked Deal value" in deals.columns:
    deals["Masked Deal value"] = pd.to_numeric(
        deals["Masked Deal value"],
        errors="coerce"
    )

# Normalize sector names
if "Sector/service" in deals.columns:
    deals["Sector/service"] = (
        deals["Sector/service"]
        .str.strip()
        .str.title()
    )

# Normalize status
if "Deal Status" in deals.columns:
    deals["Deal Status"] = (
        deals["Deal Status"]
        .str.strip()
        .str.title()
    )

# Remove completely empty rows
deals = deals.dropna(
    how="all"
).reset_index(drop=True)

# Save cleaned deals
deals_output = os.path.join(
    OUTPUT_DIR,
    "deals_cleaned.csv"
)

deals.to_csv(
    deals_output,
    index=False
)

print(f"Deals records: {len(deals)}")
print(f"Deals columns: {len(deals.columns)}")
print(f"Saved: {deals_output}")


# ============================================================
# 2. CLEAN WORK ORDERS DATA
# ============================================================

print("\n" + "=" * 60)
print("CLEANING WORK ORDERS DATA")
print("=" * 60)

work_orders_file = os.path.join(
    DATA_DIR,
    "Work_Order_Tracker Data.xlsx"
)

# IMPORTANT:
# The actual headers are in Excel row 2
# because row 1 is completely empty.
work_orders = pd.read_excel(
    work_orders_file,
    sheet_name="work order tracker",
    header=1
)

# Clean column names
work_orders.columns = [
    clean_column_name(col)
    for col in work_orders.columns
]

# Clean all text values
for col in work_orders.columns:
    if work_orders[col].dtype == "object":
        work_orders[col] = normalize_text_column(
            work_orders[col]
        )

# Date columns
work_order_date_columns = [
    "Data Delivery Date",
    "Date of PO/LOI",
    "Probable Start Date",
    "Probable End Date",
    "Last invoice date",
    "Collection Date"
]

work_orders = normalize_dates(
    work_orders,
    work_order_date_columns
)

# Convert numeric fields
numeric_columns = [
    "Amount in Rupees (Excl of GST) (Masked)",
    "Amount in Rupees (Incl of GST) (Masked)",
    "Billed Value in Rupees (Excl of GST.) (Masked)",
    "Billed Value in Rupees (Incl of GST.) (Masked)",
    "Collected Amount in Rupees (Incl. GST.) (Masked)",
    "Amount to be billed in Rs. (Exl. of GST) (Masked)",
    "Amount to be billed in Rs. (Incl. of GST) (Masked)",
    "Amount Receivable (Masked)"
]

for col in numeric_columns:
    if col in work_orders.columns:
        work_orders[col] = pd.to_numeric(
            work_orders[col],
            errors="coerce"
        )

# Normalize Sector
if "Sector" in work_orders.columns:
    work_orders["Sector"] = (
        work_orders["Sector"]
        .str.strip()
        .str.title()
    )

# Normalize execution status
if "Execution Status" in work_orders.columns:
    work_orders["Execution Status"] = (
        work_orders["Execution Status"]
        .str.strip()
        .str.title()
    )

# Normalize WO Status
if "WO Status (billed)" in work_orders.columns:
    work_orders["WO Status (billed)"] = (
        work_orders["WO Status (billed)"]
        .str.strip()
        .str.title()
    )

# Remove completely empty rows
work_orders = work_orders.dropna(
    how="all"
).reset_index(drop=True)

# Save cleaned work orders
work_orders_output = os.path.join(
    OUTPUT_DIR,
    "work_orders_cleaned.csv"
)

work_orders.to_csv(
    work_orders_output,
    index=False
)

print(f"Work Order records: {len(work_orders)}")
print(f"Work Order columns: {len(work_orders.columns)}")
print(f"Saved: {work_orders_output}")


# ============================================================
# 3. FINAL SUMMARY
# ============================================================

print("\n" + "=" * 60)
print("DATA CLEANING COMPLETED")
print("=" * 60)

print("\nOutput files:")

print(f"1. {deals_output}")
print(f"2. {work_orders_output}")

print("\nYou can now import these CSV files into Monday.com.")