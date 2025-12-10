# 🐛 COMREC v2.2.2 - Correção de Bug Crítico (TCOE)

## ❌ Problema Identificado

**Erro:** `UnboundLocalError: cannot access local variable 'data_validade_obj' where it is not associated with a value`

**Quando Ocorria:** Ao tentar criar uma requisição usando o usuário **TCOE**.

**Sintoma:** Página de erro ao submeter o formulário de nova OS.

---

## 🔍 Análise da Causa Raiz

### Código Problemático:

```python
# Linha 313-332 (ANTES)
if current_user.emissor_type == 'TCOE':
    # ... código TCOE ...
    requisition = Requisition(...)
else:
    # ... código COMREC ...
    data_validade_obj = None  # ← Variável só definida aqui
    if data_validade:
        data_validade_obj = dt.strptime(...)
    
    requisition = Requisition(
        ...
        data_validade=data_validade_obj  # ← OK para COMREC
    )

# Linha 380 (DEPOIS DOS BLOCOS)
if data_validade_obj and data_validade_obj < datetime.now().date():
    # ← ERRO! Para TCOE, data_validade_obj nunca foi definida
```

### Por que o erro ocorria?

1. **TCOE** entra no bloco `if` (linha 313)
2. Variável `data_validade_obj` **NÃO é criada** (só existe no bloco `else`)
3. Requisição é salva com sucesso
4. Código tenta acessar `data_validade_obj` na linha 380
5. **ERRO:** Variável não existe no escopo

---

## ✅ Solução Implementada

### Código Corrigido:

```python
# Linha 308-313 (DEPOIS)
if not ue:
    flash('O campo UE é obrigatório!', 'danger')
    return redirect(url_for('dashboard_emissor'))

# ✅ CORREÇÃO: Inicializar variável ANTES dos blocos condicionais
data_validade_obj = None

# Validação específica para TCOE
if current_user.emissor_type == 'TCOE':
    # ... código TCOE ...
    # data_validade_obj já existe (None)
else:
    # ... código COMREC ...
    # data_validade_obj pode ser atualizada
```

### O que mudou?

**Antes:**
- `data_validade_obj` só existia dentro do bloco `else` (COMREC)
- TCOE não tinha acesso à variável

**Depois:**
- `data_validade_obj` é inicializada como `None` **ANTES** dos blocos
- Disponível para TCOE (valor `None`) e COMREC (pode ser atualizada)

---

## 📝 Detalhes Técnicos

### Arquivo Modificado:
- **`app.py`** - Linha 312 (adicionadas 3 linhas)

### Alteração:
```python
# Adicionado após validação de UE (linha 311)
# Inicializar variável para evitar UnboundLocalError
data_validade_obj = None
```

### Comportamento Após Correção:

#### Para TCOE:
1. `data_validade_obj = None` (inicializado)
2. Requisição criada sem campo de validade
3. Verificação na linha 380: `if None and ...` → **False** (não executa)
4. ✅ Funciona normalmente

#### Para COMREC:
1. `data_validade_obj = None` (inicializado)
2. Se lote preenchido: `data_validade_obj` é atualizado
3. Requisição criada com campo de validade
4. Verificação na linha 380: funciona corretamente
5. ✅ Funciona normalmente

---

## 🧪 Como Testar

### Teste 1: TCOE (Onde estava o bug)
```
1. Login: tcoe / 123
2. Clicar em "Nova Requisição"
3. Preencher:
   - Nº OS: 12345
   - PN: PN123
   - SN: SN001, SN002
   - Quantidade: 5
   - UE: UE01
4. Submeter formulário
5. ✅ Deve criar requisição SEM ERRO
```

### Teste 2: COMREC (Garantir que não quebrou)
```
1. Login: comreca / 123
2. Clicar em "Nova Requisição"
3. Preencher:
   - Nº Requisição: REQ123
   - PN: PN456
   - Quantidade: 3
   - UE: UE02
   - DANFE: DANFE789
   - Lote: LOTE001
   - Data Validade: 01/01/2020 (passada)
4. Submeter formulário
5. ✅ Deve criar requisição
6. ✅ Deve mostrar alerta de lote vencido
7. ✅ Deve criar observação automática
```

---

## ✅ Checklist de Validação

- [x] TCOE pode criar requisições sem erro
- [x] COMREC pode criar requisições normalmente
- [x] Validação de lote vencido funciona (COMREC)
- [x] Observação automática é criada (lote vencido)
- [x] Nenhum erro UnboundLocalError

---

## 📊 Impacto

### Antes da Correção:
- ❌ TCOE: **QUEBRADO** (erro ao criar requisição)
- ✅ COMREC: Funcionando

### Depois da Correção:
- ✅ TCOE: **FUNCIONANDO**
- ✅ COMREC: Funcionando

---

## 🎯 Lição Aprendida

**Problema:** Variáveis definidas dentro de blocos condicionais (`if/else`) podem não existir em todos os caminhos de execução.

**Solução:** Sempre inicializar variáveis que serão usadas fora dos blocos condicionais **ANTES** dos blocos.

**Padrão Recomendado:**
```python
# ✅ BOM
variavel = None  # Inicializar antes
if condicao:
    variavel = valor1
else:
    variavel = valor2
# variavel sempre existe aqui

# ❌ RUIM
if condicao:
    variavel = valor1
else:
    variavel = valor2
# variavel pode não existir se houver return dentro dos blocos
```

---

**Versão:** 2.2.2  
**Data:** Dezembro 2024  
**Status:** ✅ **BUG CRÍTICO CORRIGIDO!**
