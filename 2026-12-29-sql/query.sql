WITH dedup AS (
    -- 1) 비로그인 제외 + 같은 event_id 중복 제거 (완성)
    SELECT DISTINCT ON (event_id)
           event_id, user_id, event_ts, event_name
    FROM app_events
    WHERE user_id IS NOT NULL
    ORDER BY event_id
),
flagged AS (
    -- 2) TODO: 새 세션 시작 여부 표시
    --    출력 컬럼: event_id, user_id, event_ts, is_new_session (1 = 새 세션 시작, 0 = 이어짐)
    --    규칙: 요구사항 3, 4번
    -- 세션은 사용자별로 나눈다. 같은 사용자의 이벤트를 event_ts 순으로 봤을 때, 직전 이벤트와의 간격이 30분을 초과하면 새 세션이 시작된다. 정확히 30분이면 같은 세션이다. 사용자의 첫 이벤트는 항상 새 세션의 시작이다.
    -- 같은 사용자에게 event_ts가 같은 이벤트가 여러 개 있으면(간격 0) 같은 세션이다. 정렬 동률은 event_id 오름차순으로 깬다. event_id 크기는 시각 순서와 관계없다.
    SELECT
        event_id,
        user_id,
        event_ts,
        CASE
            WHEN event_ts - (LAG(event_ts) OVER(PARTITION BY user_id ORDER BY event_ts, event_id)) <= INTERVAL '30 minutes' THEN 0
            ELSE 1
        END AS is_new_session
    FROM dedup
),
sessionized AS (
    -- 3) TODO: 사용자별 세션 번호 부여
    --    출력 컬럼: event_id, user_id, event_ts, session_seq
    --    같은 세션의 이벤트는 같은 session_seq, 세션이 바뀌면 다른 session_seq
    SELECT
        event_id,
        user_id,
        event_ts,
        SUM(is_new_session) OVER(PARTITION BY USER_ID ORDER BY event_ts, event_id) AS session_seq
    FROM flagged
),
session_summary AS (
    -- 4) 세션 단위로 요약 (완성)
    SELECT user_id,
           session_seq,
           MIN(event_ts) AS started_at,
           MAX(event_ts) AS ended_at,
           COUNT(*)      AS event_cnt
    FROM sessionized
    GROUP BY user_id, session_seq
)
-- 5) 세션 시작일 기준 일별 리포트 (완성)
SELECT started_at::date                                   AS session_date,
       COUNT(DISTINCT user_id)                            AS users,
       COUNT(*)                                           AS sessions,
       ROUND(AVG(event_cnt), 2)                           AS avg_events_per_session,
       ROUND(AVG(EXTRACT(EPOCH FROM ended_at - started_at) / 60), 1) AS avg_duration_min
FROM session_summary
GROUP BY started_at::date
ORDER BY session_date;
