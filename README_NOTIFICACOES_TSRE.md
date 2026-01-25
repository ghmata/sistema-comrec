# Sistema de Notificações TSRE

O sistema ComRec agora possui um sistema inteligente de notificações visuais para ajudar a equipe TSRE a identificar rapidamente quais materiais precisam de atenção.

## Como Funciona

### 1. O que é um "Flag" (Indicador Visual)?

É uma marcação visual (Etiqueta vermelha "Novo" e linha destacada) que aparece no **Dashboard TSRE** quando um material sofreu alguma alteração que você ainda não viu.

### 2. Quando o Flag aparece?

O flag aparece automaticamente para você quando:
*   Um novo material é criado.
*   Um emissor altera o status de um material.
*   Um emissor edita os dados de um material.
*   Outro usuário da TSRE altera o material (exceto se for você mesmo).

### 3. Como faço o Flag sumir?

Basta **abrir a visualização** do material (clicar em "Ver").
O sistema entende que você já tomou ciência das mudanças e remove o flag automaticamente.

### 4. O Flag volta a aparecer?

Sim! Se depois de você visualizar, alguém fizer uma **NOVA alteração**, o flag reaparecerá para indicar que há novidades.

## Regras Importantes

1.  **Individualidade**: O fato de o `Sgt A` visualizar um material **não** remove o flag para o `Sgt B`. Cada usuário tem seu próprio controle de leitura.
2.  **Quem altera não vê flag**: Se você mesmo alterou o status de um material, o sistema assume que você já viu a mudança, então o flag não aparecerá para você (mas aparecerá para seus colegas).
3.  **Visualização apenas na tela de detalhes**: Olhar para a lista no dashboard não remove o flag. É necessário entrar no detalhe da requisição.

## Legenda Visual

*   🔴 **Badge "Novo"**: Indica material não lido.
*   🔔 **Sino no Título**: Mostra o contador total de materiais com alterações pendentes.
*   🟨 **Fundo Amarelo**: Destaca a linha inteira da tabela para fácil identificação.

## Para Suporte Técnico

Caso note algum comportamento estranho (ex: flags não somem), informe ao administrador com o número da requisição.
