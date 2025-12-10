# INSTRUÇÕES: Barra de Pesquisa Avançada - Implementação Frontend

## Código HTML para substituir nos templates

### Para dashboard_emissor.html, dashboard_tsre.html e dashboard_admin.html

Substitua a seção "NOVA FEATURE: Barra de Pesquisa" por:

```html
<!-- NOVA FEATURE: Barra de Pesquisa Avançada -->
<form method="GET" class="mb-3">
    <div class="input-group">
        <select class="form-select" name="search_filter" style="max-width: 180px;">
            <option value="geral" {% if search_filter == 'geral' or not search_filter %}selected{% endif %}>Busca Geral</option>
            <option value="pn" {% if search_filter == 'pn' %}selected{% endif %}>PN</option>
            <option value="sn" {% if search_filter == 'sn' %}selected{% endif %}>SN</option>
            <option value="id_doc" {% if search_filter == 'id_doc' %}selected{% endif %}>Nº Req/OS</option>
        </select>
        <input type="text" class="form-control" name="q"
            placeholder="Digite sua busca..." value="{{ search_query or '' }}">
        <button class="btn btn-primary" type="submit"><i class="bi bi-search"></i> Buscar</button>
        {% if search_query %}
        <a href="{{ url_for('dashboard_emissor') }}" class="btn btn-secondary">Limpar</a>
        {% endif %}
    </div>
    {% if search_query %}
    <small class="text-muted">
        Buscando por: "{{ search_query }}" 
        {% if search_filter == 'pn' %}(apenas PN)
        {% elif search_filter == 'sn' %}(apenas SN)
        {% elif search_filter == 'id_doc' %}(apenas Nº Req/OS)
        {% else %}(em todos os campos)
        {% endif %}
    </small>
    {% endif %}
</form>
```

### Para dashboard_tsre.html (que já tem filtro de setor)

O formulário deve manter o filtro de setor existente:

```html
<form method="GET" class="row g-3 mb-3">
    <div class="col-md-3">
        <label for="emissor" class="form-label">Filtrar por Setor</label>
        <select class="form-select" id="emissor" name="emissor" onchange="this.form.submit()">
            <option value="">Todos os Setores</option>
            {% for emissor in emissores %}
            <option value="{{ emissor }}" {% if emissor_filter==emissor %}selected{% endif %}>
                {{ emissor }}
            </option>
            {% endfor %}
        </select>
    </div>
    <div class="col-md-9">
        <label for="search" class="form-label">Busca Avançada</label>
        <div class="input-group">
            <select class="form-select" name="search_filter" style="max-width: 160px;">
                <option value="geral" {% if search_filter == 'geral' or not search_filter %}selected{% endif %}>Geral</option>
                <option value="pn" {% if search_filter == 'pn' %}selected{% endif %}>PN</option>
                <option value="sn" {% if search_filter == 'sn' %}selected{% endif %}>SN</option>
                <option value="id_doc" {% if search_filter == 'id_doc' %}selected{% endif %}>Nº Req/OS</option>
            </select>
            <input type="text" class="form-control" id="search" name="q" 
                   placeholder="Digite sua busca..." value="{{ search_query or '' }}">
            <button class="btn btn-primary" type="submit"><i class="bi bi-search"></i> Buscar</button>
            {% if search_query or emissor_filter %}
            <a href="{{ url_for('dashboard_tsre') }}" class="btn btn-secondary">Limpar</a>
            {% endif %}
        </div>
        {% if search_query %}
        <small class="text-muted">
            Buscando: "{{ search_query }}"
            {% if search_filter == 'pn' %}(PN)
            {% elif search_filter == 'sn' %}(SN)
            {% elif search_filter == 'id_doc' %}(Nº Req/OS)
            {% else %}(todos os campos)
            {% endif %}
        </small>
        {% endif %}
    </div>
</form>
```

## ✅ BACKEND JÁ IMPLEMENTADO

O backend já está 100% funcional em:
- dashboard_emissor (linhas 390-443)
- dashboard_tsre (linhas 444-517)
- dashboard_admin (linhas 538-724)

## 📝 PRÓXIMOS PASSOS MANUAIS

1. Abra `dashboard_emissor.html`
2. Localize a seção "NOVA FEATURE: Barra de Pesquisa" (linha ~25)
3. Substitua pelo código HTML acima
4. Repita para `dashboard_tsre.html` (usando a versão com filtro de setor)
5. Repita para `dashboard_admin.html`

## 🎯 TESTE

Após a implementação, teste:
1. Busca Geral: Digite "ABC" → deve buscar em PN, SN, Nº Req e Nº OS
2. Busca por PN: Selecione "PN" e digite "ABC" → busca apenas em PN
3. Busca por SN: Selecione "SN" e digite "123" → busca apenas em SN
4. Busca por Nº Req/OS: Selecione "Nº Req/OS" e digite "456" → busca em nr_requisicao e nr_os
5. Verifique que os contadores das abas NÃO mudam com a busca
