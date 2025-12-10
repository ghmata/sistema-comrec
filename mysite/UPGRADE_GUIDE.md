# 🚀 Guia de Atualização para v2.0

## Opção 1: Instalação Limpa (Recomendado para Desenvolvimento)

Se você quer começar do zero com a v2.0:

```bash
# 1. Fazer backup do banco de dados atual (se existir)
cp instance/comrec.db instance/comrec_backup.db

# 2. Remover banco de dados antigo
rm instance/comrec.db

# 3. Instalar novas dependências
pip install -r requirements.txt

# 4. Executar aplicação (criará novo banco automaticamente)
python app.py
```

Os usuários padrão serão criados automaticamente:
- `admin` / `admin`
- `tsre` / `123`
- `comreca` / `123`
- `comrecb` / `123`
- `comrecc` / `123`
- `comrecd` / `123`
- `comrecsss` / `123`
- `tcoe` / `123`

---

## Opção 2: Migração do Banco Existente

Se você quer manter os dados da v1.0:

```bash
# 1. Fazer backup do banco de dados
cp instance/comrec.db instance/comrec_backup.db

# 2. Instalar novas dependências
pip install -r requirements.txt

# 3. Executar script de migração
python migrate_to_v2.py

# 4. Executar aplicação
python app.py
```

### ⚠️ Notas sobre Migração:

1. **Backup Automático:** O script cria tabelas de backup automaticamente
2. **Usernames:** Usernames com underline serão atualizados (ex: `comrec_a` → `comreca`)
3. **Dados Preservados:** Todas as requisições e observações serão mantidas
4. **Novas Colunas:** Campos novos serão adicionados com valores padrão

---

## Opção 3: Deploy no PythonAnywhere

### Primeira Vez:

1. Faça upload de todos os arquivos para `/home/seuusername/mysite/`
2. Configure o WSGI conforme `DEPLOY_GUIDE.md`
3. Instale dependências no console Bash:
   ```bash
   pip3.10 install --user -r requirements.txt
   ```
4. Inicialize o banco:
   ```bash
   python3.10 app.py
   ```
5. Recarregue a aplicação web

### Atualizando de v1.0 para v2.0:

1. Faça backup do banco de dados:
   ```bash
   cp instance/comrec.db instance/comrec_backup.db
   ```

2. Atualize os arquivos:
   - `app.py`
   - `models.py`
   - `requirements.txt`
   - Todos os templates em `templates/`

3. Instale novas dependências:
   ```bash
   pip3.10 install --user fpdf openpyxl
   ```

4. Execute migração:
   ```bash
   python3.10 migrate_to_v2.py
   ```

5. Recarregue a aplicação web no painel do PythonAnywhere

---

## 🧪 Testando a Instalação

Após a instalação/migração, teste:

### 1. Login
- ✅ Faça login com `admin` / `admin`
- ✅ Verifique se o menu mostra "Gestão de Usuários"
- ✅ Verifique se o menu mostra "Alterar Senha"

### 2. Dashboard com Abas
- ✅ Verifique se existem 3 abas: Pendentes, Recebidas, Com Problemas
- ✅ Teste trocar entre as abas
- ✅ Verifique os contadores de badges

### 3. Criar Requisição (COMREC)
- ✅ Login com `comreca` / `123`
- ✅ Criar nova requisição
- ✅ Verificar campos obrigatórios: Nº Requisição, PN, Qtd, UE, DANFE
- ✅ Testar campo SN com múltiplos valores (separados por vírgula)

### 4. Criar Requisição (TCOE)
- ✅ Login com `tcoe` / `123`
- ✅ Criar nova requisição
- ✅ Verificar campos obrigatórios: Nº OS, PN, SN, Qtd, UE
- ✅ Verificar que campo DANFE NÃO aparece
- ✅ Verificar campo Ficha Histórico

### 5. TSRE - Observação em Massa
- ✅ Login com `tsre` / `123`
- ✅ Selecionar múltiplas requisições (checkboxes)
- ✅ Clicar em "Observação em Massa"
- ✅ Enviar mensagem para todas

### 6. TSRE - Relatório PDF
- ✅ Selecionar requisições
- ✅ Clicar em "Gerar PDF"
- ✅ Verificar download do PDF
- ✅ Abrir PDF e verificar conteúdo

### 7. Admin - Gestão de Usuários
- ✅ Login com `admin` / `admin`
- ✅ Acessar "Gestão de Usuários"
- ✅ Criar novo usuário
- ✅ Resetar senha de um usuário
- ✅ Excluir usuário (criar um teste antes)

### 8. Admin - Relatório Excel
- ✅ No dashboard admin
- ✅ Preencher filtros (setor, status, datas)
- ✅ Clicar em "Gerar Excel"
- ✅ Verificar download do arquivo .xlsx
- ✅ Abrir Excel e verificar formatação

### 9. Auditoria
- ✅ Criar requisição como emissor
- ✅ Login como TSRE e visualizar
- ✅ Login como admin
- ✅ Verificar ícone "visto" na coluna "TSRE Viu"

### 10. Alterar Senha
- ✅ Login com qualquer usuário
- ✅ Clicar no menu do usuário → "Alterar Senha"
- ✅ Alterar senha
- ✅ Fazer logout e login com nova senha

---

## 📦 Dependências Novas

A v2.0 adiciona duas novas bibliotecas:

```txt
fpdf==1.7.2        # Para geração de PDF
openpyxl==3.1.2    # Para geração de Excel
```

Certifique-se de instalá-las:
```bash
pip install fpdf openpyxl
```

---

## 🔄 Rollback (Se Necessário)

Se algo der errado, você pode voltar para a v1.0:

```bash
# 1. Restaurar backup do banco de dados
cp instance/comrec_backup.db instance/comrec.db

# 2. Restaurar arquivos antigos da v1.0
# (use git ou seus backups)

# 3. Remover novas dependências (opcional)
pip uninstall fpdf openpyxl
```

---

## 📞 Suporte

Se encontrar problemas:

1. Verifique os logs de erro
2. Confirme que todas as dependências estão instaladas
3. Verifique se o banco de dados foi migrado corretamente
4. Consulte `README_V2.md` para documentação completa

---

## ✅ Checklist de Atualização

- [ ] Backup do banco de dados criado
- [ ] Novas dependências instaladas (`fpdf`, `openpyxl`)
- [ ] Migração executada (se aplicável)
- [ ] Aplicação iniciada sem erros
- [ ] Login testado
- [ ] Abas funcionando
- [ ] Formulários COMREC/TCOE testados
- [ ] Observação em massa testada
- [ ] PDF gerado com sucesso
- [ ] Excel gerado com sucesso
- [ ] Gestão de usuários testada
- [ ] Alteração de senha testada

---

**Versão:** 2.0  
**Última Atualização:** Dezembro 2024
