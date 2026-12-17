-- 2026-12-15 SQL 구현 연습 (구현형 F) — 스키마 + 공개 시드 데이터
-- 실행: psql -d <DB> -f seed.sql  (테이블이 이미 있으면 아래 DROP이 먼저 지웁니다)
DROP TABLE IF EXISTS refunds, order_items, orders, products;

CREATE TABLE products (
    product_id   integer PRIMARY KEY,
    product_name text    NOT NULL
);

CREATE TABLE orders (
    order_id    bigint    PRIMARY KEY,
    customer_id bigint    NOT NULL,
    ordered_at  timestamp NOT NULL,
    status      text
);
CREATE INDEX idx_orders_ordered_at ON orders (ordered_at);

CREATE TABLE order_items (
    order_item_id bigint  PRIMARY KEY,
    order_id      bigint  NOT NULL REFERENCES orders (order_id),
    product_id    integer NOT NULL REFERENCES products (product_id),
    quantity      integer NOT NULL,
    unit_price    integer NOT NULL
);
CREATE INDEX idx_order_items_order_id ON order_items (order_id);

CREATE TABLE refunds (
    refund_id     bigint    PRIMARY KEY,
    order_item_id bigint    NOT NULL REFERENCES order_items (order_item_id),
    refund_amount integer   NOT NULL,
    refunded_at   timestamp NOT NULL
);
CREATE INDEX idx_refunds_order_item_id ON refunds (order_item_id);

INSERT INTO products VALUES
    (1, '무선 키보드'),
    (2, '기계식 마우스'),
    (3, 'USB-C 허브');

INSERT INTO orders VALUES
    (101, 9001, '2026-10-31 23:10:00', 'delivered'),
    (102, 9002, '2026-11-02 10:00:00', 'delivered'),
    (103, 9003, '2026-11-05 14:30:00', 'shipped'),
    (104, 9001, '2026-11-11 09:00:00', 'cancelled'),
    (105, 9004, '2026-11-20 20:45:00', 'paid'),
    (106, 9002, '2026-12-02 08:00:00', 'paid');

INSERT INTO order_items VALUES
    (1001, 101, 1, 1, 50000),
    (1002, 102, 1, 2, 50000),
    (1003, 102, 2, 1, 30000),
    (1004, 103, 3, 3, 20000),
    (1005, 104, 2, 5, 30000),
    (1006, 105, 1, 1, 50000),
    (1007, 105, 3, 1, 20000),
    (1008, 106, 2, 2, 30000);

INSERT INTO refunds VALUES
    (1, 1002, 50000, '2026-11-10 12:00:00'),
    (2, 1004, 20000, '2026-12-01 09:00:00');
