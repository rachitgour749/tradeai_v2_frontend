import sqlite3

db_path = r'C:\Users\Lenovo\Desktop\TRADEAI_V1\tradeai_frontend\backend\db.sqlite3'
print(f"Checking database at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [t[0] for t in cursor.fetchall()]
    print("Tables in frontend backend db:")
    print("websocketApp_webhookdetails exists:", 'websocketApp_webhookdetails' in tables)
    conn.close()
except Exception as e:
    print(f"Error: {e}")
