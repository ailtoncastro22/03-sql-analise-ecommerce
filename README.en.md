# 🛒 E-commerce Analysis with SQL

[🇧🇷 Português](README.md) · 🇺🇸 English

Relational database of a fictitious e-commerce store (**2,000 customers, 5,685 orders, 11,000 items**) and a series of SQL queries that answer real business questions, from basic KPIs to **RFM segmentation** and **basket analysis**.

![Monthly revenue](outputs/receita_mensal.png)

## 🖥️ Interactive demo
**[Open the demo →](https://ailtoncastro22.github.io/demos/sql_ecommerce.html?lang=en)** (in English, with a PT/EN switch): a SQL console that runs the whole database in the browser (SQLite in WebAssembly), with the 7 queries, challenges and automatic charts.

To build it locally: `python src/console_sql.py` creates [`outputs/console_sql.html`](outputs/console_sql.html), a self-contained HTML file that opens straight in the browser.

## 🗄️ Data model
Table and column names are in Portuguese: *clientes* (customers), *produtos* (products), *pedidos* (orders), *itens_pedido* (order items).
```mermaid
erDiagram
    clientes ||--o{ pedidos : places
    pedidos ||--|{ itens_pedido : contains
    produtos ||--o{ itens_pedido : appears_in
    clientes {
        int cliente_id PK
        text nome
        text estado
        date data_cadastro
    }
    produtos {
        int produto_id PK
        text nome
        text categoria
        real preco
        real custo
    }
    pedidos {
        int pedido_id PK
        int cliente_id FK
        date data_pedido
        text status
        real frete
    }
    itens_pedido {
        int pedido_id FK
        int produto_id FK
        int quantidade
        real preco_unitario
    }
```

## ❓ Questions answered ([`sql/consultas.sql`](sql/consultas.sql))
| # | Question | SQL techniques |
|---|---|---|
| 1 | How big is the business and what is the cancellation rate? | aggregations, `CASE` inside aggregates |
| 2 | How does revenue evolve month by month? | **CTE**, `SUM() OVER`, `LAG()` |
| 3 | What are the top 3 products in each category, and their margin? | `RANK() OVER (PARTITION BY)` |
| 4 | Which states generate the most revenue and the highest ticket? | subquery, `HAVING` |
| 5 | Who are the champion, at-risk and hibernating customers? | **RFM** with `NTILE()` |
| 6 | How many customers buy again within 90 days? | `LEAD()` |
| 7 | Which categories are bought together? | **self-join** |

All results: [`outputs/resultados.md`](outputs/resultados.md)

## 🔍 Highlights
- **R$ 11.8 million** in net revenue and **8.2%** of orders cancelled.
- **São Paulo (SP)** accounts for ~31% of revenue; the highest average ticket is in **Goiás (GO)** (R$ 2,594).
- RFM: **535 "Champion" customers** (28%) generate **55% of revenue**; 338 loyal customers are **at risk** (no purchase for ~200 days) → target for a win-back campaign.
- **40%** of customers make a second purchase within 90 days.
- Computers appear in 4 of the 5 category pairs most often bought together → a *cross-sell* opportunity.

## ▶️ How to run
```bash
pip install -r requirements.txt
python src/criar_banco.py          # creates data/ecommerce.db
python src/executar_consultas.py   # runs the queries and writes outputs/
```
The database can also be opened in [DB Browser for SQLite](https://sqlitebrowser.org/) or DBeaver to run the queries by hand.

## 🛠️ Technologies
SQL (SQLite) · CTEs · Window functions · Python (sqlite3, pandas, matplotlib)
