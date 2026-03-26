import sqlite3
import pandas as pd

conn = sqlite3.connect("instance/volunteer_system.db")

df_users = pd.read_sql_query("SELECT * FROM users", conn)
df_events = pd.read_sql_query("SELECT * FROM events", conn)
df_attendance = pd.read_sql_query("SELECT * FROM attendance", conn)


df_users.to_csv("exported_data.csv", index=False)
df_events.to_csv("exported_events.csv", index=False)
df_attendance.to_csv("exported_attendance.csv", index=False)

conn.close()
