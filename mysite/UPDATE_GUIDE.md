
# 🔄 Guia de Atualização - COMREC no PythonAnywhere

Este guia descreve como atualizar sua aplicação no PythonAnywhere com as últimas alterações do GitHub.

## 📋 Pré-requisitos

1. O projeto já deve estar configurado no PythonAnywhere e conectado ao Git (conforme o Guia de Deploy).
2. Você deve ter feito login no [PythonAnywhere Dashboard](https://www.pythonanywhere.com).

---

## 🚀 Passo 1: Baixar as Atualizações (Git Pull)

1. Vá para a aba **Consoles**.
2. Abra um console **Bash** existente ou crie um novo.
3. Navegue até a pasta do seu projeto:
   ```bash
   cd ~/mysite
   ```
4. Baixe as alterações do GitHub:
   ```bash
   git pull origin main
   ```
   
   > **Nota:** Se você fez alterações diretas nos arquivos no PythonAnywhere, o git pode reclamar. Nesse caso, se você quiser **descartar** suas alterações locais e forçar a versão do GitHub, use:
   > ```bash
   > git fetch --all
   > git reset --hard origin/main
   > ```

---

## 🐍 Passo 2: Atualizar Banco de Dados (Se necessário)

Se houver alterações na estrutura do banco de dados (novas colunas, tabelas), você pode precisar rodar scripts de migração.

1. Ative o ambiente virtual:
   ```bash
   workon comrec-env
   ```
   
2. (Opcional) Rode scripts de correção se instruído:
   ```bash
   # Exemplo: python fix_db_schema.py
   ```
   
   *Para esta atualização específica (correção do nome no chat), não há alterações de banco de dados, então este passo pode ser pulado.*

---

## 🌐 Passo 3: Recarregar a Aplicação

Para que as alterações entrem em vigor, você precisa reiniciar o servidor web.

1. Vá para a aba **Web** no menu superior do PythonAnywhere.
2. Clique no botão verde **Reload <seu-usuario>.pythonanywhere.com**.

---

## ✅ Passo 4: Verificar

1. Acesse seu site.
2. Verifique se a correção/funcionalidade nova está funcionando conforme esperado.

---

## 🆘 Problemas Comuns

### "Permission denied"
Verifique se você está na pasta correta (`~/mysite`) e se tem permissão de escrita.

### "Merge conflict"
Significa que você editou arquivos no PythonAnywhere que também foram editados no GitHub. Se quiser manter o do GitHub, use o comando de reset mencionado acima.

### Mudanças não aparecem
Certifique-se de que clicou no botão **Reload** na aba Web. Se ainda não aparecer, tente limpar o cache do navegador (Ctrl+F5).
