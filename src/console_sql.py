"""Gera um console SQL que roda no navegador (outputs/console_sql.html).

O banco SQLite vai embutido no HTML e é executado com sql.js (SQLite compilado para WebAssembly):
dá para rodar as 7 consultas do projeto, editá-las, escrever consultas novas e resolver desafios,
sem instalar nada.

Uso:  python src/console_sql.py
"""
import base64
import re
import sqlite3
from pathlib import Path

from painel import gerar

RAIZ = Path(__file__).resolve().parents[1]
DB = RAIZ / "data" / "ecommerce.db"

DESAFIOS = [
    ("Quais 5 estados têm mais clientes cadastrados?",
     "SELECT estado, COUNT(*) AS clientes\nFROM clientes\nGROUP BY estado\nORDER BY clientes DESC\nLIMIT 5;"),
    ("Qual a margem bruta (receita − custo) de cada categoria, só em pedidos entregues?",
     "SELECT pr.categoria,\n       ROUND(SUM(i.quantidade * i.preco_unitario), 2) AS receita,\n"
     "       ROUND(SUM(i.quantidade * (i.preco_unitario - pr.custo)), 2) AS margem_bruta,\n"
     "       ROUND(100.0 * SUM(i.quantidade * (i.preco_unitario - pr.custo))\n"
     "             / SUM(i.quantidade * i.preco_unitario), 1) AS margem_pct\n"
     "FROM pedidos p\nJOIN itens_pedido i USING (pedido_id)\nJOIN produtos pr USING (produto_id)\n"
     "WHERE p.status = 'entregue'\nGROUP BY pr.categoria\nORDER BY margem_bruta DESC;"),
    ("Qual o % de pedidos cancelados ou devolvidos em cada trimestre?",
     "SELECT strftime('%Y', data_pedido) || '-T' || ((CAST(strftime('%m', data_pedido) AS INT) + 2) / 3) AS trimestre,\n"
     "       COUNT(*) AS pedidos,\n"
     "       ROUND(100.0 * SUM(status IN ('cancelado', 'devolvido')) / COUNT(*), 1) AS pct_perdidos\n"
     "FROM pedidos\nGROUP BY trimestre\nORDER BY trimestre;"),
    ("Quem são os 10 clientes que mais gastaram (pedidos entregues), e de que estado?",
     "SELECT c.nome, c.estado, COUNT(DISTINCT p.pedido_id) AS pedidos,\n"
     "       ROUND(SUM(i.quantidade * i.preco_unitario), 2) AS total_gasto\n"
     "FROM clientes c\nJOIN pedidos p USING (cliente_id)\nJOIN itens_pedido i USING (pedido_id)\n"
     "WHERE p.status = 'entregue'\nGROUP BY c.cliente_id\nORDER BY total_gasto DESC\nLIMIT 10;"),
]


def main():
    texto = (RAIZ / "sql" / "consultas.sql").read_text(encoding="utf-8")
    blocos = re.split(r"^-- name:\s*(.+)$", texto, flags=re.M)[1:]
    consultas = []
    for nome, sql in zip(blocos[::2], blocos[1::2]):
        linhas = sql.strip().splitlines()
        conceitos = linhas[0].removeprefix("-- Conceitos:").strip() if linhas and linhas[0].startswith("-- Conceitos") else ""
        consultas.append({"nome": nome.strip(), "conceitos": conceitos, "sql": sql.strip()})

    con = sqlite3.connect(DB)
    esquema = []
    for (tab,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
        cols = [(r[1], r[2]) for r in con.execute(f"PRAGMA table_info({tab})")]
        n = con.execute(f"SELECT COUNT(*) FROM {tab}").fetchone()[0]
        esquema.append({"tabela": tab, "linhas": n, "colunas": cols})
    con.close()

    dados = {"db": base64.b64encode(DB.read_bytes()).decode(), "consultas": consultas,
             "esquema": esquema, "desafios": [{"pergunta": p, "sql": s} for p, s in DESAFIOS]}

    css = """
.console{display:grid;grid-template-columns:260px 1fr;gap:14px}
@media (max-width:860px){.console{grid-template-columns:1fr}}
.esquema details{border-bottom:1px solid var(--line);padding:6px 0}
.esquema summary{cursor:pointer;font-weight:600}
.esquema summary small{color:var(--text2);font-weight:400}
.esquema ul{margin:4px 0 2px;padding-left:16px;font-size:.82rem;color:var(--text2)}
.esquema code{color:var(--text);cursor:pointer}
textarea.codigo{width:100%;min-height:230px;font-size:.85rem;line-height:1.45;tab-size:4;resize:vertical;padding:10px}
.barra{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:8px 0}
.erro{color:var(--crit);font-family:ui-monospace,Consolas,monospace;font-size:.85rem;white-space:pre-wrap}
.desafio{border:1px solid var(--line);border-radius:8px;padding:8px 10px;margin:6px 0;font-size:.85rem}
.desafio button{margin-top:6px;font-size:.78rem;padding:3px 8px}
"""
    corpo = """
<div class="console">
  <aside class="cartao esquema">
    <h2>Tabelas</h2><p class="nota">Clique numa coluna para inseri-la no editor.</p>
    <div id="esquema"></div>
    <h2 style="margin-top:14px">Desafios</h2><p class="nota">Tente resolver antes de ver a resposta.</p>
    <div id="desafios"></div>
  </aside>
  <main style="min-width:0;display:flex;flex-direction:column;gap:14px">
    <section class="cartao">
      <div class="barra">
        <label class="dica">Consulta do projeto <select id="consulta"></select></label>
        <span class="dica" id="conceitos"></span>
      </div>
      <textarea class="codigo" id="sql" spellcheck="false"></textarea>
      <div class="barra">
        <button class="botao primario" id="rodar">▶ Executar (Ctrl+Enter)</button>
        <button class="botao" id="csv">Baixar CSV</button>
        <span class="dica" id="status">Carregando o SQLite…</span>
      </div>
      <div class="erro" id="erro"></div>
    </section>
    <section class="cartao" id="cartao-grafico" hidden>
      <div class="barra"><h2 style="margin:0">Gráfico</h2>
        <label class="dica">coluna <select id="col-grafico"></select></label></div>
      <div class="area-grafico"><canvas id="g"></canvas></div>
    </section>
    <section class="cartao"><h2>Resultado</h2><div class="tabela-wrap" id="resultado"><p class="dica" style="padding:8px">Execute uma consulta.</p></div></section>
  </main>
</div>"""

    script = r"""
let db = null, ultimo = null;
$("#esquema").innerHTML = D.esquema.map((t) => `<details open><summary>${esc(t.tabela)} <small>${nf(t.linhas)} linhas</small></summary>
  <ul>${t.colunas.map(([c, tipo]) => `<li><code data-ins="${esc(c)}">${esc(c)}</code> <small>${esc(tipo)}</small></li>`).join("")}</ul></details>`).join("");
$$("[data-ins]").forEach((el) => el.addEventListener("click", () => inserir(el.dataset.ins)));
function inserir(txt) { const ta = $("#sql"), i = ta.selectionStart; ta.value = ta.value.slice(0, i) + txt + ta.value.slice(ta.selectionEnd); ta.focus(); ta.selectionStart = ta.selectionEnd = i + txt.length; }

$("#desafios").innerHTML = D.desafios.map((d, i) => `<div class="desafio">${i + 1}. ${esc(d.pergunta)}<br><button class="botao" data-d="${i}">Ver resposta</button></div>`).join("");
$$("[data-d]").forEach((b) => b.addEventListener("click", () => { $("#sql").value = D.desafios[+b.dataset.d].sql; $("#consulta").value = ""; $("#conceitos").textContent = ""; rodar(); }));

$("#consulta").innerHTML = `<option value="">(consulta livre)</option>` + D.consultas.map((c, i) => `<option value="${i}">${esc(c.nome)}</option>`).join("");
$("#consulta").addEventListener("change", () => { const c = D.consultas[$("#consulta").value]; if (!c) return;
  $("#sql").value = c.sql; $("#conceitos").textContent = c.conceitos ? "Conceitos: " + c.conceitos : ""; rodar(); });
$("#sql").addEventListener("keydown", (e) => {
  if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); rodar(); }
  if (e.key === "Tab") { e.preventDefault(); inserir("    "); }
});
$("#rodar").addEventListener("click", rodar);
$("#csv").addEventListener("click", () => { if (!ultimo) return;
  const q = (v) => (v == null ? "" : /[",;\n]/.test(String(v)) ? `"${String(v).replace(/"/g, '""')}"` : v);
  baixar("resultado.csv", "﻿" + [ultimo.columns, ...ultimo.values].map((l) => l.map(q).join(",")).join("\n"), "text/csv"); });

function rodar() {
  if (!db) return;
  $("#erro").textContent = "";
  const t0 = performance.now();
  try {
    const res = db.exec($("#sql").value);
    const ms = performance.now() - t0;
    if (!res.length) { $("#status").textContent = `Executado em ${nf(ms, 0)} ms (sem linhas retornadas)`; $("#resultado").innerHTML = ""; $("#cartao-grafico").hidden = true; ultimo = null; return; }
    ultimo = res.at(-1);
    $("#status").textContent = `${nf(ultimo.values.length)} linha${ultimo.values.length === 1 ? "" : "s"} em ${nf(ms, 0)} ms`;
    const linhas = ultimo.values.map((v) => Object.fromEntries(ultimo.columns.map((c, i) => [c, v[i]])));
    const num = ultimo.columns.map((c, i) => ultimo.values.length > 0 && ultimo.values.every((v) => v[i] == null || typeof v[i] === "number"));
    $("#resultado")._estado = null;
    tabela("#resultado", ultimo.columns.map((c, i) => ({ chave: c, rotulo: c, num: num[i], fmt: (v) => (typeof v === "number" ? nf(v, Number.isInteger(v) ? 0 : 2) : v ?? "NULL") })), linhas, { limite: 1000 });
    desenhar(num);
  } catch (e) { $("#erro").textContent = e.message; $("#status").textContent = "Erro"; }
}

function desenhar(num) {
  const cols = ultimo.columns, n = ultimo.values.length;
  const numericas = cols.filter((c, i) => num[i] && i > 0);
  const ok = n >= 2 && n <= 60 && !num[0] && numericas.length;
  $("#cartao-grafico").hidden = !ok;
  if (!ok) return;
  const sel = $("#col-grafico"), atual = sel.value;
  sel.innerHTML = numericas.map((c) => `<option>${esc(c)}</option>`).join("");
  if (numericas.includes(atual)) sel.value = atual;
  const c = sel.value, i = cols.indexOf(c);
  const linhaTempo = /^\d{4}-\d{2}/.test(String(ultimo.values[0][0]));
  grafico("g", { type: linhaTempo ? "line" : "bar", data: { labels: ultimo.values.map((v) => v[0]),
      datasets: [{ label: c, data: ultimo.values.map((v) => v[i]), backgroundColor: SERIES()[0], borderColor: SERIES()[0] }] },
    options: { indexAxis: !linhaTempo && n > 8 ? "y" : "x", plugins: { legend: { display: false } },
      scales: { x: { ticks: { maxRotation: 0, autoSkip: true } }, y: { ticks: { autoSkip: true } } } } });
}
$("#col-grafico").addEventListener("change", () => desenhar(ultimo.columns.map((c, i) => ultimo.values.every((v) => v[i] == null || typeof v[i] === "number"))));

initSqlJs({ locateFile: (f) => `https://cdnjs.cloudflare.com/ajax/libs/sql.js/1.10.3/${f}` }).then((SQL) => {
  db = new SQL.Database(Uint8Array.from(atob(D.db), (c) => c.charCodeAt(0)));
  $("#status").textContent = "Pronto. O banco roda inteiro no seu navegador.";
  $("#consulta").value = "0"; $("#consulta").dispatchEvent(new Event("change"));
}).catch((e) => { $("#status").textContent = "Não foi possível carregar o SQLite: " + e.message; });
"""
    destino = gerar(RAIZ / "outputs" / "console_sql.html", "Console SQL: E-commerce",
                    "O banco do projeto (clientes, produtos, pedidos e itens) roda direto no navegador. "
                    "Escolha uma das 7 consultas de análise, edite à vontade ou resolva os desafios.",
                    dados, corpo, script, libs=("chart", "sql"), repo="03-sql-analise-ecommerce", css_extra=css)
    print(f"Console salvo em {destino} ({destino.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
