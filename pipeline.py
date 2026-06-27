import pandas as pd
import numpy as np
import sqlite3
import os


# ── Task 1: Load Data ──────────────────────────────────────────────
def load_data():
    sales = pd.read_csv("data/sales_data.csv")
    products = pd.read_csv("data/products.csv")
    stores = pd.read_csv("data/stores.csv")

    print("=== SALES DATA ===")
    print("Shape:", sales.shape)
    print(sales.head())

    print("\n=== PRODUCTS DATA ===")
    print("Shape:", products.shape)
    print(products.head())

    print("\n=== STORES DATA ===")
    print("Shape:", stores.shape)
    print(stores.head())

    return sales, products, stores


# ── Task 1: Check Missing Values ───────────────────────────────────
def check_missing(sales, products, stores):
    print("\n=== MISSING VALUES ===")
    print("\nSales:")
    print(sales.isnull().sum())
    print("\nProducts:")
    print(products.isnull().sum())
    print("\nStores:")
    print(stores.isnull().sum())


# ── Task 2: Clean Data ─────────────────────────────────────────────
def clean_data(sales):
    before = len(sales)
    sales = sales.drop_duplicates()
    after = len(sales)
    print(f"\n=== DUPLICATES REMOVED: {before - after} ===")

    sales["quantity"] = sales["quantity"].fillna(0)
    sales = sales.dropna(subset=["amount"])
    print(f"Shape after cleaning: {sales.shape}")

    sales["sale_date"] = pd.to_datetime(sales["sale_date"])
    sales["amount"] = sales["amount"].astype(float)
    print("\nData types after fixing:")
    print(sales.dtypes)

    return sales


# ── Task 3: Transform Data ─────────────────────────────────────────
def transform_data(sales, products, stores):
    df = sales.merge(products, on="product_id", how="left")
    df = df.merge(stores, on="store_id", how="left")
    print("\n=== MERGED DATAFRAME ===")
    print(df)

    df["total_revenue"] = df["quantity"] * df["price"]

    print("\n=== TOTAL REVENUE STATS ===")
    print(f"Mean : {np.mean(df['total_revenue']):.2f}")
    print(f"Max  : {np.max(df['total_revenue']):.2f}")
    print(f"Min  : {np.min(df['total_revenue']):.2f}")

    city_revenue = df.groupby("city")["total_revenue"].sum().sort_values(ascending=False)
    print("\n=== REVENUE BY CITY ===")
    print(city_revenue)

    return df


# ── Task 4: Load to SQLite ─────────────────────────────────────────
def load_to_db(df):
    conn = sqlite3.connect("output/retail_sales.db")

    df.to_sql("retail_sales", conn, if_exists="replace", index=False)
    print("\n=== DATA LOADED TO SQLITE ===")
    print("Table 'retail_sales' created successfully")

    query_top3 = """
        SELECT product_name, SUM(quantity) as total_quantity
        FROM retail_sales
        GROUP BY product_name
        ORDER BY total_quantity DESC
        LIMIT 3
    """
    top3 = pd.read_sql_query(query_top3, conn)
    print("\n=== TOP 3 BEST SELLING PRODUCTS ===")
    print(top3)

    conn.close()


# ── Task 5: Reporting ──────────────────────────────────────────────
def generate_report(df):
    conn = sqlite3.connect("output/retail_sales.db")

    query_store_day = """
        SELECT store_name, sale_date, SUM(total_revenue) as revenue
        FROM retail_sales
        GROUP BY store_name, sale_date
        ORDER BY store_name, sale_date
    """
    store_day = pd.read_sql_query(query_store_day, conn)
    print("\n=== REVENUE PER STORE PER DAY ===")
    print(store_day)

    conn.close()

    total_transactions = len(df)
    total_revenue = df["total_revenue"].sum()
    top_city = df.groupby("city")["total_revenue"].sum().idxmax()
    top_product = df.groupby("product_name")["total_revenue"].sum().idxmax()

    print("\n========== SUMMARY REPORT ==========")
    print(f"Total Transactions : {total_transactions}")
    print(f"Total Revenue      : {total_revenue:.2f}")
    print(f"Top Selling City   : {top_city}")
    print(f"Top Selling Product: {top_product}")
    print("=====================================")

    with open("reports/summary_report.txt", "w") as f:
        f.write("========== SUMMARY REPORT ==========\n")
        f.write(f"Total Transactions : {total_transactions}\n")
        f.write(f"Total Revenue      : {total_revenue:.2f}\n")
        f.write(f"Top Selling City   : {top_city}\n")
        f.write(f"Top Selling Product: {top_product}\n")
        f.write("=====================================\n")

    print("\nReport saved to reports/summary_report.txt")


# ── Task 6: Full Pipeline with Error Handling ──────────────────────
def run_pipeline():
    print("Starting RetailMart Data Pipeline...\n")

    # Check all required files exist before doing anything
    required_files = [
        "data/sales_data.csv",
        "data/products.csv",
        "data/stores.csv"
    ]

    for file in required_files:
        if not os.path.exists(file):
            print(f"ERROR: Required file not found: {file}")
            print("Pipeline stopped. Please check your data folder.")
            return

    # Create output folders if missing
    os.makedirs("output", exist_ok=True)
    os.makedirs("reports", exist_ok=True)

    try:
        sales, products, stores = load_data()
    except Exception as e:
        print(f"ERROR during data loading: {e}")
        return

    try:
        check_missing(sales, products, stores)
        sales = clean_data(sales)
    except Exception as e:
        print(f"ERROR during data cleaning: {e}")
        return

    try:
        df = transform_data(sales, products, stores)
    except Exception as e:
        print(f"ERROR during data transformation: {e}")
        return

    try:
        load_to_db(df)
    except Exception as e:
        print(f"ERROR during database load: {e}")
        return

    try:
        generate_report(df)
    except Exception as e:
        print(f"ERROR during report generation: {e}")
        return

    print("\nPipeline completed successfully.")


# ── Run ────────────────────────────────────────────────────────────
run_pipeline()