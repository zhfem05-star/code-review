CREATE TABLE orders (
    order_id    bigint    PRIMARY KEY,
    ordered_at  timestamp NOT NULL,          -- 주문 시각 (KST, 타임존 없음)
    region      text                         -- 배송 지역. NULL 가능 (주소 정제 실패)
);
CREATE INDEX idx_orders_ordered_at ON orders (ordered_at);

CREATE TABLE shipments (
    shipment_id   bigint    PRIMARY KEY,     -- 재발송하면 더 큰 shipment_id로 새 행이 생긴다
    order_id      bigint    NOT NULL,
    status        text      NOT NULL CHECK (status IN ('IN_TRANSIT', 'DELIVERED', 'CANCELLED')),
    delivered_at  timestamp,                 -- status = 'DELIVERED'일 때만 값이 있다
    CHECK ((status = 'DELIVERED') = (delivered_at IS NOT NULL))
);
CREATE INDEX idx_shipments_order ON shipments (order_id, shipment_id);

INSERT INTO orders (order_id, ordered_at, region) VALUES
    (1,  '2026-12-01 09:00:00', 'SEOUL'),
    (2,  '2026-12-03 14:00:00', 'SEOUL'),
    (3,  '2026-12-10 20:00:00', 'SEOUL'),
    (4,  '2026-12-15 08:00:00', 'SEOUL'),
    (5,  '2026-12-02 11:00:00', 'BUSAN'),
    (6,  '2026-12-20 16:30:00', 'BUSAN'),
    (7,  '2026-12-28 10:00:00', 'BUSAN'),
    (8,  '2026-12-05 13:00:00', 'DAEGU'),
    (9,  '2026-11-30 23:30:00', 'DAEGU'),
    (10, '2027-01-02 09:00:00', 'DAEGU');

INSERT INTO shipments (shipment_id, order_id, status, delivered_at) VALUES
    (101, 1,  'DELIVERED',  '2026-12-02 10:00:00'),
    (102, 2,  'DELIVERED',  '2026-12-05 14:00:00'),
    (103, 3,  'CANCELLED',  NULL),
    (110, 3,  'DELIVERED',  '2026-12-14 09:00:00'),
    (104, 4,  'IN_TRANSIT', NULL),
    (105, 5,  'DELIVERED',  '2026-12-03 18:00:00'),
    (106, 6,  'DELIVERED',  '2026-12-23 09:00:00'),
    (107, 7,  'DELIVERED',  '2026-12-28 19:00:00'),
    (111, 7,  'IN_TRANSIT', NULL),
    (108, 8,  'DELIVERED',  '2026-12-06 09:00:00'),
    (109, 9,  'DELIVERED',  '2026-12-01 10:00:00'),
    (112, 10, 'IN_TRANSIT', NULL);
