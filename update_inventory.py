"""Atualiza a coluna de estoque de uma planilha Google Sheets a partir
do site https://r2-dash.vercel.app/produto.

Fluxo:
    1. Lê o HTML da página de produtos.
    2. Tenta extrair os produtos de três formas, nesta ordem:
        a) JSON embutido em __NEXT_DATA__ (Next.js SSR/SSG).
        b) Chamada a uma API JSON detectada no HTML (ex: /api/produtos).
        c) Parser de tabela HTML com BeautifulSoup.
    3. Abre a planilha com gspread + Service Account.
    4. Lê a coluna de produtos já existente e mantém a ordem.
    5. Escreve apenas a coluna de estoque, casando pelo nome do produto.

Uso:
    cp .env.example .env     # edite com seus valores
    pip install -r requirements.txt
    python update_inventory.py
"""

from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import dataclass
from typing import Iterable
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

import gspread
from google.oauth2.service_account import Credentials


SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
}


@dataclass
class Product:
    name: str
    stock: int | str

    def normalized_name(self) -> str:
        return _normalize(self.name)


def _normalize(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip().lower()


# --------------------------------------------------------------------------- #
# Scraping
# --------------------------------------------------------------------------- #

def fetch_html(url: str) -> str:
    resp = requests.get(url, headers=DEFAULT_HEADERS, timeout=30)
    resp.raise_for_status()
    return resp.text


def extract_from_next_data(html: str) -> list[Product]:
    """Tenta extrair produtos do blob __NEXT_DATA__ (Next.js)."""
    soup = BeautifulSoup(html, "html.parser")
    tag = soup.find("script", id="__NEXT_DATA__")
    if not tag or not tag.string:
        return []
    try:
        data = json.loads(tag.string)
    except json.JSONDecodeError:
        return []
    return list(_walk_for_products(data))


def _walk_for_products(node) -> Iterable[Product]:
    """Varre um JSON arbitrário procurando objetos que pareçam produtos.

    Considera 'produto' qualquer dict que tenha alguma chave com nome
    e alguma chave com estoque/quantidade.
    """
    name_keys = {"nome", "name", "titulo", "title", "produto"}
    stock_keys = {"estoque", "stock", "quantidade", "qty", "quantity", "saldo"}

    if isinstance(node, dict):
        lower = {k.lower(): k for k in node.keys()}
        name_key = next((lower[k] for k in name_keys if k in lower), None)
        stock_key = next((lower[k] for k in stock_keys if k in lower), None)
        if name_key and stock_key:
            yield Product(name=str(node[name_key]), stock=node[stock_key])
        for v in node.values():
            yield from _walk_for_products(v)
    elif isinstance(node, list):
        for item in node:
            yield from _walk_for_products(item)


def extract_from_api(html: str, page_url: str) -> list[Product]:
    """Tenta detectar uma API JSON referenciada no HTML e chamá-la."""
    candidates = set(re.findall(r'"(/api/[^"]+)"', html))
    for path in candidates:
        url = urljoin(page_url, path)
        try:
            resp = requests.get(url, headers=DEFAULT_HEADERS, timeout=30)
            resp.raise_for_status()
            data = resp.json()
        except Exception:
            continue
        products = list(_walk_for_products(data))
        if products:
            print(f"  -> produtos encontrados via API: {url}")
            return products
    return []


def extract_from_table(html: str) -> list[Product]:
    """Último recurso: tenta achar uma <table> com colunas de produto e estoque."""
    soup = BeautifulSoup(html, "html.parser")
    for table in soup.find_all("table"):
        headers = [_normalize(th.get_text()) for th in table.find_all("th")]
        if not headers:
            continue
        name_idx = next(
            (i for i, h in enumerate(headers)
             if h in {"produto", "nome", "name", "titulo"}),
            None,
        )
        stock_idx = next(
            (i for i, h in enumerate(headers)
             if h in {"estoque", "stock", "quantidade", "qty", "saldo"}),
            None,
        )
        if name_idx is None or stock_idx is None:
            continue
        products: list[Product] = []
        for row in table.find_all("tr")[1:]:
            cells = [c.get_text(strip=True) for c in row.find_all(["td", "th"])]
            if len(cells) <= max(name_idx, stock_idx):
                continue
            products.append(Product(name=cells[name_idx], stock=cells[stock_idx]))
        if products:
            return products
    return []


def scrape_products(url: str) -> list[Product]:
    print(f"Buscando {url} ...")
    html = fetch_html(url)

    for strategy in (extract_from_next_data,
                     lambda h: extract_from_api(h, url),
                     extract_from_table):
        products = strategy(html)
        if products:
            print(f"  -> {len(products)} produtos extraídos via {strategy.__name__ if hasattr(strategy, '__name__') else 'api'}")
            return products

    raise RuntimeError(
        "Não consegui extrair produtos do HTML. "
        "A página provavelmente é renderizada 100% no cliente. "
        "Opções: (1) inspecione o DevTools > Network para achar a API real e "
        "ajuste este script, ou (2) instale playwright e use uma versão com "
        "navegador headless."
    )


# --------------------------------------------------------------------------- #
# Google Sheets
# --------------------------------------------------------------------------- #

def open_worksheet(credentials_path: str, spreadsheet_id: str, worksheet_name: str):
    creds = Credentials.from_service_account_file(credentials_path, scopes=SCOPES)
    gc = gspread.authorize(creds)
    sh = gc.open_by_key(spreadsheet_id)
    if worksheet_name:
        return sh.worksheet(worksheet_name)
    return sh.sheet1


def update_stock_column(ws, products: list[Product],
                        product_column: str, stock_column: str) -> None:
    values = ws.get_all_values()
    if not values:
        raise RuntimeError("Planilha vazia — nenhum cabeçalho encontrado.")

    header = values[0]
    try:
        product_col_idx = header.index(product_column)
    except ValueError:
        raise RuntimeError(
            f"Coluna de produto '{product_column}' não encontrada. "
            f"Cabeçalhos disponíveis: {header}"
        )

    if stock_column in header:
        stock_col_idx = header.index(stock_column)
    else:
        stock_col_idx = len(header)
        ws.update_cell(1, stock_col_idx + 1, stock_column)
        print(f"Coluna '{stock_column}' criada na posição {stock_col_idx + 1}")

    index_by_name = {p.normalized_name(): p.stock for p in products}

    updates: list[dict] = []
    missing: list[str] = []
    for row_idx, row in enumerate(values[1:], start=2):
        if product_col_idx >= len(row):
            continue
        name = row[product_col_idx]
        if not name.strip():
            continue
        stock = index_by_name.get(_normalize(name))
        if stock is None:
            missing.append(name)
            continue
        updates.append({
            "range": gspread.utils.rowcol_to_a1(row_idx, stock_col_idx + 1),
            "values": [[stock]],
        })

    if updates:
        ws.batch_update(updates, value_input_option="USER_ENTERED")
        print(f"{len(updates)} linhas atualizadas.")
    if missing:
        print(f"Aviso: {len(missing)} produtos da planilha não foram "
              f"encontrados no site: {missing[:5]}{'...' if len(missing) > 5 else ''}")

    scraped_names = {p.normalized_name() for p in products}
    sheet_names = {_normalize(row[product_col_idx])
                   for row in values[1:]
                   if len(row) > product_col_idx and row[product_col_idx].strip()}
    extras = scraped_names - sheet_names
    if extras:
        print(f"Aviso: {len(extras)} produtos do site NÃO estão na planilha: "
              f"{list(extras)[:5]}{'...' if len(extras) > 5 else ''}")


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #

def main() -> int:
    load_dotenv()

    credentials_path = os.getenv("GOOGLE_CREDENTIALS_PATH", "./service_account.json")
    spreadsheet_id = os.getenv("SPREADSHEET_ID")
    worksheet_name = os.getenv("WORKSHEET_NAME", "")
    product_url = os.getenv("PRODUCT_URL", "https://r2-dash.vercel.app/produto")
    product_column = os.getenv("PRODUCT_COLUMN", "Produto")
    stock_column = os.getenv("STOCK_COLUMN", "Estoque")

    if not spreadsheet_id:
        print("ERRO: defina SPREADSHEET_ID no .env", file=sys.stderr)
        return 2
    if not os.path.exists(credentials_path):
        print(f"ERRO: arquivo de credenciais não encontrado em {credentials_path}",
              file=sys.stderr)
        return 2

    products = scrape_products(product_url)

    print("Abrindo planilha ...")
    ws = open_worksheet(credentials_path, spreadsheet_id, worksheet_name)
    update_stock_column(ws, products, product_column, stock_column)
    print("Pronto.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
