# Sistema ComRec (Local Windows)

Sistema de Controle de Materiais e Recebimento (ComRec), migrado para execução local.

## Pré-requisitos
-   Python 3.8 ou superior instalado no Windows.
-   Git (opcional, para clonagem).

## Instalação Rápida

O projeto já inclui um script automatizado para configuração e execução.

1.  Abra a pasta do projeto.
2.  Execute o arquivo **`run_local.bat`** (clique duplo).
    -   Ele criará o ambiente virtual automaticamente na primeira vez.
    -   Instalará as dependências.
    -   Iniciará o servidor.

## Execução Manual (Se preferir)

```bash
# 1. Configurar ambiente
python -m venv .venv
.venv\Scripts\activate

# 2. Instalar dependências
pip install -r mysite/requirements.txt

# 3. Rodar aplicação
python mysite/app.py
```

## Acesso
-   **URL**: `http://127.0.0.1:5000`
-   **Login Admin**: `admin` / `admin`
-   **Login Emissor**: `comreca` / `123`
-   **Login TCOE**: `tcoe` / `123`

## Estrutura de Arquivos
-   `mysite/app.py`: Núcleo da aplicação Flask.
-   `mysite/instance/comrec.db`: Banco de dados SQLite (criado automaticamente).
-   `mysite/templates/`: Arquivos HTML.
-   `run_local.bat`: Script facilitador para Windows.

## Troubleshooting

### Erro: "Ambiente virtual não encontrado" no script
Certifique-se de que o Python está no PATH do Windows. Tente rodar `python --version` no CMD.

### Erro 500 ou Banco de Dados não encontrado
O sistema deve criar a pasta `instance` automaticamente. Se houver erro, verifique se você tem permissão de escrita na pasta.
