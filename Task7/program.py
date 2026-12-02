from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

base_dir = Path(__file__).resolve().parent
data_dir = base_dir / "data"

orders_files = [
    data_dir / "orders_2024_01.csv",
    data_dir / "orders_2024_02.csv",
    data_dir / "orders_2024_03.csv",
]

df_orders = pd.concat([pd.read_csv(f) for f in orders_files], ignore_index=True)
df_orders["order_datetime"] = pd.to_datetime(df_orders["order_datetime"])
df_orders["revenue"] = df_orders["price"] * df_orders["quantity"]

print("1. Построить histogram для quantity.")

plt.figure(figsize=(8, 5))
sns.histplot(data=df_orders, x="quantity", discrete=True, kde=False)
plt.title("Распределение количества единиц товара в заказе (quantity)")
plt.xlabel("Количество единиц (quantity)")
plt.ylabel("Частота (число позиций)")
plt.grid(axis="y", linestyle="--", alpha=0.6)
plt.tight_layout()
plt.show()

print("Гистограмма для quantity построена.\n")

median_qty = df_orders["quantity"].median()
mean_qty = df_orders["quantity"].mean()

print("2. Найти медиану и среднее quantity.")

print(f"Медиана quantity: {median_qty:.2f}")
print(f"Среднее quantity: {mean_qty:.2f}\n")

df_orders["weekday"] = df_orders["order_datetime"].dt.day_name()

days_order = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

print("3. Построить countplot по weekday .")

plt.figure(figsize=(9, 5))
sns.countplot(data=df_orders, x="weekday", order=days_order)
plt.title("Количество заказов по дням недели (weekday)")
plt.xlabel("День недели")
plt.ylabel("Количество заказов")
plt.xticks(rotation=30)
plt.grid(axis="y", linestyle="--", alpha=0.6)
plt.tight_layout()
plt.show()

print("График countplot по weekday построен.\n")

weekday_counts = df_orders["weekday"].value_counts()
top_weekday = weekday_counts.idxmax()
top_weekday_count = weekday_counts.max()

print("4. Найти день недели с наибольшим количеством заказов.")
print(f"День с наибольшим числом заказов: {top_weekday} (заказов: {top_weekday_count})\n")

print("5. Сформулировать аналитический вывод.")
print(
    f"1. Распределение объема позиций: среднее количество товаров в позиции: ({mean_qty:.2f}) "
    f"то что у медианы ({median_qty:.2f}) — обычно покупатель приобретает от 1-3 товара. "
    "Крупные оптовые заказы носят единичный характер и не почти не создают перекоса.\n"
    
    f"2. Недельная активность (пик покупательной способности): {top_weekday} "
    f"Итого: ({top_weekday_count} заказов). Имеет смысл делать рассылки и увеличить запас товаров."
)
