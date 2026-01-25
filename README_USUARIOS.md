# Gestão de Usuários - ComRec (Modelo Individual)

Este documento detalha o novo modelo de gestão de usuários do sistema ComRec, implementado na versão 2.0.

## 🔄 Mudança de Conceito

| Modelo Antigo (Deprecated) | Novo Modelo (Atual) |
| :--- | :--- |
| 1 Usuário Genérico por Setor (ex: `comrecd`) | **Múltiplos Usuários por Setor** (ex: `sgt_patricio`, `cb_silva`) |
| Senha compartilhada | **Senha individual** |
| Sem rastreabilidade de quem fez o quê | **Auditoria completa** (quem criou cada requisição) |
| Visualização restrita ao usuário logado | **Visualização compartilhada por setor** (todos do setor veem os itens) |

## 👥 Como Cadastrar Usuários

O processo técnico no painel Admin (`/admin/users`) permanece o mesmo, mas a estratégia muda:

1.  Acesse o **Dashboard Admin** > **Usuários**.
2.  Clique em **Criar Usuário**.
3.  Preencha os dados seguindo a lógica do setor:
    *   **Username**: Identificação pessoal (ex: `sgt_patricio`, `nome.sobrenome`).
    *   **Role**: `Emissor`.
    *   **Tipo de Emissor**: Selecione o setor correto (ex: `COMREC D`).
        *   ⚠️ **CRÍTICO**: É este campo que "liga" os usuários. Se você criar 10 usuários com o tipo `COMREC D`, todos eles poderão ver e gerenciar as requisições da COMREC D.

### Exemplo Prático

Se a **COMREC A** tem 3 militares, você criará:

1.  **Usuário**: `militar.um` | **Tipo**: `COMREC A`
2.  **Usuário**: `militar.dois` | **Tipo**: `COMREC A`
3.  **Usuário**: `militar.tres` | **Tipo**: `COMREC A`

Resultado:
*   O `militar.um` faz login com sua senha pessoal.
*   Ele vê as requisições criadas por `militar.dois` e `militar.tres` no dashboard.
*   Na coluna **"Cadastrado por"**, o sistema mostrará exatamente qual dos três criou o item.

## 🛡️ Segurança e Auditoria

*   **Isolamento**: Um usuário da `COMREC A` **NUNCA** verá dados da `COMREC B`.
*   **Rastreabilidade**: Todas as requisições agora possuem o "carimbo" do autor original.
*   **Edição**: As permissões de visualização e edição seguem a regra do setor.

## ❓ Perguntas Frequentes

**P: O que acontece com os usuários antigos (ex: `comreca`)?**
R: Eles continuam funcionando normalmente. O sistema trata `comreca` como apenas mais um usuário do setor `COMREC A`.

**P: Posso ter um usuário sem setor?**
R: Não se ele for um Emissor. Todo emissor deve ter um `Tipo de Emissor` definido para que a visibilidade funcione.
