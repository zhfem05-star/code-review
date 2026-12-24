-- 12월 지역별 배송 SLA 리포트 (모범 수정본)
WITH latest_shipment AS (
    SELECT
        s.order_id,
        s.status,
        s.delivered_at,
        ROW_NUMBER() OVER (
            PARTITION BY s.order_id
            ORDER BY s.shipment_id DESC
        ) AS rn
    FROM shipments s
),
order_status AS (
    SELECT
        o.order_id,
        COALESCE(o.region, 'UNKNOWN') AS region,
        (ls.status = 'DELIVERED') AS is_delivered,
        (ls.status = 'DELIVERED'
         AND ls.delivered_at <= o.ordered_at + INTERVAL '48 hours') AS is_on_time
    FROM orders o
    LEFT JOIN latest_shipment ls
           ON ls.order_id = o.order_id
          AND ls.rn = 1
    WHERE o.ordered_at >= '2026-12-01'
      AND o.ordered_at <  '2027-01-01'
)
SELECT
    region,
    COUNT(*)                               AS total_orders,
    COUNT(*) FILTER (WHERE is_delivered)   AS delivered_orders,
    COUNT(*) FILTER (WHERE is_on_time)     AS on_time_orders,
    ROUND(100.0 * COUNT(*) FILTER (WHERE is_on_time)
          / NULLIF(COUNT(*) FILTER (WHERE is_delivered), 0), 1) AS sla_rate
FROM order_status
GROUP BY region
ORDER BY total_orders DESC, region;
