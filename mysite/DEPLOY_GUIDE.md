# 🚀 Guia de Deploy - COMREC no PythonAnywhere

Este guia fornece instruções passo-a-passo para hospedar o sistema COMREC no PythonAnywhere (Free Tier).

---

## 📋 Pré-requisitos

1. Conta criada no [PythonAnywhere](https://www.pythonanywhere.com) (Free Tier)
2. Arquivos do projeto COMREC prontos para upload

---

## 🔧 Passo 1: Upload dos Arquivos

### Opção A: Via Upload Manual
1. Acesse o PythonAnywhere Dashboard
2. Vá em **Files** no menu superior
3. Navegue até `/home/seu_usuario/`
4. Crie a pasta `mysite`:
   ```bash
   mkdir mysite
   ```
5. Faça upload de todos os arquivos do projeto para `/home/seu_usuario/mysite/`

### Opção B: Via Console (Git)
1. Acesse **Consoles** → **Bash**
2. Clone seu repositório:
   ```bash
   cd ~
   git clone https://github.com/seu-usuario/seu-repo.git mysite
   cd mysite
   ```

---

## 🐍 Passo 2: Criar Virtual Environment

1. Acesse **Consoles** → **Bash**
2. Execute os seguintes comandos:

```bash
# Navegar para o diretório do projeto
cd ~/mysite

# Criar virtual environment com Python 3.10
mkvirtualenv --python=/usr/bin/python3.10 comrec-env

# Ativar o ambiente virtual (caso não ative automaticamente)
workon comrec-env
```

---

## 📦 Passo 3: Instalar Dependências

Com o virtual environment ativado, instale as dependências:

```bash
pip install -r requirements.txt
```

Aguarde a instalação de:
- Flask
- Flask-SQLAlchemy
- Flask-Login
- Werkzeug

---

## 🌐 Passo 4: Configurar Web App

1. Vá em **Web** no menu superior
2. Clique em **Add a new web app**
3. Escolha **Manual configuration** (NÃO escolha Flask wizard)
4. Selecione **Python 3.10**
5. Clique em **Next**

---

## ⚙️ Passo 5: Configurar WSGI File

**MUITO IMPORTANTE**: Este é o passo mais crítico!

1. Na página **Web**, role até a seção **Code**
2. Clique no link do **WSGI configuration file** (algo como `/var/www/seu_usuario_pythonanywhere_com_wsgi.py`)
3. **DELETE TODO O CONTEÚDO** do arquivo
4. Cole o seguinte código:

```python
import sys
import os

# Adicionar o diretório do projeto ao path
project_home = '/home/seu_usuario/mysite'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Configurar variável de ambiente para o Flask
os.environ['FLASK_APP'] = 'app.py'

# Importar a aplicação Flask
from app import app as application

# Inicializar o banco de dados
from app import init_database
init_database()
```

**⚠️ ATENÇÃO**: Substitua `seu_usuario` pelo seu username do PythonAnywhere!

5. Clique em **Save** (Ctrl+S)

---

## 🔗 Passo 6: Configurar Virtual Environment no Web App

1. Volte para a página **Web**
2. Role até a seção **Virtualenv**
3. No campo **Enter path to a virtualenv**, digite:
   ```
   /home/seu_usuario/.virtualenvs/comrec-env
   ```
4. Clique no ícone de ✓ (check) para confirmar

---

## 🗄️ Passo 7: Inicializar o Banco de Dados

### Método 1: Via Console Python
1. Acesse **Consoles** → **Python 3.10**
2. Execute:

```python
import sys
sys.path.insert(0, '/home/seu_usuario/mysite')

from app import app, init_database
init_database()
print("✓ Banco de dados inicializado!")
```

### Método 2: Via Bash
1. Acesse **Consoles** → **Bash**
2. Execute:

```bash
cd ~/mysite
workon comrec-env
python3 << EOF
from app import app, init_database
init_database()
print("✓ Banco de dados inicializado!")
EOF
```

Você deve ver a mensagem: **"✓ Usuários padrão criados com sucesso!"**

---

## 🚀 Passo 8: Reload e Testar

1. Volte para a página **Web**
2. Clique no botão verde **Reload seu_usuario.pythonanywhere.com**
3. Aguarde alguns segundos
4. Clique no link do seu site: `https://seu_usuario.pythonanywhere.com`

---

## 🔐 Passo 9: Fazer Login

Use as credenciais padrão:

| Usuário | Senha | Perfil |
|---------|-------|--------|
| admin | admin | Administrador |
| tsre | 123 | TSRE (Auditor) |
| comrec_a | 123 | COMREC A |
| comrec_b | 123 | COMREC B |
| comrec_c | 123 | COMREC C |
| comrec_d | 123 | COMREC D |
| comrec_sss | 123 | COMREC SSS |
| tcoe | 123 | TCOE |

---

## 🔍 Troubleshooting

### Erro 500 - Internal Server Error

1. Verifique os **Error logs** na página Web:
   - Clique em **Log files** → **Error log**
2. Problemas comuns:
   - Caminho incorreto no WSGI file
   - Virtual environment não configurado
   - Dependências não instaladas

### Erro de Import

Se aparecer erro tipo `ModuleNotFoundError`:
```bash
# No console Bash
cd ~/mysite
workon comrec-env
pip install -r requirements.txt --upgrade
```

### Banco de Dados Não Criado

Verifique se a pasta `instance` existe:
```bash
cd ~/mysite
ls -la
# Se não existir:
mkdir instance
```

Depois execute novamente o Passo 7.

### Página em Branco

1. Verifique se o WSGI file está correto
2. Verifique os logs de erro
3. Force reload: **Web** → **Reload**

---

## 📝 Estrutura Final no PythonAnywhere

```
/home/seu_usuario/
├── mysite/
│   ├── app.py
│   ├── models.py
│   ├── requirements.txt
│   ├── instance/
│   │   └── comrec.db (criado automaticamente)
│   └── templates/
│       ├── base.html
│       ├── login.html
│       ├── dashboard_emissor.html
│       ├── dashboard_tsre.html
│       ├── dashboard_admin.html
│       └── requisition_detail.html
└── .virtualenvs/
    └── comrec-env/
```

---

## 🔒 Segurança em Produção

**IMPORTANTE**: Antes de usar em produção real:

1. **Altere a SECRET_KEY** no `app.py`:
   ```python
   app.config['SECRET_KEY'] = 'gere-uma-chave-aleatoria-segura-aqui'
   ```

2. **Altere as senhas padrão** dos usuários

3. **Desative o modo DEBUG**:
   ```python
   app.run(debug=False)  # No final do app.py
   ```

---

## 📞 Suporte

Se encontrar problemas:
1. Verifique os logs de erro no PythonAnywhere
2. Consulte a [documentação oficial](https://help.pythonanywhere.com/pages/Flask/)
3. Verifique se todos os passos foram seguidos corretamente

---

## ✅ Checklist Final

- [ ] Arquivos enviados para `/home/seu_usuario/mysite/`
- [ ] Virtual environment criado e ativado
- [ ] Dependências instaladas via pip
- [ ] Web app criado (Manual configuration)
- [ ] WSGI file configurado corretamente
- [ ] Virtual environment configurado no Web app
- [ ] Banco de dados inicializado
- [ ] Site recarregado (Reload)
- [ ] Login testado com sucesso

---

**🎉 Parabéns! Seu sistema COMREC está no ar!**
