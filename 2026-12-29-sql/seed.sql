CREATE TABLE app_events (
    event_id   bigint      NOT NULL,   -- 적재 재시도로 같은 event_id가 두 번 들어올 수 있음(내용 동일)
    user_id    bigint,                 -- NULL = 비로그인 이벤트
    event_ts   timestamp   NOT NULL,   -- KST 기준 시각
    event_name text        NOT NULL
);
CREATE INDEX idx_app_events_user_ts ON app_events (user_id, event_ts);

INSERT INTO app_events (event_id, user_id, event_ts, event_name) VALUES
(1, 101, '2026-12-27 09:00:00', 'app_open'),
(2, 101, '2026-12-27 09:10:00', 'view_item'),
(3, 101, '2026-12-27 09:25:00', 'add_cart'),
(4, 101, '2026-12-27 10:30:00', 'app_open'),
(5, 102, '2026-12-27 09:05:00', 'app_open'),
(6, 102, '2026-12-27 09:20:00', 'view_item'),
(7, NULL, '2026-12-27 09:30:00', 'app_open'),
(8, 101, '2026-12-28 08:00:00', 'app_open'),
(8, 101, '2026-12-28 08:00:00', 'app_open'),
(9, 101, '2026-12-28 08:45:00', 'view_item'),
(10, 103, '2026-12-28 21:00:00', 'app_open'),
(11, 103, '2026-12-28 21:40:00', 'purchase');
