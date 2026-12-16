-- 估算销售额 Top 10 店铺
SELECT
    shop_name,
    shop_type,
    COUNT(*) AS product_count,
    ROUND(AVG(price), 2) AS avg_price,
    ROUND(SUM(sales_est), 2) AS est_sales
FROM lego_taobao_clean
GROUP BY shop_name, shop_type
ORDER BY est_sales DESC
LIMIT 10;
