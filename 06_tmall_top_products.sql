-- 天猫旗舰店：按标题汇总的销量 Top 10
SELECT
    title,
    ROUND(AVG(price), 2) AS avg_price,
    ROUND(MAX(price), 2) AS max_price,
    ROUND(SUM(COALESCE(sales_num, 0)), 0) AS total_sales,
    ROUND(AVG(comment_num), 0) AS avg_comments
FROM lego_tmall_clean
GROUP BY title
ORDER BY total_sales DESC
LIMIT 10;
