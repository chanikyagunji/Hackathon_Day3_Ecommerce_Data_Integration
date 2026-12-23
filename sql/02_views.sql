-- Business rules live here so SQL reports, Python and the dashboard agree.
-- Revenue = value of orders that are not CANCELLED or RETURNED.
CREATE OR REPLACE VIEW v_order_summary AS
SELECT o.order_id, o.source_system, o.source_order_id, o.customer_id, c.customer_name, c.city,
       o.order_date, o.order_status,
       -- NULL when any line has an unusable price or quantity: the total is unknown, not smaller.
       CASE WHEN COUNT(i.line_amount) = COUNT(*) THEN SUM(i.line_amount) END AS order_amount,
       CASE WHEN o.order_status IN ('CANCELLED','RETURNED') OR COUNT(i.line_amount) < COUNT(*)
            THEN 0 ELSE 1 END AS is_revenue
FROM Orders o
JOIN Order_Items i ON i.order_id = o.order_id
LEFT JOIN Customers c ON c.customer_id = o.customer_id
GROUP BY o.order_id, o.source_system, o.source_order_id, o.customer_id, c.customer_name, c.city,
         o.order_date, o.order_status;

CREATE OR REPLACE VIEW v_payment_summary AS
SELECT order_id,
       COUNT(*) AS attempts,
       COALESCE(SUM(CASE WHEN payment_status = 'SUCCESS' THEN payment_amount END), 0) AS paid_amount,
       SUM(payment_status = 'SUCCESS') AS success_count,
       CASE WHEN SUM(payment_status = 'SUCCESS') > 0 THEN 'SUCCESS'
            WHEN SUM(payment_status = 'REFUNDED') > 0 THEN 'REFUNDED'
            WHEN SUM(payment_status = 'PENDING') > 0 THEN 'PENDING'
            ELSE 'FAILED' END AS payment_state
FROM Payments WHERE order_id IS NOT NULL GROUP BY order_id;

CREATE OR REPLACE VIEW v_delivery_summary AS
SELECT order_id,
       CASE WHEN SUM(delivery_status = 'RETURNED') > 0 THEN 'RETURNED'
            WHEN SUM(delivery_status = 'DELIVERED') > 0 THEN 'DELIVERED'
            WHEN SUM(delivery_status = 'IN_TRANSIT') > 0 THEN 'IN_TRANSIT'
            ELSE 'PENDING' END AS delivery_state
FROM Deliveries WHERE order_id IS NOT NULL GROUP BY order_id;

CREATE OR REPLACE VIEW v_unified_orders AS
SELECT s.order_id, s.source_system, s.source_order_id, s.customer_id, s.customer_name, s.city,
       i.product_id, i.source_code, p.product_name, p.category, p.brand,
       s.order_date, i.quantity, i.unit_price, i.line_amount, s.order_status,
       COALESCE(pm.payment_state, 'NO_RECORD') AS payment_state,
       COALESCE(d.delivery_state, 'NO_RECORD') AS delivery_state,
       s.is_revenue
FROM v_order_summary s
JOIN Order_Items i ON i.order_id = s.order_id
JOIN Products p ON p.product_id = i.product_id
LEFT JOIN v_payment_summary pm ON pm.order_id = s.order_id
LEFT JOIN v_delivery_summary d ON d.order_id = s.order_id;

-- Stage 06: one row per issue found.
CREATE OR REPLACE VIEW v_reconciliation AS
SELECT 'ORDER_WITHOUT_PAYMENT' AS issue_type, 'HIGH' AS severity, s.order_id, s.source_order_id AS reference,
       s.order_amount, CAST(NULL AS DECIMAL(14,2)) AS paid_amount, CAST(NULL AS DECIMAL(14,2)) AS difference,
       CONCAT('Order status ', s.order_status) AS detail
FROM v_order_summary s LEFT JOIN v_payment_summary p ON p.order_id = s.order_id
WHERE p.order_id IS NULL AND s.order_status <> 'CANCELLED'
UNION ALL
SELECT 'PAYMENT_WITHOUT_ORDER', 'HIGH', NULL, order_reference, NULL, payment_amount, NULL,
       CONCAT(payment_id, ' ', payment_status)
FROM Payments WHERE order_id IS NULL
UNION ALL
SELECT 'AMOUNT_MISMATCH', 'HIGH', s.order_id, s.source_order_id, s.order_amount, p.paid_amount,
       p.paid_amount - s.order_amount,
       CASE WHEN p.paid_amount < s.order_amount THEN 'Underpaid' ELSE 'Overpaid' END
FROM v_order_summary s JOIN v_payment_summary p ON p.order_id = s.order_id
WHERE p.success_count > 0 AND ABS(p.paid_amount - s.order_amount) > 0.01
UNION ALL
SELECT 'CANCELLED_BUT_PAID', 'CRITICAL', s.order_id, s.source_order_id, s.order_amount, p.paid_amount, NULL,
       'Refund to be verified'
FROM v_order_summary s JOIN v_payment_summary p ON p.order_id = s.order_id
WHERE s.order_status = 'CANCELLED' AND p.success_count > 0
UNION ALL
SELECT 'PAID_WITHOUT_DELIVERY',
       CASE WHEN s.order_status = 'PENDING' THEN 'LOW' ELSE 'HIGH' END,
       s.order_id, s.source_order_id, s.order_amount, p.paid_amount, NULL,
       CASE WHEN s.order_status = 'PENDING' THEN 'Awaiting dispatch'
            ELSE CONCAT('Order is ', s.order_status, ' but has no delivery record') END
FROM v_order_summary s
JOIN v_payment_summary p ON p.order_id = s.order_id
LEFT JOIN v_delivery_summary d ON d.order_id = s.order_id
WHERE p.success_count > 0 AND d.order_id IS NULL AND s.order_status <> 'CANCELLED'
UNION ALL
SELECT 'DELIVERED_BUT_CANCELLED', 'CRITICAL', s.order_id, s.source_order_id, s.order_amount, NULL, NULL,
       'Courier reports delivered for a cancelled order'
FROM v_order_summary s JOIN v_delivery_summary d ON d.order_id = s.order_id
WHERE s.order_status = 'CANCELLED' AND d.delivery_state = 'DELIVERED'
UNION ALL
SELECT 'DELIVERY_WITHOUT_ORDER', 'MEDIUM', NULL, order_reference, NULL, NULL, NULL,
       CONCAT(delivery_id, ' ', delivery_status)
FROM Deliveries WHERE order_id IS NULL;
