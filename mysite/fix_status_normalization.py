"""
Script de Migração: Normalização de Status
============================================

Este script corrige registros existentes no banco de dados que possam ter
status com variações de case (maiúsculas/minúsculas) ou espaços extras.

BUG FIX 1: Garante que todos os status no banco estejam padronizados como:
- "Pendente"
- "Recebido"
- "Com Problema"

Execute este script UMA VEZ após aplicar as correções no app.py.
"""

from app import app, db
from models import Requisition
from sqlalchemy import func

def normalize_status_value(status_input):
    """Normaliza o status para o formato correto"""
    if not status_input:
        return 'Pendente'  # Default
    
    status_clean = status_input.strip().lower()
    
    status_map = {
        'pendente': 'Pendente',
        'recebido': 'Recebido',
        'com problema': 'Com Problema',
        'com problemas': 'Com Problema',
    }
    
    return status_map.get(status_clean, 'Pendente')


def fix_status_normalization():
    """Corrige todos os status no banco de dados"""
    with app.app_context():
        print("🔧 Iniciando correção de normalização de status...")
        
        # Buscar todas as requisições
        all_requisitions = Requisition.query.all()
        
        corrected_count = 0
        
        for req in all_requisitions:
            old_status = req.status
            normalized_status = normalize_status_value(old_status)
            
            if old_status != normalized_status:
                print(f"  ✓ Requisição #{req.id}: '{old_status}' → '{normalized_status}'")
                req.status = normalized_status
                corrected_count += 1
        
        if corrected_count > 0:
            db.session.commit()
            print(f"\n✅ {corrected_count} registro(s) corrigido(s) com sucesso!")
        else:
            print("\n✅ Nenhuma correção necessária. Todos os status já estão normalizados.")
        
        # Exibir estatísticas
        print("\n📊 Estatísticas atuais:")
        pendentes = Requisition.query.filter(
            func.lower(Requisition.status) == 'pendente'
        ).count()
        recebidos = Requisition.query.filter(
            func.lower(Requisition.status) == 'recebido'
        ).count()
        com_problema = Requisition.query.filter(
            func.lower(Requisition.status) == 'com problema'
        ).count()
        
        print(f"  - Pendentes: {pendentes}")
        print(f"  - Recebidos: {recebidos}")
        print(f"  - Com Problema: {com_problema}")
        print(f"  - TOTAL: {pendentes + recebidos + com_problema}")


if __name__ == '__main__':
    fix_status_normalization()
