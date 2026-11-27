# Resultados das consultas

_Gerado automaticamente por `src/executar_consultas.py`._


## 1. Visão geral do negócio

| pedidos   | clientes_compradores   | receita_liquida   | pct_pedidos_cancelados   |
|:----------|:-----------------------|:------------------|:-------------------------|
| 5.685     | 2.000                  | 11.800.117,05     | 8,20                     |

## 2. Receita mensal com acumulado e variação mês a mês

| mes     | receita      | acumulado_ano   | variacao_pct   |
|:--------|:-------------|:----------------|:---------------|
| 2024-01 | 1.360,29     | 1.360,29        | -              |
| 2024-02 | 30.429,53    | 31.789,82       | 2.137          |
| 2024-03 | 84.325,14    | 116.114,96      | 177,10         |
| 2024-04 | 83.045,30    | 199.160,26      | -1,50          |
| 2024-05 | 127.644,18   | 326.804,44      | 53,70          |
| 2024-06 | 170.755,65   | 497.560,09      | 33,80          |
| 2025-07 | 764.497,51   | 4.289.678,08    | -9,70          |
| 2025-08 | 1.009.443,39 | 5.299.121,47    | 32,00          |
| 2025-09 | 1.009.361,05 | 6.308.482,52    | -0,00          |
| 2025-10 | 1.206.465,54 | 7.514.948,06    | 19,50          |
| 2025-11 | 1.057.378,52 | 8.572.326,58    | -12,40         |
| 2025-12 | 1.217.612,63 | 9.789.939,21    | 15,20          |

_(24 linhas no total; exibindo primeiras e últimas 6)_

## 3. Top 3 produtos por categoria (receita e margem)

| categoria   | nome            | receita      | margem_pct   | posicao   |
|:------------|:----------------|:-------------|:-------------|:----------|
| Casa        | Aspirador robô  | 1.072.094,03 | 23,40        | 1         |
| Casa        | Air fryer       | 302.751,83   | 17,20        | 2         |
| Casa        | Cafeteira       | 217.916,48   | 19,80        | 3         |
| Celulares   | Smartphone A    | 1.411.226,18 | 18,40        | 1         |
| Celulares   | Smartphone B    | 804.577,10   | 27,30        | 2         |
| Celulares   | Fone Bluetooth  | 163.062,70   | 15,30        | 3         |
| Informática | Notebook        | 2.552.570,47 | 24,50        | 1         |
| Informática | Monitor 27"     | 927.248,94   | 30,90        | 2         |
| Informática | SSD 1TB         | 304.686,65   | 15,80        | 3         |
| Livros      | Box de ficção   | 103.821,35   | 17,80        | 1         |
| Livros      | Livro de Python | 63.000,21    | 35,70        | 2         |
| Livros      | Livro de SQL    | 53.325,25    | 29,20        | 3         |

_(15 linhas no total; exibindo primeiras e últimas 6)_

## 4. Receita e ticket médio por estado

| estado   | pedidos   | receita      | ticket_medio   |
|:---------|:----------|:-------------|:---------------|
| SP       | 1.564     | 3.660.699,18 | 2.340,60       |
| MG       | 555       | 1.322.626,43 | 2.383,11       |
| RJ       | 589       | 1.304.285,89 | 2.214,41       |
| PR       | 408       | 911.723,05   | 2.234,62       |
| BA       | 358       | 884.273,06   | 2.470,04       |
| RS       | 300       | 681.237,48   | 2.270,79       |
| GO       | 247       | 640.680,57   | 2.593,85       |
| SC       | 244       | 580.900,16   | 2.380,74       |
| DF       | 224       | 538.506,82   | 2.404,05       |
| CE       | 199       | 498.930,80   | 2.507,19       |
| PE       | 176       | 430.587,99   | 2.446,52       |
| PA       | 139       | 345.665,62   | 2.486,80       |

## 5. Segmentação RFM de clientes

| segmento                 | clientes   | recencia_media_dias   | frequencia_media   | receita_total   |
|:-------------------------|:-----------|:----------------------|:-------------------|:----------------|
| 1. Campeões              | 535        | 36,00                 | 4,50               | 6.477.778,25    |
| 2. Novos / promissores   | 338        | 47,00                 | 1,30               | 756.864,27      |
| 3. Em risco (eram fiéis) | 338        | 199,00                | 3,40               | 2.980.061,15    |
| 4. Hibernando            | 686        | 245,00                | 1,40               | 1.585.413,38    |

## 6. Taxa de recompra: clientes que voltaram em até 90 dias

| clientes   | recompraram_90d   | taxa_pct   |
|:-----------|:------------------|:-----------|
| 1.588      | 638               | 40,20      |

## 7. Categorias compradas juntas (cesta de produtos)

| categoria_a   | categoria_b   | pedidos_juntos   |
|:--------------|:--------------|:-----------------|
| Games         | Informática   | 657              |
| Casa          | Informática   | 643              |
| Informática   | Livros        | 632              |
| Celulares     | Informática   | 613              |
| Games         | Livros        | 537              |
