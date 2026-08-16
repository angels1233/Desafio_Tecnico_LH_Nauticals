SELECT DISTINCT
    o.customer_id,
    p.id AS product_id,
    p.name AS product_name
FROM orders o
JOIN order_items oi
    ON oi.order_id = o.id
JOIN product_variants pv
    ON pv.id = oi.product_variant_id
JOIN products p
    ON p.id = pv.product_id;

SELECT
    SUM(total) AS faturamento_total,
    COUNT(DISTINCT id) AS total_pedidos
FROM orders;

SELECT
    COUNT(DISTINCT id) AS total_clientes
FROM customers;

SELECT
    SUM(quantity) AS total_itens
FROM order_items;

SELECT
    SUM(total) AS faturamento_pedidos,
    (
        SELECT SUM(line_total)
        FROM order_items
    ) AS faturamento_itens
FROM orders;

SELECT
    SUM(subtotal) AS subtotal,
    SUM(discount_amount) AS descontos,
    SUM(total) AS total
FROM public.orders;

SELECT
    SUM(line_total) AS total_itens
FROM public.order_items;