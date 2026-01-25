
import os
import sqlite3
import sys

# Redirect output to file
sys.stdout = open('db_inspection_output.txt', 'w', encoding='utf-8')

db_path = os.path.join(os.getcwd(), 'instance', 'comrec.db')
print(f"Checking database at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    def get_columns(table):
        cursor.execute(f"PRAGMA table_info({table})")
        return [c[1] for c in cursor.fetchall()]

    params = ['users', 'requisitions']
    for p in params:
        print(f"\nMeasurements for {p}:")
        cols = get_columns(p)
        print(f"Columns: {cols}")
        
    print("\nUsers content:")
    cursor.execute("SELECT * FROM users LIMIT 3")
    for r in cursor.fetchall():
        print(r)
        
    conn.close()
except Exception as e:
    print(f"Error: {e}")
