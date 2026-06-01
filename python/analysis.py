# =============================================================
#  PIZZA SALES ANALYSIS — Python Script
#  Author: Oluwatosin Eleja
#  Data: pizza_sales.csv | Year: 2015 | 48,620 rows
# =============================================================
#
# WHAT IS PYTHON FOR DATA ANALYSIS?
# -----------------------------------
# Python is a programming language. For data analysis we use
# a library called pandas — think of it as Excel but in code,
# capable of handling millions of rows instantly.
#
# HOW TO RUN THIS SCRIPT
# -----------------------
# 1. Make sure you have Python installed (python.org)
# 2. Install required libraries by running in your terminal:
#       pip install pandas matplotlib seaborn openpyxl
# 3. Run this script:
#       python analysis.py
# 4. Charts will be saved to the ../images/ folder
#
# =============================================================


# --- IMPORTS -------------------------------------------------
# "import" loads a library so we can use its functions.
# We give libraries short nicknames (pd, plt, sns) to save typing.

import pandas as pd                  # pandas: data manipulation
import matplotlib.pyplot as plt      # matplotlib: creating charts
import matplotlib.ticker as mticker  # for formatting axis labels
import seaborn as sns                # seaborn: prettier charts
import os                            # os: file/folder operations
import warnings
warnings.filterwarnings('ignore')    # hide non-critical warnings


# --- SETTINGS ------------------------------------------------
# These control the look of all charts we create.

sns.set_theme(style="darkgrid")      # dark background with grid lines
plt.rcParams['figure.dpi'] = 150     # chart resolution (higher = sharper)
plt.rcParams['font.family'] = 'DejaVu Sans'

# Color palette — we'll use these consistently across charts
COLORS = {
    'primary':   '#e74c3c',   # red — main highlight color
    'secondary': '#3498db',   # blue
    'accent':    '#f39c12',   # orange
    'green':     '#2ecc71',
    'purple':    '#9b59b6',
    'bg':        '#2c2c3e',   # dark background
}

# Category color mapping — same color for each category everywhere
CATEGORY_COLORS = {
    'Classic': COLORS['primary'],
    'Supreme': COLORS['secondary'],
    'Chicken': COLORS['accent'],
    'Veggie':  COLORS['green'],
}


# --- PATHS ---------------------------------------------------
# os.path.dirname(__file__)  →  the folder this script is in
# os.path.join(...)          →  builds a file path correctly
#                               across Windows/Mac/Linux

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
DATA_PATH  = os.path.join(BASE_DIR, '..', 'data', 'pizza_sales.csv')
IMG_DIR    = os.path.join(BASE_DIR, '..', 'images')
os.makedirs(IMG_DIR, exist_ok=True)  # create images/ folder if missing


# =============================================================
# STEP 1 — LOAD THE DATA
# =============================================================
# pd.read_csv() reads a CSV file into a DataFrame.
# A DataFrame is like an Excel spreadsheet in Python —
# rows and columns, where each column has a name.

print("Loading data...")
df = pd.read_csv(DATA_PATH)

# parse_dates converts the order_date column from plain text
# ("2015-01-01") into a real date object Python understands.
df['order_date'] = pd.to_datetime(df['order_date'])
df['order_time'] = pd.to_datetime(df['order_time'], format='%H:%M:%S', errors='coerce')

print(f"  Loaded {len(df):,} rows × {len(df.columns)} columns")
print(f"  Columns: {list(df.columns)}\n")


# =============================================================
# STEP 2 — DATA EXPLORATION (always do this first!)
# =============================================================
# Before analysing, understand what you're working with.
# .head() shows the first 5 rows
# .info() shows column types and missing values
# .describe() shows statistics (mean, min, max, etc.)

print("=" * 60)
print("BASIC EXPLORATION")
print("=" * 60)

print("\nFirst 3 rows:")
print(df.head(3).to_string())

print("\nData types and nulls:")
print(df.info())

print("\nNumeric statistics:")
print(df[['quantity', 'unit_price', 'total_price']].describe().round(2))


# =============================================================
# STEP 3 — ADD HELPER COLUMNS
# =============================================================
# We'll extract useful pieces of the date for grouping later.
# .dt. is how you access date parts from a datetime column.

df['month']      = df['order_date'].dt.month           # 1–12
df['month_name'] = df['order_date'].dt.strftime('%b')  # Jan, Feb, ...
df['day_name']   = df['order_date'].dt.day_name()      # Monday, ...
df['hour']       = df['order_time'].dt.hour             # 0–23

print("\nHelper columns added: month, month_name, day_name, hour")


# =============================================================
# STEP 4 — KEY PERFORMANCE INDICATORS
# =============================================================
# .sum()   → adds all values in a column
# .nunique() → counts unique values (like COUNT DISTINCT in SQL)

total_revenue   = df['total_price'].sum()
total_orders    = df['order_id'].nunique()
total_pizzas    = df['quantity'].sum()
avg_order_value = total_revenue / total_orders
avg_per_order   = total_pizzas / total_orders

print("\n" + "=" * 60)
print("KEY PERFORMANCE INDICATORS (KPIs)")
print("=" * 60)
print(f"  Total Revenue      : ${total_revenue:>12,.2f}")
print(f"  Total Orders       : {total_orders:>12,}")
print(f"  Total Pizzas Sold  : {total_pizzas:>12,}")
print(f"  Avg Order Value    : ${avg_order_value:>12,.2f}")
print(f"  Avg Pizzas/Order   : {avg_per_order:>12.2f}")


# =============================================================
# STEP 5 — GROUPBY AGGREGATIONS
# =============================================================
# .groupby() is pandas' version of SQL GROUP BY.
# You group rows by a column, then apply a function (sum, count, etc.)
# .reset_index() turns the group labels back into regular columns.
# .sort_values() sorts the result.


# -- Revenue by Category --------------------------------------
category_rev = (
    df.groupby('pizza_category')['total_price']
    .sum()
    .reset_index()
    .rename(columns={'total_price': 'revenue'})
    .sort_values('revenue', ascending=False)
)
category_rev['pct'] = (category_rev['revenue'] / total_revenue * 100).round(1)
print("\n\nRevenue by Category:")
print(category_rev.to_string(index=False))


# -- Revenue by Size ------------------------------------------
size_rev = (
    df.groupby('pizza_size')['total_price']
    .sum()
    .reset_index()
    .rename(columns={'total_price': 'revenue'})
    .sort_values('revenue', ascending=False)
)
size_qty = df.groupby('pizza_size')['quantity'].sum().reset_index()
size_rev = size_rev.merge(size_qty, on='pizza_size')


# -- Monthly Revenue ------------------------------------------
month_order = ['Jan','Feb','Mar','Apr','May','Jun',
               'Jul','Aug','Sep','Oct','Nov','Dec']

monthly = (
    df.groupby(['month', 'month_name'])['total_price']
    .sum()
    .reset_index()
    .rename(columns={'total_price': 'revenue'})
    .sort_values('month')
)
# pd.Categorical enforces a custom sort order (Jan→Dec)
monthly['month_name'] = pd.Categorical(monthly['month_name'],
                                        categories=month_order,
                                        ordered=True)
monthly = monthly.sort_values('month_name')


# -- Daily Trend ----------------------------------------------
day_order = ['Monday','Tuesday','Wednesday','Thursday',
             'Friday','Saturday','Sunday']

daily = (
    df.groupby('day_name')['order_id']
    .nunique()
    .reset_index()
    .rename(columns={'order_id': 'orders'})
)
daily['day_name'] = pd.Categorical(daily['day_name'],
                                    categories=day_order, ordered=True)
daily = daily.sort_values('day_name')


# -- Hourly Trend ---------------------------------------------
hourly = (
    df.groupby('hour')['order_id']
    .nunique()
    .reset_index()
    .rename(columns={'order_id': 'orders'})
    .sort_values('hour')
)


# -- Top & Bottom Sellers -------------------------------------
pizza_summary = (
    df.groupby('pizza_name')
    .agg(
        revenue=('total_price', 'sum'),
        qty_sold=('quantity', 'sum'),
        orders=('order_id', 'nunique')
    )
    .reset_index()
    .sort_values('revenue', ascending=False)
)

top10_rev    = pizza_summary.head(10)
bottom5_rev  = pizza_summary.tail(5).sort_values('revenue')
top10_qty    = pizza_summary.sort_values('qty_sold', ascending=False).head(10)
bottom5_qty  = pizza_summary.sort_values('qty_sold').head(5)


# =============================================================
# STEP 6 — CHARTS
# =============================================================
# plt.subplots() creates a figure (the canvas) and axes (the plot area).
# fig, ax = plt.subplots() — fig is the whole image, ax is where we draw.
# ax.bar(), ax.plot() etc. draw the actual chart.
# plt.tight_layout() fixes spacing automatically.
# plt.savefig() saves the chart as an image file.
# plt.close() frees memory after saving.

def save(filename):
    """Helper: save chart to images/ folder."""
    path = os.path.join(IMG_DIR, filename)
    plt.tight_layout()
    plt.savefig(path, bbox_inches='tight', facecolor=COLORS['bg'])
    plt.close()
    print(f"  Saved: images/{filename}")


# --- CHART 1: Monthly Revenue Bar Chart ----------------------
print("\n\nGenerating charts...")

fig, ax = plt.subplots(figsize=(12, 5), facecolor=COLORS['bg'])
ax.set_facecolor(COLORS['bg'])

bar_colors = [COLORS['primary'] if v == monthly['revenue'].max()
              else '#555577' for v in monthly['revenue']]

bars = ax.bar(monthly['month_name'], monthly['revenue'],
              color=bar_colors, edgecolor='none', width=0.65)

# Annotate the highest bar
max_idx = monthly['revenue'].idxmax()
max_bar = bars[monthly.index.get_loc(max_idx)]
ax.annotate('Best Month!',
            xy=(max_bar.get_x() + max_bar.get_width()/2, max_bar.get_height()),
            xytext=(0, 10), textcoords='offset points',
            ha='center', color=COLORS['primary'], fontsize=9, fontweight='bold')

ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x/1000:.0f}k'))
ax.tick_params(colors='#cccccc')
ax.set_title('Monthly Revenue — 2015', color='white', fontsize=14, pad=14)
ax.set_xlabel('Month', color='#aaaaaa')
ax.set_ylabel('Revenue (USD)', color='#aaaaaa')
for spine in ax.spines.values(): spine.set_visible(False)
save('01_monthly_revenue.png')


# --- CHART 2: Revenue by Category (Horizontal Bar) -----------
fig, ax = plt.subplots(figsize=(8, 4), facecolor=COLORS['bg'])
ax.set_facecolor(COLORS['bg'])

colors = [CATEGORY_COLORS.get(c, COLORS['secondary'])
          for c in category_rev['pizza_category']]
ax.barh(category_rev['pizza_category'], category_rev['revenue'],
        color=colors, edgecolor='none', height=0.55)

for i, (rev, pct) in enumerate(zip(category_rev['revenue'], category_rev['pct'])):
    ax.text(rev + 1000, i, f'${rev:,.0f}  ({pct}%)',
            va='center', color='#cccccc', fontsize=9)

ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x/1000:.0f}k'))
ax.tick_params(colors='#cccccc')
ax.set_title('Revenue by Pizza Category', color='white', fontsize=13, pad=12)
ax.set_xlabel('Revenue (USD)', color='#aaaaaa')
for spine in ax.spines.values(): spine.set_visible(False)
save('02_revenue_by_category.png')


# --- CHART 3: Orders by Day of Week --------------------------
fig, ax = plt.subplots(figsize=(9, 4), facecolor=COLORS['bg'])
ax.set_facecolor(COLORS['bg'])

day_colors = [COLORS['primary'] if o == daily['orders'].max()
              else COLORS['secondary'] for o in daily['orders']]
ax.bar(daily['day_name'], daily['orders'],
       color=day_colors, edgecolor='none', width=0.6)

ax.tick_params(colors='#cccccc')
ax.set_title('Total Orders by Day of Week', color='white', fontsize=13, pad=12)
ax.set_ylabel('Number of Orders', color='#aaaaaa')
for spine in ax.spines.values(): spine.set_visible(False)
save('03_orders_by_day.png')


# --- CHART 4: Hourly Trend (Line Chart) ----------------------
fig, ax = plt.subplots(figsize=(12, 4), facecolor=COLORS['bg'])
ax.set_facecolor(COLORS['bg'])

ax.fill_between(hourly['hour'], hourly['orders'],
                alpha=0.2, color=COLORS['primary'])
ax.plot(hourly['hour'], hourly['orders'],
        color=COLORS['primary'], linewidth=2.5, marker='o', markersize=4)

# Mark lunch and dinner peaks
for peak_hour, label in [(12, 'Lunch Peak'), (18, 'Dinner Peak')]:
    peak_val = hourly.loc[hourly['hour'] == peak_hour, 'orders'].values
    if len(peak_val):
        ax.annotate(label,
                    xy=(peak_hour, peak_val[0]),
                    xytext=(0, 12), textcoords='offset points',
                    ha='center', color=COLORS['accent'],
                    fontsize=9, fontweight='bold')

ax.set_xticks(range(0, 24))
ax.set_xticklabels([f'{h}:00' for h in range(24)], rotation=45, fontsize=7)
ax.tick_params(colors='#cccccc')
ax.set_title('Orders by Hour of Day', color='white', fontsize=13, pad=12)
ax.set_ylabel('Number of Orders', color='#aaaaaa')
for spine in ax.spines.values(): spine.set_visible(False)
save('04_hourly_trend.png')


# --- CHART 5: Top 10 Pizzas by Revenue -----------------------
fig, ax = plt.subplots(figsize=(10, 6), facecolor=COLORS['bg'])
ax.set_facecolor(COLORS['bg'])

ax.barh(top10_rev['pizza_name'][::-1],   # [::-1] reverses order so #1 is on top
        top10_rev['revenue'][::-1],
        color=COLORS['primary'], edgecolor='none', height=0.65)

for i, (name, rev) in enumerate(zip(top10_rev['pizza_name'][::-1],
                                     top10_rev['revenue'][::-1])):
    ax.text(rev + 200, i, f'${rev:,.0f}', va='center',
            color='#cccccc', fontsize=8)

ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x/1000:.0f}k'))
ax.tick_params(colors='#cccccc', labelsize=8)
ax.set_title('Top 10 Pizzas by Revenue', color='white', fontsize=13, pad=12)
for spine in ax.spines.values(): spine.set_visible(False)
save('05_top10_revenue.png')


# --- CHART 6: Bottom 5 Pizzas by Revenue ---------------------
fig, ax = plt.subplots(figsize=(9, 4), facecolor=COLORS['bg'])
ax.set_facecolor(COLORS['bg'])

ax.barh(bottom5_rev['pizza_name'],
        bottom5_rev['revenue'],
        color='#c0392b', edgecolor='none', height=0.55)

for i, rev in enumerate(bottom5_rev['revenue']):
    ax.text(rev + 100, i, f'${rev:,.0f}', va='center',
            color='#cccccc', fontsize=9)

ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x/1000:.0f}k'))
ax.tick_params(colors='#cccccc', labelsize=9)
ax.set_title('Bottom 5 Pizzas by Revenue (Candidates for Review)',
             color='white', fontsize=12, pad=12)
for spine in ax.spines.values(): spine.set_visible(False)
save('06_bottom5_revenue.png')


# --- CHART 7: Pizza Size — Donut Chart -----------------------
fig, ax = plt.subplots(figsize=(7, 6), facecolor=COLORS['bg'])
ax.set_facecolor(COLORS['bg'])

size_labels = size_rev['pizza_size'].tolist()
size_values = size_rev['revenue'].tolist()
size_colors = [COLORS['primary'], COLORS['secondary'],
               COLORS['accent'], COLORS['green'], COLORS['purple']]

wedges, texts, autotexts = ax.pie(
    size_values,
    labels=size_labels,
    autopct='%1.1f%%',
    colors=size_colors[:len(size_labels)],
    startangle=90,
    pctdistance=0.75,
    wedgeprops=dict(width=0.55, edgecolor=COLORS['bg'], linewidth=2)  # donut hole
)
for t in texts: t.set_color('#cccccc')
for at in autotexts: at.set_color('white'); at.set_fontsize(9)

ax.set_title('Revenue Share by Pizza Size', color='white', fontsize=13, pad=12)
save('07_revenue_by_size.png')


# =============================================================
# STEP 7 — SUMMARY INSIGHTS
# =============================================================
# Print a concise written summary — useful for reports.

print("\n" + "=" * 60)
print("KEY INSIGHTS SUMMARY")
print("=" * 60)

best_month   = monthly.loc[monthly['revenue'].idxmax(), 'month_name']
worst_month  = monthly.loc[monthly['revenue'].idxmin(), 'month_name']
best_day     = daily.loc[daily['orders'].idxmax(), 'day_name']
peak_hour    = hourly.loc[hourly['orders'].idxmax(), 'hour']
top_pizza    = pizza_summary.iloc[0]['pizza_name']
bottom_pizza = pizza_summary.iloc[-1]['pizza_name']
top_category = category_rev.iloc[0]['pizza_category']

print(f"""
Revenue
  • Total 2015 Revenue   : ${total_revenue:,.2f}
  • Best month           : {best_month}
  • Worst month          : {worst_month}
  • Avg order value      : ${avg_order_value:.2f}

Traffic
  • Busiest day          : {best_day}
  • Peak hour            : {peak_hour}:00 (noon rush)
  • Total orders         : {total_orders:,}
  • Avg pizzas per order : {avg_per_order:.2f}

Products
  • Top category         : {top_category} (${category_rev.iloc[0]['revenue']:,.0f})
  • Top pizza (revenue)  : {top_pizza}
  • Lowest pizza         : {bottom_pizza}
  • Total pizza varieties: {pizza_summary.shape[0]}
""")

print("All charts saved to the images/ folder.")
print("Analysis complete!")
