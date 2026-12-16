-- 天猫旗舰店：年龄层与价格、销量、评论
SELECT
    age_group,
    COUNT(*) AS product_count,
    ROUND(AVG(price), 2) AS avg_price,
    ROUND(AVG(sales_num), 1) AS avg_sales,
    ROUND(SUM(COALESCE(sales_num, 0)), 0) AS total_sales,
    ROUND(
        100 * SUM(COALESCE(sales_num, 0)) /
        (SELECT SUM(COALESCE(sales_num, 0)) FROM lego_tmall_clean),
        2
    ) AS sales_share_pct,
    ROUND(AVG(comment_num), 1) AS avg_comments
FROM lego_tmall_clean
GROUP BY age_group
ORDER BY total_sales DESC;
