# COMREC Sistema v2.0 - Documentação Completa

## 📋 Visão Geral

Sistema de Gestão de Recebimento de Materiais versão 2.0 com regras de negócio complexas, auditoria avançada e relatórios.

## 🆕 Novidades da Versão 2.0

### 1. Estrutura de Dados Aprimorada

#### Tabela `User`
- ✅ Campo `is_admin` para gestão de perfis
- ✅ Método `get_display_name()` para nome de exibição personalizado
- ✅ Suporte completo para alteração de senha

#### Tabela `Requisition`
- ✅ Campos separados: `nr_requisicao` (COMREC) e `nr_os` (TCOE)
- ✅ Campo `sn` aceita múltiplos Serial Numbers (separados por vírgula ou quebra de linha)
- ✅ Auditoria de visualização:
  - `tsre_viewed_at`: Timestamp de quando TSRE visualizou
  - `user_viewed_feedback_at`: Timestamp de quando Emissor viu feedback
- ✅ Métodos auxiliares:
  - `get_sn_list()`: Retorna lista de SNs
  - `get_requisition_number()`: Retorna número correto baseado no tipo
  - `has_unread_observations_by_emissor()`: Verifica observações não lidas
  - `has_unread_observations_by_tsre()`: Verifica observações não lidas

#### Tabela `Observation`
- ✅ Campo `read_by_emissor` para rastreamento bidirecional de leitura
- ✅ Campo `read_by_tsre` atualizado automaticamente

### 2. Regras de Negócio por Perfil

#### COMREC (A, B, C, D, SSS)
**Usernames Padronizados:** `comreca`, `comrecb`, `comrecc`, `comrecd`, `comrecsss`

**Campos Obrigatórios:**
- Nº Requisição ✅
- PN (Part Number) ✅
- Quantidade ✅
- UE (Unidade Executora) ✅
- DANFE ✅

**Campos Opcionais:**
- SN (Serial Numbers) - Suporta múltiplos

#### TCOE
**Username:** `tcoe`

**Campos Obrigatórios:**
- Nº OS ✅
- PN (Part Number) ✅
- SN (Serial Numbers) ✅ - **OBRIGATÓRIO e suporta múltiplos**
- Quantidade ✅
- UE (Unidade Executora) ✅

**Campos Específicos:**
- Ficha Histórico (Boolean)
- **SEM campo DANFE**

#### TSRE (Receptores)
**Username:** `tsre`

**Funcionalidades:**
- ✅ Observação em Massa (selecionar múltiplas requisições)
- ✅ Geração de Relatório PDF para conferência
- ✅ Visualização automática registrada
- ✅ Sistema de abas (Pendentes/Recebidas/Com Problemas)
- ✅ Filtro por setor persistente

#### Administrador (Seção COMREC)
**Username:** `admin`
**Nome de Exibição:** "Seção COMREC"

**Funcionalidades:**
- ✅ CRUD completo de usuários
  - Criar novo usuário
  - Excluir usuário
  - Resetar senha
- ✅ Relatórios Excel com filtros avançados:
  - Por Perfil/Setor
  - Por Período (data início/fim)
  - Por Status
- ✅ Dashboard de Auditoria:
  - Requisições pendentes não visualizadas pela TSRE
  - Requisições "Com Problema" não vistas pelo Emissor
- ✅ Sistema de abas completo

### 3. Interface e UX

#### Sistema de Abas
Todos os dashboards possuem 3 abas:
1. **Pendentes** (Badge amarelo)
2. **Recebidas** (Badge verde)
3. **Com Problemas** (Badge vermelho)

#### Filtros
- ✅ Filtro de Setor persistente (mantém-se ao trocar de abas)
- ✅ Filtros de data para relatórios
- ✅ Filtros de status

#### Gestão de Conta
- ✅ Rota `/change-password` para todos os usuários
- ✅ Validação de senha atual
- ✅ Confirmação de nova senha

### 4. Relatórios

#### PDF (TSRE)
- ✅ Checklist para conferência in-loco
- ✅ Contém: PN, SNs, Quantidade
- ✅ Checkbox vazio para visto manual
- ✅ Gerado via biblioteca `fpdf`

#### Excel (Admin)
- ✅ Exportação completa com filtros
- ✅ Formatação profissional (cabeçalhos coloridos)
- ✅ Colunas: ID, Data, Emissor, Nº Req/OS, PN, SN, Qtd, UE, DANFE, Status
- ✅ Gerado via biblioteca `openpyxl`

### 5. Auditoria Automática

#### Timestamps de Visualização
- ✅ `tsre_viewed_at`: Atualizado quando TSRE acessa dashboard ou detalhes
- ✅ `user_viewed_feedback_at`: Atualizado quando Emissor visualiza observações

#### Indicadores Visuais
- ✅ Ícones de "visto" vs "não visto" no dashboard admin
- ✅ Linhas destacadas (amarelo) para observações não lidas
- ✅ Contadores de requisições não visualizadas

## 🚀 Como Usar

### Instalação

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Executar aplicação
python app.py
```

### Usuários Padrão

| Username    | Senha | Perfil     | Tipo         |
|-------------|-------|------------|--------------|
| admin       | admin | Admin      | -            |
| tsre        | 123   | TSRE       | -            |
| comreca     | 123   | Emissor    | COMREC A     |
| comrecb     | 123   | Emissor    | COMREC B     |
| comrecc     | 123   | Emissor    | COMREC C     |
| comrecd     | 123   | Emissor    | COMREC D     |
| comrecsss   | 123   | Emissor    | COMREC SSS   |
| tcoe        | 123   | Emissor    | TCOE         |

### Fluxo de Trabalho

#### 1. Emissor (COMREC/TCOE)
1. Login com credenciais
2. Criar nova requisição (formulário específico para seu tipo)
3. Acompanhar status nas abas
4. Receber notificações de observações (linha amarela)
5. Responder observações

#### 2. TSRE
1. Login com credenciais
2. Visualizar todas as requisições (filtrar por setor se necessário)
3. Selecionar múltiplas requisições
4. Opções:
   - Enviar observação em massa
   - Gerar PDF para conferência
   - Alterar status individual
5. Marcar como Recebido ou Com Problema

#### 3. Admin
1. Login com credenciais
2. Visualizar estatísticas de auditoria
3. Gerar relatórios Excel com filtros
4. Gerenciar usuários:
   - Criar novos usuários
   - Resetar senhas
   - Excluir usuários
5. Monitorar requisições não visualizadas

## 📊 Estrutura de Arquivos

```
mysite/
├── app.py                          # Aplicação Flask principal
├── models.py                       # Modelos SQLAlchemy
├── requirements.txt                # Dependências
├── instance/
│   └── comrec.db                  # Banco de dados SQLite
└── templates/
    ├── base.html                  # Template base
    ├── login.html                 # Página de login
    ├── change_password.html       # Alteração de senha
    ├── dashboard_emissor.html     # Dashboard Emissor (com abas)
    ├── dashboard_tsre.html        # Dashboard TSRE (com abas)
    ├── dashboard_admin.html       # Dashboard Admin (com abas)
    ├── admin_users.html           # Gestão de usuários
    └── requisition_detail.html    # Detalhes da requisição
```

## 🔧 Tecnologias Utilizadas

- **Backend:** Flask 3.0.0
- **ORM:** SQLAlchemy 3.1.1
- **Autenticação:** Flask-Login 0.6.3
- **Frontend:** Bootstrap 5.3.0
- **PDF:** fpdf 1.7.2
- **Excel:** openpyxl 3.1.2
- **Banco de Dados:** SQLite

## 🌐 Deploy no PythonAnywhere

O sistema está 100% compatível com PythonAnywhere:
- ✅ Sem WebSockets
- ✅ Flask puro
- ✅ SQLite como banco de dados
- ✅ Todas as bibliotecas compatíveis

Consulte `DEPLOY_GUIDE.md` para instruções detalhadas de deploy.

## 🎨 Design

- Gradiente moderno (roxo/azul)
- Cards com glassmorphism
- Animações suaves
- Responsivo (Bootstrap 5)
- Ícones Bootstrap Icons
- Badges coloridos para status

## 📝 Notas Importantes

1. **Múltiplos SNs:** Digite os Serial Numbers separados por vírgula ou quebra de linha
2. **Auditoria:** Timestamps são atualizados automaticamente ao visualizar
3. **Filtros:** O filtro de setor persiste ao trocar de abas
4. **Segurança:** Senhas são armazenadas com hash (Werkzeug)
5. **Validações:** Campos obrigatórios são validados no backend

## 🔐 Segurança

- ✅ Senhas com hash (SHA-256)
- ✅ Proteção CSRF (Flask)
- ✅ Validação de permissões por rota
- ✅ Sessões seguras (Flask-Login)

## 📞 Suporte

Para dúvidas ou problemas, consulte a documentação ou entre em contato com o administrador do sistema.

---

**Versão:** 2.0  
**Data:** Dezembro 2024  
**Stack:** Flask + SQLAlchemy + Bootstrap 5
