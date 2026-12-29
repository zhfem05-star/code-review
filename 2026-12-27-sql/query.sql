-- 일별 상품 매출 마트 적재 (매일 01:00 KST 배치, 전날 하루치)
-- 실행: psql -v target_date=2026-12-26 -f load_daily_product_sales.sql
BEGIN;

INSERT INTO mart_daily_product_sales
    (sales_date, product_id, order_cnt, gross_amount, refund_amount, net_amount, loaded_at)
WITH target_orders AS (
    SELECT o.order_id
    FROM orders o
    WHERE DATE(o.ordered_at) = :'target_date'
      AND o.status IN ('PAID', 'SHIPPED', 'DELIVERED')
      AND o.user_id NOT IN (SELECT user_id FROM internal_users)
),
item_sales AS (
    SELECT
        oi.product_id,
        oi.order_id,
        oi.qty * oi.unit_price AS line_amount,
        r.amount               AS refund_amount
    FROM target_orders t
    JOIN order_items oi ON oi.order_id = t.order_id
    LEFT JOIN refunds r ON r.order_item_id = oi.order_item_id
)
SELECT
    :'target_date'::date                  AS sales_date,
    product_id,
    COUNT(DISTINCT order_id)              AS order_cnt,
    SUM(line_amount)                      AS gross_amount,
    SUM(refund_amount)                    AS refund_amount,
    SUM(line_amount) - SUM(refund_amount) AS net_amount,
    now()                                 AS loaded_at
FROM item_sales
GROUP BY product_id;

COMMIT;
