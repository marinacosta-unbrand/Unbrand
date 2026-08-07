# Unbrand — ferramentas de operação

- **[Rotina semanal de vendas](docs/rotina-semanal.md)** — checklist do que
  olhar todo dia e em cada dia da semana (Full, reposição, promoções, Ads,
  ofertas relâmpago, saúde da conta) no Mercado Livre, Shopee e Shein.

## Atualizador de estoque — r2-dash → Google Sheets

Script Python que lê o estoque de produtos em `https://r2-dash.vercel.app/produto`
e atualiza a coluna de estoque de uma planilha do Google Sheets, preservando a
ordem já existente dos produtos.

## Pré-requisitos

- Python 3.10+
- Uma **Service Account** do Google Cloud com a API do Google Sheets habilitada
- A planilha compartilhada (modo "Editor") com o email da Service Account

### Criando a Service Account (uma vez só)

1. Acesse <https://console.cloud.google.com/> e crie (ou escolha) um projeto.
2. Ative a **Google Sheets API** em *APIs & Services → Library*.
3. Vá em *IAM & Admin → Service Accounts → Create service account*.
4. Depois de criada, abra a conta → aba *Keys* → *Add key → JSON*. Vai baixar um
   arquivo `.json`. Salve como `service_account.json` na raiz deste projeto.
5. Copie o email da Service Account (algo como
   `minha-sa@meu-projeto.iam.gserviceaccount.com`).
6. Abra a planilha, clique em *Compartilhar* e dê acesso de **Editor** a esse
   email.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edite .env com os nomes exatos das colunas da sua planilha
```

## Rodar

```bash
python update_inventory.py
```

O script:

1. Baixa o HTML da página de produtos.
2. Tenta extrair a lista de produtos por três estratégias (Next.js data,
   API JSON detectada no HTML, tabela HTML).
3. Abre a planilha e lê a coluna `PRODUCT_COLUMN` para descobrir a ordem.
4. Atualiza apenas a coluna `STOCK_COLUMN`, casando pelo nome do produto
   (case-insensitive, ignora espaços extras).

## Se o site for 100% client-side

Se o script reclamar que não conseguiu extrair os produtos, a página
provavelmente só monta o conteúdo via JavaScript no navegador. Duas saídas:

1. **Mais rápida**: abra o DevTools (F12) → aba *Network* → recarregue e
   identifique a chamada de API que traz os produtos. Me avise qual é a URL e
   o formato da resposta que eu adapto o script.
2. **Genérica**: descomente `playwright` em `requirements.txt`, rode
   `playwright install chromium` e troque `fetch_html` por uma versão headless.

## Segurança

- `service_account.json` está no `.gitignore` — **nunca** faça commit dele.
- `.env` também está ignorado.
