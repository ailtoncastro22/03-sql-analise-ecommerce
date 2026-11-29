# 🛒 Análise de E-commerce com SQL

🇧🇷 Português · [🇺🇸 English](README.en.md)

Banco relacional de um e-commerce fictício (**2.000 clientes, 5.685 pedidos, 11 mil itens**) e uma série de consultas SQL que respondem perguntas reais de negócio — de KPIs básicos a **segmentação RFM** e **análise de cesta**.

![Receita mensal](outputs/receita_mensal.png)

## 🖥️ Demo interativa
**[Abrir a demo →](https://ailtoncastro22.github.io/demos/sql_ecommerce.html)**: console SQL que roda o banco inteiro no navegador (SQLite em WebAssembly), com as 7 consultas, desafios e gráfico automático.

Para gerar localmente: `python src/console_sql.py` cria [`outputs/console_sql.html`](outputs/console_sql.html), um HTML autocontido que abre direto no navegador.

## 🗄️ Modelo de dados
```mermaid
erDiagram
    clientes ||--o{ pedidos : faz
    pedidos ||--|{ itens_pedido : contem
    produtos ||--o{ itens_pedido : aparece_em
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

## ❓ Perguntas respondidas ([`sql/consultas.sql`](sql/consultas.sql))
| # | Pergunta | Técnicas SQL |
|---|---|---|
| 1 | Qual o tamanho do negócio e a taxa de cancelamento? | agregações, `CASE` em agregação |
| 2 | Como a receita evolui mês a mês? | **CTE**, `SUM() OVER`, `LAG()` |
| 3 | Quais os 3 produtos mais vendidos de cada categoria e sua margem? | `RANK() OVER (PARTITION BY)` |
| 4 | Quais estados geram mais receita e maior ticket? | subconsulta, `HAVING` |
| 5 | Quem são os clientes campeões, em risco e hibernando? | **RFM** com `NTILE()` |
| 6 | Quantos clientes voltam a comprar em até 90 dias? | `LEAD()` |
| 7 | Quais categorias são compradas juntas? | **self-join** |

Todos os resultados: [`outputs/resultados.md`](outputs/resultados.md)

## 🔍 Destaques
- **R$ 11,8 milhões** em receita líquida e **8,2%** de pedidos cancelados.
- **SP** concentra ~31% da receita; o maior ticket médio está em **GO** (R$ 2.594).
- RFM: **535 clientes "Campeões"** (28%) geram **55% da receita**; 338 clientes fiéis estão **em risco** (sem comprar há ~200 dias) → alvo para campanha de reativação.
- **40%** dos clientes fazem uma segunda compra em até 90 dias.
- Informática aparece em 4 dos 5 pares de categorias mais comprados juntos → oportunidade de *cross-sell*.

## ▶️ Como rodar
```bash
pip install -r requirements.txt
python src/criar_banco.py          # cria data/ecommerce.db
python src/executar_consultas.py   # roda as consultas e gera outputs/
```
O banco também pode ser aberto no [DB Browser for SQLite](https://sqlitebrowser.org/) ou DBeaver para rodar as consultas manualmente.

## 🛠️ Tecnologias
SQL (SQLite) · CTEs · Window functions · Python (sqlite3, pandas, matplotlib)
