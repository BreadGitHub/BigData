from pathlib import Path
import pandas as pd

# По обычному Path не ищет
base_dir = Path(__file__).resolve().parent
data_dir = base_dir / "data"

csv_files = sorted(data_dir.glob("orders_2024_*.csv"))
if not csv_files:
    raise FileNotFoundError(
        "Files are not found."
    )

# Задание 1
df_orders = pd.concat((pd.read_csv(f) for f in csv_files), ignore_index=True)
df_orders["revenue"] = df_orders["price"] * df_orders["quantity"]

print("1. Объединить все файлы orders_2024_.csv в один DataFrame")
print(f"Объединено файлов: {len(csv_files)}. Всего строк: {len(df_orders)}")
print(df_orders.head(), "\n")

# Задание 2
df_orders["order_datetime"] = pd.to_datetime(df_orders["order_datetime"])
df_orders["month"] = df_orders["order_datetime"].dt.month

print("2. Преобразовать order_datetime в тип datetime и извлечь месяц в отдельный столбец.")

print(df_orders[["order_id", "order_datetime", "month"]].head(), "\n")

# 3 задание
paid_orders = df_orders[df_orders["status"] == "paid"]
monthly_revenue = (
    paid_orders.groupby("month", as_index=False)["revenue"]
    .sum()
    .rename(columns={"revenue": "total_revenue"})
)

output_path = data_dir / "monthly_revenue.csv"
monthly_revenue.to_csv(output_path, index=False)
print("3. Посчитать выручку по месяцам и сохранить результат в monthly_revenue.csv.")

print(monthly_revenue, "\n")

mem_before = df_orders["status"].memory_usage(deep=True)
df_orders["status"] = df_orders["status"].astype("category")
mem_after = df_orders["status"].memory_usage(deep=True)

# 4 задание
print("4. Задать для status тип category и показать, как меняется потребление памяти.")

print(f"Память (было):  {mem_before} байт")
print(f"Память (стало): {mem_after}  байт")
print(f"Экономия:       {(1 - mem_after / mem_before) * 100:.1f}%\n")

# 5 задание
top_10_users = (
    paid_orders.groupby("user_id")["revenue"]
    .sum()
    .nlargest(10)
    .reset_index()
    .rename(columns={"revenue": "total_revenue"})
)
print("5. Найти топ‑10 пользователей по суммарной выручке.")
print(top_10_users)
