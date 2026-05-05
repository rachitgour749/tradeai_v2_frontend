import sqlite3

db_path = 'C:\\Users\\Lenovo\\Desktop\\TRADEAI_V1\\tradeai_backend\\db.sqlite3'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
try:
    cursor.execute('SELECT * FROM "websocketapp_webhookdetails" LIMIT 1;')
    print("Lowercase quoted works!")
except Exception as e:
    print(f"Error with lowercase quoted: {e}")

try:
    cursor.execute('SELECT * FROM "websocketApp_webhookdetails" LIMIT 1;')
    print("Exact quoted works!")
except Exception as e:
    print(f"Error with exact quoted: {e}")

conn.close()
