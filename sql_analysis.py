import pandas as pd
import sqlite3

print("--- Starting SQL Analysis Script ---")

# 1. Load CSV into Pandas
try:
    df = pd.read_csv("amazon.csv")
    print("✔ Dataset loaded successfully!")
except FileNotFoundError:
    print("❌ Error: Could not find 'amazon.csv' in this folder. Make sure VS Code is open to the correct folder!")
    exit()

# 2. Clean pricing and rating columns
print("Cleaning data columns...")
df['discounted_price'] = df['discounted_price'].astype(str).str.replace('[₹,]', '', regex=True).str.strip()
df['actual_price'] = df['actual_price'].astype(str).str.replace('[₹,]', '', regex=True).str.strip()
df['discount_percentage'] = df['discount_percentage'].astype(str).str.replace('%', '', regex=True).str.strip()

df['rating'] = pd.to_numeric(df['rating'], errors='coerce')
df['discounted_price'] = pd.to_numeric(df['discounted_price'], errors='coerce')
df['actual_price'] = pd.to_numeric(df['actual_price'], errors='coerce')
df['discount_percentage'] = pd.to_numeric(df['discount_percentage'], errors='coerce')

df['rating_count'] = df['rating_count'].astype(str).str.replace(',', '').str.strip()
df['rating_count'] = pd.to_numeric(df['rating_count'], errors='coerce')

# 3. Create and connect to local SQLite Database
conn = sqlite3.connect("ecommerce.db")
df.to_sql("amazon", conn, if_exists="replace", index=False)
print("✔ SQLite Database 'ecommerce.db' created and populated.")

# --- QUERY 1: Top 10 highest rated product categories ---
q1 = """
SELECT category, ROUND(AVG(rating), 2) AS avg_rating, COUNT(*) AS total_products
FROM amazon
WHERE rating IS NOT NULL
GROUP BY category
ORDER BY avg_rating DESC
LIMIT 10;
"""

# --- QUERY 2: Top 10 most reviewed products ---
q2 = """
SELECT product_name, rating, rating_count
FROM amazon
WHERE rating_count IS NOT NULL
ORDER BY rating_count DESC
LIMIT 10;
"""

# --- QUERY 3: Average discount by category ---
q3 = """
SELECT category, 
       ROUND(AVG(discount_percentage), 1) AS avg_discount_pct, 
       ROUND(AVG(discounted_price), 0) AS avg_sale_price
FROM amazon
WHERE discount_percentage IS NOT NULL
GROUP BY category
ORDER BY avg_discount_pct DESC
LIMIT 10;
"""

# --- QUERY 4: High rating + high discount products (best deals) ---
q4 = """
SELECT product_name, rating, discount_percentage, discounted_price
FROM amazon
WHERE rating >= 4.5 AND discount_percentage >= 50
ORDER BY discount_percentage DESC
LIMIT 10;
"""

# Run and print results
print("\n" + "="*50 + "\n=== Top Rated Categories ===\n" + "="*50)
print(pd.read_sql(q1, conn).to_string(index=False))

print("\n" + "="*50 + "\n=== Most Reviewed Products ===\n" + "="*50)
print(pd.read_sql(q2, conn).head(5).to_string(index=False))

print("\n" + "="*50 + "\n=== Avg Discount by Category ===\n" + "="*50)
print(pd.read_sql(q3, conn).to_string(index=False))

print("\n" + "="*50 + "\n=== Best Deals (High Rating + High Discount) ===\n" + "="*50)
print(pd.read_sql(q4, conn).head(5).to_string(index=False))

conn.close()
print("\n--- Script Finished Successfully ---")