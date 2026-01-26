
import sqlite3
import os
from datetime import datetime

# Caminho do banco no PythonAnywhere (ajustado para o seu path)
db_path = os.path.join('/home/sgmcomrec/comrec/mysite', 'instance', 'comrec.db')

if not os.path.exists(db_path):
    # Tentar path alternativo caso esteja rodando localmente/diferente
    db_path = os.path.join(os.getcwd(), 'instance', 'comrec.db')

print(f"Buscando banco de dados em: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # --- 1. Tabela USERS ---
    print("Verificando tabela 'users'...")
    cursor.execute("PRAGMA table_info(users)")
    cols = [c[1] for c in cursor.fetchall()]
    
    if 'full_name' not in cols:
        print("Adicionando coluna 'full_name' em 'users'")
        cursor.execute("ALTER TABLE users ADD COLUMN full_name VARCHAR(150)")
        
    if 'active' not in cols:
        print("Adicionando coluna 'active' em 'users'")
        cursor.execute("ALTER TABLE users ADD COLUMN active BOOLEAN DEFAULT 1")
    
    # --- 2. Tabela REQUISITIONS ---
    print("Verificando tabela 'requisitions'...")
    cursor.execute("PRAGMA table_info(requisitions)")
    cols = [c[1] for c in cursor.fetchall()]
    
    new_req_cols = [
        ('last_modified_at', 'DATETIME'),
        ('creator_emissor_type_override', 'VARCHAR(50)'),
        ('tsre_viewed_at', 'DATETIME'),
        ('user_viewed_feedback_at', 'DATETIME'),
        ('lote', 'VARCHAR(100)'),
        ('data_validade', 'DATE')
    ]
    
    for col_name, col_type in new_req_cols:
        if col_name not in cols:
            print(f"Adicionando coluna '{col_name}' em 'requisitions'")
            cursor.execute(f"ALTER TABLE requisitions ADD COLUMN {col_name} {col_type}")

    # Popular last_modified_at se tiver sido criada agora
    cursor.execute("UPDATE requisitions SET last_modified_at = data_criacao WHERE last_modified_at IS NULL")

    # --- 3. Tabela OBSERVATIONS ---
    print("Verificando tabela 'observations'...")
    cursor.execute("PRAGMA table_info(observations)")
    cols = [c[1] for c in cursor.fetchall()]
    
    if 'read_by_tsre' not in cols:
        print("Adicionando coluna 'read_by_tsre' em 'observations'")
        cursor.execute("ALTER TABLE observations ADD COLUMN read_by_tsre BOOLEAN DEFAULT 0")
        
    if 'read_by_emissor' not in cols:
        print("Adicionando coluna 'read_by_emissor' em 'observations'")
        cursor.execute("ALTER TABLE observations ADD COLUMN read_by_emissor BOOLEAN DEFAULT 0")

    # --- 4. NOVAS TABELAS ---
    # O SQLAlchemy criaria estas no Reload, mas vamos garantir aqui
    print("Garantindo existência de novas tabelas...")
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS material_views (
        id INTEGER PRIMARY KEY,
        requisition_id INTEGER NOT NULL REFERENCES requisitions(id),
        user_id INTEGER NOT NULL REFERENCES users(id),
        viewed_at DATETIME NOT NULL,
        last_modified_at_view DATETIME NOT NULL,
        UNIQUE(requisition_id, user_id)
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS requisition_history (
        id INTEGER PRIMARY KEY,
        requisition_id INTEGER NOT NULL REFERENCES requisitions(id),
        user_id INTEGER NOT NULL REFERENCES users(id),
        edited_at DATETIME NOT NULL,
        reason TEXT NOT NULL,
        previous_data TEXT
    )
    """)

    conn.commit()
    conn.close()
    print("\n✅ Banco de dados atualizado com sucesso!")

except Exception as e:
    print(f"\n❌ ERRO ao atualizar banco: {e}")
