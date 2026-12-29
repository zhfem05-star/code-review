-- 2026-12-27 SQL 리뷰용 테스트 데이터 (PostgreSQL)
-- 스키마는 화면에 보여준 것과 같다. 기준일은 2026-12-26 이다.
-- 값은 자유롭게 바꿔 가며 실험해도 된다.

DROP TABLE IF EXISTS mart_daily_product_sales, refunds, order_items, orders, internal_users;

CREATE TABLE orders (
    order_id    bigint PRIMARY KEY,
    user_id     bigint,                -- 비회원 주문 가능
    status      text NOT NULL,         -- PAID / SHIPPED / DELIVERED / CANCELLED
    ordered_at  timestamptz NOT NULL
);
CREATE INDEX idx_orders_ordered_at ON orders (ordered_at);

CREATE TABLE order_items (
    order_item_id bigint PRIMARY KEY,
    order_id      bigint NOT NULL REFERENCES orders(order_id),
    product_id    bigint NOT NULL,
    qty           int NOT NULL,
    unit_price    numeric(12,2) NOT NULL
);
CREATE INDEX idx_order_items_order_id ON order_items (order_id);

CREATE TABLE refunds (
    refund_id     bigint PRIMARY KEY,
    order_item_id bigint NOT NULL REFERENCES order_items(order_item_id),
    amount        numeric(12,2) NOT NULL,
    refunded_at   timestamptz NOT NULL
);
CREATE INDEX idx_refunds_order_item_id ON refunds (order_item_id);

CREATE TABLE internal_users (
    user_id  bigint,
    email    text NOT NULL,
    note     text
);

CREATE TABLE mart_daily_product_sales (
    sales_date     date NOT NULL,
    product_id     bigint NOT NULL,
    order_cnt      int NOT NULL,
    gross_amount   numeric(14,2),
    refund_amount  numeric(14,2),
    net_amount     numeric(14,2),
    loaded_at      timestamptz NOT NULL
);
CREATE INDEX idx_mart_dps_date ON mart_daily_product_sales (sales_date);

INSERT INTO orders VALUES
 (1, 101,  'PAID',      '2026-12-26 10:00+09'),
 (2, 102,  'DELIVERED', '2026-12-26 15:00+09'),
 (3, NULL, 'PAID',      '2026-12-26 12:00+09'),
 (4, 900,  'PAID',      '2026-12-26 11:00+09'),
 (5, 103,  'PAID',      '2026-12-26 03:00+09'),
 (6, 104,  'PAID',      '2026-12-27 02:00+09'),
 (7, 105,  'CANCELLED', '2026-12-26 13:00+09');

INSERT INTO order_items VALUES
 (11, 1, 1000,  2,  5000),
 (12, 1, 2000,  1, 30000),
 (21, 2, 1000,  1,  5000),
 (31, 3, 2000,  1, 25000),
 (41, 4, 1000, 10,  5000),
 (51, 5, 3000,  1, 12000),
 (61, 6, 3000,  1,  9000),
 (71, 7, 1000,  1,  5000);

INSERT INTO refunds VALUES
 (1, 12, 10000, '2026-12-26 20:00+09'),
 (2, 12,  5000, '2026-12-26 21:00+09');

INSERT INTO internal_users VALUES
 (900, 'qa01@example.com', 'QA 계정');
