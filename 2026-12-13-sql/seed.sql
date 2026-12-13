-- 2026-12-13 SQL 리뷰용 테스트 데이터 (PostgreSQL)
-- dbt 없이 돌려 보기 위해 상류 모델 두 개(stg_orders, order_items)를 일반 테이블로 만든다.
-- 값은 자유롭게 바꿔 가며 실험해도 된다.

drop table if exists order_items;
drop table if exists stg_orders;

create table stg_orders (
    order_id     text primary key,
    location_id  text,
    customer_id  text,
    subtotal     numeric(16, 2),
    tax_paid     numeric(16, 2),
    order_total  numeric(16, 2),
    ordered_at   timestamp
);

create table order_items (
    order_item_id text primary key,
    order_id      text,
    product_id    text,
    ordered_at    timestamp,
    product_name  text,
    product_price numeric(16, 2),
    is_food_item  boolean,
    is_drink_item boolean,
    supply_cost   numeric(16, 2)
);

insert into stg_orders values
('o1', 'L1', 'c1', 11.00, 0.66, 11.66, '2026-12-01'),
('o2', 'L1', 'c1',  4.00, 0.24,  4.24, '2026-12-03'),
('o3', 'L2', 'c1',  7.00, 0.42,  7.42, '2026-12-03'),
('o4', 'L1', 'c2',  0.00, 0.00,  0.00, '2026-12-02'),
('o5', 'L2', 'c2', 18.00, 1.08, 19.08, '2026-12-05'),
('o6', 'L1', 'c3',  5.00, 0.30,  5.30, '2026-12-04');

insert into order_items values
('i1', 'o1', 'JAF-1', '2026-12-01', 'nutella jaffle', 7.00, true,  false, 2.10),
('i2', 'o1', 'BEV-1', '2026-12-01', 'flat white',     4.00, false, true,  0.50),
('i3', 'o2', 'BEV-1', '2026-12-03', 'flat white',     4.00, false, true,  0.50),
('i4', 'o3', 'JAF-1', '2026-12-03', 'nutella jaffle', 7.00, true,  false, 2.10),
('i5', 'o5', 'JAF-2', '2026-12-05', 'ham jaffle',     9.00, true,  false, 3.00),
('i6', 'o5', 'JAF-2', '2026-12-05', 'ham jaffle',     9.00, true,  false, 3.00),
('i7', 'o6', 'BEV-2', '2026-12-04', 'iced tea',       5.00, false, true,  0.40);
