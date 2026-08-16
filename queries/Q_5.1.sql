with calendario as (
    SELECT
        data::date as data,
        case EXTRACT(DOW FROM data)
            when 0 THEN 'Domingo'
            when 1 THEN 'Segunda-feira'
            when 2 THEN 'Terça-feira'
            when 3 THEN 'Quarta-feira'
            when 4 THEN 'Quinta-feira'
            when 5 THEN 'Sexta-feira'
            when 6 THEN 'Sábado'
        END as dia_semana,
        EXTRACT(DOW FROM data) as ordem_dia
    FROM generate_series((SELECT MIN(placed_at)::date FROM orders), CURRENT_DATE, INTERVAL '1 day') as data
),

vendas_diarias as (
    SELECT
        placed_at::date as data,
        SUM(total) as valor_venda
    FROM orders
    WHERE channel = 'pos'
    GROUP BY placed_at::date
),

calendario_vendas as (
    SELECT
        c.data,
        c.dia_semana,
        c.ordem_dia,
        COALESCE(v.valor_venda, 0) as valor_venda
    FROM calendario as c 
    LEFT JOIN vendas_diarias as v 
        ON v.data = c.data
    ORDER BY c.data
)

SELECT
    dia_semana,
    ROUND(AVG(valor_venda), 2) as media_vendas
FROM calendario_vendas
GROUP BY dia_semana, ordem_dia
ORDER BY ordem_dia;