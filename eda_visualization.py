import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

print("--- Starting Python EDA & Visualization ---")

# 1. Load Dataset
try:
    df = pd.read_csv("amazon.csv")
    print(" Dataset loaded successfully!")
except FileNotFoundError:
    print("Error: Could not find 'amazon.csv' in this folder.")
    exit()

# 2. Clean Data
print("Cleaning data for visualizations...")
for col in ['discounted_price', 'actual_price']:
    df[col] = df[col].astype(str).str.replace('[₹,]', '', regex=True)
    df[col] = pd.to_numeric(df[col], errors='coerce')

df['discount_percentage'] = df['discount_percentage'].astype(str).str.replace('%', '', regex=True)
df['discount_percentage'] = pd.to_numeric(df['discount_percentage'], errors='coerce')
df['rating'] = pd.to_numeric(df['rating'], errors='coerce')

df['rating_count'] = df['rating_count'].astype(str).str.replace(',', '')
df['rating_count'] = pd.to_numeric(df['rating_count'], errors='coerce')

# Extract main category (split hierarchical categories by '|')
df['main_category'] = df['category'].astype(str).str.split('|').str[0].str.strip()

# 3. Setup Visualization Styles and Figure Layout
sns.set_style("whitegrid")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("E-Commerce Sales & Customer Behaviour Analysis", fontsize=16, fontweight='bold')

# --- CHART 1: Rating distribution ---
axes[0,0].hist(df['rating'].dropna(), bins=20, color='#e67e22', edgecolor='white')
axes[0,0].set_title("Product Rating Distribution", fontweight='bold')
axes[0,0].set_xlabel("Rating")
axes[0,0].set_ylabel("Number of Products")

# --- CHART 2: Discount % vs Rating scatter ---
# Take a sample of 500 rows to avoid overlapping points
sample = df.dropna(subset=['discount_percentage', 'rating']).sample(min(500, len(df)), random_state=42)
axes[0,1].scatter(sample['discount_percentage'], sample['rating'], alpha=0.4, color='#3498db', s=20)
axes[0,1].set_title("Discount % vs Product Rating", fontweight='bold')
axes[0,1].set_xlabel("Discount (%)")
axes[0,1].set_ylabel("Rating")

# --- CHART 3: Top categories by product count ---
top_cats = df['main_category'].value_counts().head(8)
sns.barplot(
    x=top_cats.values, 
    y=top_cats.index, 
    hue=top_cats.index, 
    palette='Oranges_r', 
    legend=False, 
    ax=axes[1,0]
)
axes[1,0].set_title("Top 8 Categories by Product Count", fontweight='bold')
axes[1,0].set_xlabel("Number of Products")

# --- CHART 4: Actual vs Discounted price by category ---
price_df = df.groupby('main_category')[['actual_price', 'discounted_price']].mean().dropna()
price_df = price_df.sort_values('actual_price', ascending=False).head(7)
x = range(len(price_df))

axes[1,1].bar(x, price_df['actual_price'], width=0.4, label='Actual Price', color='#e74c3c', align='center')
axes[1,1].bar([i + 0.4 for i in x], price_df['discounted_price'], width=0.4, label='Discounted Price', color='#2ecc71', align='center')

axes[1,1].set_xticks([i + 0.2 for i in x])
axes[1,1].set_xticklabels(price_df.index, rotation=30, ha='right', fontsize=8)
axes[1,1].set_title("Actual vs Discounted Price by Category", fontweight='bold')
axes[1,1].legend()

# 4. Save and Show Chart
plt.tight_layout()
plt.savefig("ecommerce_analysis.png", dpi=150, bbox_inches='tight')
print("Chart saved successfully as 'ecommerce_analysis.png'")
plt.show()