-- 官方旗舰店 / 兼容乐高 / 第三方店铺：规模、价格与估算销售额
SELECT
    shop_type,
    COUNT(*) AS product_count,
    COUNT(DISTINCT shop_name) AS shop_count,
    ROUND(AVG(price), 2) AS avg_price,
    ROUND(SUM(sales_est), 2) AS est_sales,
    ROUND(
        100 * SUM(sales_est) /
        (SELECT SUM(sales_est) FROM lego_taobao_clean),
        2
    ) AS sales_share_pct
FROM lego_taobao_clean
GROUP BY shop_type
ORDER BY est_sales DESC;
