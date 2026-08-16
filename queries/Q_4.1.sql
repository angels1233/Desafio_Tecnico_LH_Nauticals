with cliente_vendas as (
    SELECT 
        customer_id,
        SUM(total) as faturamento_total,
        COUNT(id) as frequencia,
        SUM(total)/ COUNT(id) as ticket_medio
    FROM orders
    GROUP BY customer_id
),

cliente_categorias as (
    SELECT
        o.customer_id,
        COUNT(DISTINCT p.category_id) as diversidade_categorias
    
    FROM orders as o
    JOIN order_items as oi 
        on oi.order_id = o.id
    JOIN product_variants pv
        ON pv.id = oi.product_variant_id
    JOIN products as p
        ON p.id = pv.product_id
    
    GROUP BY o.customer_id
)


SELECT
    cv.customer_id,
    cv.faturamento_total,
    cv.frequencia,
    cv.ticket_medio,
    cc.diversidade_categorias

FROM cliente_vendas as cv
JOIN cliente_categorias as cc
    ON cc.customer_id = cv.customer_id
    
WHERE cc.diversidade_categorias >= 13
ORDER BY cv.ticket_medio DESC, cv.customer_id ASC
LIMIT 10
