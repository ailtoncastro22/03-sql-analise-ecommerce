"""Cria um banco SQLite de e-commerce fictício: clientes, produtos, pedidos e itens."""
import sqlite3
from datetime import date, timedelta
from pathlib import Path

import numpy as np

RNG = np.random.default_rng(123)
DB = Path(__file__).resolve().parents[1] / "data" / "ecommerce.db"

SCHEMA = """
CREATE TABLE clientes (
    cliente_id   INTEGER PRIMARY KEY,
    nome         TEXT NOT NULL,
    estado       TEXT NOT NULL,
    data_cadastro DATE NOT NULL
);
CREATE TABLE produtos (
    produto_id INTEGER PRIMARY KEY,
    nome       TEXT NOT NULL,
    categoria  TEXT NOT NULL,
    preco      REAL NOT NULL,
    custo      REAL NOT NULL
);
CREATE TABLE pedidos (
    pedido_id   INTEGER PRIMARY KEY,
    cliente_id  INTEGER NOT NULL REFERENCES clientes(cliente_id),
    data_pedido DATE NOT NULL,
    status      TEXT NOT NULL CHECK (status IN ('entregue', 'cancelado', 'devolvido')),
    frete       REAL NOT NULL
);
CREATE TABLE itens_pedido (
    pedido_id  INTEGER NOT NULL REFERENCES pedidos(pedido_id),
    produto_id INTEGER NOT NULL REFERENCES produtos(produto_id),
    quantidade INTEGER NOT NULL,
    preco_unitario REAL NOT NULL,
    PRIMARY KEY (pedido_id, produto_id)
);
CREATE INDEX idx_pedidos_cliente ON pedidos(cliente_id);
CREATE INDEX idx_pedidos_data ON pedidos(data_pedido);
"""

NOMES = ["Ana", "Bruno", "Carla", "Diego", "Elisa", "Felipe", "Gabriela", "Heitor", "Isabela", "João",
         "Larissa", "Marcos", "Natália", "Otávio", "Paula", "Rafael", "Sofia", "Thiago", "Vanessa", "Yuri"]
SOBRENOMES = ["Silva", "Souza", "Oliveira", "Santos", "Lima", "Costa", "Pereira", "Almeida", "Ferreira", "Rocha"]
ESTADOS = ["SP", "RJ", "MG", "PR", "RS", "BA", "PE", "SC", "GO", "CE", "PA", "DF"]
PESO_UF = np.array([30, 12, 11, 7, 6, 6, 4, 5, 4, 4, 3, 4], dtype=float)
CATALOGO = {
    "Informática": [("Notebook", 3800), ("Monitor 27\"", 1400), ("Teclado mecânico", 380), ("Mouse sem fio", 120), ("SSD 1TB", 450)],
    "Celulares": [("Smartphone A", 2200), ("Smartphone B", 1300), ("Fone Bluetooth", 250), ("Carregador rápido", 90)],
    "Casa": [("Air fryer", 450), ("Cafeteira", 320), ("Aspirador robô", 1600), ("Liquidificador", 180)],
    "Livros": [("Livro de Python", 95), ("Livro de SQL", 85), ("Romance", 55), ("Box de ficção", 160)],
    "Games": [("Console", 3900), ("Controle", 380), ("Jogo AAA", 300), ("Headset gamer", 420)],
}


def main() -> None:
    DB.parent.mkdir(exist_ok=True)
    DB.unlink(missing_ok=True)
    con = sqlite3.connect(DB)
    con.executescript(SCHEMA)

    inicio = date(2024, 1, 1)
    clientes = []
    for cid in range(1, 2001):
        nome = f"{RNG.choice(NOMES)} {RNG.choice(SOBRENOMES)}"
        uf = RNG.choice(ESTADOS, p=PESO_UF / PESO_UF.sum())
        cad = inicio + timedelta(days=int(RNG.integers(0, 640)))
        clientes.append((cid, nome, str(uf), cad.isoformat()))
    con.executemany("INSERT INTO clientes VALUES (?,?,?,?)", clientes)

    produtos, pid = [], 0
    for cat, itens in CATALOGO.items():
        for nome, preco in itens:
            pid += 1
            produtos.append((pid, nome, cat, preco, round(preco * RNG.uniform(0.55, 0.8), 2)))
    con.executemany("INSERT INTO produtos VALUES (?,?,?,?,?)", produtos)

    pedidos, itens, ped = [], [], 0
    fim = date(2025, 12, 31)
    for cid, _, _, cad in clientes:
        cad = date.fromisoformat(cad)
        n_pedidos = int(RNG.geometric(0.35))  # muitos clientes compram 1x, poucos compram muito
        for _ in range(n_pedidos):
            dias = (fim - cad).days
            if dias <= 0:
                break
            ped += 1
            dt = cad + timedelta(days=int(RNG.integers(0, dias)))
            status = RNG.choice(["entregue", "cancelado", "devolvido"], p=[0.88, 0.08, 0.04])
            pedidos.append((ped, cid, dt.isoformat(), str(status), round(float(RNG.uniform(0, 45)), 2)))
            for p in RNG.choice(len(produtos), size=int(RNG.integers(1, 4)), replace=False):
                prod = produtos[p]
                preco = round(prod[3] * RNG.uniform(0.85, 1.0), 2)
                itens.append((ped, prod[0], int(RNG.integers(1, 3)), preco))
    con.executemany("INSERT INTO pedidos VALUES (?,?,?,?,?)", pedidos)
    con.executemany("INSERT INTO itens_pedido VALUES (?,?,?,?)", itens)
    con.commit()
    print(f"Banco criado: {len(clientes)} clientes, {len(produtos)} produtos, {len(pedidos)} pedidos, {len(itens)} itens")
    con.close()


if __name__ == "__main__":
    main()
