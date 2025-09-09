SELECT 
    c.nome AS nome_cliente,
    SUM(p.preco * ip.quantidade) AS total_gasto,
    SUM(ip.quantidade) AS quantidade_total_itens
FROM Pedido pd
JOIN Cliente c ON pd.id_cliente = c.id_cliente
JOIN Item_Pedido ip ON pd.id_pedido = ip.id_pedido
JOIN Produto p ON ip.id_produto = p.id_produto
GROUP BY pd.id_pedido, c.nome
ORDER BY total_gasto DESC;

SELECT 
    pd.id_pedido,
    pd.data_pedido,
    c.nome AS nome_cliente,
    COALESCE(MAX(ap.data_modificacao), pd.data_pedido) AS data_ultima_modificacao
FROM Pedido pd
JOIN Cliente c ON pd.id_cliente = c.id_cliente
LEFT JOIN Auditoria_Pedido ap ON pd.id_pedido = ap.id_pedido
WHERE pd.data_pedido >= NOW() - INTERVAL 30 DAY
GROUP BY pd.id_pedido, pd.data_pedido, c.nome
ORDER BY pd.data_pedido DESC;

SELECT 
    p.nome AS nome_produto,
    COALESCE(SUM(ip.quantidade), 0) AS quantidade_total_vendida,
    CASE 
        WHEN COALESCE(SUM(ip.quantidade), 0) > 50 THEN 'Alta demanda'
        WHEN COALESCE(SUM(ip.quantidade), 0) BETWEEN 10 AND 50 THEN 'Média demanda'
        ELSE 'Baixa demanda'
    END AS categoria_demanda
FROM Produto p
LEFT JOIN Item_Pedido ip ON p.id_produto = ip.id_produto
GROUP BY p.id_produto, p.nome
ORDER BY quantidade_total_vendida DESC;