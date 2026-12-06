-- seed.sql : jaffle_shop 원본 테이블 + 테스트 데이터 (PostgreSQL 16)
-- 실행: psql -U postgres -d jaffle -f seed.sql   (다시 실행하면 전부 초기화됨)

DROP SCHEMA IF EXISTS jaffle_shop CASCADE;
CREATE SCHEMA jaffle_shop;

CREATE TABLE jaffle_shop.customers (
    id          integer PRIMARY KEY,
    first_name  varchar(50),
    last_name   varchar(50)
);

CREATE TABLE jaffle_shop.orders (
    id          integer PRIMARY KEY,
    user_id     integer,
    order_date  date,
    status      varchar(20)
);

INSERT INTO jaffle_shop.customers (id, first_name, last_name) VALUES
    (1, 'Michael', 'P.'),
    (2, 'Shawn',   'M.'),
    (3, 'Kathleen','P.'),
    (4, 'Jimmy',   'C.'),
    (5, 'Katherine','R.'),
    (6, 'Sarah',   'R.'),
    (7, 'Martin',  'M.'),
    (8, 'Frank',   'R.');

INSERT INTO jaffle_shop.orders (id, user_id, order_date, status) VALUES
    (1,  1, '2018-01-01', 'returned'),
    (2,  3, '2018-01-02', 'completed'),
    (3,  1, '2018-01-04', 'completed'),
    (4,  6, '2018-01-05', 'completed'),
    (5,  6, '2018-01-05', 'completed'),
    (6,  2, '2018-01-07', 'completed'),
    (7,  1, '2018-01-09', 'completed'),
    (8,  3, '2018-01-11', 'return_pending'),
    (9,  7, '2018-01-12', 'completed'),
    (10, 1, '2018-01-14', 'placed'),
    (11, 6, '2018-01-15', 'shipped'),
    (12, 9, '2018-01-16', 'completed'),
    (13, 2, NULL,         'placed'),
    (14, 7, '2018-01-20', 'returned'),
    (15, 4, '2018-01-22', 'shipped');
