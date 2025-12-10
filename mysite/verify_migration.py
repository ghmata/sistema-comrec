"""
Script de Verificação: Confirmar que a coluna tipo_os foi adicionada
"""

from app import app, db
from sqlalchemy import inspect

def verify_migration():
    """Verifica se a coluna tipo_os existe na tabela requisitions"""
    with app.app_context():
        inspector = inspect(db.engine)
        columns = inspector.get_columns('requisitions')
        
        print("\n" + "="*80)
        print("🔍 VERIFICAÇÃO DE MIGRAÇÃO - Coluna tipo_os")
        print("="*80 + "\n")
        
        print("Colunas na tabela 'requisitions':")
        print("-" * 80)
        
        tipo_os_found = False
        for col in columns:
            marker = "✅" if col['name'] == 'tipo_os' else "  "
            print(f"{marker} {col['name']:<30} {str(col['type']):<20}")
            if col['name'] == 'tipo_os':
                tipo_os_found = True
        
        print("-" * 80)
        
        if tipo_os_found:
            print("\n✅ SUCESSO! Coluna 'tipo_os' encontrada no banco de dados!")
            print("   O sistema está pronto para usar o campo Tipo de OS.")
        else:
            print("\n❌ ERRO! Coluna 'tipo_os' NÃO foi encontrada!")
            print("   Execute novamente: python mysite\\migrate_tipo_os.py")
        
        print("\n" + "="*80 + "\n")
        
        return tipo_os_found

if __name__ == '__main__':
    verify_migration()
