from pathlib import Path
import pandas as pd

base_dir = Path(__file__).resolve().parent
data_dir = base_dir / "data"

df_records = pd.read_json(data_dir / "events_records.json")
# В event_lines НЕ добавлять запятые и []
df_lines = pd.read_json(data_dir / "events_lines.json", lines=True)
df_events = pd.concat([df_records, df_lines], ignore_index=True)

df_events["event_time"] = pd.to_datetime(df_events["event_time"])
events_ts = df_events.set_index("event_time").sort_index()

events_hourly_count = (
    events_ts.resample("h")["event_id"].count().to_frame("events_count")
)
print("1. Построить часовую агрегированную таблицу по событиям: количество событий в час.")
print(events_hourly_count.head(10), "\n")

events_hourly_count["events_rolling_3h"] = (
    events_hourly_count["events_count"].rolling(window=3, min_periods=1).sum()
)
print("2. Добавить 3‑часовое скользящее окно по количеству событий.")
print(events_hourly_count.head(10), "\n")

user_hourly_events = (
    events_ts.groupby("user_id")
    .resample("h")["event_id"]
    .count()
    .reset_index(name="events_count")
)
top_user_hour = user_hourly_events.sort_values(
    by="events_count", ascending=False
).iloc[0]

print("3. Найти пользователя, у которого в течение одного часа было больше всего событий.")

print(f"ID пользователя:   {int(top_user_hour['user_id'])}")
print(f"Часовой интервал:  {top_user_hour['event_time']}")
print(f"Количество событий: {int(top_user_hour['events_count'])}")
