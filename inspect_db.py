import sqlite3
import os

db_path = "instance/volunteer_system.db"
if not os.path.exists(db_path):
    print(f"File not found: {db_path}")
    db_path = "volunteer_system.db"

print(f"Inspecting: {db_path}")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = [t[0] for t in cursor.fetchall()]

for table in tables:
    print(f"\nTable: {table}")
    cursor.execute(f"PRAGMA table_info({table});")
    columns = cursor.fetchall()
    for col in columns:
        print(f"  Column: {col[1]} ({col[2]})")
    
    cursor.execute(f"PRAGMA foreign_key_list({table});")
    fks = cursor.fetchall()
    for fk in fks:
        print(f"  FK: {fk[3]} -> {fk[2]}({fk[4]})")

conn.close()
