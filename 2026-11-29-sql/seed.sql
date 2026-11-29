-- seed.sql : jaffle_shop 스테이징 모델을 흉내 낸 테이블 + 테스트 데이터 (PostgreSQL 15)
-- 실행: psql -U postgres -d jaffle -f seed.sql   (다시 실행하면 전부 초기화됨)
-- 원본 jaffle_shop의 stg_* 모델은 raw_* seed를 이름만 바꾼 view다. 여기서는 바로 테이블로 만든다.

DROP SCHEMA IF EXISTS analytics CASCADE;
CREATE SCHEMA analytics;
SET search_path TO analytics;

CREATE TABLE stg_customers (
    customer_id  integer,
    first_name   text,
    last_name    text
);

CREATE TABLE stg_orders (
    order_id     integer,
    customer_id  integer,
    order_date   date,
    status       text
);

CREATE TABLE stg_payments (
    payment_id      integer,
    order_id        integer,
    payment_method  text,
    amount          numeric   -- 달러 단위 (원천은 센트, 스테이징에서 /100)
);

INSERT INTO stg_customers VALUES
 (1, 'Michael', 'P.'),
 (2, 'Shawn',   'M.'),
 (3, 'Kathleen','P.'),
 (4, 'Jimmy',   'C.'),
 (5, 'Katherine','R.'),
 (6, 'Sarah',   'R.'),
 (7, 'Martin',  'M.'),
 (8, 'Frank',   'R.');

INSERT INTO stg_orders VALUES
 (101, 1, '2018-01-01', 'returned'),
 (102, 3, '2018-01-02', 'completed'),
 (103, 1, '2018-01-04', 'completed'),
 (104, 2, '2018-01-05', 'completed'),
 (105, 3, '2018-01-07', 'completed'),
 (106, 3, '2018-01-09', 'completed'),
 (107, 4, '2018-01-11', 'shipped'),
 (108, 6, '2018-01-12', 'placed'),
 (109, 6, '2018-01-14', 'completed'),
 (110, 7, '2018-01-15', 'return_pending'),
 (111, 2, '2018-01-20', 'placed');

INSERT INTO stg_payments VALUES
 (1001, 101, 'credit_card',   10.00),
 (1002, 102, 'credit_card',   20.00),
 (1003, 103, 'coupon',         1.00),
 (1004, 103, 'credit_card',   24.00),
 (1005, 104, 'coupon',        25.00),
 (1006, 105, 'gift_card',     17.00),
 (1007, 106, 'credit_card',    6.00),
 (1008, 107, 'bank_transfer', 23.00),
 (1009, 107, 'coupon',         2.00),
 (1010, 109, 'credit_card',   14.00),
 (1011, 110, 'bank_transfer', 12.00),
 (1012, 112, 'credit_card',   30.00),
 (1013, 106, 'gift_card',      0.00);
