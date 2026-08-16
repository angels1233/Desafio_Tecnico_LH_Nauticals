SELECT COUNT(*) as quantidade_total_linhas,
MIN(DATE(placed_at)) as data_minima,
MAX(DATE(placed_at)) as data_maxima,
MIN(total) as valor_minimo,
MAX(total) as valor_maximo,
ROUND(AVG(total),2) as valor_medio
FROM orders;
