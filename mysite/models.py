from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

from pytz import timezone

db = SQLAlchemy()

def get_brasilia_time():
    """Retorna data/hora atual em Brasília (GMT-3)"""
    return datetime.now(timezone('America/Sao_Paulo'))


class User(UserMixin, db.Model):
    """Modelo de Usuário com autenticação"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # 'emissor', 'tsre', 'admin'
    emissor_type = db.Column(db.String(50))  # 'COMREC A', 'COMREC B', 'COMREC C', 'COMREC D', 'COMREC SSS', 'TCOE'
    is_admin = db.Column(db.Boolean, default=False)  # Flag para administradores
    full_name = db.Column(db.String(150), nullable=True) # Nome de exibição (diferente do login)
    active = db.Column(db.Boolean, default=True, nullable=False)  # Soft Delete flag
    
    # Relacionamento com requisições
    requisitions = db.relationship('Requisition', backref='creator', lazy=True)
    observations = db.relationship('Observation', backref='author', lazy=True)
    
    def set_password(self, password):
        """Define a senha com hash"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verifica a senha"""
        return check_password_hash(self.password_hash, password)
    
    @property
    def is_active(self):
        """Retorna True se o usuário está ativo (para Flask-Login)"""
        return self.active
    
    def get_display_name(self):
        """Retorna o nome de exibição do usuário"""
        if self.full_name:
            return self.full_name
            
        if self.role == 'admin':
            return 'Seção COMREC'
        elif self.role == 'visualizador':
            return 'Visualizador Global'
        elif self.emissor_type:
            return self.emissor_type
        elif self.role == 'tsre':
            return 'TSRE'
        return self.username
    
    def __repr__(self):
        return f'<User {self.username}>'


class MaterialView(db.Model):
    """
    Rastreamento de visualizações de materiais por usuários TSRE.
    Registra quando um usuário visualizou um material pela última vez.
    """
    __tablename__ = 'material_views'
    
    id = db.Column(db.Integer, primary_key=True)
    requisition_id = db.Column(db.Integer, db.ForeignKey('requisitions.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    viewed_at = db.Column(db.DateTime, nullable=False, default=get_brasilia_time)
    last_modified_at_view = db.Column(db.DateTime, nullable=False)
    
    # Índices para performance
    __table_args__ = (
        db.UniqueConstraint('requisition_id', 'user_id', name='uq_material_view'),
    )
    
    def __repr__(self):
        return f'<MaterialView req={self.requisition_id} user={self.user_id}>'


class Requisition(db.Model):
    """Modelo de Requisição de Material"""
    __tablename__ = 'requisitions'
    
    id = db.Column(db.Integer, primary_key=True)
    data_criacao = db.Column(db.DateTime, nullable=False, default=get_brasilia_time)
    last_modified_at = db.Column(db.DateTime, nullable=False, default=get_brasilia_time, onupdate=get_brasilia_time)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Campos da requisição - COMREC
    nr_requisicao = db.Column(db.String(100))  # Para COMREC
    
    # Campos da requisição - TCOE
    nr_os = db.Column(db.String(100))  # Para TCOE
    tipo_os = db.Column(db.String(50))  # Tipo de OS: "Conclusão", "Cancelamento", "Alienável" (apenas TCOE)
    
    # Campos comuns
    pn = db.Column(db.String(100), nullable=False)  # Obrigatório para todos
    sn = db.Column(db.Text)  # Múltiplos SNs (separados por vírgula/quebra de linha) - Obrigatório para TCOE
    quantidade = db.Column(db.Integer)
    ue = db.Column(db.String(100))
    ficha_historico = db.Column(db.Boolean, default=False)  # Apenas TCOE
    danfe = db.Column(db.String(200))  # Apenas COMREC
    lote = db.Column(db.String(100))  # Lote (opcional) - Apenas COMREC
    data_validade = db.Column(db.Date)  # Data de Validade (obrigatório se lote preenchido) - Apenas COMREC
    status = db.Column(db.String(50), nullable=False, default='Pendente')  # 'Pendente', 'Recebido', 'Com Problema'
    
    # Auditoria de visualização
    tsre_viewed_at = db.Column(db.DateTime)  # Quando a TSRE visualizou
    user_viewed_feedback_at = db.Column(db.DateTime)  # Quando o emissor viu a observação/status
    
    # Campo para Override de Setor (Quando criado por Seção COMREC ou similar)
    creator_emissor_type_override = db.Column(db.String(50)) 
    
    # Relacionamento com observações
    observations = db.relationship('Observation', backref='requisition', lazy=True, cascade='all, delete-orphan')
    
    def get_display_sector(self):
        """Retorna o setor (emissor_type) correto da requisição, considerando override"""
        if self.creator_emissor_type_override:
            return self.creator_emissor_type_override
        return self.creator.emissor_type
    
    def has_unread_observations_by_emissor(self):
        """Verifica se há observações não lidas pelo emissor"""
        if not self.observations:
            return False
        # Verifica se há observações da TSRE que o emissor ainda não leu
        for obs in self.observations:
            if obs.author.role == 'tsre' and not obs.read_by_emissor:
                return True
        return False
    
    def has_unread_observations_by_tsre(self):
        """Verifica se há observações não lidas pela TSRE"""
        if not self.observations:
            return False
        # Verifica se há observações do emissor que a TSRE ainda não leu
        for obs in self.observations:
            if obs.author.role == 'emissor' and not obs.read_by_tsre:
                return True
        return False
    
    def get_sn_list(self):
        """Retorna lista de SNs (separados por vírgula ou quebra de linha)"""
        if not self.sn:
            return []
        # Separar por vírgula ou quebra de linha
        sns = self.sn.replace('\n', ',').split(',')
        # Limpar espaços em branco
        return [sn.strip() for sn in sns if sn.strip()]
    
    def get_requisition_number(self):
        """Retorna o número da requisição/OS baseado no tipo de emissor ou campos preenchidos"""
        # Se tem Override ou é TCOE nativo
        sector = self.get_display_sector()
        if sector == 'TCOE':
            return self.nr_os or 'N/A'
            
        # Fallback: Se tem OS preenchida e não tem Requisição (caso de inconsistência ou legado)
        if self.nr_os and not self.nr_requisicao:
            return self.nr_os
            
        return self.nr_requisicao or 'N/A'
    
    def mark_as_viewed_by(self, user):
        """Marca este material como visualizado pelo usuário especificado."""
        existing_view = MaterialView.query.filter_by(
            requisition_id=self.id,
            user_id=user.id
        ).first()
        
        current_time = get_brasilia_time()
        
        if existing_view:
            existing_view.viewed_at = current_time
            existing_view.last_modified_at_view = self.last_modified_at
        else:
            new_view = MaterialView(
                requisition_id=self.id,
                user_id=user.id,
                viewed_at=current_time,
                last_modified_at_view=self.last_modified_at
            )
            db.session.add(new_view)
        
        db.session.commit()

    def has_unread_changes_for(self, user):
        """Verifica se há alterações não visualizadas para o usuário especificado."""
        view = MaterialView.query.filter_by(
            requisition_id=self.id,
            user_id=user.id
        ).first()
        
        # Se nunca foi visualizado, há alterações não lidas
        if not view:
            return True
        
        # Se foi modificado após última visualização, há alterações não lidas
        return self.last_modified_at > view.last_modified_at_view

    def __repr__(self):
        return f'<Requisition {self.id} - {self.pn}>'


class RequisitionHistory(db.Model):
    """Histórico de edições de requisições"""
    __tablename__ = 'requisition_history'
    
    id = db.Column(db.Integer, primary_key=True)
    requisition_id = db.Column(db.Integer, db.ForeignKey('requisitions.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    edited_at = db.Column(db.DateTime, nullable=False, default=get_brasilia_time)
    reason = db.Column(db.Text, nullable=False)  # Motivo da edição (Obrigatório)
    previous_data = db.Column(db.Text)  # Snapshot dos dados anteriores (JSON string ou texto)
    
    # Relacionamentos
    requisition = db.relationship('Requisition', backref=db.backref('history', lazy=True, cascade='all, delete-orphan'))
    editor = db.relationship('User', backref='edits')  # Quem editou

    def __repr__(self):
        return f'<RequisitionHistory {self.id} on Requisition {self.requisition_id}>'


class Observation(db.Model):
    """Modelo de Observação/Chat"""
    __tablename__ = 'observations'
    
    id = db.Column(db.Integer, primary_key=True)
    requisition_id = db.Column(db.Integer, db.ForeignKey('requisitions.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=get_brasilia_time)
    read_by_tsre = db.Column(db.Boolean, default=False)
    read_by_emissor = db.Column(db.Boolean, default=False)
    
    def __repr__(self):
        return f'<Observation {self.id} on Requisition {self.requisition_id}>'
