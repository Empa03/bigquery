SELECT
  FORMAT_DATE('%Y-%m', CAST(sale_date AS DATE)) AS month,
  category,
  COUNT(*) AS sale_count,
  SUM(quantity) AS units_sold,
  SUM(total_sales) AS revenue
FROM `{table_id}`
GROUP BY month, category
ORDER BY month, category
