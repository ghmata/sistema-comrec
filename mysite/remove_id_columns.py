# Script para remover colunas ID do dashboard_tsre.html

file_path = r"c:\Users\gabri\OneDrive\Desktop\Freela\Portifólio - Automações\Charec - Remake\mysite\templates\dashboard_tsre.html"

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Remover <th>ID</th> das 3 tabelas
content = content.replace('<th>ID</th>', '')

# Remover <td>{{ req.id }}</td> das 3 tabelas
content = content.replace('<td>{{ req.id }}</td>', '')

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Colunas ID removidas do dashboard_tsre.html")
