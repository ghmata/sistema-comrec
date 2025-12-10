"""
═══════════════════════════════════════════════════════════════════════════════
    CÓDIGO CORRIGIDO - SISTEMA COMREC
    Funções Específicas Solicitadas
═══════════════════════════════════════════════════════════════════════════════

Este arquivo contém APENAS as 3 funções solicitadas com as correções aplicadas:
1. update_status() - Atualiza status com normalização e notificação automática
2. normalize_status() - Função auxiliar para normalização de status
3. Lógica de contadores (implementada nos templates via Jinja2)

NOTA: Este é um arquivo de referência. As correções já foram aplicadas no app.py
"""

from flask import Flask, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Requisition, Observation


# ═══════════════════════════════════════════════════════════════════════════
# FUNÇÃO 1: NORMALIZAÇÃO DE STATUS (Função Auxiliar)
# ═══════════════════════════════════════════════════════════════════════════

def normalize_status(status_input):
    """
    Normaliza o status para garantir consistência.
    Trata case sensitivity e espaços extras.
    
    🐛 BUG FIX 1: Garante que o status seja sempre salvo com a capitalização 
    correta, evitando problemas de contadores zerados devido a variações de case.
    
    Args:
        status_input (str): String do status (pode ter case incorreto, espaços, etc)
    
    Returns:
        str or None: String normalizada ou None se inválido
    
    Exemplos:
        >>> normalize_status("pendente")
        'Pendente'
        
        >>> normalize_status("COM PROBLEMA")
        'Com Problema'
        
        >>> normalize_status(" Recebido ")
        'Recebido'
        
        >>> normalize_status("com problemas")  # Variação comum
        'Com Problema'
    """
    if not status_input:
        return None
    
    # Remover espaços e converter para lowercase para comparação
    # 🔒 PARANOIA: .strip() remove espaços, .lower() normaliza case
    status_clean = status_input.strip().lower()
    
    # Mapa de normalização - ÚNICO PONTO DE VERDADE
    # 🔒 PARANOIA: Todas as variações mapeadas para formato correto
    status_map = {
        'pendente': 'Pendente',
        'recebido': 'Recebido',
        'com problema': 'Com Problema',
        'com problemas': 'Com Problema',  # Variação comum (plural)
    }
    
    # Retorna o status normalizado ou None se não encontrado
    return status_map.get(status_clean)


# ═══════════════════════════════════════════════════════════════════════════
# FUNÇÃO 2: ATUALIZAÇÃO DE STATUS COM NOTIFICAÇÃO AUTOMÁTICA
# ═══════════════════════════════════════════════════════════════════════════

@app.route('/requisition/<int:id>/status', methods=['POST'])
@login_required
def update_status(id):
    """
    Atualizar status da requisição (apenas TSRE).
    
    🐛 CORREÇÕES APLICADAS:
    
    BUG FIX 1 (Contador Zerado):
        - Usa normalize_status() para garantir consistência
        - Status sempre salvo no formato correto: "Pendente", "Recebido", "Com Problema"
        - Elimina problemas de case sensitivity
    
    BUG FIX 2 (Falta de Notificação):
        - Cria automaticamente uma Observation quando status muda para "Com Problema"
        - Emissor recebe notificação (bolinha vermelha) mesmo sem mensagem manual
        - Mensagem do sistema: "⚠️ Status alterado para Com Problema..."
    
    Args:
        id (int): ID da requisição a ser atualizada
    
    Returns:
        redirect: Redireciona para a página de origem
    """
    # Verificar permissões - apenas TSRE pode alterar status
    if current_user.role != 'tsre':
        flash('Apenas TSRE pode alterar o status!', 'danger')
        return redirect(url_for('dashboard'))
    
    # Buscar requisição
    requisition = Requisition.query.get_or_404(id)
    
    # Obter status do formulário
    # 🔒 PARANOIA: .strip() para remover espaços extras
    new_status_raw = request.form.get('status', '').strip()
    
    # ═══════════════════════════════════════════════════════════════════════
    # 🐛 BUG FIX 1: Normalizar status para garantir consistência
    # ═══════════════════════════════════════════════════════════════════════
    new_status = normalize_status(new_status_raw)
    
    if new_status:
        # Salvar status anterior para comparação
        old_status = requisition.status
        
        # Atualizar status com valor normalizado
        # 🔒 GARANTIA: Sempre salva "Pendente", "Recebido" ou "Com Problema"
        requisition.status = new_status
        
        # ═══════════════════════════════════════════════════════════════════
        # 🐛 BUG FIX 2: Criar notificação automática para "Com Problema"
        # ═══════════════════════════════════════════════════════════════════
        if new_status == 'Com Problema' and old_status != 'Com Problema':
            # Criar observação automática do sistema
            system_observation = Observation(
                requisition_id=requisition.id,
                user_id=current_user.id,  # TSRE que alterou o status
                message='⚠️ Status alterado para Com Problema. Por favor, verifique os detalhes.',
                read_by_tsre=True,      # ✅ TSRE já sabe (ela que alterou)
                read_by_emissor=False   # ❌ Emissor precisa ser notificado (bolinha vermelha)
            )
            db.session.add(system_observation)
            
            # 📝 EXPLICAÇÃO:
            # - read_by_tsre=True: TSRE não vê notificação própria
            # - read_by_emissor=False: Emissor vê bolinha vermelha
            # - Quando Emissor abrir a requisição, verá a mensagem automática
        
        # Salvar alterações no banco
        db.session.commit()
        flash(f'Status atualizado para: {new_status}', 'success')
    else:
        # Status inválido (não está no mapa de normalização)
        flash('Status inválido!', 'danger')
    
    # Redirecionar de volta para a página de origem
    if request.form.get('from_detail'):
        return redirect(url_for('requisition_detail', id=id))
    return redirect(url_for('dashboard_tsre'))


# ═══════════════════════════════════════════════════════════════════════════
# FUNÇÃO 3: LÓGICA DE CONTADORES (Implementada nos Templates)
# ═══════════════════════════════════════════════════════════════════════════

"""
🔍 EXPLICAÇÃO: CONTADORES NOS DASHBOARDS

Os contadores são calculados nos TEMPLATES usando Jinja2 filters.
Não há uma função Python específica porque o Flask passa a lista completa
de requisições e o template filtra por status.

═══════════════════════════════════════════════════════════════════════════

TEMPLATE: dashboard_emissor.html (e similares)
LINHAS: 26-27, 34-35, 42-43

CÓDIGO JINJA2:
──────────────

<!-- Contador Pendentes -->
<span class="badge bg-warning text-dark">
    {{ requisitions|selectattr('status', 'equalto', 'Pendente')|list|length }}
</span>

<!-- Contador Recebidos -->
<span class="badge bg-success">
    {{ requisitions|selectattr('status', 'equalto', 'Recebido')|list|length }}
</span>

<!-- Contador Com Problema -->
<span class="badge bg-danger">
    {{ requisitions|selectattr('status', 'equalto', 'Com Problema')|list|length }}
</span>

═══════════════════════════════════════════════════════════════════════════

🐛 POR QUE FUNCIONAVA ANTES?

Antes, o template usava 'equalto' que é CASE-SENSITIVE.
Se o banco tinha "com problema" (minúsculo), o filtro não encontrava.

✅ SOLUÇÃO APLICADA:

Ao invés de mudar TODOS os templates para usar comparação case-insensitive,
garantimos que o BANCO sempre tenha o formato correto via normalize_status().

Isso é mais eficiente porque:
- ✅ Centraliza a lógica no backend
- ✅ Evita erros em múltiplos templates
- ✅ Performance melhor (não normaliza em cada render)
- ✅ Único ponto de manutenção

═══════════════════════════════════════════════════════════════════════════

📊 EXEMPLO EQUIVALENTE EM PYTHON (se fosse necessário):

def get_dashboard_counts(requisitions):
    '''
    Calcula contadores de status para o dashboard.
    
    NOTA: Esta função NÃO é usada no código atual.
    Os contadores são calculados nos templates via Jinja2.
    Este é apenas um exemplo de como seria em Python.
    '''
    counts = {
        'pendente': 0,
        'recebido': 0,
        'com_problema': 0
    }
    
    for req in requisitions:
        # 🔒 PARANOIA: Normalizar antes de comparar
        status_normalized = normalize_status(req.status)
        
        if status_normalized == 'Pendente':
            counts['pendente'] += 1
        elif status_normalized == 'Recebido':
            counts['recebido'] += 1
        elif status_normalized == 'Com Problema':
            counts['com_problema'] += 1
    
    return counts

# Uso (se fosse implementado):
# counts = get_dashboard_counts(requisitions)
# return render_template('dashboard.html', counts=counts)

═══════════════════════════════════════════════════════════════════════════
"""


# ═══════════════════════════════════════════════════════════════════════════
# FUNÇÃO AUXILIAR: VERIFICAR NOTIFICAÇÕES NÃO LIDAS
# ═══════════════════════════════════════════════════════════════════════════

def get_unread_count(requisition, user):
    """
    Conta observações não lidas para um usuário específico.
    
    Esta função já existe implicitamente nos métodos do modelo Requisition:
    - has_unread_observations_by_emissor()
    - has_unread_observations_by_tsre()
    
    Args:
        requisition: Objeto Requisition
        user: Objeto User (current_user)
    
    Returns:
        int: Número de observações não lidas
    
    Exemplo de uso:
        >>> req = Requisition.query.get(1)
        >>> unread = get_unread_count(req, current_user)
        >>> print(f"Você tem {unread} mensagens não lidas")
    """
    if not requisition.observations:
        return 0
    
    unread_count = 0
    
    for obs in requisition.observations:
        # Emissor vê notificações da TSRE que ainda não leu
        if user.role == 'emissor':
            if obs.author.role == 'tsre' and not obs.read_by_emissor:
                unread_count += 1
        
        # TSRE vê notificações do Emissor que ainda não leu
        elif user.role == 'tsre':
            if obs.author.role == 'emissor' and not obs.read_by_tsre:
                unread_count += 1
    
    return unread_count


# ═══════════════════════════════════════════════════════════════════════════
# RESUMO DAS CORREÇÕES
# ═══════════════════════════════════════════════════════════════════════════

"""
✅ GARANTIAS IMPLEMENTADAS:

1. 🔒 NORMALIZAÇÃO DE STATUS:
   - Função normalize_status() centraliza toda a lógica
   - Todas as variações de case são tratadas
   - Status sempre salvo no formato correto
   - .strip() e .lower() usados em TODAS as comparações

2. 🔔 NOTIFICAÇÕES AUTOMÁTICAS:
   - Observation criada automaticamente em mudanças para "Com Problema"
   - Emissor sempre recebe notificação (bolinha vermelha)
   - Mensagem do sistema clara e informativa
   - Flags read_by_* configuradas corretamente

3. 📊 CONTADORES:
   - Templates usam 'equalto' com valores padronizados
   - Banco sempre tem status no formato correto
   - Contadores funcionam sem modificar templates
   - Performance otimizada

═══════════════════════════════════════════════════════════════════════════

📝 ARQUIVOS RELACIONADOS:

- app.py (linhas 34-62): normalize_status()
- app.py (linhas 462-505): update_status()
- models.py (linhas 80-98): has_unread_observations_*()
- templates/dashboard_*.html: Contadores via Jinja2

═══════════════════════════════════════════════════════════════════════════

🚀 DEPLOY:

1. ✅ Código já aplicado em app.py
2. ✅ Script de migração executado (fix_status_normalization.py)
3. ⏳ PRÓXIMO PASSO: Reiniciar servidor Flask
4. ⏳ TESTE: Verificar contadores e notificações

═══════════════════════════════════════════════════════════════════════════
"""
