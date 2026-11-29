"""Executa cada consulta de sql/consultas.sql, salva os resultados em Markdown
(outputs/resultados.md) e gera um gráfico da receita mensal."""
import re
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

import estilo

BASE = Path(__file__).resolve().parents[1]
DB = BASE / "data" / "ecommerce.db"
SQL = BASE / "sql" / "consultas.sql"
OUT = BASE / "outputs"


def carregar_consultas() -> list[tuple[str, str]]:
    texto = SQL.read_text(encoding="utf-8")
    blocos = re.split(r"^-- name:\s*(.+)$", texto, flags=re.M)[1:]
    return [(blocos[i].strip(), blocos[i + 1].strip()) for i in range(0, len(blocos), 2)]


def formatar(df: pd.DataFrame) -> pd.DataFrame:
    """Números no padrão brasileiro: 11.800.117,05 (inteiros sem casas decimais)."""
    def fmt(v):
        if pd.isna(v):
            return "-"
        if isinstance(v, (int,)) or (isinstance(v, float) and v.is_integer() and abs(v) >= 1000):
            s = f"{int(v):,}"
        elif isinstance(v, float):
            s = f"{v:,.2f}"
        else:
            return str(v)
        return s.replace(",", "X").replace(".", ",").replace("X", ".")
    return df.astype(object).map(fmt)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    con = sqlite3.connect(DB)
    partes = ["# Resultados das consultas\n", "_Gerado automaticamente por `src/executar_consultas.py`._\n"]
    resultados = {}
    for titulo, consulta in carregar_consultas():
        df = pd.read_sql_query(consulta, con)
        resultados[titulo] = df
        partes.append(f"\n## {titulo}\n")
        mostrar = df if len(df) <= 12 else pd.concat([df.head(6), df.tail(6)])
        partes.append(formatar(mostrar).to_markdown(index=False, disable_numparse=True))
        if len(df) > 12:
            partes.append(f"\n_({len(df)} linhas no total; exibindo primeiras e últimas 6)_")
        print(f"✔ {titulo} ({len(df)} linhas)")
    (OUT / "resultados.md").write_text("\n".join(partes) + "\n", encoding="utf-8")

    mensal = next(df for t, df in resultados.items() if t.startswith("2."))
    estilo.aplicar()
    fig, ax = plt.subplots(figsize=(11, 5))
    datas = pd.to_datetime(mensal.mes)
    ax.bar(range(len(mensal)), mensal.receita, color=estilo.AZUL, width=0.75)
    rotulos = [f"{estilo.MESES[d.month - 1]}\n{d.year}" if d.month == 1 else estilo.MESES[d.month - 1] for d in datas]
    ax.set_xticks(range(len(mensal)), rotulos, fontsize=8.5)
    ax.grid(axis="x", visible=False)
    ax.yaxis.set_major_formatter(estilo.fmt_reais("mil"))
    ax.set_title("Receita mensal de pedidos entregues")
    ultimo, ano_antes = mensal.receita.iloc[-1], mensal.receita.iloc[-13]
    ax.annotate(f"+{estilo.numero(100 * (ultimo / ano_antes - 1))}% em 12 meses", (len(mensal) - 1, ultimo),
                xytext=(-10, 12), textcoords="offset points", ha="right", fontsize=9.5, fontweight="bold", color=estilo.TINTA)
    fig.savefig(OUT / "receita_mensal.png", dpi=150)
    con.close()


if __name__ == "__main__":
    main()
