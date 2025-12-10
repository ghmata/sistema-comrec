from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    """Modelo de Usuário com autenticação"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # 'emissor', 'tsre', 'admin'
    emissor_type = db.Column(db.String(50))  # 'COMREC A', 'COMREC B', 'COMREC C', 'COMREC D', 'COMREC SSS', 'TCOE'
    is_admin = db.Column(db.Boolean, default=False)  # Flag para administradores
    
    # Relacionamento com requisições
    requisitions = db.relationship('Requisition', backref='creator', lazy=True)
    observations = db.relationship('Observation', backref='author', lazy=True)
    
    def set_password(self, password):
        """Define a senha com hash"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verifica a senha"""
        return check_password_hash(self.password_hash, password)
    
    def get_display_name(self):
        """Retorna o nome de exibição do usuário"""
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


class Requisition(db.Model):
    """Modelo de Requisição de Material"""
    __tablename__ = 'requisitions'
    
    id = db.Column(db.Integer, primary_key=True)
    data_criacao = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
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
    
    # Relacionamento com observações
    observations = db.relationship('Observation', backref='requisition', lazy=True, cascade='all, delete-orphan')
    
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
        """Retorna o número da requisição/OS baseado no tipo de emissor"""
        if self.creator.emissor_type == 'TCOE':
            return self.nr_os or 'N/A'
        return self.nr_requisicao or 'N/A'
    
    def __repr__(self):
        return f'<Requisition {self.id} - {self.pn}>'


class Observation(db.Model):
    """Modelo de Observação/Chat"""
    __tablename__ = 'observations'
    
    id = db.Column(db.Integer, primary_key=True)
    requisition_id = db.Column(db.Integer, db.ForeignKey('requisitions.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    read_by_tsre = db.Column(db.Boolean, default=False)
    read_by_emissor = db.Column(db.Boolean, default=False)
    
    def __repr__(self):
        return f'<Observation {self.id} on Requisition {self.requisition_id}>'
