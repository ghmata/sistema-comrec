
import os
import sqlite3

db_path = os.path.join(os.getcwd(), 'instance', 'comrec.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

def get_columns(table):
    cursor.execute(f"PRAGMA table_info({table})")
    return [c[1] for c in cursor.fetchall()]

print("Users columns:", get_columns('users'))
print("Requisitions columns:", get_columns('requisitions'))

# Check data content sample
cursor.execute("SELECT id, username, role, emissor_type FROM users LIMIT 5")
print("\nUsers sample:")
for row in cursor.fetchall():
    print(row)
    
cursor.execute("SELECT id, user_id, status FROM requisitions LIMIT 5")
print("\nRequisitions sample:")
for row in cursor.fetchall():
    print(row)

conn.close()
