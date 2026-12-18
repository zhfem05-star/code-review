-- 2026년 11월 상품별 순매출 리포트 (AI 코딩 도우미 작성)
WITH nov_orders AS (
    SELECT order_id
    FROM orders
    WHERE ordered_at >= '2026-11-01' AND ordered_at < '2026-12-01'
      AND (status <> 'cancelled'
      OR status IS NULL)
),
item_sales AS (
    SELECT oi.product_id,
           oi.order_id,
           oi.quantity * oi.unit_price AS line_amount,
           r.refund_amount
    FROM order_items oi
    JOIN nov_orders o ON o.order_id = oi.order_id
    LEFT JOIN refunds r ON r.order_item_id = oi.order_item_id
)
SELECT p.product_id,
       p.product_name,
       COALESCE(COUNT(DISTINCT s.order_id), 0)                            AS order_count,
       COALESCE(SUM(s.line_amount), 0)                                 AS gross_amount,
       COALESCE(SUM(COALESCE(s.refund_amount, 0)), 0)                  AS refund_amount, -- 수정
       COALESCE(SUM(s.line_amount) - SUM(COALESCE(s.refund_amount, 0)), 0) AS net_amount
FROM products p
LEFT JOIN item_sales s ON s.product_id = p.product_id
GROUP BY p.product_id, p.product_name
ORDER BY net_amount DESC, p.product_id;
