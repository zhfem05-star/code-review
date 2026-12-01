-- seed.sql : 주문·주문상품·결제·일별요약 테이블 + 테스트 데이터 (PostgreSQL 16)
-- 실행: psql -U postgres -d sales -f seed.sql   (다시 실행하면 전부 초기화됨)

DROP TABLE IF EXISTS daily_sales_summary, payments, order_items, orders;

CREATE TABLE orders (
    order_id    bigint PRIMARY KEY,
    customer_id bigint NOT NULL,
    status      varchar(20),
    created_at  timestamptz NOT NULL
);
CREATE INDEX idx_orders_created_at ON orders (created_at);

CREATE TABLE order_items (
    order_item_id bigint PRIMARY KEY,
    order_id      bigint NOT NULL REFERENCES orders,
    product_id    bigint NOT NULL,
    quantity      int NOT NULL,
    unit_price    numeric(12,2) NOT NULL
);
CREATE INDEX idx_order_items_order_id ON order_items (order_id);

CREATE TABLE payments (
    payment_id bigint PRIMARY KEY,
    order_id   bigint NOT NULL REFERENCES orders,
    amount     numeric(12,2) NOT NULL,
    method     varchar(20) NOT NULL,
    paid_at    timestamptz NOT NULL
);
CREATE INDEX idx_payments_order_id ON payments (order_id);

CREATE TABLE daily_sales_summary (
    sales_date        date PRIMARY KEY,
    order_count       int NOT NULL,
    customer_count    int NOT NULL,
    gross_item_amount numeric(14,2),
    paid_amount       numeric(14,2),
    loaded_at         timestamptz NOT NULL
);

INSERT INTO orders VALUES
    (101, 1, 'paid',      '2026-11-29 23:40:00+09'),
    (102, 1, 'paid',      '2026-11-30 00:10:00+09'),
    (103, 2, 'shipped',   '2026-11-30 08:30:00+09'),
    (104, 3, NULL,        '2026-11-30 12:05:00+09'),
    (105, 4, 'cancelled', '2026-11-30 13:20:00+09'),
    (106, 2, 'paid',      '2026-11-30 19:45:00+09'),
    (107, 5, 'paid',      '2026-11-30 23:55:00+09'),
    (108, 6, 'paid',      '2026-12-01 00:20:00+09');

INSERT INTO order_items VALUES
    (1001, 101, 501, 1, 12000.00),
    (1002, 102, 502, 2,  8000.00),
    (1003, 103, 501, 1, 12000.00),
    (1004, 103, 503, 3,  2500.00),
    (1005, 104, 504, 1, 30000.00),
    (1006, 105, 502, 1,  8000.00),
    (1007, 106, 505, 2,  4500.00),
    (1008, 106, 506, 1, 21000.00),
    (1009, 107, 501, 1, 12000.00),
    (1010, 108, 503, 4,  2500.00);

INSERT INTO payments VALUES
    (9001, 101, 12000.00, 'card',  '2026-11-29 23:41:00+09'),
    (9002, 102, 16000.00, 'card',  '2026-11-30 00:11:00+09'),
    (9003, 103, 15000.00, 'card',  '2026-11-30 08:31:00+09'),
    (9004, 103,  4500.00, 'point', '2026-11-30 08:31:00+09'),
    (9005, 104, 30000.00, 'card',  '2026-11-30 12:06:00+09'),
    (9006, 105,  8000.00, 'card',  '2026-11-30 13:21:00+09'),
    (9007, 106, 25000.00, 'card',  '2026-11-30 19:46:00+09'),
    (9008, 106,  5000.00, 'point', '2026-11-30 19:46:00+09'),
    (9009, 107, 12000.00, 'card',  '2026-11-30 23:56:00+09'),
    (9010, 108, 10000.00, 'card',  '2026-12-01 00:21:00+09');
