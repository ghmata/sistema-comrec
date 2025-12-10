"""
Script para aplicar as alterações do banco de dados para v2.1
Adiciona colunas Lote e Data de Validade
"""

from app import app, db
from sqlalchemy import text

def apply_v21_updates():
    """Aplica as atualizações da versão 2.1 no banco de dados"""
    
    with app.app_context():
        print("🔄 Aplicando atualizações v2.1...")
        
        try:
            # Adicionar coluna Lote
            print("\n📝 Adicionando coluna 'lote'...")
            db.session.execute(text("ALTER TABLE requisitions ADD COLUMN lote VARCHAR(100)"))
            db.session.commit()
            print("✅ Coluna 'lote' adicionada com sucesso!")
        except Exception as e:
            if "duplicate column name" in str(e).lower():
                print("⚠️  Coluna 'lote' já existe!")
            else:
                print(f"❌ Erro ao adicionar coluna 'lote': {e}")
                db.session.rollback()
        
        try:
            # Adicionar coluna Data de Validade
            print("\n📝 Adicionando coluna 'data_validade'...")
            db.session.execute(text("ALTER TABLE requisitions ADD COLUMN data_validade DATE"))
            db.session.commit()
            print("✅ Coluna 'data_validade' adicionada com sucesso!")
        except Exception as e:
            if "duplicate column name" in str(e).lower():
                print("⚠️  Coluna 'data_validade' já existe!")
            else:
                print(f"❌ Erro ao adicionar coluna 'data_validade': {e}")
                db.session.rollback()
        
        print("\n✅ Atualizações v2.1 aplicadas com sucesso!")
        print("\n📊 Estrutura da tabela requisitions:")
        
        # Mostrar estrutura da tabela
        result = db.session.execute(text("PRAGMA table_info(requisitions)"))
        for row in result:
            print(f"   - {row[1]} ({row[2]})")

if __name__ == '__main__':
    apply_v21_updates()
