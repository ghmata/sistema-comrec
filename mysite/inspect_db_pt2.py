
import os
import sqlite3
import sys

sys.stdout = open('db_inspection_output_pt2.txt', 'w', encoding='utf-8')

db_path = os.path.join(os.getcwd(), 'instance', 'comrec.db')
try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    def get_columns(table):
        cursor.execute(f"PRAGMA table_info({table})")
        return [c[1] for c in cursor.fetchall()]

    params = ['observations', 'material_views']
    for p in params:
        print(f"\nMeasurements for {p}:")
        cols = get_columns(p)
        print(f"Columns: {cols}")
        
    conn.close()
except Exception as e:
    print(f"Error: {e}")
