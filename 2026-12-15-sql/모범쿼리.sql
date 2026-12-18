-- 2026-12-15 모범 쿼리 (구현형 F 최소 수정판) — 공개 예시 + 숨은 테스트 6개 모두 통과
-- 실행: psql -d <DB> -f seed.sql 후 psql -d <DB> -f 모범쿼리.sql
WITH nov_orders AS (
    SELECT order_id
    FROM orders
    WHERE ordered_at >= '2026-11-01' AND ordered_at < '2026-12-01'
      AND status IS DISTINCT FROM 'cancelled'
),
item_sales AS (
    SELECT oi.product_id,
           oi.order_id,
           oi.quantity * oi.unit_price AS line_amount,
           r.refund_amount
    FROM order_items oi
    JOIN nov_orders o ON o.order_id = oi.order_id
    LEFT JOIN (SELECT order_item_id, SUM(refund_amount) AS refund_amount
               FROM refunds GROUP BY order_item_id) r ON r.order_item_id = oi.order_item_id
)
SELECT p.product_id,
       p.product_name,
       COUNT(DISTINCT s.order_id)                            AS order_count,
       COALESCE(SUM(s.line_amount), 0)                       AS gross_amount,
       COALESCE(SUM(s.refund_amount), 0)                     AS refund_amount,
       COALESCE(SUM(s.line_amount), 0) - COALESCE(SUM(s.refund_amount), 0) AS net_amount
FROM products p
LEFT JOIN item_sales s ON s.product_id = p.product_id
GROUP BY p.product_id, p.product_name
ORDER BY net_amount DESC, p.product_id;
