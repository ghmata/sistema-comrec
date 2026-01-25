
import sqlite3
import os
from datetime import datetime

db_path = os.path.join(os.getcwd(), 'instance', 'comrec.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("Applying schema fixes to existing database...")

# 1. Fix Users table
print("Updating 'users' table...")
try:
    # Check if columns exist first to avoid error
    cursor.execute("PRAGMA table_info(users)")
    columns = [c[1] for c in cursor.fetchall()]
    
    if 'full_name' not in columns:
        print("Adding 'full_name' column...")
        cursor.execute("ALTER TABLE users ADD COLUMN full_name VARCHAR(150)")
        
    if 'active' not in columns:
        print("Adding 'active' column...")
        cursor.execute("ALTER TABLE users ADD COLUMN active BOOLEAN DEFAULT 1")
        # Update existing users to be active
        cursor.execute("UPDATE users SET active = 1 WHERE active IS NULL")
        
except Exception as e:
    print(f"Error updating users: {e}")

# 2. Fix Requisitions table
print("Updating 'requisitions' table...")
try:
    cursor.execute("PRAGMA table_info(requisitions)")
    columns = [c[1] for c in cursor.fetchall()]
    
    if 'last_modified_at' not in columns:
        print("Adding 'last_modified_at' column...")
        # Add as nullable first or with default
        cursor.execute("ALTER TABLE requisitions ADD COLUMN last_modified_at DATETIME")
        # Populate with data_criacao for existing records
        print("Populating 'last_modified_at' with 'data_criacao'...")
        cursor.execute("UPDATE requisitions SET last_modified_at = data_criacao WHERE last_modified_at IS NULL")
        # Fallback if data_criacao is null (unlikely but safe)
        cursor.execute(f"UPDATE requisitions SET last_modified_at = '{datetime.now()}' WHERE last_modified_at IS NULL")
        
    if 'creator_emissor_type_override' not in columns:
        print("Adding 'creator_emissor_type_override' column...")
        cursor.execute("ALTER TABLE requisitions ADD COLUMN creator_emissor_type_override VARCHAR(50)")

except Exception as e:
    print(f"Error updating requisitions: {e}")

conn.commit()
conn.close()
print("Schema update completed successfully!")
