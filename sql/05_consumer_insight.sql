-- Lowest seller price for each product

SELECT
    p.title,
    s.shop_name,
    MIN(f.effective_price) AS lowest_price
FROM fact_product_snapshot f
JOIN dim_product p
    ON f.product_key = p.product_key
JOIN dim_seller s
    ON f.seller_key = s.seller_key
GROUP BY
    p.title,
    s.shop_name
ORDER BY
    lowest_price ASC;