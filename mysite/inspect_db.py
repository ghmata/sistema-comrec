
import os
import sqlite3

db_path = os.path.join(os.getcwd(), 'instance', 'comrec.db')
print(f"Checking database at: {db_path}")

if not os.path.exists(db_path):
    print("Database file NOT found!")
else:
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print("Tables:", [t[0] for t in tables])
        
        # Check Users
        if ('user',) in tables or ('User',) in tables:
            cursor.execute("SELECT count(*) FROM user")
            print("User count:", cursor.fetchone()[0])
            
            cursor.execute("SELECT id, username, role FROM user LIMIT 5")
            print("Sample users:", cursor.fetchall())
        
        # Check Requisitions
        if ('requisition',) in tables or ('Requisition',) in tables:
            cursor.execute("SELECT count(*) FROM requisition")
            print("Requisition count:", cursor.fetchone()[0])
            
            cursor.execute("SELECT id, pn, status FROM requisition LIMIT 5")
            print("Sample requisitions:", cursor.fetchall())
            
        conn.close()
    except Exception as e:
        print(f"Error reading database: {e}")
