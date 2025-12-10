"""
Script de Migração para COMREC v2.0
Atualiza o banco de dados da v1.0 para v2.0
"""

from app import app, db
from models import User, Requisition, Observation
from sqlalchemy import text

def migrate_database():
    """Migra o banco de dados para a versão 2.0"""
    
    with app.app_context():
        print("🔄 Iniciando migração para v2.0...")
        
        # 1. Fazer backup das tabelas existentes
        print("\n📦 Criando backup das tabelas...")
        try:
            # Criar tabelas temporárias de backup
            db.session.execute(text("CREATE TABLE IF NOT EXISTS requisitions_backup AS SELECT * FROM requisitions"))
            db.session.execute(text("CREATE TABLE IF NOT EXISTS users_backup AS SELECT * FROM users"))
            db.session.execute(text("CREATE TABLE IF NOT EXISTS observations_backup AS SELECT * FROM observations"))
            db.session.commit()
            print("✅ Backup criado com sucesso!")
        except Exception as e:
            print(f"⚠️  Aviso: {e}")
        
        # 2. Adicionar novas colunas na tabela User
        print("\n🔧 Atualizando tabela User...")
        try:
            db.session.execute(text("ALTER TABLE users ADD COLUMN is_admin BOOLEAN DEFAULT 0"))
            db.session.commit()
            print("✅ Coluna is_admin adicionada!")
        except Exception as e:
            print(f"⚠️  Coluna is_admin já existe ou erro: {e}")
        
        # Atualizar is_admin para usuários admin
        try:
            db.session.execute(text("UPDATE users SET is_admin = 1 WHERE role = 'admin'"))
            db.session.commit()
            print("✅ Flag is_admin atualizada para admins!")
        except Exception as e:
            print(f"⚠️  Erro ao atualizar is_admin: {e}")
        
        # 3. Adicionar novas colunas na tabela Requisition
        print("\n🔧 Atualizando tabela Requisition...")
        
        # Adicionar nr_requisicao (para COMREC)
        try:
            db.session.execute(text("ALTER TABLE requisitions ADD COLUMN nr_requisicao VARCHAR(100)"))
            db.session.commit()
            print("✅ Coluna nr_requisicao adicionada!")
        except Exception as e:
            print(f"⚠️  Coluna nr_requisicao já existe ou erro: {e}")
        
        # Adicionar nr_os (para TCOE)
        try:
            db.session.execute(text("ALTER TABLE requisitions ADD COLUMN nr_os VARCHAR(100)"))
            db.session.commit()
            print("✅ Coluna nr_os adicionada!")
        except Exception as e:
            print(f"⚠️  Coluna nr_os já existe ou erro: {e}")
        
        # Adicionar timestamps de auditoria
        try:
            db.session.execute(text("ALTER TABLE requisitions ADD COLUMN tsre_viewed_at DATETIME"))
            db.session.commit()
            print("✅ Coluna tsre_viewed_at adicionada!")
        except Exception as e:
            print(f"⚠️  Coluna tsre_viewed_at já existe ou erro: {e}")
        
        try:
            db.session.execute(text("ALTER TABLE requisitions ADD COLUMN user_viewed_feedback_at DATETIME"))
            db.session.commit()
            print("✅ Coluna user_viewed_feedback_at adicionada!")
        except Exception as e:
            print(f"⚠️  Coluna user_viewed_feedback_at já existe ou erro: {e}")
        
        # Migrar dados de nr_requisicao_os para campos separados
        print("\n🔄 Migrando dados de nr_requisicao_os...")
        try:
            # Para TCOE, copiar para nr_os
            db.session.execute(text("""
                UPDATE requisitions 
                SET nr_os = nr_requisicao_os 
                WHERE user_id IN (SELECT id FROM users WHERE emissor_type = 'TCOE')
                AND nr_requisicao_os IS NOT NULL
            """))
            
            # Para COMREC, copiar para nr_requisicao
            db.session.execute(text("""
                UPDATE requisitions 
                SET nr_requisicao = nr_requisicao_os 
                WHERE user_id IN (SELECT id FROM users WHERE emissor_type LIKE 'COMREC%')
                AND nr_requisicao_os IS NOT NULL
            """))
            
            db.session.commit()
            print("✅ Dados migrados com sucesso!")
        except Exception as e:
            print(f"⚠️  Erro ao migrar dados: {e}")
        
        # 4. Adicionar nova coluna na tabela Observation
        print("\n🔧 Atualizando tabela Observation...")
        try:
            db.session.execute(text("ALTER TABLE observations ADD COLUMN read_by_emissor BOOLEAN DEFAULT 0"))
            db.session.commit()
            print("✅ Coluna read_by_emissor adicionada!")
        except Exception as e:
            print(f"⚠️  Coluna read_by_emissor já existe ou erro: {e}")
        
        # Marcar observações antigas como lidas
        try:
            db.session.execute(text("UPDATE observations SET read_by_emissor = 1 WHERE user_id IN (SELECT id FROM users WHERE role = 'emissor')"))
            db.session.commit()
            print("✅ Observações antigas marcadas como lidas!")
        except Exception as e:
            print(f"⚠️  Erro ao atualizar observações: {e}")
        
        # 5. Atualizar usernames (remover underlines)
        print("\n🔧 Atualizando usernames...")
        username_mappings = {
            'comrec_a': 'comreca',
            'comrec_b': 'comrecb',
            'comrec_c': 'comrecc',
            'comrec_d': 'comrecd',
            'comrec_sss': 'comrecsss'
        }
        
        for old_username, new_username in username_mappings.items():
            try:
                user = User.query.filter_by(username=old_username).first()
                if user:
                    user.username = new_username
                    db.session.commit()
                    print(f"✅ Username atualizado: {old_username} -> {new_username}")
            except Exception as e:
                print(f"⚠️  Erro ao atualizar {old_username}: {e}")
        
        print("\n✅ Migração concluída com sucesso!")
        print("\n📊 Estatísticas:")
        print(f"   - Total de usuários: {User.query.count()}")
        print(f"   - Total de requisições: {Requisition.query.count()}")
        print(f"   - Total de observações: {Observation.query.count()}")
        
        print("\n⚠️  IMPORTANTE:")
        print("   - Tabelas de backup criadas: requisitions_backup, users_backup, observations_backup")
        print("   - Teste o sistema antes de remover os backups")
        print("   - Para remover backups, use: DROP TABLE requisitions_backup;")

if __name__ == '__main__':
    migrate_database()
