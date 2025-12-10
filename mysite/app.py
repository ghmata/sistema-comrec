from flask import Flask, render_template, request, redirect, url_for, flash, send_file, make_response
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Requisition, Observation
from datetime import datetime
from fpdf import FPDF
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
import os
import io

app = Flask(__name__)
app.config['SECRET_KEY'] = 'sua-chave-secreta-muito-segura-aqui-12345'

# Configurar caminho absoluto para o banco de dados
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "instance", "comrec.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializar extensões
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


# ==================== FILTROS JINJA2 CUSTOMIZADOS ====================

@app.template_filter('status_equals')
def status_equals_filter(status_value, target_status):
    """
    Filtro Jinja2 para comparação case-insensitive de status.
    
    Uso no template:
        {% if req.status|status_equals('Com Problema') %}
    
    Isso resolve o problema de case sensitivity nos templates.
    """
    if not status_value or not target_status:
        return False
    return status_value.strip().lower() == target_status.strip().lower()


@app.template_filter('count_by_status')
def count_by_status_filter(requisitions, target_status):
    """
    Filtro Jinja2 para contar requisições por status (case-insensitive).
    
    Uso no template:
        {{ requisitions|count_by_status('Com Problema') }}
    
    Substitui: requisitions|selectattr('status', 'equalto', 'Com Problema')|list|length
    """
    if not requisitions:
        return 0
    
    target_lower = target_status.strip().lower()
    count = 0
    
    for req in requisitions:
        if req.status and req.status.strip().lower() == target_lower:
            count += 1
    
    return count


@app.template_filter('filter_by_status')
def filter_by_status_filter(requisitions, target_status):
    """
    Filtro Jinja2 para filtrar requisições por status (case-insensitive).
    
    Uso no template:
        {% set pending_reqs = requisitions|filter_by_status('Pendente') %}
    
    Substitui: requisitions|selectattr('status', 'equalto', 'Pendente')|list
    """
    if not requisitions:
        return []
    
    target_lower = target_status.strip().lower()
    filtered = []
    
    for req in requisitions:
        if req.status and req.status.strip().lower() == target_lower:
            filtered.append(req)
    
    return filtered


@login_manager.user_loader
def load_user(user_id):
    """Carrega usuário para Flask-Login"""
    return User.query.get(int(user_id))


# ==================== FUNÇÕES AUXILIARES ====================

def normalize_status(status_input):
    """
    Normaliza o status para garantir consistência.
    Trata case sensitivity e espaços extras.
    
    BUG FIX 1: Garante que o status seja sempre salvo com a capitalização correta,
    evitando problemas de contadores zerados devido a variações de case.
    
    Args:
        status_input: String do status (pode ter case incorreto, espaços, etc)
    
    Returns:
        String normalizada ou None se inválido
    """
    if not status_input:
        return None
    
    # Remover espaços e converter para lowercase para comparação
    status_clean = status_input.strip().lower()
    
    # Mapa de normalização
    status_map = {
        'pendente': 'Pendente',
        'recebido': 'Recebido',
        'com problema': 'Com Problema',
        'com problemas': 'Com Problema',  # Variação comum
    }
    
    return status_map.get(status_clean)


def get_unread_metrics(user):
    """
    Calcula métricas detalhadas de notificações para um usuário.
    
    LÓGICA UNIVERSAL: Toda mensagem nova gera notificação, independente do status.
    
    Args:
        user: Objeto User (current_user)
    
    Returns:
        dict: {
            'new_requisitions': int,      # Requisições nunca vistas
            'unread_messages': int,       # Mensagens não lidas no chat
            'total_notifications': int,   # Soma total
            'problem_requisitions': int   # Requisições "Com Problema" (apenas para emissor)
        }
    """
    from sqlalchemy import func, and_, or_
    
    metrics = {
        'new_requisitions': 0,
        'unread_messages': 0,
        'total_notifications': 0,
        'problem_requisitions': 0
    }
    
    # ═══════════════════════════════════════════════════════════════════════
    # TSRE: Vê TODAS as requisições do sistema
    # ═══════════════════════════════════════════════════════════════════════
    if user.role == 'tsre':
        # 1. Novas Requisições (nunca visualizadas pela TSRE)
        metrics['new_requisitions'] = Requisition.query.filter(
            Requisition.tsre_viewed_at.is_(None)
        ).count()
        
        # 2. Mensagens Não Lidas (de emissores para TSRE)
        # CRUCIAL: Não filtra por status da requisição!
        metrics['unread_messages'] = Observation.query.filter(
            Observation.read_by_tsre == False,
            Observation.user_id != user.id  # Não contar minhas próprias mensagens
        ).join(Observation.author).filter(
            User.role == 'emissor'  # Apenas mensagens de emissores
        ).count()
        
        metrics['total_notifications'] = metrics['new_requisitions'] + metrics['unread_messages']
    
    # ═══════════════════════════════════════════════════════════════════════
    # EMISSOR: Vê apenas SUAS requisições
    # ═══════════════════════════════════════════════════════════════════════
    elif user.role == 'emissor':
        # 1. Mensagens Não Lidas (de TSRE para este emissor)
        # CRUCIAL: Não filtra por status! Mensagens em "Recebido" ou "Com Problema" contam!
        metrics['unread_messages'] = Observation.query.join(
            Observation.requisition
        ).filter(
            Requisition.user_id == user.id,           # Minhas requisições
            Observation.read_by_emissor == False,     # Não lidas por mim
            Observation.user_id != user.id            # Não contar minhas próprias
        ).join(Observation.author).filter(
            User.role == 'tsre'  # Apenas mensagens da TSRE
        ).count()
        
        # 2. Requisições "Com Problema" (case-insensitive)
        metrics['problem_requisitions'] = Requisition.query.filter(
            Requisition.user_id == user.id,
            func.lower(Requisition.status) == 'com problema'
        ).count()
        
        metrics['total_notifications'] = metrics['unread_messages']
    
    # ═══════════════════════════════════════════════════════════════════════
    # ADMIN e VISUALIZADOR: Apenas métricas gerais
    # ═══════════════════════════════════════════════════════════════════════
    elif user.role in ['admin', 'visualizador']:
        # Não têm notificações pessoais, apenas visualizam dados
        metrics['total_notifications'] = 0
    
    return metrics


def get_unread_requisition_ids(user):
    """
    Retorna um SET de IDs de requisições que possuem mensagens não lidas para o usuário.
    
    PERFORMANCE: Uma única query ao invés de N queries (evita N+1 problem).
    
    Args:
        user: Objeto User (current_user)
    
    Returns:
        set: {1, 5, 7, 12} - IDs das requisições com mensagens não lidas
    
    Uso no template:
        {% if req.id in unread_req_ids %}
            <span class="badge bg-danger">🔴 Nova mensagem</span>
        {% endif %}
    """
    from sqlalchemy import distinct
    
    unread_ids = set()
    
    # ═══════════════════════════════════════════════════════════════════════
    # TSRE: Mensagens de emissores não lidas
    # ═══════════════════════════════════════════════════════════════════════
    if user.role == 'tsre':
        # Query otimizada: Busca apenas os IDs únicos de requisições
        result = db.session.query(distinct(Observation.requisition_id)).filter(
            Observation.read_by_tsre == False,
            Observation.user_id != user.id
        ).join(Observation.author).filter(
            User.role == 'emissor'
        ).all()
        
        unread_ids = {r[0] for r in result}
    
    # ═══════════════════════════════════════════════════════════════════════
    # EMISSOR: Mensagens da TSRE não lidas (apenas SUAS requisições)
    # ═══════════════════════════════════════════════════════════════════════
    elif user.role == 'emissor':
        result = db.session.query(distinct(Observation.requisition_id)).join(
            Observation.requisition
        ).filter(
            Requisition.user_id == user.id,
            Observation.read_by_emissor == False,
            Observation.user_id != user.id
        ).join(Observation.author).filter(
            User.role == 'tsre'
        ).all()
        
        unread_ids = {r[0] for r in result}
    
    # ═══════════════════════════════════════════════════════════════════════
    # ADMIN: Todas as mensagens não lidas do sistema
    # ═══════════════════════════════════════════════════════════════════════
    elif user.role == 'admin':
        # Admin vê TODAS as requisições com mensagens não lidas
        # (de qualquer usuário para qualquer usuário)
        result = db.session.query(distinct(Observation.requisition_id)).filter(
            db.or_(
                Observation.read_by_tsre == False,
                Observation.read_by_emissor == False
            )
        ).all()
        
        unread_ids = {r[0] for r in result}
    
    return unread_ids


def init_database():
    """Inicializa o banco de dados e cria usuários padrão"""
    with app.app_context():
        db.create_all()
        
        # Verificar se já existem usuários
        if User.query.count() == 0:
            # Criar usuários padrão (usernames sem underline)
            users_data = [
                {'username': 'admin', 'password': 'admin', 'role': 'admin', 'emissor_type': None, 'is_admin': True},
                {'username': 'visualizador', 'password': '123', 'role': 'visualizador', 'emissor_type': None, 'is_admin': False},
                {'username': 'tsre', 'password': '123', 'role': 'tsre', 'emissor_type': None, 'is_admin': False},
                {'username': 'comreca', 'password': '123', 'role': 'emissor', 'emissor_type': 'COMREC A', 'is_admin': False},
                {'username': 'comrecb', 'password': '123', 'role': 'emissor', 'emissor_type': 'COMREC B', 'is_admin': False},
                {'username': 'comrecc', 'password': '123', 'role': 'emissor', 'emissor_type': 'COMREC C', 'is_admin': False},
                {'username': 'comrecd', 'password': '123', 'role': 'emissor', 'emissor_type': 'COMREC D', 'is_admin': False},
                {'username': 'comrecsss', 'password': '123', 'role': 'emissor', 'emissor_type': 'COMREC SSS', 'is_admin': False},
                {'username': 'tcoe', 'password': '123', 'role': 'emissor', 'emissor_type': 'TCOE', 'is_admin': False},
            ]
            
            for user_data in users_data:
                user = User(
                    username=user_data['username'],
                    role=user_data['role'],
                    emissor_type=user_data['emissor_type'],
                    is_admin=user_data['is_admin']
                )
                user.set_password(user_data['password'])
                db.session.add(user)
            
            db.session.commit()
            print("✓ Usuários padrão criados com sucesso!")


# ==================== ROTAS DE AUTENTICAÇÃO ====================

@app.route('/')
def index():
    """Redireciona para login ou dashboard"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Página de login"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash(f'Bem-vindo, {user.get_display_name()}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Usuário ou senha inválidos!', 'danger')
    
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    """Logout do usuário"""
    logout_user()
    flash('Você saiu do sistema.', 'info')
    return redirect(url_for('login'))


@app.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Alterar senha do usuário"""
    if request.method == 'POST':
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        # Validações
        if not current_user.check_password(current_password):
            flash('Senha atual incorreta!', 'danger')
        elif new_password != confirm_password:
            flash('As senhas não coincidem!', 'danger')
        elif len(new_password) < 3:
            flash('A nova senha deve ter pelo menos 3 caracteres!', 'danger')
        else:
            current_user.set_password(new_password)
            db.session.commit()
            flash('Senha alterada com sucesso!', 'success')
            return redirect(url_for('dashboard'))
    
    return render_template('change_password.html')


# ==================== ROTAS DE DASHBOARD ====================

@app.route('/dashboard')
@login_required
def dashboard():
    """Redireciona para o dashboard apropriado baseado no role"""
    if current_user.role == 'admin':
        return redirect(url_for('dashboard_admin'))
    elif current_user.role == 'visualizador':
        return redirect(url_for('dashboard_visualizador'))
    elif current_user.role == 'tsre':
        return redirect(url_for('dashboard_tsre'))
    else:  # emissor
        return redirect(url_for('dashboard_emissor'))


@app.route('/dashboard/emissor')
@login_required
def dashboard_emissor():
    """Dashboard para emissores (COMREC e TCOE) com abas"""
    if current_user.role != 'emissor':
        flash('Acesso negado!', 'danger')
        return redirect(url_for('dashboard'))
    
    # NOVA FEATURE: Barra de Pesquisa Avançada
    search_query = request.args.get('q', '').strip()
    search_filter = request.args.get('search_filter', 'geral')  # geral, pn, sn, id_doc
    
    # Query base: apenas requisições do usuário atual
    query = Requisition.query.filter_by(user_id=current_user.id)
    
    # NOVA FEATURE: Filtro de busca avançada (NÃO afeta contadores!)
    if search_query:
        search_pattern = f'%{search_query}%'
        
        if search_filter == 'pn':
            # Busca apenas no PN
            query = query.filter(Requisition.pn.ilike(search_pattern))
        elif search_filter == 'sn':
            # Busca apenas no SN
            query = query.filter(Requisition.sn.ilike(search_pattern))
        elif search_filter == 'id_doc':
            # Busca em Nº Requisição OU Nº OS
            query = query.filter(
                db.or_(
                    Requisition.nr_requisicao.ilike(search_pattern),
                    Requisition.nr_os.ilike(search_pattern)
                )
            )
        else:  # geral (padrão)
            # Busca em TODOS os campos
            query = query.filter(
                db.or_(
                    Requisition.pn.ilike(search_pattern),
                    Requisition.nr_requisicao.ilike(search_pattern),
                    Requisition.nr_os.ilike(search_pattern),
                    Requisition.sn.ilike(search_pattern)
                )
            )
    
    requisitions = query.order_by(Requisition.data_criacao.desc()).all()
    
    # Calcular métricas de notificações
    metrics = get_unread_metrics(current_user)
    
    # Set de IDs com mensagens não lidas (indicador visual)
    unread_req_ids = get_unread_requisition_ids(current_user)
    
    # Marcar observações como lidas quando o emissor visualiza o dashboard
    for req in requisitions:
        if req.has_unread_observations_by_emissor():
            for obs in req.observations:
                if obs.author.role == 'tsre':
                    obs.read_by_emissor = True
            req.user_viewed_feedback_at = datetime.utcnow()
    db.session.commit()
    
    return render_template('dashboard_emissor.html', 
                         requisitions=requisitions,
                         metrics=metrics,
                         unread_req_ids=unread_req_ids,
                         search_query=search_query,
                         search_filter=search_filter)


@app.route('/dashboard/tsre')
@login_required
def dashboard_tsre():
    """Dashboard para TSRE (visualiza todas as requisições) com abas e seleção em massa"""
    if current_user.role != 'tsre':
        flash('Acesso negado!', 'danger')
        return redirect(url_for('dashboard'))
    
    # Filtros
    search_query = request.args.get('q', '').strip()
    search_filter = request.args.get('search_filter', 'geral')  # geral, pn, sn, id_doc
    emissor_filter = request.args.get('emissor', '')
    
    query = Requisition.query
    
    if emissor_filter:
        # Filtrar por emissor_type do criador
        query = query.join(User).filter(User.emissor_type == emissor_filter)
    
    # NOVA FEATURE: Filtro de busca avançada (NÃO afeta contadores!)
    if search_query:
        search_pattern = f'%{search_query}%'
        
        if search_filter == 'pn':
            query = query.filter(Requisition.pn.ilike(search_pattern))
        elif search_filter == 'sn':
            query = query.filter(Requisition.sn.ilike(search_pattern))
        elif search_filter == 'id_doc':
            query = query.filter(
                db.or_(
                    Requisition.nr_requisicao.ilike(search_pattern),
                    Requisition.nr_os.ilike(search_pattern)
                )
            )
        else:  # geral
            query = query.filter(
                db.or_(
                    Requisition.pn.ilike(search_pattern),
                    Requisition.nr_requisicao.ilike(search_pattern),
                    Requisition.nr_os.ilike(search_pattern),
                    Requisition.sn.ilike(search_pattern)
                )
            )
    
    requisitions = query.order_by(Requisition.data_criacao.desc()).all()
    
    # Calcular métricas de notificações ANTES de marcar como visto
    metrics = get_unread_metrics(current_user)
    
    # Set de IDs com mensagens não lidas (indicador visual)
    unread_req_ids = get_unread_requisition_ids(current_user)
    
    # Marcar como visualizado pela TSRE
    for req in requisitions:
        if not req.tsre_viewed_at:
            req.tsre_viewed_at = datetime.utcnow()
    db.session.commit()
    
    # Obter lista de emissores para o filtro
    emissores = db.session.query(User.emissor_type).filter(User.emissor_type.isnot(None)).distinct().all()
    emissores = [e[0] for e in emissores]
    
    return render_template('dashboard_tsre.html', 
                         requisitions=requisitions, 
                         emissores=emissores,
                         emissor_filter=emissor_filter,
                         metrics=metrics,
                         unread_req_ids=unread_req_ids,
                         search_query=search_query,
                         search_filter=search_filter)


@app.route('/dashboard/visualizador')
@login_required
def dashboard_visualizador():
    """Dashboard para Visualizador Global (Read-Only) - vê tudo mas não pode alterar"""
    if current_user.role != 'visualizador':
        flash('Acesso negado!', 'danger')
        return redirect(url_for('dashboard'))
    
    # Filtros
    emissor_filter = request.args.get('emissor', '')
    
    query = Requisition.query
    
    if emissor_filter:
        # Filtrar por emissor_type do criador
        query = query.join(User).filter(User.emissor_type == emissor_filter)
    
    requisitions = query.order_by(Requisition.data_criacao.desc()).all()
    
    # Obter lista de emissores para o filtro
    emissores = db.session.query(User.emissor_type).filter(User.emissor_type.isnot(None)).distinct().all()
    emissores = [e[0] for e in emissores]
    
    return render_template('dashboard_visualizador.html', 
                         requisitions=requisitions, 
                         emissores=emissores,
                         emissor_filter=emissor_filter)


@app.route('/dashboard/admin')
@login_required
def dashboard_admin():
    """Dashboard para administradores com controle de auditoria"""
    if current_user.role != 'admin':
        flash('Acesso negado!', 'danger')
        return redirect(url_for('dashboard'))
    
    # ═══════════════════════════════════════════════════════════════════════
    # NOVA FEATURE: Barra de Pesquisa Avançada
    # ═══════════════════════════════════════════════════════════════════════
    search_query = request.args.get('q', '').strip()
    search_filter = request.args.get('search_filter', 'geral')  # geral, pn, sn, id_doc
    emissor_filter = request.args.get('emissor', '')
    
    # Query base
    query = Requisition.query
    
    # Filtro por emissor
    if emissor_filter:
        query = query.join(User).filter(User.emissor_type == emissor_filter)
    
    # NOVA FEATURE: Filtro de busca avançada (NÃO afeta contadores!)
    if search_query:
        search_pattern = f'%{search_query}%'
        
        if search_filter == 'pn':
            query = query.filter(Requisition.pn.ilike(search_pattern))
        elif search_filter == 'sn':
            query = query.filter(Requisition.sn.ilike(search_pattern))
        elif search_filter == 'id_doc':
            query = query.filter(
                db.or_(
                    Requisition.nr_requisicao.ilike(search_pattern),
                    Requisition.nr_os.ilike(search_pattern)
                )
            )
        else:  # geral
            query = query.filter(
                db.or_(
                    Requisition.pn.ilike(search_pattern),
                    Requisition.nr_requisicao.ilike(search_pattern),
                    Requisition.nr_os.ilike(search_pattern),
                    Requisition.sn.ilike(search_pattern)
                )
            )
    
    requisitions = query.order_by(Requisition.data_criacao.desc()).all()
    
    # Obter lista de emissores para o filtro
    emissores = db.session.query(User.emissor_type).filter(User.emissor_type.isnot(None)).distinct().all()
    emissores = [e[0] for e in emissores]
    
    # ═══════════════════════════════════════════════════════════════════════
    # CORREÇÃO DEFINITIVA: Contadores IDÊNTICOS à TSRE (func.lower)
    # ═══════════════════════════════════════════════════════════════════════
    from sqlalchemy import func
    
    total_requisitions = Requisition.query.count()
    total_users = User.query.count()
    
    # CORREÇÃO: Queries IDÊNTICAS às da TSRE/Emissor
    pending_count = Requisition.query.filter(
        func.lower(Requisition.status) == 'pendente'
    ).count()
    
    received_count = Requisition.query.filter(
        func.lower(Requisition.status) == 'recebido'
    ).count()
    
    # 🔍 DEBUG RIGOROSO: "Cercando o burro" no contador "Com Problema"
    problem_count = Requisition.query.filter(
        func.lower(Requisition.status) == 'com problema'
    ).count()
    
    print(f"\n{'🔴'*40}")
    print(f"🔍 DEBUG ADMIN - CONTADOR 'COM PROBLEMA'")
    print(f"{'🔴'*40}")
    print(f"Query SQL executada:")
    print(f"  Requisition.query.filter(func.lower(Requisition.status) == 'com problema').count()")
    print(f"Resultado: {problem_count}")
    print(f"\n🔍 Verificando TODOS os status no banco (raw):")
    
    all_reqs = Requisition.query.all()
    status_breakdown = {}
    for req in all_reqs:
        status_raw = req.status
        status_lower = status_raw.lower() if status_raw else 'NULL'
        if status_lower not in status_breakdown:
            status_breakdown[status_lower] = []
        status_breakdown[status_lower].append(f"ID:{req.id} Status:'{status_raw}'")
    
    for status_key, reqs_list in status_breakdown.items():
        print(f"\n  Status '{status_key}': {len(reqs_list)} requisições")
        for req_info in reqs_list[:3]:  # Mostra até 3 exemplos
            print(f"    - {req_info}")
    
    print(f"\n🎯 Contagem específica 'com problema':")
    com_problema_reqs = [r for r in all_reqs if r.status and r.status.lower() == 'com problema']
    print(f"  Total encontrado: {len(com_problema_reqs)}")
    if com_problema_reqs:
        print(f"  Exemplos:")
        for req in com_problema_reqs[:5]:
            print(f"    - ID:{req.id} Status:'{req.status}' PN:{req.pn}")
    
    print(f"{'🔴'*40}\n")
    
    # Requisições pendentes que a TSRE ainda não visualizou
    pending_not_viewed = Requisition.query.filter(
        func.lower(Requisition.status) == 'pendente',
        Requisition.tsre_viewed_at.is_(None)
    ).count()
    
    # Requisições "Com Problema" cujas observações o emissor ainda não leu
    problem_not_viewed = Requisition.query.filter(
        func.lower(Requisition.status) == 'com problema',
        Requisition.user_viewed_feedback_at.is_(None)
    ).count()
    
    # Contador de mensagens não lidas (SEM filtro de status!)
    total_unread_messages = Observation.query.filter(
        db.or_(
            Observation.read_by_tsre == False,
            Observation.read_by_emissor == False
        )
    ).count()
    
    # Set de IDs com mensagens não lidas (indicador visual)
    unread_req_ids = get_unread_requisition_ids(current_user)
    
    # 🔍 DEBUG LOG RESUMIDO
    print(f"\n{'='*80}")
    print(f"📊 DASHBOARD ADMIN - {current_user.username}")
    print(f"{'='*80}")
    print(f"Total de requisições: {total_requisitions}")
    print(f"Busca ativa: '{search_query}' (resultados: {len(requisitions)})")
    print(f"Estatísticas por status (case-insensitive):")
    print(f"  - Pendentes: {pending_count}")
    print(f"  - Recebidos: {received_count}")
    print(f"  - Com Problema: {problem_count} ← VERIFICAR SE É 0!")
    print(f"Auditoria:")
    print(f"  - Pendentes não vistas pela TSRE: {pending_not_viewed}")
    print(f"  - Com Problema não vistas pelo Emissor: {problem_not_viewed}")
    print(f"  - Total de mensagens não lidas no sistema: {total_unread_messages}")
    print(f"Requisições com mensagens não lidas: {unread_req_ids}")
    print(f"{'='*80}\n")
    
    return render_template('dashboard_admin.html', 
                         requisitions=requisitions,
                         emissores=emissores,
                         emissor_filter=emissor_filter,
                         search_query=search_query,
                         search_filter=search_filter,
                         total_requisitions=total_requisitions,
                         total_users=total_users,
                         pending_count=pending_count,
                         received_count=received_count,
                         problem_count=problem_count,
                         pending_not_viewed=pending_not_viewed,
                         problem_not_viewed=problem_not_viewed,
                         total_unread_messages=total_unread_messages,
                         unread_req_ids=unread_req_ids)


# ==================== ROTAS DE REQUISIÇÃO ====================

@app.route('/requisition/new', methods=['POST'])
@login_required
def new_requisition():
    """Criar nova requisição (formulário distinto para TCOE vs COMREC)"""
    if current_user.role != 'emissor':
        flash('Apenas emissores podem criar requisições!', 'danger')
        return redirect(url_for('dashboard'))
    
    # Validações
    pn = request.form.get('pn', '').strip()
    sn = request.form.get('sn', '').strip()
    quantidade = request.form.get('quantidade', '').strip()
    ue = request.form.get('ue', '').strip()
    
    # Validações básicas
    if not pn:
        flash('O campo PN é obrigatório!', 'danger')
        return redirect(url_for('dashboard_emissor'))
    
    if not quantidade:
        flash('O campo Quantidade é obrigatório!', 'danger')
        return redirect(url_for('dashboard_emissor'))
    
    if not ue:
        flash('O campo UE é obrigatório!', 'danger')
        return redirect(url_for('dashboard_emissor'))
    
    # Inicializar variável para evitar UnboundLocalError
    data_validade_obj = None
    
    # Validação específica para TCOE
    if current_user.emissor_type == 'TCOE':
        nr_os = request.form.get('nr_os', '').strip()
        tipo_os = request.form.get('tipo_os', '').strip()  # NOVA FEATURE
        
        if not nr_os:
            flash('O campo Nº OS é obrigatório para TCOE!', 'danger')
            return redirect(url_for('dashboard_emissor'))
        if not sn:
            flash('O campo SN é obrigatório para TCOE!', 'danger')
            return redirect(url_for('dashboard_emissor'))
        if not tipo_os:  # NOVA FEATURE: Validação obrigatória
            flash('O campo Tipo de OS é obrigatório para TCOE!', 'danger')
            return redirect(url_for('dashboard_emissor'))
        
        # Criar requisição TCOE
        requisition = Requisition(
            user_id=current_user.id,
            nr_os=nr_os,
            tipo_os=tipo_os,  # NOVA FEATURE
            pn=pn,
            sn=sn,  # Múltiplos SNs
            quantidade=int(quantidade),
            ue=ue,
            ficha_historico=request.form.get('ficha_historico') == 'on',
            status='Pendente'
        )
    else:
        # Validação específica para COMREC
        nr_requisicao = request.form.get('nr_requisicao', '').strip()
        danfe = request.form.get('danfe', '').strip()
        lote = request.form.get('lote', '').strip()
        data_validade = request.form.get('data_validade', '').strip()
        
        if not nr_requisicao:
            flash('O campo Nº Requisição é obrigatório para COMREC!', 'danger')
            return redirect(url_for('dashboard_emissor'))
        if not danfe:
            flash('O campo DANFE é obrigatório para COMREC!', 'danger')
            return redirect(url_for('dashboard_emissor'))
        
        # Validação condicional: Se lote preenchido, data de validade é obrigatória
        if lote and not data_validade:
            flash('Se o Lote for informado, a Data de Validade é obrigatória!', 'danger')
            return redirect(url_for('dashboard_emissor'))
        
        # Processar data de validade
        data_validade_obj = None
        if data_validade:
            try:
                from datetime import datetime as dt
                data_validade_obj = dt.strptime(data_validade, '%Y-%m-%d').date()
            except ValueError:
                flash('Data de Validade inválida!', 'danger')
                return redirect(url_for('dashboard_emissor'))
        
        # Criar requisição COMREC
        requisition = Requisition(
            user_id=current_user.id,
            nr_requisicao=nr_requisicao,
            pn=pn,
            sn=sn if sn else None,  # SN opcional para COMREC
            quantidade=int(quantidade),
            ue=ue,
            danfe=danfe,
            lote=lote if lote else None,
            data_validade=data_validade_obj,
            status='Pendente'
        )
    
    db.session.add(requisition)
    db.session.commit()
    
    # AJUSTE 4: Verificar se lote está vencido e criar observação automática
    if data_validade_obj and data_validade_obj < datetime.now().date():
        # Criar observação automática do sistema
        system_observation = Observation(
            requisition_id=requisition.id,
            user_id=current_user.id,  # Usar o ID do usuário atual como autor
            message='⚠️ ALERTA DO SISTEMA: Item cadastrado com lote vencido.',
            read_by_tsre=False,
            read_by_emissor=True  # Emissor já sabe que cadastrou vencido
        )
        db.session.add(system_observation)
        db.session.commit()
        flash('Requisição criada com sucesso! ATENÇÃO: Lote vencido detectado.', 'warning')
    else:
        flash('Requisição criada com sucesso!', 'success')
    
    return redirect(url_for('dashboard_emissor'))


@app.route('/requisition/<int:id>')
@login_required
def requisition_detail(id):
    """Visualizar detalhes de uma requisição"""
    requisition = Requisition.query.get_or_404(id)
    
    # Verificar permissões
    if current_user.role == 'emissor' and requisition.user_id != current_user.id:
        flash('Você não tem permissão para visualizar esta requisição!', 'danger')
        return redirect(url_for('dashboard'))
    
    # Marcar observações como lidas
    if current_user.role == 'tsre':
        for obs in requisition.observations:
            obs.read_by_tsre = True
        if not requisition.tsre_viewed_at:
            requisition.tsre_viewed_at = datetime.utcnow()
    elif current_user.role == 'emissor':
        for obs in requisition.observations:
            if obs.author.role == 'tsre':
                obs.read_by_emissor = True
        requisition.user_viewed_feedback_at = datetime.utcnow()
    
    db.session.commit()
    
    return render_template('requisition_detail.html', requisition=requisition)


@app.route('/requisition/<int:id>/status', methods=['POST'])
@login_required
def update_status(id):
    """Atualizar status da requisição (apenas TSRE)"""
    if current_user.role != 'tsre':
        flash('Apenas TSRE pode alterar o status!', 'danger')
        return redirect(url_for('dashboard'))
    
    requisition = Requisition.query.get_or_404(id)
    new_status_raw = request.form.get('status', '').strip()
    
    # 🔍 DEBUG LOG 1: Status recebido do formulário
    print(f"\n{'='*80}")
    print(f"🔍 DEBUG UPDATE_STATUS - Requisição ID: {id}")
    print(f"{'='*80}")
    print(f"📥 Status RAW recebido do form: '{new_status_raw}' (tipo: {type(new_status_raw)})")
    print(f"📊 Status ATUAL no banco: '{requisition.status}'")
    print(f"👤 Usuário alterando: {current_user.username} (ID: {current_user.id}, Role: {current_user.role})")
    
    # BUG FIX 1: Normalizar status para garantir consistência
    new_status = normalize_status(new_status_raw)
    
    # 🔍 DEBUG LOG 2: Status após normalização
    print(f"✨ Status NORMALIZADO: '{new_status}'")
    
    if new_status:
        old_status = requisition.status
        requisition.status = new_status
        
        print(f"🔄 Mudança: '{old_status}' → '{new_status}'")
        
        # BUG FIX 2: Criar notificação automática quando status mudar para "Com Problema"
        if new_status == 'Com Problema' and old_status != 'Com Problema':
            print(f"\n{'🔔'*40}")
            print(f"🔔 GATILHO DE NOTIFICAÇÃO ATIVADO!")
            print(f"🔔 Criando Observation automática...")
            
            # Criar observação automática para notificar o emissor
            system_observation = Observation(
                requisition_id=requisition.id,
                user_id=current_user.id,
                message='⚠️ Status alterado para Com Problema. Por favor, verifique os detalhes.',
                read_by_tsre=True,  # TSRE já sabe (ela que alterou)
                read_by_emissor=False  # Emissor precisa ser notificado
            )
            db.session.add(system_observation)
            
            print(f"✅ Observation criada:")
            print(f"   - Requisition ID: {requisition.id}")
            print(f"   - User ID (autor): {current_user.id}")
            print(f"   - Emissor da requisição: {requisition.creator.username} (ID: {requisition.creator.id})")
            print(f"   - read_by_tsre: True")
            print(f"   - read_by_emissor: False (NOTIFICAÇÃO ATIVA)")
            print(f"{'🔔'*40}\n")
        else:
            print(f"ℹ️  Notificação NÃO criada (condição não atendida)")
            print(f"   - new_status == 'Com Problema'? {new_status == 'Com Problema'}")
            print(f"   - old_status != 'Com Problema'? {old_status != 'Com Problema'}")
        
        # Commit no banco
        print(f"💾 Executando db.session.commit()...")
        db.session.commit()
        print(f"✅ Commit realizado com sucesso!")
        print(f"{'='*80}\n")
        
        flash(f'Status atualizado para: {new_status}', 'success')
    else:
        print(f"❌ Status inválido! normalize_status() retornou None")
        print(f"{'='*80}\n")
        flash('Status inválido!', 'danger')
    
    # Redirecionar de volta
    if request.form.get('from_detail'):
        return redirect(url_for('requisition_detail', id=id))
    return redirect(url_for('dashboard_tsre'))


@app.route('/requisition/<int:id>/observation', methods=['POST'])
@login_required
def add_observation(id):
    """Adicionar observação/mensagem"""
    requisition = Requisition.query.get_or_404(id)
    
    # Verificar permissões
    if current_user.role == 'emissor' and requisition.user_id != current_user.id:
        flash('Você não tem permissão para comentar nesta requisição!', 'danger')
        return redirect(url_for('dashboard'))
    
    message = request.form.get('message', '').strip()
    
    if message:
        observation = Observation(
            requisition_id=id,
            user_id=current_user.id,
            message=message,
            read_by_tsre=(current_user.role == 'tsre'),
            read_by_emissor=(current_user.role == 'emissor')
        )
        db.session.add(observation)
        db.session.commit()
        flash('Observação adicionada!', 'success')
    else:
        flash('A mensagem não pode estar vazia!', 'warning')
    
    return redirect(url_for('requisition_detail', id=id))


@app.route('/requisition/bulk-observation', methods=['POST'])
@login_required
def bulk_observation():
    """Adicionar observação em massa (apenas TSRE)"""
    if current_user.role != 'tsre':
        flash('Acesso negado!', 'danger')
        return redirect(url_for('dashboard'))
    
    requisition_ids = request.form.getlist('requisition_ids[]')
    message = request.form.get('message', '').strip()
    
    if not requisition_ids:
        flash('Nenhuma requisição selecionada!', 'warning')
        return redirect(url_for('dashboard_tsre'))
    
    if not message:
        flash('A mensagem não pode estar vazia!', 'warning')
        return redirect(url_for('dashboard_tsre'))
    
    # Adicionar observação para cada requisição selecionada
    count = 0
    for req_id in requisition_ids:
        requisition = Requisition.query.get(int(req_id))
        if requisition:
            observation = Observation(
                requisition_id=requisition.id,
                user_id=current_user.id,
                message=message,
                read_by_tsre=True,
                read_by_emissor=False
            )
            db.session.add(observation)
            count += 1
    
    db.session.commit()
    flash(f'Observação adicionada a {count} requisição(ões)!', 'success')
    return redirect(url_for('dashboard_tsre'))


# ==================== ROTAS DE RELATÓRIOS ====================

@app.route('/report/pdf', methods=['POST'])
@login_required
def generate_pdf_report():
    """Gerar relatório PDF de conferência (apenas TSRE)"""
    if current_user.role != 'tsre':
        flash('Acesso negado!', 'danger')
        return redirect(url_for('dashboard'))
    
    requisition_ids = request.form.getlist('requisition_ids[]')
    
    if not requisition_ids:
        flash('Nenhuma requisição selecionada!', 'warning')
        return redirect(url_for('dashboard_tsre'))
    
    # Criar PDF em orientação PAISAGEM (Landscape)
    pdf = FPDF(orientation='L', unit='mm', format='A4')  # L = Landscape
    pdf.add_page()
    
    # Cabeçalho
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, 'Relatorio de Conferencia - TSRE', 0, 1, 'C')
    pdf.ln(3)
    
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 5, f'Data: {datetime.now().strftime("%d/%m/%Y %H:%M")}', 0, 1)
    pdf.cell(0, 5, f'Total de Requisicoes: {len(requisition_ids)}', 0, 1)
    pdf.ln(5)
    
    # Cabeçalhos da tabela
    pdf.set_font('Arial', 'B', 9)
    pdf.cell(30, 8, 'DANFE', 1, 0, 'C')
    pdf.cell(35, 8, 'PN', 1, 0, 'C')
    pdf.cell(40, 8, 'SN', 1, 0, 'C')
    pdf.cell(15, 8, 'Qtd', 1, 0, 'C')
    pdf.cell(25, 8, 'Lote', 1, 0, 'C')
    pdf.cell(25, 8, 'Validade', 1, 0, 'C')
    pdf.cell(60, 8, 'Observacoes', 1, 0, 'C')
    pdf.cell(15, 8, 'Confere', 1, 1, 'C')
    
    # Dados das requisições
    pdf.set_font('Arial', '', 8)
    for req_id in requisition_ids:
        requisition = Requisition.query.get(int(req_id))
        if requisition:
            # Preparar dados
            danfe = requisition.danfe or '-'
            pn = requisition.pn or '-'
            sns = requisition.get_sn_list()
            qtd = str(requisition.quantidade) if requisition.quantidade else '-'
            lote = requisition.lote or '-'
            validade = requisition.data_validade.strftime('%d/%m/%Y') if requisition.data_validade else '-'
            
            # AJUSTE 6: Calcular altura dinâmica baseada no número de SNs
            # Cada SN ocupa aproximadamente 4mm de altura
            # Altura mínima: 8mm, adicionar 4mm para cada SN adicional
            num_sns = len(sns) if sns else 1
            # Altura base + altura adicional para SNs extras
            row_height = max(8, 4 + (num_sns * 4))
            
            # Salvar posição Y atual
            y_before = pdf.get_y()
            x_start = pdf.get_x()
            
            # DANFE
            pdf.cell(30, row_height, '', 1, 0, 'L')  # Borda
            pdf.set_xy(x_start, y_before)
            pdf.cell(30, row_height, danfe[:20], 0, 0, 'L')  # Texto
            
            # PN
            pdf.cell(35, row_height, '', 1, 0, 'L')  # Borda
            pdf.set_xy(x_start + 30, y_before)
            pdf.cell(35, row_height, pn[:25], 0, 0, 'L')  # Texto
            
            # SN (múltiplos) - Com quebra de linha
            x_sn = x_start + 65
            pdf.set_xy(x_sn, y_before)
            pdf.cell(40, row_height, '', 1, 0, 'L')  # Borda
            
            # Escrever SNs linha por linha
            pdf.set_xy(x_sn + 1, y_before + 1)
            if sns:
                for i, sn in enumerate(sns):
                    if i > 0:
                        pdf.set_xy(x_sn + 1, y_before + 1 + (i * 4))
                    pdf.cell(38, 4, sn[:25], 0, 0, 'L')
            else:
                pdf.cell(38, 4, '-', 0, 0, 'L')
            
            # Quantidade
            pdf.set_xy(x_start + 105, y_before)
            pdf.cell(15, row_height, qtd, 1, 0, 'C')
            
            # Lote
            pdf.set_xy(x_start + 120, y_before)
            pdf.cell(25, row_height, lote[:15], 1, 0, 'L')
            
            # Data de Validade
            pdf.set_xy(x_start + 145, y_before)
            pdf.cell(25, row_height, validade, 1, 0, 'C')
            
            # Observações (campo vazio para anotações manuais)
            pdf.set_xy(x_start + 170, y_before)
            pdf.cell(60, row_height, '', 1, 0, 'L')
            
            # Confere (checkbox vazio)
            pdf.set_xy(x_start + 230, y_before)
            pdf.cell(15, row_height, '[ ]', 1, 0, 'C')
            
            # Mover para próxima linha
            pdf.set_xy(x_start, y_before + row_height)
    
    # Rodapé
    pdf.ln(5)
    pdf.set_font('Arial', 'I', 8)
    pdf.cell(0, 5, 'Nota: Preencha a coluna "Observacoes" com anotacoes durante a conferencia.', 0, 1)
    pdf.cell(0, 5, 'Marque o checkbox "Confere" apos verificar cada item.', 0, 1)
    
    # Salvar PDF em memória
    pdf_output = io.BytesIO()
    pdf_content = pdf.output(dest='S').encode('latin1')
    pdf_output.write(pdf_content)
    pdf_output.seek(0)
    
    return send_file(
        pdf_output,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'relatorio_conferencia_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
    )


@app.route('/report/excel', methods=['POST'])
@login_required
def generate_excel_report():
    """Gerar relatório Excel (apenas Admin)"""
    if current_user.role != 'admin':
        flash('Acesso negado!', 'danger')
        return redirect(url_for('dashboard'))
    
    # Filtros
    emissor_filter = request.form.get('emissor', '')
    status_filter = request.form.get('status', '')
    date_from = request.form.get('date_from', '')
    date_to = request.form.get('date_to', '')
    
    query = Requisition.query
    
    if emissor_filter:
        query = query.join(User).filter(User.emissor_type == emissor_filter)
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    if date_from:
        date_from_obj = datetime.strptime(date_from, '%Y-%m-%d')
        query = query.filter(Requisition.data_criacao >= date_from_obj)
    
    if date_to:
        date_to_obj = datetime.strptime(date_to, '%Y-%m-%d')
        query = query.filter(Requisition.data_criacao <= date_to_obj)
    
    requisitions = query.order_by(Requisition.data_criacao.desc()).all()
    
    # Criar Excel
    wb = Workbook()
    ws = wb.active
    ws.title = "Requisições"
    
    # Cabeçalhos
    headers = ['ID', 'Data', 'Emissor', 'Nº Req/OS', 'PN', 'SN', 'Qtd', 'UE', 'DANFE', 'Status']
    ws.append(headers)
    
    # Estilizar cabeçalhos
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center')
    
    # Dados
    for req in requisitions:
        ws.append([
            req.id,
            req.data_criacao.strftime('%d/%m/%Y %H:%M'),
            req.creator.emissor_type,
            req.get_requisition_number(),
            req.pn,
            ', '.join(req.get_sn_list()) if req.sn else '',
            req.quantidade,
            req.ue,
            req.danfe or '',
            req.status
        ])
    
    # Ajustar largura das colunas
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(cell.value)
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Salvar Excel em memória
    excel_output = io.BytesIO()
    wb.save(excel_output)
    excel_output.seek(0)
    
    return send_file(
        excel_output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'relatorio_requisicoes_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    )


# ==================== ROTAS DE GESTÃO DE USUÁRIOS (ADMIN) ====================

@app.route('/admin/users')
@login_required
def admin_users():
    """Gestão de usuários (apenas Admin)"""
    if current_user.role != 'admin':
        flash('Acesso negado!', 'danger')
        return redirect(url_for('dashboard'))
    
    users = User.query.order_by(User.username).all()
    return render_template('admin_users.html', users=users)


@app.route('/admin/users/create', methods=['POST'])
@login_required
def create_user():
    """Criar novo usuário (apenas Admin)"""
    if current_user.role != 'admin':
        flash('Acesso negado!', 'danger')
        return redirect(url_for('dashboard'))
    
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()
    role = request.form.get('role', '').strip()
    emissor_type = request.form.get('emissor_type', '').strip()
    
    # Validações
    if not username or not password or not role:
        flash('Todos os campos são obrigatórios!', 'danger')
        return redirect(url_for('admin_users'))
    
    if User.query.filter_by(username=username).first():
        flash('Usuário já existe!', 'danger')
        return redirect(url_for('admin_users'))
    
    # Criar usuário
    user = User(
        username=username,
        role=role,
        emissor_type=emissor_type if emissor_type else None,
        is_admin=(role == 'admin')
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    
    flash(f'Usuário {username} criado com sucesso!', 'success')
    return redirect(url_for('admin_users'))


@app.route('/admin/users/<int:id>/delete', methods=['POST'])
@login_required
def delete_user(id):
    """Excluir usuário (apenas Admin)"""
    if current_user.role != 'admin':
        flash('Acesso negado!', 'danger')
        return redirect(url_for('dashboard'))
    
    user = User.query.get_or_404(id)
    
    # Não permitir excluir a si mesmo
    if user.id == current_user.id:
        flash('Você não pode excluir sua própria conta!', 'danger')
        return redirect(url_for('admin_users'))
    
    username = user.username
    db.session.delete(user)
    db.session.commit()
    
    flash(f'Usuário {username} excluído com sucesso!', 'success')
    return redirect(url_for('admin_users'))


@app.route('/admin/users/<int:id>/reset-password', methods=['POST'])
@login_required
def reset_user_password(id):
    """Resetar senha do usuário (apenas Admin)"""
    if current_user.role != 'admin':
        flash('Acesso negado!', 'danger')
        return redirect(url_for('dashboard'))
    
    user = User.query.get_or_404(id)
    new_password = request.form.get('new_password', '').strip()
    
    if not new_password or len(new_password) < 3:
        flash('A senha deve ter pelo menos 3 caracteres!', 'danger')
        return redirect(url_for('admin_users'))
    
    user.set_password(new_password)
    db.session.commit()
    
    flash(f'Senha do usuário {user.username} resetada com sucesso!', 'success')
    return redirect(url_for('admin_users'))


# ==================== INICIALIZAÇÃO ====================

if __name__ == '__main__':
    # Criar diretório instance se não existir
    os.makedirs('instance', exist_ok=True)
    
    # Inicializar banco de dados
    init_database()
    
    # Executar aplicação
    app.run(debug=True, host='0.0.0.0', port=5000)
