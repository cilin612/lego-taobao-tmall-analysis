-- 大陆省份 Top 10（排除海外/港澳台，单独统计）
SELECT
    province,
    COUNT(*) AS product_count,
    COUNT(DISTINCT shop_name) AS shop_count,
    ROUND(SUM(sales_est), 2) AS est_sales
FROM lego_taobao_clean
WHERE province NOT IN ('美国', '澳大利亚', '日本', '香港', '台湾')
GROUP BY province
ORDER BY est_sales DESC
LIMIT 10;
