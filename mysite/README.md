# 📦 COMREC - Sistema de Gestão de Recebimento de Materiais

Sistema web desenvolvido em Flask para gerenciar o recebimento de materiais com controle de requisições, autenticação por perfis e sistema de observações integrado.

---

## 🎯 Funcionalidades

### 👥 Perfis de Usuário

1. **Emissores** (COMREC A, B, C, D, SSS e TCOE)
   - Criar novas requisições de material
   - Visualizar suas próprias requisições
   - Adicionar observações/comentários
   - Acompanhar status das requisições

2. **TSRE** (Auditor/Recebedor)
   - Visualizar TODAS as requisições do sistema
   - Filtrar por status e setor
   - Alterar status das requisições
   - Receber notificações de novas observações
   - Comunicar-se via chat com emissores

3. **Admin** (Administrador)
   - Acesso total ao sistema
   - Visualizar estatísticas
   - Gerenciar todas as requisições
   - Acesso completo aos dados

---

## 🛠️ Tecnologias Utilizadas

- **Backend**: Python 3.10+ com Flask
- **Banco de Dados**: SQLite com SQLAlchemy ORM
- **Autenticação**: Flask-Login
- **Frontend**: HTML5 + Bootstrap 5 (via CDN)
- **Templates**: Jinja2

---

## 📋 Campos da Requisição

- **NR Requisição/OS**: Número da requisição ou ordem de serviço
- **PN** (Part Number): Código da peça - **OBRIGATÓRIO**
- **SN** (Serial Number): Número de série - **OBRIGATÓRIO apenas para TCOE**
- **Quantidade**: Quantidade de itens
- **UE**: Unidade Executora
- **Ficha Histórico**: Checkbox indicativo
- **DANFE**: Número do documento fiscal
- **Status**: Pendente / Recebido / Com Problema

---

## 🚀 Instalação Local

### Pré-requisitos
- Python 3.10 ou superior
- pip (gerenciador de pacotes Python)

### Passos

1. **Clone ou baixe o projeto**
   ```bash
   cd mysite
   ```

2. **Crie um ambiente virtual**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Instale as dependências**
   ```bash
   pip install -r requirements.txt
   ```

4. **Execute a aplicação**
   ```bash
   python app.py
   ```

5. **Acesse no navegador**
   ```
   http://localhost:5000
   ```

---

## 🔐 Credenciais Padrão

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

**⚠️ IMPORTANTE**: Altere as senhas antes de usar em produção!

---

## 📁 Estrutura do Projeto

```
mysite/
├── app.py                          # Aplicação Flask principal
├── models.py                       # Modelos do banco de dados
├── requirements.txt                # Dependências Python
├── DEPLOY_GUIDE.md                 # Guia de deploy PythonAnywhere
├── README.md                       # Este arquivo
├── instance/
│   └── comrec.db                   # Banco de dados SQLite (criado automaticamente)
└── templates/
    ├── base.html                   # Template base
    ├── login.html                  # Página de login
    ├── dashboard_emissor.html      # Dashboard dos emissores
    ├── dashboard_tsre.html         # Dashboard TSRE
    ├── dashboard_admin.html        # Dashboard admin
    └── requisition_detail.html     # Detalhes + Chat
```

---

## 🎨 Recursos Visuais

- ✅ Design responsivo (mobile-first)
- ✅ Interface moderna com gradientes e glassmorphism
- ✅ Notificações visuais (flash messages)
- ✅ Badges coloridos para status
- ✅ Destaque visual para requisições com mensagens não lidas
- ✅ Sistema de chat em tempo real
- ✅ Ícones Bootstrap Icons

---

## 🔄 Fluxo de Trabalho

1. **Emissor** cria uma requisição de material
2. Requisição fica com status **"Pendente"**
3. **TSRE** visualiza a requisição no dashboard
4. **TSRE** pode alterar o status para:
   - **"Recebido"**: Material recebido com sucesso
   - **"Com Problema"**: Há algum problema com o material
5. Ambos podem trocar mensagens via sistema de observações
6. **Admin** tem visão geral de todo o sistema

---

## 📊 Regras de Negócio

### Validações
- ✅ Campo **PN** é obrigatório para todos
- ✅ Campo **SN** é obrigatório apenas para usuários **TCOE**
- ✅ Apenas **TSRE** pode alterar o status das requisições
- ✅ Emissores só visualizam suas próprias requisições
- ✅ TSRE e Admin visualizam todas as requisições

### Sistema de Notificações
- 🔔 Requisições com observações não lidas pela TSRE são destacadas em amarelo
- 🔔 Ícone de chat indica novas mensagens

---

## 🌐 Deploy no PythonAnywhere

Consulte o arquivo **[DEPLOY_GUIDE.md](DEPLOY_GUIDE.md)** para instruções detalhadas de como hospedar o sistema no PythonAnywhere (Free Tier).

---

## 🔒 Segurança

### Implementado
- ✅ Senhas com hash (Werkzeug)
- ✅ Autenticação via Flask-Login
- ✅ Controle de acesso baseado em roles
- ✅ Proteção de rotas com `@login_required`
- ✅ Validação de permissões em cada ação

### Recomendações para Produção
- 🔐 Alterar `SECRET_KEY` para valor aleatório seguro
- 🔐 Usar HTTPS (SSL/TLS)
- 🔐 Implementar rate limiting
- 🔐 Adicionar logs de auditoria
- 🔐 Configurar backup automático do banco de dados

---

## 🐛 Troubleshooting

### Banco de dados não foi criado
```bash
python
>>> from app import app, init_database
>>> init_database()
```

### Erro de importação
```bash
pip install -r requirements.txt --upgrade
```

### Porta 5000 já em uso
Altere a porta no final do `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8000)
```

---

## 📝 Licença

Este projeto foi desenvolvido para fins educacionais e de portfólio.

---

## 👨‍💻 Desenvolvedor

Desenvolvido como parte do portfólio de automações e sistemas web.

---

## 📞 Suporte

Para dúvidas ou sugestões sobre o sistema, consulte a documentação ou entre em contato.

---

**🎉 Sistema pronto para uso!**
