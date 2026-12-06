import sqlite3

DB = r"C:\Users\laipt\Documents\rinconada-floodwatch\.flet\storage\data\floodwatch.db"

conn = sqlite3.connect(DB)
rows = conn.execute(
    "SELECT id, username, full_name, role, is_active FROM users ORDER BY id"
).fetchall()

if not rows:
    print("No users found. Register an account in the app first.")
for r in rows:
    print(r)
conn.close()