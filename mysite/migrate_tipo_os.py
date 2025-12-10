"""
Script de Migração: Adicionar campo tipo_os na tabela Requisition

Execute este script para adicionar a nova coluna tipo_os ao banco de dados existente.
"""

from app import app, db
from models import Requisition

def migrate_database():
    """Adiciona coluna tipo_os à tabela requisitions"""
    with app.app_context():
        try:
            # Tentar adicionar a coluna (SQLite)
            with db.engine.connect() as conn:
                conn.execute(db.text("ALTER TABLE requisitions ADD COLUMN tipo_os VARCHAR(50)"))
                conn.commit()
            
            print("✅ Coluna 'tipo_os' adicionada com sucesso!")
            print("   Tipo: VARCHAR(50)")
            print("   Valores permitidos: 'Conclusão', 'Cancelamento', 'Alienável'")
            
        except Exception as e:
            if "duplicate column name" in str(e).lower() or "already exists" in str(e).lower():
                print("ℹ️  Coluna 'tipo_os' já existe no banco de dados.")
            else:
                print(f"❌ Erro ao adicionar coluna: {e}")
                raise

if __name__ == '__main__':
    print("\n" + "="*80)
    print("🔧 MIGRAÇÃO DE BANCO DE DADOS - Campo tipo_os")
    print("="*80 + "\n")
    
    migrate_database()
    
    print("\n" + "="*80)
    print("✅ Migração concluída!")
    print("="*80 + "\n")
