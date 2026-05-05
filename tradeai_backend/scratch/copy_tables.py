import sqlite3

src_db = r'C:\Users\Lenovo\Desktop\TRADEAI_V1\tradeai_backend\db.sqlite3'
dst_db = r'C:\Users\Lenovo\Desktop\TRADEAI_V1\tradeai_frontend\backend\db.sqlite3'

src_conn = sqlite3.connect(src_db)
dst_conn = sqlite3.connect(dst_db)

src_cursor = src_conn.cursor()
dst_cursor = dst_conn.cursor()

# Get the schemas for websocketApp tables
src_cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='table' AND name LIKE 'websocketApp_%';")
tables = src_cursor.fetchall()

for name, sql in tables:
    print(f"Creating table {name}...")
    try:
        dst_cursor.execute(sql)
    except Exception as e:
        print(f"Failed to create {name}: {e}")

dst_conn.commit()
print("Done creating tables.")

src_conn.close()
dst_conn.close()
