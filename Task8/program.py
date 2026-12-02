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
df_orders["order_date"] = df_orders["order_datetime"].dt.date
df_orders["order_hour"] = df_orders["order_datetime"].dt.hour
df_orders["weekday"] = df_orders["order_datetime"].dt.day_name()
df_orders["month"] = df_orders["order_datetime"].dt.month

sheets = pd.read_excel(
    data_dir / "products.xlsx", sheet_name=["products", "categories"]
)

df_full = df_orders.merge(
    sheets["products"], on="product_id", how="left"
).merge(sheets["categories"], on="category_id", how="left")

print("1. Построить распределение price.")

plt.figure(figsize=(8, 4))
sns.histplot(data=df_orders, x="price", kde=True, bins=15)
plt.title("График 1. Распределение цены товаров (price)")
plt.xlabel("Цена (price)")
plt.ylabel("Частота")
plt.grid(axis="y", linestyle="--", alpha=0.6)
plt.tight_layout()
plt.show()

mean_price = df_orders["price"].mean()
median_price = df_orders["price"].median()
print("2. Сравнить среднее и медиану price.")
print(f"Среднее значение (mean): {mean_price:.2f}")
print(f"Медиана (median):        {median_price:.2f}")
print(f"Разница (mean - median): {mean_price - median_price:.2f}\n")

q1 = df_orders["price"].quantile(0.25)
q3 = df_orders["price"].quantile(0.75)
iqr = q3 - q1
lower_bound = q1 - 1.5 * iqr
upper_bound = q3 + 1.5 * iqr
outliers = df_orders[
    (df_orders["price"] < lower_bound) | (df_orders["price"] > upper_bound)
]

print("3. Найти выбросы по price .")
print(f"Q1 = {q1:.2f}, Q3 = {q3:.2f}, IQR = {iqr:.2f}")
print(
    f"Границы нормальных значений: [{max(0, lower_bound):.2f};"
    f" {upper_bound:.2f}]"
)
print(f"Найдено выбросов: {len(outliers)}")
if not outliers.empty:
    print(outliers[["order_id", "product_id", "price", "quantity", "status"]])
print()

plt.figure(figsize=(8, 3))
sns.boxplot(data=df_orders, x="price")
plt.title("График 2. Диаграмма размаха (Boxplot) для выявления выбросов по price")
plt.xlabel("Цена (price)")
plt.grid(axis="x", linestyle="--", alpha=0.6)
plt.tight_layout()
plt.show()

print("4. Объяснить, как выбросы влияют на интерпретацию среднего")
print(
    "Слишком большая разница в цене разных товаров непредсказуемо влияет на среднюю цену."
    f"({mean_price:.2f}) сильно вверх относительно медианы ({median_price:.2f}). "
    "Итог: Средняя цена для асимметричных распределений с выбросами не дает точную картину - корректнее опираться на медиану и IQR.\n"
)

print("5. Написать аналитический вывод.")

print(
    "1. Наблюдение: "
    
    f"среднее ({mean_price:.2f}) заметно превышает медиану ({median_price:.2f}), "
    f"верхние выбросы выше {upper_bound:.2f}.\n"
    "2. Интерпретация: ассортимент включает в себя как массовые и недорогие товары, так и дорогостоящие премиум-товары.\n"
    "3. Следствие: при создании акций или среднего чека нельзя ориентироваться просто на среднюю цену из-за разницы в товарах.\n"
)

print("Аналитика")

table_1 = df_full.groupby("category_name", as_index=False).agg(
    orders_count=("order_id", "count"),
    total_revenue=("revenue", "sum"),
    mean_price=("price", "mean"),
    median_price=("price", "median"),
)
print("Агрегирующая таблица 1. Показатели по категориям товаров")
print(table_1, "\n")

table_2 = df_full.groupby("status", as_index=False).agg(
    orders_count=("order_id", "count"),
    total_revenue=("revenue", "sum"),
    avg_order_value=("revenue", "mean"),
)
print("Агрегирующая таблица 2. Распределение по статусам заказов")
print(table_2, "\n")

table_3 = df_full.groupby(["month", "weekday"], as_index=False).agg(
    orders_count=("order_id", "count"), total_revenue=("revenue", "sum")
)
print("Агрегирующая таблица 3. Динамика по месяцам и дням недели")
print(table_3.head(10), "\n")

plt.figure(figsize=(8, 4))
sns.barplot(data=table_1, x="category_name", y="total_revenue")

plt.title("График 3. Суммарная выручка по категориям товаров")
plt.xlabel("Категория")
plt.ylabel("Выручка")
plt.grid(axis="y", linestyle="--", alpha=0.6)
plt.tight_layout()
plt.show()

plt.figure(figsize=(8, 4))
sns.boxplot(data=df_full, x="status", y="revenue")

plt.title("График 4. Распределение суммы заказа (revenue) по статусам")
plt.xlabel("Статус заказа")
plt.ylabel("Сумма позиции (revenue)")
plt.grid(axis="y", linestyle="--", alpha=0.6)
plt.tight_layout()
plt.show()

top_cat = table_1.sort_values(by="total_revenue", ascending=False).iloc[0]
paid_share = (
    (df_orders["status"] == "paid").mean() * 100
)

print("Аналитические выводы \n")

print(
    f"Вывод 1. Ценовая асимметрия \n"
    
    f"1. Наблюдение:    средняя цена ({mean_price:.2f}) выше медианной ({median_price:.2f}), на boxplot зафиксированы верхние выбросы.\n"

)

print(
    f"Вывод 2. Вклад категорий в выручку \n"
    f"1. Наблюдение:    категория {top_cat['category_name']} лидирует по суммарной выручке ({top_cat['total_revenue']:.2f}). \n"
    f"2. Следствие:     больше всего влияет на оборот: {top_cat['category_name']}. \n"
)

print(
    f"Вывод 3. Конверсия в оплату и потери от отмен\n"
    
    f"1. Доля успешно оплаченных заказов (то есть paid) составляет {paid_share:.1f}%, остальная часть это cancelled и refunded.\n"
)



