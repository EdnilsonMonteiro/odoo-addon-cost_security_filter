# Filtro de Segurança de Custo

Módulo simples para **Odoo 18** com uma única função: **avisar antes de confirmar um pedido de compra com preço absurdo**.

## O problema

Um erro de digitação no preço de compra (`450` no lugar de `4,50`, ou o preço da caixa numa linha em unidade) muda o custo
médio do produto. A margem e os relatórios ficam errados, e corrigir depois do recebimento dá trabalho.

Este módulo nasceu dessa necessidade específica de uma distribuidora de bebidas. Não é um sistema de aprovação de compras.

## O que ele faz

Ao clicar em **Confirmar pedido**, compara o preço de cada linha com o custo atual do produto. Se algum passar de
**10 vezes o custo**, abre um aviso com os produtos, o preço novo e o custo:

- **Sim, o preço está correto**: confirma o pedido;
- **Cancelar e revisar**: o pedido continua em rascunho.

A comparação é feita **na medida do produto**. Uma caixa de 24 a R$ 72,00 é comparada como R$ 3,00 por unidade, então comprar
em caixa ou fardo não gera alarme falso.

## O que ele não faz

- Não avisa sobre preço baixo demais.
- Não verifica produto sem custo cadastrado (custo zero).
- Compara valores na moeda da empresa: pedido em outra moeda não é convertido.
- Não bloqueia: quem confirma decide. O limite de 10 vezes fica em `LIMITE`, em `models/purchase_order.py`.

Pedido confirmado por integração pode pular a verificação com `skip_cost_check=True` no contexto.

## Instalação

Copie a pasta `cost_security_filter` para os addons, atualize a lista de aplicativos e instale
**Filtro de Segurança de Custo (Popup)**. Depende só de módulos do próprio Odoo: Compras, Estoque e Avaliação de estoque.

Testes: `odoo -d BANCO -u cost_security_filter --test-tags /cost_security_filter --stop-after-init`

## Licença

[GPL-3](LICENSE).
