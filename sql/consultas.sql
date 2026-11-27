-- =====================================================================
-- Análise de E-commerce com SQL (SQLite)
-- Cada bloco começa com "-- name:" e é executado por src/executar_consultas.py
-- =====================================================================

-- name: 1. Visão geral do negócio
-- Conceitos: agregações, CASE dentro de agregação, JOIN
SELECT
    COUNT(DISTINCT p.pedido_id)                                         AS pedidos,
    COUNT(DISTINCT p.cliente_id)                                        AS clientes_compradores,
    ROUND(SUM(CASE WHEN p.status = 'entregue' THEN i.quantidade * i.preco_unitario END), 2) AS receita_liquida,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN p.status = 'cancelado' THEN p.pedido_id END)
          / COUNT(DISTINCT p.pedido_id), 1)                             AS pct_pedidos_cancelados
FROM pedidos p
JOIN itens_pedido i USING (pedido_id);

-- name: 2. Receita mensal com acumulado e variação mês a mês
-- Conceitos: CTE, window functions (SUM OVER, LAG)
WITH mensal AS (
    SELECT strftime('%Y-%m', p.data_pedido)          AS mes,
           ROUND(SUM(i.quantidade * i.preco_unitario), 2) AS receita
    FROM pedidos p
    JOIN itens_pedido i USING (pedido_id)
    WHERE p.status = 'entregue'
    GROUP BY mes
)
SELECT mes,
       receita,
       ROUND(SUM(receita) OVER (PARTITION BY substr(mes, 1, 4) ORDER BY mes), 2) AS acumulado_ano,
       ROUND(100.0 * (receita - LAG(receita) OVER (ORDER BY mes)) / LAG(receita) OVER (ORDER BY mes), 1) AS variacao_pct
FROM mensal
ORDER BY mes;

-- name: 3. Top 3 produtos por categoria (receita e margem)
-- Conceitos: RANK() com PARTITION BY, margem bruta
WITH vendas AS (
    SELECT pr.categoria, pr.nome,
           SUM(i.quantidade * i.preco_unitario)              AS receita,
           SUM(i.quantidade * (i.preco_unitario - pr.custo)) AS margem
    FROM itens_pedido i
    JOIN pedidos p   USING (pedido_id)
    JOIN produtos pr USING (produto_id)
    WHERE p.status = 'entregue'
    GROUP BY pr.produto_id
)
SELECT categoria, nome, ROUND(receita, 2) AS receita,
       ROUND(100.0 * margem / receita, 1) AS margem_pct, posicao
FROM (SELECT *, RANK() OVER (PARTITION BY categoria ORDER BY receita DESC) AS posicao FROM vendas)
WHERE posicao <= 3
ORDER BY categoria, posicao;

-- name: 4. Receita e ticket médio por estado
-- Conceitos: subconsulta por pedido, HAVING
WITH por_pedido AS (
    SELECT p.pedido_id, c.estado, SUM(i.quantidade * i.preco_unitario) AS valor
    FROM pedidos p
    JOIN clientes c     USING (cliente_id)
    JOIN itens_pedido i USING (pedido_id)
    WHERE p.status = 'entregue'
    GROUP BY p.pedido_id
)
SELECT estado,
       COUNT(*)              AS pedidos,
       ROUND(SUM(valor), 2)  AS receita,
       ROUND(AVG(valor), 2)  AS ticket_medio
FROM por_pedido
GROUP BY estado
HAVING COUNT(*) >= 50
ORDER BY receita DESC;

-- name: 5. Segmentação RFM de clientes
-- Conceitos: NTILE, julianday, CASE para classificar segmentos
WITH base AS (
    SELECT p.cliente_id,
           julianday('2025-12-31') - julianday(MAX(p.data_pedido)) AS recencia_dias,
           COUNT(DISTINCT p.pedido_id)                              AS frequencia,
           SUM(i.quantidade * i.preco_unitario)                     AS valor
    FROM pedidos p
    JOIN itens_pedido i USING (pedido_id)
    WHERE p.status = 'entregue'
    GROUP BY p.cliente_id
),
notas AS (
    SELECT *,
           NTILE(4) OVER (ORDER BY recencia_dias DESC) AS r,
           NTILE(4) OVER (ORDER BY frequencia)         AS f,
           NTILE(4) OVER (ORDER BY valor)              AS m
    FROM base
)
SELECT CASE
           WHEN r >= 3 AND f >= 3 AND m >= 3 THEN '1. Campeões'
           WHEN r >= 3 AND f <= 2            THEN '2. Novos / promissores'
           WHEN r <= 2 AND f >= 3            THEN '3. Em risco (eram fiéis)'
           ELSE                                   '4. Hibernando'
       END                       AS segmento,
       COUNT(*)                  AS clientes,
       ROUND(AVG(recencia_dias)) AS recencia_media_dias,
       ROUND(AVG(frequencia), 1) AS frequencia_media,
       ROUND(SUM(valor), 2)      AS receita_total
FROM notas
GROUP BY segmento
ORDER BY segmento;

-- name: 6. Taxa de recompra: clientes que voltaram em até 90 dias
-- Conceitos: LEAD para comparar pedidos consecutivos do mesmo cliente
WITH seq AS (
    SELECT cliente_id, data_pedido,
           LEAD(data_pedido) OVER (PARTITION BY cliente_id ORDER BY data_pedido) AS proximo
    FROM pedidos
    WHERE status = 'entregue'
),
primeira AS (
    SELECT cliente_id, MIN(data_pedido) AS d1 FROM pedidos WHERE status = 'entregue' GROUP BY cliente_id
)
SELECT COUNT(*) AS clientes,
       SUM(julianday(s.proximo) - julianday(s.data_pedido) <= 90) AS recompraram_90d,
       ROUND(100.0 * SUM(julianday(s.proximo) - julianday(s.data_pedido) <= 90) / COUNT(*), 1) AS taxa_pct
FROM primeira f
JOIN seq s ON s.cliente_id = f.cliente_id AND s.data_pedido = f.d1
WHERE f.d1 <= '2025-10-01';  -- só quem teve 90 dias para voltar

-- name: 7. Categorias compradas juntas (cesta de produtos)
-- Conceitos: self-join
SELECT MIN(a.categoria, b.categoria) AS categoria_a,
       MAX(a.categoria, b.categoria) AS categoria_b,
       COUNT(DISTINCT x.pedido_id)   AS pedidos_juntos
FROM itens_pedido x
JOIN itens_pedido y ON x.pedido_id = y.pedido_id AND x.produto_id < y.produto_id
JOIN produtos a ON a.produto_id = x.produto_id
JOIN produtos b ON b.produto_id = y.produto_id
WHERE a.categoria <> b.categoria
GROUP BY MIN(a.categoria, b.categoria), MAX(a.categoria, b.categoria)
ORDER BY pedidos_juntos DESC
LIMIT 5;
