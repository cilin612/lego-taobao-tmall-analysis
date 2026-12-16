-- 价格带与估算销售额
SELECT
    CASE
        WHEN price < 100 THEN '1. <100'
        WHEN price < 300 THEN '2. 100-299'
        WHEN price < 600 THEN '3. 300-599'
        WHEN price < 1000 THEN '4. 600-999'
        ELSE '5. 1000+'
    END AS price_band,
    COUNT(*) AS product_count,
    ROUND(AVG(price), 2) AS avg_price,
    ROUND(SUM(sales_est), 2) AS est_sales
FROM lego_taobao_clean
GROUP BY price_band
ORDER BY MIN(price);
