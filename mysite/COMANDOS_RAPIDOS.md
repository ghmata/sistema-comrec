# ⚡ Comandos Rápidos - COMREC v2.0

## 🚀 Instalação e Execução

### Primeira Instalação (Limpa)
```bash
# Instalar dependências
pip install -r requirements.txt

# Executar aplicação (cria banco automaticamente)
python app.py
```

### Atualização da v1.0 para v2.0
```bash
# Backup do banco
cp instance/comrec.db instance/comrec_backup.db

# Instalar novas dependências
pip install fpdf openpyxl

# Migrar banco de dados
python migrate_to_v2.py

# Executar aplicação
python app.py
```

---

## 🔧 Comandos de Desenvolvimento

### Verificar Sintaxe
```bash
python -m py_compile app.py
python -m py_compile models.py
```

### Resetar Banco de Dados
```bash
# CUIDADO: Apaga todos os dados!
rm instance/comrec.db
python app.py
```

### Criar Backup
```bash
# Backup manual
cp instance/comrec.db instance/comrec_backup_$(date +%Y%m%d_%H%M%S).db
```

### Restaurar Backup
```bash
# Restaurar último backup
cp instance/comrec_backup.db instance/comrec.db
```

---

## 🌐 Deploy PythonAnywhere

### Upload de Arquivos
```bash
# Via SCP (se tiver acesso SSH)
scp -r mysite/* username@ssh.pythonanywhere.com:/home/username/mysite/

# Ou use o upload do painel web
```

### Console Bash no PythonAnywhere
```bash
# Navegar para diretório
cd ~/mysite

# Instalar dependências
pip3.10 install --user -r requirements.txt

# Inicializar banco (primeira vez)
python3.10 app.py

# Migrar banco (atualização)
python3.10 migrate_to_v2.py
```

### Recarregar Aplicação
```bash
# No painel Web do PythonAnywhere:
# Web → Reload [seu-username].pythonanywhere.com
```

---

## 🧪 Testes Rápidos

### Teste de Login
```bash
# Abrir navegador em:
http://localhost:5000

# Testar logins:
# admin / admin
# tsre / 123
# comreca / 123
# tcoe / 123
```

### Teste de Funcionalidades

#### 1. COMREC - Criar Requisição
```
Login: comreca / 123
Ação: Nova Requisição
Campos: Nº Req, PN, Qtd, UE, DANFE
SN: Opcional (testar múltiplos: "SN001, SN002, SN003")
```

#### 2. TCOE - Criar Requisição
```
Login: tcoe / 123
Ação: Nova Requisição
Campos: Nº OS, PN, SN (obrigatório), Qtd, UE
SN: "SN001, SN002" (múltiplos obrigatórios)
Verificar: SEM campo DANFE
```

#### 3. TSRE - Observação em Massa
```
Login: tsre / 123
Ação: Selecionar 2+ requisições
Clicar: "Observação em Massa"
Enviar: Mensagem de teste
```

#### 4. TSRE - Gerar PDF
```
Login: tsre / 123
Ação: Selecionar requisições
Clicar: "Gerar PDF"
Verificar: Download do PDF
```

#### 5. Admin - Gerar Excel
```
Login: admin / admin
Ação: Preencher filtros (setor, status, datas)
Clicar: "Gerar Excel"
Verificar: Download do .xlsx
```

#### 6. Admin - Gestão de Usuários
```
Login: admin / admin
Menu: Gestão de Usuários
Ações:
  - Criar novo usuário
  - Resetar senha
  - Excluir usuário
```

---

## 📊 Consultas SQL Úteis

### Ver Todos os Usuários
```sql
SELECT id, username, role, emissor_type, is_admin FROM users;
```

### Ver Requisições Recentes
```sql
SELECT id, nr_requisicao, nr_os, pn, status, data_criacao 
FROM requisitions 
ORDER BY data_criacao DESC 
LIMIT 10;
```

### Ver Requisições Não Vistas pela TSRE
```sql
SELECT id, nr_requisicao, nr_os, pn, status 
FROM requisitions 
WHERE status = 'Pendente' AND tsre_viewed_at IS NULL;
```

### Ver Observações Não Lidas
```sql
SELECT o.id, o.message, r.id as req_id, u.username 
FROM observations o
JOIN requisitions r ON o.requisition_id = r.id
JOIN users u ON o.user_id = u.id
WHERE o.read_by_tsre = 0 OR o.read_by_emissor = 0;
```

### Resetar Senha de Usuário (SQL)
```sql
-- Senha: 123
UPDATE users 
SET password_hash = 'scrypt:32768:8:1$...' 
WHERE username = 'comreca';
```

---

## 🐛 Troubleshooting

### Erro: "No module named 'fpdf'"
```bash
pip install fpdf
```

### Erro: "No module named 'openpyxl'"
```bash
pip install openpyxl
```

### Erro: "Database is locked"
```bash
# Fechar todas as conexões e reiniciar
rm instance/comrec.db-journal
python app.py
```

### Erro: "Column not found"
```bash
# Executar migração
python migrate_to_v2.py
```

### Resetar Senha do Admin
```bash
# Via Python
python
>>> from app import app, db
>>> from models import User
>>> with app.app_context():
...     admin = User.query.filter_by(username='admin').first()
...     admin.set_password('admin')
...     db.session.commit()
```

---

## 📝 Logs e Debug

### Habilitar Debug Mode
```python
# No app.py, última linha:
app.run(debug=True, host='0.0.0.0', port=5000)
```

### Ver Logs no Console
```bash
# Executar com output verbose
python app.py 2>&1 | tee app.log
```

---

## 🔐 Segurança

### Alterar SECRET_KEY (Produção)
```python
# No app.py, linha 8:
app.config['SECRET_KEY'] = 'sua-chave-super-secreta-aqui'

# Gerar nova chave:
python -c "import secrets; print(secrets.token_hex(32))"
```

### Backup Automático (Cron)
```bash
# Adicionar ao crontab:
0 2 * * * cp /path/to/instance/comrec.db /path/to/backups/comrec_$(date +\%Y\%m\%d).db
```

---

## 📦 Estrutura de Diretórios

```
mysite/
├── app.py                      # Aplicação principal
├── models.py                   # Modelos de dados
├── migrate_to_v2.py           # Script de migração
├── requirements.txt            # Dependências
├── README_V2.md               # Documentação completa
├── UPGRADE_GUIDE.md           # Guia de atualização
├── ENTREGA_V2.md              # Resumo de entregas
├── COMANDOS_RAPIDOS.md        # Este arquivo
├── instance/
│   └── comrec.db              # Banco de dados
└── templates/
    ├── base.html
    ├── login.html
    ├── change_password.html
    ├── dashboard_emissor.html
    ├── dashboard_tsre.html
    ├── dashboard_admin.html
    ├── admin_users.html
    └── requisition_detail.html
```

---

## ⚡ Atalhos Úteis

### Criar Usuário Rapidamente
```python
python
>>> from app import app, db
>>> from models import User
>>> with app.app_context():
...     user = User(username='teste', role='emissor', emissor_type='COMREC A')
...     user.set_password('123')
...     db.session.add(user)
...     db.session.commit()
```

### Criar Requisição de Teste
```python
python
>>> from app import app, db
>>> from models import Requisition, User
>>> with app.app_context():
...     user = User.query.filter_by(username='comreca').first()
...     req = Requisition(
...         user_id=user.id,
...         nr_requisicao='REQ001',
...         pn='PN12345',
...         quantidade=10,
...         ue='UE01',
...         danfe='DANFE123',
...         status='Pendente'
...     )
...     db.session.add(req)
...     db.session.commit()
```

---

## 🎯 Checklist Pré-Deploy

- [ ] Alterar SECRET_KEY
- [ ] Desabilitar debug mode (`debug=False`)
- [ ] Testar todos os perfis de usuário
- [ ] Testar geração de PDF
- [ ] Testar geração de Excel
- [ ] Testar observação em massa
- [ ] Verificar permissões de arquivos
- [ ] Criar backup do banco
- [ ] Documentar credenciais de produção

---

**Versão:** 2.0  
**Última Atualização:** Dezembro 2024
