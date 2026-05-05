import sqlite3
import os

db_path = 'C:\\Users\\Lenovo\\Desktop\\TRADEAI_V1\\tradeai_backend\\db.sqlite3'
print(f"Checking database at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM websocketApp_webhookdetails LIMIT 1;")
    rows = cursor.fetchall()
    print("Successfully queried table.")
    print("Rows:", rows)
    conn.close()
except Exception as e:
    print(f"Error: {e}")
