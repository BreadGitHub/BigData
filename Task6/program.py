from pathlib import Path
import pandas as pd

base_dir = Path(__file__).resolve().parent
data_dir = base_dir / "data"

order_files = [
    data_dir / "orders_2024_01.csv",
    data_dir / "orders_2024_02.csv",
    data_dir / "orders_2024_03.csv",
]
df_orders = pd.concat(
    [pd.read_csv(f, parse_dates=["order_datetime"]) for f in order_files],
    ignore_index=True,
)
df_orders["revenue"] = df_orders["price"] * df_orders["quantity"]

sheets = pd.read_excel(
    data_dir / "products.xlsx", sheet_name=["products", "categories"]
)
df_products = sheets["products"]
df_categories = sheets["categories"]

df_events_records = pd.read_json(
    data_dir / "events_records.json", orient="records"
)
df_events_lines = pd.read_json(data_dir / "events_lines.json", lines=True)
df_events = pd.concat([df_events_records, df_events_lines], ignore_index=True)
df_events["event_time"] = pd.to_datetime(df_events["event_time"])

df_full = df_orders.merge(df_products, on="product_id", how="left").merge(
    df_categories, on="category_id", how="left"
)

pivot_rev = pd.pivot_table(
    df_full,
    values="revenue",
    index="category_name",
    columns="status",
    aggfunc="sum",
    fill_value=0,
)
print("1. Построить pivot_table выручки по category_name × status.")
print(pivot_rev, "\n")

pivot_orders = pd.pivot_table(
    df_full,
    values="order_id",
    index="category_name",
    columns="status",
    aggfunc="count",
    fill_value=0,
)

if "cancelled" not in pivot_orders.columns:
    pivot_orders["cancelled"] = 0

pivot_orders["total_orders"] = pivot_orders.sum(axis=1)
pivot_orders["cancelled_share"] = (
    pivot_orders["cancelled"] / pivot_orders["total_orders"]
).round(4)

print("2. Преобразовать таблицу так, чтобы получить долю отменённых заказов по каждой категории.")
print(pivot_orders, "\n")

pivot_orders["risk_level"] = pd.cut(
    pivot_orders["cancelled_share"],
    bins=[-0.01, 0.15, 0.35, 1.0],
    labels=["низкий", "средний", "высокий"],
)

print("3. Добавить категориальный признак «risk_level» для категории (низкий/средний/высокий риск отмен).")
print(pivot_orders[["cancelled", "total_orders", "cancelled_share", "risk_level"]])
