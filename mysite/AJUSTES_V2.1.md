# 📋 COMREC v2.1 - Ajustes Críticos Implementados

## ✅ Resumo das Alterações

### 1. ✅ CORREÇÃO VISUAL: Z-Index (Sobreposição de Menus)

**Problema Resolvido:** Modais e dropdowns agora aparecem corretamente sobre as tabelas.

**Arquivos Alterados:**
- `templates/base.html` - CSS global com z-index correto
- `templates/dashboard_emissor.html` - CSS local adicional

**CSS Implementado:**
```css
.modal {
    z-index: 1055 !important;
}

.modal-backdrop {
    z-index: 1050 !important;
}

.dropdown-menu {
    z-index: 1060 !important;
}

.table-responsive {
    z-index: 1 !important;
}
```

---

### 2. ✅ AJUSTE DE COLUNAS: Coluna ID Oculta

**Regra Implementada:** Coluna "ID" removida visualmente para perfis COMREC e TSRE.

**Arquivos Alterados:**
- `templates/dashboard_emissor.html` - 3 tabelas (Pendentes, Recebidas, Com Problemas)
- `templates/dashboard_tsre.html` - 3 tabelas (Pendentes, Recebidas, Com Problemas)

**Resultado:**
- ✅ ID removido do `<thead>` (cabeçalho)
- ✅ ID removido do `<tbody>` (linhas de dados)
- ✅ ID mantido apenas no código para lógica de seleção (value dos checkboxes)

---

### 3. ✅ NOVA REGRA DE NEGÓCIO: Lote e Validade

#### A. Banco de Dados

**Arquivo:** `models.py`

**Campos Adicionados:**
```python
lote = db.Column(db.String(100))  # Lote (opcional) - Apenas COMREC
data_validade = db.Column(db.Date)  # Data de Validade (obrigatório se lote preenchido)
```

**Script SQL:** `sql_updates_lote_validade.sql`
```sql
ALTER TABLE requisitions ADD COLUMN lote VARCHAR(100);
ALTER TABLE requisitions ADD COLUMN data_validade DATE;
```

#### B. Formulário (Frontend)

**Arquivo:** `templates/dashboard_emissor.html`

**Campos Adicionados:**
1. **Lote** (opcional)
   - Input text
   - Evento `onkeyup="toggleDataValidade()"`

2. **Data de Validade** (condicional)
   - Input date
   - Inicialmente oculto (`display: none`)
   - Aparece e torna-se obrigatório quando Lote é preenchido

**JavaScript Implementado:**
```javascript
function toggleDataValidade() {
    const loteInput = document.getElementById('lote');
    const dataValidadeDiv = document.getElementById('data_validade_div');
    const dataValidadeInput = document.getElementById('data_validade');
    
    if (loteInput.value.trim().length > 0) {
        // Lote preenchido: mostrar e tornar obrigatório
        dataValidadeDiv.style.display = 'block';
        dataValidadeInput.required = true;
    } else {
        // Lote vazio: ocultar e remover obrigatoriedade
        dataValidadeDiv.style.display = 'none';
        dataValidadeInput.required = false;
        dataValidadeInput.value = '';
    }
}
```

#### C. Backend (Validação)

**Arquivo:** `app.py` - Função `new_requisition()`

**Validações Implementadas:**
```python
# Capturar campos
lote = request.form.get('lote', '').strip()
data_validade = request.form.get('data_validade', '').strip()

# Validação condicional
if lote and not data_validade:
    flash('Se o Lote for informado, a Data de Validade é obrigatória!', 'danger')
    return redirect(url_for('dashboard_emissor'))

# Processar data
data_validade_obj = None
if data_validade:
    try:
        from datetime import datetime as dt
        data_validade_obj = dt.strptime(data_validade, '%Y-%m-%d').date()
    except ValueError:
        flash('Data de Validade inválida!', 'danger')
        return redirect(url_for('dashboard_emissor'))

# Salvar no banco
requisition = Requisition(
    ...
    lote=lote if lote else None,
    data_validade=data_validade_obj,
    ...
)
```

---

### 4. ✅ CORREÇÃO DO RELATÓRIO PDF (Backend Python)

**Arquivo:** `app.py` - Função `generate_pdf_report()`

#### Alterações Implementadas:

**A. Orientação Paisagem (Landscape)**
```python
pdf = FPDF(orientation='L', unit='mm', format='A4')  # L = Landscape
```

**B. Colunas do Relatório (SEM ID)**

| Coluna | Largura | Descrição |
|--------|---------|-----------|
| DANFE | 30mm | Número da DANFE |
| PN | 35mm | Part Number |
| SN | 40mm | Serial Numbers (até 2, com "...") |
| Qtd | 15mm | Quantidade |
| Lote | 25mm | Lote do material |
| Validade | 25mm | Data de validade (dd/mm/yyyy) |
| Observações | 60mm | **Campo vazio para anotações manuais** |
| Confere | 15mm | Checkbox vazio [ ] |

**C. Código da Tabela:**
```python
# Cabeçalhos
pdf.set_font('Arial', 'B', 9)
pdf.cell(30, 8, 'DANFE', 1, 0, 'C')
pdf.cell(35, 8, 'PN', 1, 0, 'C')
pdf.cell(40, 8, 'SN', 1, 0, 'C')
pdf.cell(15, 8, 'Qtd', 1, 0, 'C')
pdf.cell(25, 8, 'Lote', 1, 0, 'C')
pdf.cell(25, 8, 'Validade', 1, 0, 'C')
pdf.cell(60, 8, 'Observacoes', 1, 0, 'C')
pdf.cell(15, 8, 'Confere', 1, 1, 'C')

# Dados
for req_id in requisition_ids:
    requisition = Requisition.query.get(int(req_id))
    if requisition:
        pdf.cell(30, 8, danfe[:20], 1, 0, 'L')
        pdf.cell(35, 8, pn[:25], 1, 0, 'L')
        pdf.cell(40, 8, sn_text[:30], 1, 0, 'L')
        pdf.cell(15, 8, qtd, 1, 0, 'C')
        pdf.cell(25, 8, lote[:15], 1, 0, 'L')
        pdf.cell(25, 8, validade, 1, 0, 'C')
        pdf.cell(60, 8, '', 1, 0, 'L')  # VAZIO para anotações
        pdf.cell(15, 8, '[ ]', 1, 1, 'C')  # Checkbox
```

**D. Rodapé Informativo:**
```python
pdf.ln(5)
pdf.set_font('Arial', 'I', 8)
pdf.cell(0, 5, 'Nota: Preencha a coluna "Observacoes" com anotacoes durante a conferencia.', 0, 1)
pdf.cell(0, 5, 'Marque o checkbox "Confere" apos verificar cada item.', 0, 1)
```

---

## 📦 Arquivos Criados/Modificados

### Novos Arquivos:
1. ✅ `sql_updates_lote_validade.sql` - Script de migração do banco
2. ✅ `remove_id_columns.py` - Script auxiliar para remover colunas ID

### Arquivos Modificados:
1. ✅ `models.py` - Adicionados campos `lote` e `data_validade`
2. ✅ `app.py` - Validação de Lote/Validade + PDF atualizado
3. ✅ `templates/base.html` - CSS global de z-index
4. ✅ `templates/dashboard_emissor.html` - Campos Lote/Validade + CSS z-index + Remoção de ID
5. ✅ `templates/dashboard_tsre.html` - Remoção de coluna ID

---

## 🧪 Como Testar

### 1. Atualizar Banco de Dados
```bash
# Parar a aplicação (CTRL+C)
cd mysite
python
>>> from app import app, db
>>> from sqlalchemy import text
>>> with app.app_context():
...     db.session.execute(text("ALTER TABLE requisitions ADD COLUMN lote VARCHAR(100)"))
...     db.session.execute(text("ALTER TABLE requisitions ADD COLUMN data_validade DATE"))
...     db.session.commit()
>>> exit()
```

### 2. Testar Z-Index
1. Login como `comreca` / `123`
2. Abrir menu de usuário (canto superior direito)
3. Verificar que o dropdown aparece sobre a tabela
4. Clicar em "Nova Requisição"
5. Verificar que o modal aparece sobre a tabela

### 3. Testar Lote e Validade
1. Login como `comreca` / `123`
2. Clicar em "Nova Requisição"
3. Preencher campos obrigatórios
4. **Deixar Lote vazio** → Data de Validade deve estar oculta
5. **Digitar algo no Lote** → Data de Validade deve aparecer e ser obrigatória
6. **Apagar o Lote** → Data de Validade deve desaparecer
7. Criar requisição com Lote e Validade preenchidos
8. Verificar que foi salvo corretamente

### 4. Testar Coluna ID Oculta
1. Login como `comreca` / `123`
2. Verificar tabelas nas 3 abas
3. Confirmar que coluna "ID" não aparece
4. Login como `tsre` / `123`
5. Verificar tabelas nas 3 abas
6. Confirmar que coluna "ID" não aparece

### 5. Testar PDF Atualizado
1. Login como `tsre` / `123`
2. Selecionar algumas requisições (com Lote e Validade se possível)
3. Clicar em "Gerar PDF"
4. Abrir o PDF baixado
5. Verificar:
   - ✅ Orientação paisagem
   - ✅ Colunas: DANFE, PN, SN, Qtd, Lote, Validade, Observações, Confere
   - ✅ Coluna "Observações" vazia (espaço para escrever)
   - ✅ Checkbox "Confere" vazio [ ]
   - ✅ SEM coluna ID

---

## 📊 Checklist de Validação

- [x] Z-Index corrigido (modais sobre tabelas)
- [x] Coluna ID removida (COMREC e TSRE)
- [x] Campos Lote e Validade adicionados ao banco
- [x] Formulário com lógica condicional (JavaScript)
- [x] Validação backend (Lote → Validade obrigatória)
- [x] PDF em orientação paisagem
- [x] PDF com novas colunas (Lote, Validade, Observações)
- [x] PDF sem coluna ID
- [x] Coluna "Observações" vazia para anotações
- [x] Checkbox "Confere" vazio

---

## 🚀 Próximos Passos

1. **Parar a aplicação** (CTRL+C no terminal)
2. **Executar migração do banco** (comandos acima)
3. **Reiniciar a aplicação** (`python app.py`)
4. **Testar todas as funcionalidades** (checklist acima)
5. **Validar com usuários finais**

---

**Versão:** 2.1  
**Data:** Dezembro 2024  
**Status:** ✅ Implementado e Pronto para Testes
