"""
CÓDIGO DE TESTE - VERIFICAÇÃO DAS CORREÇÕES
============================================

Execute este script para verificar se as correções estão funcionando corretamente.
"""

from app import app, db, normalize_status
from models import Requisition, Observation, User
from sqlalchemy import func

def test_bug_fixes():
    """Testa as correções implementadas"""
    
    with app.app_context():
        print("=" * 60)
        print("🧪 TESTE DAS CORREÇÕES DE BUGS")
        print("=" * 60)
        
        # ===== TESTE 1: Normalização de Status =====
        print("\n📝 TESTE 1: Função normalize_status()")
        print("-" * 60)
        
        test_cases = [
            "Pendente",
            "pendente",
            "PENDENTE",
            " Pendente ",
            "Com Problema",
            "com problema",
            "COM PROBLEMA",
            "Com Problemas",  # Variação comum
            " Com Problema ",
            "Recebido",
            "recebido",
            "RECEBIDO",
        ]
        
        for test in test_cases:
            normalized = normalize_status(test)
            status = "✅" if normalized else "❌"
            print(f"{status} '{test}' → '{normalized}'")
        
        # ===== TESTE 2: Contadores =====
        print("\n\n📊 TESTE 2: Contadores de Status")
        print("-" * 60)
        
        # Contar usando comparação case-insensitive
        pendentes = Requisition.query.filter(
            func.lower(Requisition.status) == 'pendente'
        ).count()
        
        recebidos = Requisition.query.filter(
            func.lower(Requisition.status) == 'recebido'
        ).count()
        
        com_problema = Requisition.query.filter(
            func.lower(Requisition.status) == 'com problema'
        ).count()
        
        print(f"✅ Pendentes: {pendentes}")
        print(f"✅ Recebidos: {recebidos}")
        print(f"✅ Com Problema: {com_problema}")
        print(f"✅ TOTAL: {pendentes + recebidos + com_problema}")
        
        # Verificar se há variações de case
        print("\n🔍 Verificando variações de case no banco...")
        all_statuses = db.session.query(Requisition.status).distinct().all()
        unique_statuses = [s[0] for s in all_statuses]
        
        expected = ['Pendente', 'Recebido', 'Com Problema']
        unexpected = [s for s in unique_statuses if s not in expected]
        
        if unexpected:
            print(f"⚠️  ATENÇÃO: Encontradas variações inesperadas: {unexpected}")
            print("   Execute novamente: python fix_status_normalization.py")
        else:
            print("✅ Todos os status estão padronizados corretamente!")
        
        # ===== TESTE 3: Notificações Automáticas =====
        print("\n\n🔔 TESTE 3: Notificações Automáticas")
        print("-" * 60)
        
        # Buscar requisições "Com Problema"
        problem_reqs = Requisition.query.filter(
            func.lower(Requisition.status) == 'com problema'
        ).all()
        
        if problem_reqs:
            print(f"✅ Encontradas {len(problem_reqs)} requisições 'Com Problema'")
            
            for req in problem_reqs[:3]:  # Mostrar apenas as 3 primeiras
                # Verificar se há observações não lidas pelo emissor
                unread_obs = [
                    obs for obs in req.observations 
                    if not obs.read_by_emissor and obs.author.role == 'tsre'
                ]
                
                print(f"\n  Requisição #{req.id} ({req.pn}):")
                print(f"    - Emissor: {req.creator.get_display_name()}")
                print(f"    - Total de observações: {len(req.observations)}")
                print(f"    - Não lidas pelo emissor: {len(unread_obs)}")
                
                if unread_obs:
                    print(f"    ✅ Notificação ativa (bolinha vermelha)")
                    for obs in unread_obs:
                        preview = obs.message[:50] + "..." if len(obs.message) > 50 else obs.message
                        print(f"       - \"{preview}\"")
                else:
                    print(f"    ℹ️  Sem notificações pendentes")
        else:
            print("ℹ️  Nenhuma requisição 'Com Problema' encontrada no momento")
        
        # ===== TESTE 4: Simulação de Mudança de Status =====
        print("\n\n🎭 TESTE 4: Simulação de Mudança de Status")
        print("-" * 60)
        print("Para testar a criação automática de notificação:")
        print("1. Faça login como TSRE")
        print("2. Abra uma requisição com status 'Pendente' ou 'Recebido'")
        print("3. Altere o status para 'Com Problema'")
        print("4. Faça logout e login como o Emissor daquela requisição")
        print("5. Verifique se aparece a bolinha vermelha de notificação")
        print("6. Abra a requisição e verifique a mensagem automática:")
        print("   '⚠️ Status alterado para Com Problema. Por favor, verifique os detalhes.'")
        
        print("\n" + "=" * 60)
        print("✅ TESTES CONCLUÍDOS")
        print("=" * 60)


if __name__ == '__main__':
    test_bug_fixes()
