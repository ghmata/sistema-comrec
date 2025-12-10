"""
WSGI Configuration File para PythonAnywhere
============================================

IMPORTANTE: Este arquivo deve ser copiado para o WSGI configuration file
do PythonAnywhere, substituindo TODO o conteúdo existente.

Caminho no PythonAnywhere:
/var/www/seu_usuario_pythonanywhere_com_wsgi.py

ATENÇÃO: Substitua 'seu_usuario' pelo seu username real do PythonAnywhere!
"""

import sys
import os

# ============================================================
# CONFIGURAÇÃO DO PATH DO PROJETO
# ============================================================
# IMPORTANTE: Substitua 'seu_usuario' pelo seu username do PythonAnywhere
project_home = '/home/seu_usuario/mysite'

if project_home not in sys.path:
    sys.path.insert(0, project_home)

# ============================================================
# CONFIGURAÇÃO DE VARIÁVEIS DE AMBIENTE
# ============================================================
os.environ['FLASK_APP'] = 'app.py'

# ============================================================
# IMPORTAR A APLICAÇÃO FLASK
# ============================================================
from app import app as application
from app import init_database

# ============================================================
# INICIALIZAR O BANCO DE DADOS
# ============================================================
# Isso garante que as tabelas sejam criadas e os usuários padrão
# sejam inseridos na primeira execução
init_database()

# ============================================================
# CONFIGURAÇÃO ADICIONAL (OPCIONAL)
# ============================================================
# Se você quiser desabilitar o modo debug em produção:
# application.config['DEBUG'] = False

# Se você quiser usar um secret key diferente:
# application.config['SECRET_KEY'] = 'sua-chave-secreta-de-producao'

"""
INSTRUÇÕES DE USO:
==================

1. Acesse o PythonAnywhere Dashboard
2. Vá em "Web" no menu superior
3. Role até a seção "Code"
4. Clique no link do WSGI configuration file
5. DELETE TODO O CONTEÚDO do arquivo
6. COPIE E COLE este código completo
7. SUBSTITUA 'seu_usuario' pelo seu username real
8. Clique em "Save" (Ctrl+S)
9. Volte para a página Web e clique em "Reload"

EXEMPLO:
--------
Se seu username é "joaosilva", a linha deve ficar:
project_home = '/home/joaosilva/mysite'

VERIFICAÇÃO:
------------
Após salvar e recarregar, acesse seu site:
https://seu_usuario.pythonanywhere.com

Se aparecer erro 500, verifique os logs em:
Web → Log files → Error log
"""
