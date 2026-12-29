import json
import sys
from datetime import datetime, timedelta, timezone

SESSION_GAP_SEC = 1800
TS_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def parse_event(line):
    """JSON Lines 한 줄을 검증해 (user_id, ts, event) 튜플로 바꾼다.

    - line: 파일에서 읽은 한 줄(끝의 개행 포함 가능). 공백만 있는 줄은 main에서 미리 걸러진다.
    - 반환: 요구사항의 '유효한 이벤트' 규칙을 모두 만족하면
            (user_id: str, ts: datetime(UTC, tz-aware), event: str)
            하나라도 어기면 None. 어떤 입력에서도 예외를 밖으로 던지지 않는다.
    - ts는 TS_FORMAT 형식만 허용한다. 파싱한 datetime에는 timezone.utc를 붙인다.
    """
    try:
        data = json.loads(line)
        if not isinstance(data, dict):
            return None

        user_id = data.get("user_id")
        ts_str = data.get("ts")
        event = data.get("event")

        if not isinstance(user_id, str) or not user_id:
            return None
        if not isinstance(ts_str, str):
            return None
        if not isinstance(event, str) or not event:
            return None

        ts = datetime.strptime(ts_str, TS_FORMAT).replace(tzinfo=timezone.utc)

        return (user_id, ts, event)

    except ValueError:  # json.JSONDecodeError도 ValueError의 하위 클래스
        return None


def split_sessions(timestamps: list) -> list:
    """한 사용자의 이벤트 시각 목록을 세션 목록으로 나눈다.

    - timestamps: datetime 리스트. 입력 파일 순서 그대로라 시간순이 아닐 수 있고,
                  같은 시각이 여러 번 들어 있을 수 있다(이벤트 종류가 다른 경우).
    - 반환: 세션 리스트. 각 세션은 시간순으로 정렬된 datetime 리스트이고,
            세션들도 시작 시각 순서로 놓인다.
    - 세션 규칙은 요구사항 '세션 분할' 문단을 따른다(SESSION_GAP_SEC 사용).
    """
    # TODO
    if not timestamps:
        return []
    
    ordered = sorted(timestamps)
    sessions: list[list] = []
    current: list = [ordered[0]] # type: ignore

    for ev in ordered[1:]:
        if (ev - current[-1]).total_seconds() >= SESSION_GAP_SEC:
            sessions.append(current)
            current = [ev]
        else:
            current.append(ev)

    sessions.append(current)
    return sessions


def fmt(ts):
    return ts.strftime(TS_FORMAT)


def main():
    if len(sys.argv) != 2:
        print("usage: python main.py <events.jsonl>", file=sys.stderr)
        sys.exit(2)

    lines = valid = invalid = duplicates = 0
    seen = set()
    by_user = {}

    with open(sys.argv[1], encoding="utf-8") as f:
        for raw in f:
            if not raw.strip():
                continue
            lines += 1
            parsed = parse_event(raw)
            if parsed is None:
                invalid += 1
                continue
            valid += 1
            if parsed in seen:
                duplicates += 1
                continue
            seen.add(parsed)
            user_id, ts, _ = parsed
            by_user.setdefault(user_id, []).append(ts)

    print("user_id,session_no,start,end,duration_sec,event_count")
    total_sessions = 0
    for user_id in sorted(by_user):
        for no, session in enumerate(split_sessions(by_user[user_id]), start=1):
            start, end = session[0], session[-1]
            duration = int((end - start).total_seconds())
            print(f"{user_id},{no},{fmt(start)},{fmt(end)},{duration},{len(session)}")
            total_sessions += 1

    print(f"# lines={lines} valid={valid} invalid={invalid} "
          f"duplicates={duplicates} sessions={total_sessions}")


def check_session_boundary():
    """SESSION_GAP_SEC 경계 바로 아래, 위 값으로 split_sessions를 확인"""
    t0 = datetime(2026, 12, 24, 9, 0, 0, tzinfo=timezone.utc)
    assert len(split_sessions([t0, t0 + timedelta(seconds=SESSION_GAP_SEC - 1)])) == 1
    assert len(split_sessions([t0, t0 + timedelta(seconds=SESSION_GAP_SEC)])) == 2


if __name__ == "__main__":
    main()
