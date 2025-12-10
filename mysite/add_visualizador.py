"""
Script para adicionar o usuário Visualizador ao banco de dados
"""

from app import app, db
from models import User

def add_visualizador():
    """Adiciona o usuário visualizador ao banco de dados"""
    
    with app.app_context():
        print("🔄 Adicionando usuário Visualizador...")
        
        # Verificar se já existe
        existing = User.query.filter_by(username='visualizador').first()
        
        if existing:
            print("⚠️  Usuário 'visualizador' já existe!")
            print(f"   - Username: {existing.username}")
            print(f"   - Role: {existing.role}")
            print(f"   - Display Name: {existing.get_display_name()}")
            return
        
        # Criar novo usuário
        visualizador = User(
            username='visualizador',
            role='visualizador',
            emissor_type=None,
            is_admin=False
        )
        visualizador.set_password('123')
        
        db.session.add(visualizador)
        db.session.commit()
        
        print("✅ Usuário 'visualizador' criado com sucesso!")
        print(f"   - Username: visualizador")
        print(f"   - Password: 123")
        print(f"   - Role: visualizador")
        print(f"   - Display Name: {visualizador.get_display_name()}")
        print(f"   - ID: {visualizador.id}")
        
        print("\n📊 Total de usuários no sistema:")
        users = User.query.all()
        for user in users:
            print(f"   - {user.username} ({user.role})")

if __name__ == '__main__':
    add_visualizador()
