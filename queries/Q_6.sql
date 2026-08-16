SELECT
    pv.id AS product_variant_id,
    pv.product_id,
    pv.sku,
    pv.barcode_ean
FROM product_variants AS pv
WHERE pv.product_id IN (74, 240)
ORDER BY pv.product_id, pv.id;

SELECT
    p.id AS product_id,
    pv.id as product_variant_id,
    p.name,
    COUNT(DISTINCT o.id) AS quantidade_pedidos,
    SUM(oi.quantity) AS quantidade_vendida
FROM products AS p
JOIN product_variants AS pv
    ON pv.product_id = p.id
JOIN order_items AS oi
    ON oi.product_variant_id = pv.id
JOIN orders AS o
    ON o.id = oi.order_id
WHERE p.id IN (74, 240)
GROUP BY pv.id, p.id, p.name
ORDER BY p.id;

CREATE TABLE dataset_precisao_bussola as 
SELECT 
    o.placed_at::date as data_venda,
    DATE_TRUNC('month', o.placed_at)::date as mes,
    o.id as order_id,
    oi.id as order_item_id,
    p.id as product_id,
    p.name as produto,
    pv.id as product_variant_id,
    pv.sku,
    oi.quantity as quantidade
FROM orders as o 
JOIN order_items as oi 
    ON oi.order_id = o.id
JOIN product_variants as pv 
    ON pv.id = oi.product_variant_id
JOIN products as p 
    ON p.id = pv.product_id
WHERE p.id IN (74, 240);

SELECT
    product_id,
    product_variant_id,
    sku,
    SUM(quantidade) as qauntidade_vendida
FROM dataset_precisao_bussola
GROUP BY product_id, product_variant_id, sku
ORDER BY product_id, product_variant_id

SELECT
    mes,
    product_id,
    product_variant_id,
    sku,
    SUM(quantidade) as quantidade_vendida
FROM dataset_precisao_bussola
GROUP BY mes, product_id, product_variant_id, sku
ORDER BY mes
LIMIT 36;

---- Percebi que os meses que não vendem uma variante não aparece.... Vou replicar a mesma ideia do calendário pra que fique claro pra cada variantes a quantidade vendida mesmo sendo zero.

DROP TABLE IF EXISTS dataset_previsao_bussola;

CREATE TABLE dataset_previsao_bussola as
with meses as (
    SELECT 
        generate_series(
            DATE_TRUNC('month', MIN(o.placed_at)),
            DATE_TRUNC('month', MAX(o.placed_at)), INTERVAL '1 month')::date as mes 
    FROM orders as o 
    JOIN order_items as oi 
        ON oi.order_id = o.id 
    JOIN product_variants as pv 
        ON pv.id = oi.product_variant_id 
    WHERE pv.id IN (147, 148, 486)
    ),

variantes as (
    SELECT
        pv.id as product_variant_id,
        pv.product_id,
        p.name  as produto,
        pv.sku
    FROM product_variants as pv 
    JOIN products as p 
        ON p.id = pv.product_id
    WHERE pv.id IN (147, 148, 486)
),

vendas as (
    SELECT
        DATE_TRUNC('month', o.placed_at)::date as mes,
        pv.id as product_variant_id,
        SUM(oi.quantity) as quantidade_vendida
    FROM orders as o 
    JOIN order_items as oi 
        ON oi.order_id = o.id
    JOIN product_variants as pv 
        ON pv.id = oi.product_variant_id
    WHERE pv.id IN(147, 148, 486)
    GROUP BY DATE_TRUNC('month', o.placed_at)::date, pv.id
)

SELECT 
    m.mes,
    v.product_id,
    v.produto,
    v.product_variant_id,
    v.sku,
    COALESCE(ven.quantidade_vendida, 0) as quantidade_vendida
FROM meses as m 
CROSS JOIN variantes as v 
LEFT JOIN vendas as ven 
    ON ven.mes = m.mes AND ven.product_variant_id = v.product_variant_id
ORDER BY m.mes, v.product_variant_id;

--------------- TESTE DO DATA SET--------------------------------------------------------------------

SELECT *
FROM dataset_previsao_bussola
ORDER BY mes, product_variant_id
LIMIT 30;

SELECT *
FROM dataset_previsao_bussola
WHERE mes BETWEEN '2026-01-01' AND '2026-03-01'
ORDER BY mes, product_variant_id;

SELECT
    product_variant_id,
    sku,
    SUM(quantidade_vendida) AS total_vendido
FROM dataset_previsao_bussola
GROUP BY
    product_variant_id,
    sku
ORDER BY product_variant_id;
