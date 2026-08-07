# Rotina semanal de vendas — Unbrand

Checklist operacional para não deixar buraco em nada que afeta venda em
**Mercado Livre**, **Shopee** e **Shein**.

A lógica é simples: existem coisas que quebram a venda em **horas** (ruptura,
anúncio pausado, campanha sem saldo, pedido atrasado) e coisas que corroem a
venda em **semanas** (margem, ACOS, reputação, qualidade de anúncio). As
primeiras entram no bloco diário curto. As segundas ganham um dia fixo da
semana cada uma, para nunca dependerem de lembrança.

> **Premissas deste documento** (ajuste se não bater com a realidade):
> operação praticamente solo, ~1h30 por dia disponível para gestão além do
> operacional (embalar/despachar/responder), Mercado Livre como canal
> principal, Shopee em segundo, Shein em terceiro.

---

## Visão geral da semana

| Dia | Bloco | Tema | Tempo |
|---|---|---|---|
| Todo dia | Manhã | **Ronda diária** — o que está pegando fogo | 15–20 min |
| Segunda | Principal | **Full + Reposição** (estoque não pode furar) | 60–90 min |
| Terça | Principal | **Promoções + Preço** (Meli na frente) | 60–90 min |
| Quarta | Principal | **Ads** (ML Ads, Shopee Ads, Shein) | 60 min |
| Quinta | Principal | **Relâmpago, campanhas de plataforma e conteúdo** | 60 min |
| Sexta | Principal | **Números, saúde da conta e planejamento** | 60–90 min |
| 1x/mês | — | **Revisão profunda** (custo, ABC, conciliação, sazonal) | 2–3h |

Regra de ouro: **o bloco do dia não pula.** Se o dia virou caos operacional,
faça a versão de 20 minutos do bloco (os itens marcados com ⭐) e siga.

---

## Ronda diária (15–20 min, todo dia de manhã)

Objetivo: pegar o que quebra venda hoje. Não é hora de analisar nada.

- [ ] ⭐ **Ruptura**: algum SKU da curva A zerou ou está prestes a zerar
      (Full, estoque próprio, Shopee, Shein)? Se sim → ação imediata
      (transferir de canal, subir preço para segurar, ou pausar).
- [ ] ⭐ **Anúncios pausados**: algum anúncio caiu (sem estoque, infração,
      denúncia, catálogo)? Reativar / recorrer.
- [ ] ⭐ **Ads sem saldo**: alguma campanha pausou por orçamento ou saldo
      acabou? (Isso zera venda paga silenciosamente.)
- [ ] **Pedidos a despachar hoje** nos 3 canais — nada pode estourar o prazo
      de manuseio (é o que mais destrói reputação/métrica).
- [ ] **Perguntas e mensagens** sem resposta (ML: perguntas + mensagens pós-venda;
      Shopee: chat — responder rápido conta na métrica da loja).
- [ ] **Reclamações / mediações / pedidos de cancelamento** abertos ontem.
- [ ] Olhada de 30 segundos no faturamento de ontem por canal: caiu >30% sem
      explicação? Investiga hoje, não na sexta.

---

## Segunda — Full e Reposição

Objetivo: **nenhum SKU que vende bem pode ficar sem estoque nos próximos 30 dias**,
e nenhum SKU parado pode ficar comendo taxa de armazenagem.

### 1. Atualizar a base (10 min)
- [ ] Rodar o `update_inventory.py` para trazer o estoque do r2-dash para a
      planilha (`python update_inventory.py`).
- [ ] Baixar/atualizar as vendas dos últimos 30 dias por SKU por canal.

### 2. Cobertura de estoque (20 min)
Para cada SKU: `cobertura (dias) = estoque disponível ÷ média de vendas/dia`.
Calcule a média em duas janelas — **7 dias** (tendência atual) e **30 dias**
(base estável) — e use a **maior** das duas médias para decidir. Assim uma
subida recente de demanda não é diluída pela média longa.

| Cobertura no Full | Situação | Ação |
|---|---|---|
| > 90 dias | Excesso — pagando armazenagem | Promover, reduzir preço ou retirar do Full |
| 30–90 dias | Saudável | Nada |
| 15–30 dias | ⚠️ Entra no envio desta semana | Montar envio |
| < 15 dias | 🔴 Risco de ruptura | Envio urgente + considerar subir preço para desacelerar |
| 0 | 🔥 Já perdeu venda e posicionamento | Envio urgente; avaliar anúncio com estoque próprio enquanto isso |

- [ ] ⭐ Listar todos os SKUs com cobertura < 30 dias → esses são o envio da semana.

### 3. Saúde do Full (15 min)
- [ ] Estoque **parado** (sem venda há 60+ dias) → decidir: promoção, retirada
      ou liquidação. Estoque velho no Full custa dinheiro todo mês.
- [ ] Estoque **não disponível / danificado / extraviado** → abrir reembolso
      com o Mercado Livre (é dinheiro que só volta se você pedir).
- [ ] Conferir se há **envio anterior pendente de conferência** há muito tempo.
- [ ] Verificar se algum SKU perdeu o selo **FULL** / mudou de status.

### 4. Montar o envio (30 min)
- [ ] Criar o envio no Full com as quantidades definidas no passo 2.
      Regra prática: enviar para cobrir **60 dias** de venda (não 30 — o
      tempo de trânsito + conferência come 5 a 15 dias).
- [ ] Gerar etiquetas, agendar coleta/entrega, separar e embalar.

### 5. Compra / reposição no fornecedor (15 min)
- [ ] Para cada SKU: `ponto de pedido = (lead time do fornecedor em dias × venda/dia) + estoque de segurança`.
      Estoque de segurança sugerido: 15 dias de venda.
- [ ] Emitir os pedidos de compra do que cruzou o ponto de pedido.
- [ ] Conferir pedidos de compra em aberto e prazos prometidos.

### 6. Outros canais (10 min)
- [ ] Shopee e Shein: atualizar estoque, reativar anúncios pausados por
      estoque zerado.
- [ ] Conferir se o estoque anunciado bate com o físico (evita cancelamento
      por falta, que é o que mais penaliza a conta).

---

## Terça — Promoções e Preço (Mercado Livre na frente)

Objetivo: estar em toda promoção que **cabe na margem** e em nenhuma que não cabe.

### Antes de tudo: defina seu piso
- [ ] Ter na planilha, por SKU: `margem = preço − comissão − frete − custo do produto − imposto − rateio de Ads`.
- [ ] Definir a **margem mínima aceitável** (ex.: 15%) e a **margem mínima em
      promoção** (ex.: 8%). Sem isso, promoção vira prejuízo com volume.

### Mercado Livre (40 min)
- [ ] ⭐ **Central de Promoções**: ver todas as campanhas com convite aberto.
      Entrar em todas cujo preço final respeite o piso de margem.
- [ ] **Ofertas do dia / Relâmpago**: candidatar os SKUs de giro alto.
- [ ] **Promoções que expiram nesta semana** — decidir renovar ou deixar cair
      (preço subindo do nada derruba conversão; melhor planejar).
- [ ] ⭐ **Catálogo / Buy Box**: nos top 20 SKUs, você está ganhando? Se não,
      ver o motivo (preço, tipo de envio, reputação) e decidir se vale disputar.
- [ ] **Preço competitivo**: revisar sugestões do ML e os alertas de
      "seu preço está acima do mercado".
- [ ] **Concorrência**: nos top 10 SKUs, checar os 3 primeiros concorrentes —
      preço, frete, prazo. Anotar mudanças.
- [ ] **Frete grátis**: conferir faixa de preço e quanto o frete está comendo
      da margem. Às vezes subir R$ 5 no preço para cair em outra faixa de
      subsídio compensa.
- [ ] **Desconto por volume / segunda unidade** — ferramenta barata para subir
      ticket médio.

### Shopee e Shein (20 min)
- [ ] Shopee: cupons da loja, combos ("leve mais por menos"), desconto por
      volume, programa de frete grátis.
- [ ] Shein: campanhas/atividades abertas, preço promocional dos SKUs de giro.
- [ ] Comparar seu preço entre os 3 canais — diferença grande demais gera
      canibalização e reclamação.

---

## Quarta — Ads (todos os canais)

Objetivo: cada real de Ads precisa ter dono. Métrica central: **ACOS por
campanha** e **TACOS** (gasto total de Ads ÷ faturamento total do canal).

### Mercado Livre Ads (25 min)
- [ ] ⭐ ACOS por campanha nos últimos 7 e 14 dias vs. seu teto
      (teto = margem de contribuição do SKU; acima disso você paga para vender).
- [ ] ACOS acima do teto e sem sinal de melhora → reduzir orçamento ou pausar.
- [ ] ACOS bem abaixo do teto **e** orçamento estourando todo dia → subir
      orçamento (você está deixando venda na mesa).
- [ ] Campanhas com muita **impressão e pouco clique** → problema é
      foto/preço/título, não o Ads.
- [ ] Muito **clique e pouca conversão** → problema é a página: ficha técnica,
      descrição, avaliações, prazo de entrega.
- [ ] Conferir saldo/forma de pagamento do Ads.

### Shopee Ads (20 min)
- [ ] Anúncios de **busca**: palavras-chave que gastam e não convertem →
      reduzir lance ou negativar. Palavras que convertem → subir lance.
- [ ] Anúncios de **descoberta**: avaliar ROAS separadamente (o comportamento
      é diferente da busca).
- [ ] Verificar orçamento diário estourando cedo demais.

### Shein e consolidação (15 min)
- [ ] Campanhas pagas / posicionamentos disponíveis na Shein.
- [ ] ⭐ Anotar na planilha: gasto de Ads da semana por canal + TACOS.
      Meta sugerida: TACOS entre 5% e 12% — acima disso, ou o preço está
      errado ou o anúncio está fraco.

---

## Quinta — Relâmpago, campanhas de plataforma e conteúdo

Objetivo: garantir os slots das próximas semanas (eles fecham com
antecedência) e melhorar o que converte.

### Ofertas relâmpago e campanhas (30 min)
- [ ] ⭐ **Shopee — Ofertas Relâmpago**: inscrever SKUs para os slots da
      próxima semana. Priorizar giro alto + estoque folgado. Conferir o
      estoque reservado para não furar.
- [ ] **Shopee — campanhas da plataforma**: inscrições abertas (datas
      comemorativas, campanhas de categoria, mega ofertas).
- [ ] **Shein — atividades/campanhas** com inscrição aberta.
- [ ] **Mercado Livre** — conferir se surgiu campanha nova desde terça.
- [ ] Anotar num calendário simples: campanha, data, SKUs, preço, estoque
      reservado. Relâmpago sem estoque reservado = cancelamento = penalidade.

### Conteúdo e conversão (30 min)
Rotativo: 3 a 5 anúncios por semana, começando pela curva A.
- [ ] Ficha técnica / atributos **100% preenchidos** (é o que mais mexe em
      posicionamento no ML e é de graça).
- [ ] Fotos: fundo branco na primeira, 6+ imagens, imagem com medidas/uso.
- [ ] Título com os termos que as pessoas realmente buscam.
- [ ] Vídeo, quando fizer sentido.
- [ ] Descrição respondendo as 5 perguntas mais frequentes daquele produto.
- [ ] **Avaliações**: responder todas as negativas; SKU com nota < 4 →
      investigar (produto, embalagem, descrição enganosa, prazo).
- [ ] Anúncios com "qualidade baixa" / incompletos sinalizados pela plataforma.

---

## Sexta — Números, saúde da conta e planejamento

Objetivo: fechar a semana com número e entrar na segunda sabendo a prioridade.

### 1. Placar da semana (20 min)
Preencher a planilha, por canal:

| Métrica | ML | Shopee | Shein |
|---|---|---|---|
| Faturamento | | | |
| Unidades | | | |
| Ticket médio | | | |
| Visitas | | | |
| Conversão (%) | | | |
| Gasto de Ads | | | |
| TACOS (%) | | | |
| Margem estimada | | | |
| Cancelamentos / devoluções | | | |

- [ ] Comparar com a semana anterior e com o mesmo período do mês passado.
- [ ] Onde caiu, responder: caiu **visita** (problema de posicionamento/Ads)
      ou caiu **conversão** (problema de preço/anúncio/prazo)? São remédios
      diferentes.

### 2. Saúde da conta (15 min)
- [ ] ⭐ **Mercado Livre**: cor da reputação, % de cancelamentos, % de
      reclamações, tempo de despacho, mediações abertas. Reputação caindo
      derruba tudo — frete grátis, catálogo, posicionamento.
- [ ] ⭐ **Shopee**: taxa de não conformidade, envios atrasados, taxa e tempo
      de resposta no chat, pontos de penalidade.
- [ ] **Shein**: métricas da loja, atrasos, cancelamentos.
- [ ] Infrações, denúncias de propriedade intelectual, anúncios bloqueados.

### 3. Financeiro (15 min)
- [ ] Repasses recebidos na semana vs. esperado.
- [ ] Tarifas/descontos inesperados (armazenagem Full, taxa de estoque parado,
      frete de devolução).
- [ ] Devoluções: qual SKU está devolvendo mais? Acima de ~5% merece
      investigação — costuma ser descrição, tamanho ou embalagem.

### 4. Planejamento (20 min)
- [ ] Atualizar a **curva ABC** (20% dos SKUs que fazem ~80% do faturamento).
      Esses são o foco de Ads, conteúdo e estoque da semana seguinte.
- [ ] Olhar o **calendário das próximas 4–8 semanas** (seção abaixo) e decidir
      se precisa comprar/enviar algo agora.
- [ ] Escrever as **3 prioridades** da próxima semana. Só três.

---

## Revisão mensal (2–3h, primeira segunda do mês)

- [ ] Recalcular **custo e preço de todos os SKUs** (fornecedor subiu? dólar?
      frete mudou? comissão da plataforma mudou?).
- [ ] Conciliação financeira do mês fechado: faturamento vs. repasse vs. taxas.
- [ ] Margem real do mês por canal e por SKU — não a estimada.
- [ ] **Limpeza de SKU**: cauda longa parada há 90+ dias → liquidar e liberar
      capital de giro.
- [ ] Análise de concorrência mais profunda nas categorias principais.
- [ ] Revisar metas e revisar este próprio checklist (o que virou burocracia,
      tira; o que doeu por falta de checagem, entra).

---

## Painel de alertas — os limites que disparam ação

| Sinal | Onde olhar | Limite | Ação |
|---|---|---|---|
| Cobertura de estoque | Segunda | < 30 dias | Entra no envio Full da semana |
| Cobertura de estoque | Diário | < 15 dias / zerado | Ação no mesmo dia |
| Estoque parado no Full | Segunda | 60+ dias sem venda | Promoção ou retirada |
| ACOS | Quarta | Acima da margem de contribuição | Reduzir lance ou pausar |
| TACOS | Sexta | > 12% | Revisar preço e qualidade dos anúncios |
| Conversão | Sexta | Queda > 20% sem queda de visita | Problema no anúncio/preço |
| Visitas | Sexta | Queda > 30% | Problema de posicionamento/Ads/estoque |
| Devoluções por SKU | Sexta | > 5% | Investigar produto/descrição |
| Nota do produto | Quinta | < 4,0 | Investigar e corrigir |
| Reclamações ML | Sexta | Tendência de alta | Prioridade máxima |
| Atraso de despacho | Diário | Qualquer um | Resolver hoje |
| Chat Shopee | Diário | Resposta pendente | Responder (afeta métrica) |

---

## Calendário sazonal (planejar 45–60 dias antes)

O prazo crítico não é a data — é **quando o estoque precisa estar no Full**,
porque envio + conferência leva 1 a 3 semanas e as janelas de recebimento
ficam congestionadas antes das grandes datas.

| Data | Mês | Enviar para o Full até |
|---|---|---|
| Volta às aulas | Janeiro | Início de dezembro |
| Carnaval | Fev/Mar | Início de janeiro |
| Dia do Consumidor | 15 de março | Início de fevereiro |
| Dia das Mães | 2º domingo de maio | Meados de abril |
| Dia dos Namorados | 12 de junho | Meados de maio |
| Festas juninas | Junho | Meados de maio |
| Dia dos Pais | 2º domingo de agosto | Meados de julho |
| Dia do Cliente | 15 de setembro | Meados de agosto |
| Dia das Crianças | 12 de outubro | Meados de setembro |
| **Black Friday** | última sexta de novembro | **Início de outubro** |
| Natal | 25 de dezembro | Meados de novembro |

Para Black Friday e Natal, considere fechar compra com o fornecedor
**90 dias antes**.

---

## O que dá para automatizar daqui

Já existe:
- `update_inventory.py` — puxa o estoque do r2-dash para a planilha. Base do
  bloco de segunda.

Próximos passos naturais (ordem de retorno sobre esforço):
1. **Coluna de cobertura na planilha** — vendas/dia × estoque, com formatação
   condicional nas faixas da tabela de segunda. Transforma o passo 2 da
   segunda em "olhar as linhas vermelhas".
2. **Importar vendas por SKU** dos canais para a mesma planilha, para a média
   de vendas/dia ser automática.
3. **Alerta diário de ruptura** — rodar o script todo dia e disparar e-mail
   com os SKUs abaixo do limite. Mata metade da ronda diária.
4. **Planilha de margem por SKU** com as taxas de cada canal, para a decisão
   de promoção de terça virar um "sim/não" automático.
