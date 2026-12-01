WITH target_orders AS (
    SELECT order_id, customer_id
    FROM orders
    WHERE DATE(created_at) = :'target_date'
      AND status <> 'cancelled'
),
order_lines AS (
    SELECT t.order_id,
           t.customer_id,
           oi.quantity * oi.unit_price AS line_amount,
           p.amount                    AS paid_amount
    FROM target_orders t
    JOIN order_items oi ON oi.order_id = t.order_id
    LEFT JOIN payments p ON p.order_id = t.order_id
)
INSERT INTO daily_sales_summary
    (sales_date, order_count, customer_count, gross_item_amount, paid_amount, loaded_at)
SELECT :'target_date'::date,
       COUNT(DISTINCT order_id),
       COUNT(DISTINCT customer_id),
       SUM(line_amount),
       SUM(paid_amount),
       now()
FROM order_lines
ON CONFLICT (sales_date) DO NOTHING;
