
import os
import sqlite3

db_path = os.path.join(os.getcwd(), 'instance', 'comrec.db')
print(f"Path: {db_path}")

if not os.path.exists(db_path):
    print("DB missing.")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [t[0] for t in cursor.fetchall()]
    print(f"Tables: {tables}")
    
    for table in tables:
        try:
            cursor.execute(f"SELECT count(*) FROM \"{table}\"")
            count = cursor.fetchone()[0]
            print(f"Table '{table}': {count} rows")
            
            if table == 'users':
                cursor.execute("SELECT username FROM users LIMIT 5")
                print("Users sample:", cursor.fetchall())
        except Exception as e:
            print(f"Error reading {table}: {e}")
            
    conn.close()
