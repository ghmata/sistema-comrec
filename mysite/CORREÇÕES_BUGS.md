# 🐛 CORREÇÕES DE BUGS - SISTEMA COMREC
## Debugging Backend Python (Flask + SQLAlchemy)

---

## 📋 RESUMO DAS CORREÇÕES IMPLEMENTADAS

### ✅ BUG 1: Contador da Aba "Com Problema" Zerado

**Problema Identificado:**
- O contador mostrava "0" mesmo com itens "Com Problema" no banco
- Causa: Variações de case sensitivity ("Com Problema", "com problema", "COM PROBLEMA", "Com Problema ")

**Solução Implementada:**

1. **Função Auxiliar `normalize_status()`** (linhas 34-62 do `app.py`)
   - Normaliza TODAS as variações de status para o formato padrão
   - Remove espaços extras com `.strip()`
   - Converte para lowercase antes de comparar
   - Retorna sempre: "Pendente", "Recebido" ou "Com Problema"

2. **Atualização da Rota `update_status()`** (linhas 462-505 do `app.py`)
   - Usa `normalize_status()` para garantir consistência
   - Salva sempre com capitalização correta no banco

3. **Script de Migração** (`fix_status_normalization.py`)
   - Corrige registros existentes no banco de dados
   - Normaliza todos os status para o formato padrão
   - Exibe estatísticas antes e depois

**Como Testar:**
```bash
# 1. Executar o script de migração (uma vez)
python fix_status_normalization.py

# 2. Reiniciar o servidor Flask
# 3. Verificar os contadores nas abas do Dashboard
```

---

### ✅ BUG 2: Falta de Notificação em "Com Problema"

**Problema Identificado:**
- Quando TSRE mudava status para "Com Problema", o Emissor não recebia notificação
- Causa: Sistema só criava notificações quando havia mensagens no chat manual

**Solução Implementada:**

1. **Notificação Automática** (linhas 479-488 do `app.py`)
   - Quando status muda para "Com Problema", cria automaticamente uma `Observation`
   - Mensagem: "⚠️ Status alterado para Com Problema. Por favor, verifique os detalhes."
   - `read_by_tsre = True` (TSRE já sabe, ela que alterou)
   - `read_by_emissor = False` (Emissor precisa ser notificado - bolinha vermelha)

2. **Verificação de Status Anterior**
   - Só cria notificação se o status MUDOU para "Com Problema"
   - Evita duplicação de notificações

**Como Testar:**
```
1. Login como TSRE
2. Alterar status de uma requisição para "Com Problema"
3. Logout e login como o Emissor daquela requisição
4. Verificar se aparece a bolinha vermelha de notificação
5. Abrir a requisição e verificar a mensagem automática
```

---

## 🔧 ARQUIVOS MODIFICADOS

### `app.py`
- **Linhas 34-62**: Nova função `normalize_status()`
- **Linhas 462-505**: Rota `update_status()` refatorada com:
  - Normalização de status (BUG FIX 1)
  - Criação automática de notificação (BUG FIX 2)

### `fix_status_normalization.py` (NOVO)
- Script de migração para corrigir dados existentes
- Execução única necessária

---

## 📊 LÓGICA DE NOTIFICAÇÕES

### Sistema de Observações (Chat)

**Campos da Tabela `Observation`:**
- `requisition_id`: ID da requisição
- `user_id`: Quem criou a observação
- `message`: Conteúdo da mensagem
- `read_by_tsre`: Boolean - TSRE já leu?
- `read_by_emissor`: Boolean - Emissor já leu?

**Regras de Notificação:**

1. **Emissor vê bolinha vermelha quando:**
   - Existe `Observation` com `read_by_emissor = False`
   - E o autor (`user_id`) é TSRE

2. **TSRE vê bolinha vermelha quando:**
   - Existe `Observation` com `read_by_tsre = False`
   - E o autor (`user_id`) é Emissor

3. **Notificação Automática "Com Problema":**
   - Criada pela TSRE (user_id = current_user.id)
   - `read_by_tsre = True` (ela já sabe)
   - `read_by_emissor = False` (emissor precisa ver)

---

## 🎯 GARANTIAS IMPLEMENTADAS

### Paranoia com Strings (Conforme Solicitado)

✅ **Todas as comparações de status usam:**
- `.strip()` - Remove espaços em branco
- `.lower()` - Converte para minúsculas antes de comparar
- Mapa de normalização centralizado

✅ **Salvamento no banco:**
- Sempre usa formato padronizado
- "Pendente", "Recebido", "Com Problema" (exatamente assim)

✅ **Templates Jinja2:**
- Continuam usando `selectattr('status', 'equalto', 'Com Problema')`
- Funciona porque agora o banco SEMPRE tem "Com Problema" (padronizado)

---

## 🚀 INSTRUÇÕES DE DEPLOY

### Passo 1: Aplicar Correções
```bash
# Já aplicadas no app.py
```

### Passo 2: Executar Migração
```bash
cd mysite
python fix_status_normalization.py
```

### Passo 3: Reiniciar Servidor
```bash
# Se estiver rodando localmente:
# Ctrl+C e depois:
python app.py

# Se estiver no PythonAnywhere:
# Reload Web App no dashboard
```

### Passo 4: Testar
1. ✅ Verificar contadores nas abas (Pendentes, Recebidos, Com Problemas)
2. ✅ Alterar status para "Com Problema" como TSRE
3. ✅ Verificar notificação aparece para Emissor
4. ✅ Verificar mensagem automática no chat

---

## 📝 NOTAS TÉCNICAS

### Por que não alterar os Templates?

Os templates usam `selectattr('status', 'equalto', 'Com Problema')` que é **case-sensitive**.
Ao invés de mudar todos os templates para usar comparações case-insensitive, 
**garantimos que o banco SEMPRE tenha o formato correto**.

Isso é mais eficiente e seguro porque:
- ✅ Centraliza a lógica no backend
- ✅ Evita erros de digitação em múltiplos templates
- ✅ Performance melhor (não precisa normalizar em cada template)

### Função `normalize_status()` é Reutilizável

Pode ser usada em:
- ✅ Criação de requisições
- ✅ Atualização de status
- ✅ Filtros e queries
- ✅ Scripts de migração
- ✅ Validações de formulário

---

## 🔍 DEBUGGING ADICIONAL

Se os contadores ainda estiverem zerados após aplicar as correções:

```python
# Abrir console Python no diretório mysite/
python

>>> from app import app, db
>>> from models import Requisition
>>> with app.app_context():
...     # Verificar status únicos no banco
...     statuses = db.session.query(Requisition.status).distinct().all()
...     print("Status únicos no banco:", [s[0] for s in statuses])
...     
...     # Contar por status (case-insensitive)
...     from sqlalchemy import func
...     problema = Requisition.query.filter(
...         func.lower(Requisition.status) == 'com problema'
...     ).count()
...     print(f"Total 'Com Problema' (case-insensitive): {problema}")
```

---

## ✅ CHECKLIST DE VALIDAÇÃO

- [x] Função `normalize_status()` criada
- [x] Rota `update_status()` atualizada
- [x] Notificação automática implementada
- [x] Script de migração criado
- [ ] Script de migração executado
- [ ] Servidor reiniciado
- [ ] Testes manuais realizados
- [ ] Contadores funcionando
- [ ] Notificações funcionando

---

**Data da Correção:** 2025-12-10  
**Desenvolvedor:** Antigravity AI  
**Status:** ✅ PRONTO PARA DEPLOY
