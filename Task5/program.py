from pathlib import Path
import pandas as pd

base_dir = Path(__file__).resolve().parent
data_dir = base_dir / "data"

csv_files = sorted(data_dir.glob("orders_2024_*.csv"))
df_orders = pd.concat((pd.read_csv(f) for f in csv_files), ignore_index=True)

df_records = pd.read_json(data_dir / "events_records.json")
df_lines = pd.read_json(data_dir / "events_lines.json", lines=True)
df_events = pd.concat([df_records, df_lines], ignore_index=True)

orders_dups = df_orders.duplicated().sum()
events_dups = df_events.duplicated().sum()

print("1. Найти количество дублирующихся строк в заказах и событиях.")

print(f"Дубликаты в заказах (df_orders): {orders_dups}")
print(f"Дубликаты в событиях (df_events): {events_dups}\n")

orders_rows_before = len(df_orders)
orders_mem_before = df_orders.memory_usage(deep=True).sum()

events_rows_before = len(df_events)
events_mem_before = df_events.memory_usage(deep=True).sum()

df_orders_clean = df_orders.drop_duplicates()
df_events_clean = df_events.drop_duplicates()

orders_rows_after = len(df_orders_clean)
orders_mem_after = df_orders_clean.memory_usage(deep=True).sum()

events_rows_after = len(df_events_clean)
events_mem_after = df_events_clean.memory_usage(deep=True).sum()

print("2. Удалить дубликаты и сравнить размер таблиц до и после.")
print(
    f"Заказы (строк):  ДО = {orders_rows_before}, ПОСЛЕ = {orders_rows_after}"
)
print(
    f"Заказы (память): ДО = {orders_mem_before} байт, ПОСЛЕ ="
    f" {orders_mem_after} байт"
)
print(
    f"События (строк):  ДО = {events_rows_before}, ПОСЛЕ = {events_rows_after}"
)
print(
    f"События (память): ДО = {events_mem_before} байт, ПОСЛЕ ="
    f" {events_mem_after} байт\n"
)

orders_rows_pct = (1 - orders_rows_after / orders_rows_before) * 100
orders_mem_pct = (1 - orders_mem_after / orders_mem_before) * 100

events_rows_pct = (1 - events_rows_after / events_rows_before) * 100
events_mem_pct = (1 - events_mem_after / events_mem_before) * 100

print("3. Оценить, на сколько процентов уменьшился размер.")
print(f"Заказы:  строк меньше на {orders_rows_pct:.2f}%, памяти меньше на {orders_mem_pct:.2f}%")
print(f"События: строк меньше на {events_rows_pct:.2f}%, памяти меньше на {events_mem_pct:.2f}%")
