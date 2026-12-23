-- Stage 05. Each query is preceded by "-- name: <report>".

-- name: 25_orders_by_source
SELECT source_system, COUNT(*) AS total_orders, SUM(is_revenue) AS revenue_orders,
       SUM(CASE WHEN is_revenue = 1 THEN order_amount END) AS revenue
FROM v_order_summary GROUP BY source_system;

-- name: 26a_sales_by_category
SELECT category, SUM(quantity) AS units, SUM(line_amount) AS revenue
FROM v_unified_orders WHERE is_revenue = 1 GROUP BY category ORDER BY revenue DESC;

-- name: 26b_top_10_products
SELECT product_id, product_name, SUM(quantity) AS units, SUM(line_amount) AS revenue
FROM v_unified_orders WHERE is_revenue = 1 AND product_id <> 'UNKNOWN'
GROUP BY product_id, product_name ORDER BY units DESC, revenue DESC, product_id LIMIT 10;

-- name: 27_top_10_customers
SELECT customer_id, customer_name, city, COUNT(*) AS orders, SUM(order_amount) AS purchase_value
FROM v_order_summary WHERE is_revenue = 1 AND customer_id IS NOT NULL
GROUP BY customer_id, customer_name, city ORDER BY purchase_value DESC, customer_id LIMIT 10;

-- name: 28a_daily_revenue
SELECT order_date, COUNT(*) AS orders, SUM(order_amount) AS revenue
FROM v_order_summary WHERE is_revenue = 1 GROUP BY order_date ORDER BY order_date;

-- name: 28b_monthly_revenue
SELECT DATE_FORMAT(order_date, '%Y-%m') AS month, COUNT(*) AS orders, SUM(order_amount) AS revenue
FROM v_order_summary WHERE is_revenue = 1 GROUP BY month ORDER BY month;

-- name: 29a_payment_method_summary
SELECT payment_method, COUNT(*) AS attempts, SUM(payment_status = 'SUCCESS') AS successful,
       SUM(payment_status = 'FAILED') AS failed,
       SUM(CASE WHEN payment_status = 'SUCCESS' THEN payment_amount END) AS collected
FROM Payments GROUP BY payment_method ORDER BY collected DESC;

-- name: 29b_failed_payments
SELECT payment_id, order_reference, payment_date, payment_method, payment_amount
FROM Payments WHERE payment_status = 'FAILED' ORDER BY payment_date, payment_id;

-- name: 30_cancelled_and_pending_delivery
SELECT CASE WHEN s.order_status = 'CANCELLED' THEN 'CANCELLED' ELSE 'PENDING_DELIVERY' END AS bucket,
       s.order_id, s.order_date, s.order_status, COALESCE(d.delivery_state, 'NO_RECORD') AS delivery_state,
       s.order_amount
FROM v_order_summary s LEFT JOIN v_delivery_summary d ON d.order_id = s.order_id
WHERE s.order_status = 'CANCELLED'
   OR (s.order_status IN ('PENDING','SHIPPED') AND COALESCE(d.delivery_state, '') <> 'DELIVERED')
ORDER BY bucket, s.order_date, s.order_id;

-- name: 31_delivered_vs_returned
SELECT source_system, SUM(order_status = 'DELIVERED') AS delivered, SUM(order_status = 'RETURNED') AS returned,
       ROUND(100 * SUM(order_status = 'RETURNED') /
             NULLIF(SUM(order_status IN ('DELIVERED','RETURNED')), 0), 2) AS return_rate_pct
FROM v_order_summary GROUP BY source_system;

-- name: 32_city_summary
SELECT COALESCE(city, 'Unknown') AS city, COUNT(DISTINCT customer_id) AS customers, COUNT(*) AS orders,
       SUM(order_amount) AS revenue
FROM v_order_summary WHERE is_revenue = 1 GROUP BY COALESCE(city, 'Unknown') ORDER BY revenue DESC;

-- name: 33_low_stock_high_sales
-- Low stock: 15 units or fewer. High sales: above the average units sold per product.
WITH sales AS (
    SELECT product_id, SUM(quantity) AS units FROM v_unified_orders
    WHERE is_revenue = 1 AND product_id <> 'UNKNOWN' GROUP BY product_id)
SELECT p.product_id, p.product_name, p.stock_quantity, s.units AS units_sold
FROM sales s JOIN Products p ON p.product_id = s.product_id
WHERE p.stock_quantity <= 15 AND s.units > (SELECT AVG(units) FROM sales)
ORDER BY s.units DESC;

-- name: 34_repeat_customers
SELECT customer_id, customer_name, COUNT(*) AS orders, COUNT(DISTINCT source_system) AS channels,
       SUM(order_amount) AS purchase_value
FROM v_order_summary WHERE is_revenue = 1 AND customer_id IS NOT NULL
GROUP BY customer_id, customer_name HAVING COUNT(*) > 1 ORDER BY orders DESC, purchase_value DESC;

-- name: 35_payment_amount_differs
SELECT order_id, order_amount, paid_amount, difference, detail
FROM v_reconciliation WHERE issue_type = 'AMOUNT_MISMATCH' ORDER BY order_id;
