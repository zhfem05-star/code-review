WITH dedup AS (
    -- 1) 비로그인 제외 + 같은 event_id 중복 제거
    SELECT DISTINCT ON (event_id)
           event_id, user_id, event_ts, event_name
    FROM app_events
    WHERE user_id IS NOT NULL
    ORDER BY event_id
),
flagged AS (
    -- 2) 새 세션 시작 여부 표시 (1 = 새 세션 시작, 0 = 이어짐)
    SELECT event_id, user_id, event_ts,
           CASE
               WHEN LAG(event_ts) OVER w IS NULL THEN 1
               WHEN event_ts - LAG(event_ts) OVER w > interval '30 minutes' THEN 1
               ELSE 0
           END AS is_new_session
    FROM dedup
    WINDOW w AS (PARTITION BY user_id ORDER BY event_ts, event_id)
),
sessionized AS (
    -- 3) 사용자별 세션 번호 부여 (1, 2, 3, ...)
    SELECT event_id, user_id, event_ts,
           SUM(is_new_session) OVER (
               PARTITION BY user_id ORDER BY event_ts, event_id
               ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
           ) AS session_seq
    FROM flagged
),
session_summary AS (
    -- 4) 세션 단위로 요약
    SELECT user_id,
           session_seq,
           MIN(event_ts) AS started_at,
           MAX(event_ts) AS ended_at,
           COUNT(*)      AS event_cnt
    FROM sessionized
    GROUP BY user_id, session_seq
)
-- 5) 세션 시작일 기준 일별 리포트
SELECT started_at::date                                   AS session_date,
       COUNT(DISTINCT user_id)                            AS users,
       COUNT(*)                                           AS sessions,
       ROUND(AVG(event_cnt), 2)                           AS avg_events_per_session,
       ROUND(AVG(EXTRACT(EPOCH FROM ended_at - started_at) / 60), 1) AS avg_duration_min
FROM session_summary
GROUP BY started_at::date
ORDER BY session_date;
