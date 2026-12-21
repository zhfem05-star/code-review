"""클릭스트림 세션화 리포트.

사용법: python main.py <events.jsonl>
"""
import csv
import json
import sys
from datetime import datetime, timedelta
from typing import NamedTuple

TS_FORMAT = "%Y-%m-%dT%H:%M:%S"
ALLOWED_EVENTS = {"page_view", "add_to_cart", "purchase"}
SESSION_GAP = timedelta(minutes=30)


class Event(NamedTuple):
    user_id: str
    ts: datetime
    event: str


def parse_event(line: str) -> Event | None:
    """JSON Lines 한 줄(빈 줄이 아닌 줄)을 Event로 바꾼다.

    요구사항의 '유효한 줄' 조건을 모두 만족하면 Event(user_id, ts, event)를,
    하나라도 어기면 None을 돌려준다. ts는 datetime으로 바꿔서 넣는다.
    어떤 입력이 와도 예외를 밖으로 내보내지 않는다.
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
        if not isinstance(event, str) or event not in ALLOWED_EVENTS:
            return None

        ts = datetime.strptime(ts_str, TS_FORMAT)
        return Event(user_id, ts, event)
    except (json.JSONDecodeError, TypeError, ValueError, AttributeError):
        return None


def split_sessions(events: list[Event]) -> list[list[Event]]:
    """한 사용자의 이벤트 목록을 세션 목록으로 나눈다.

    - events: 같은 user_id의 Event들. 시간순으로 정렬돼 있다는 보장이 없다.
      (완전 중복은 main에서 이미 제거해 둔다.)
    - 반환: 세션들의 리스트. 세션은 시간순으로 놓인 Event 리스트이고,
      세션 목록도 시작 시각 순서다.
    - 세션 규칙은 요구사항 '세션 나누기' 문단을 따른다.

    - 사용자별로 이벤트를 시각 순으로 놓는다. 입력 파일의 줄 순서는 시각 순이라는 보장이 없다.
    바로 앞 이벤트와의 간격이 30분 이하면 같은 세션이고, 30분을 넘으면 새 세션이다. 정확히 30분이면 같은 세션이다.
    자정을 넘어가도 간격 규칙만 적용한다(날짜로 끊지 않는다).

    """
    # TODO: 구현
    if not events:
        return []

    ordered = sorted(events, key=lambda x: x.ts)
    sessions: list[list[Event]] = []
    current: list[Event] = [ordered[0]]

    for ev in ordered[1:]:
        if ev.ts - current[-1].ts > SESSION_GAP:
            sessions.append(current)
            current = [ev]
        else:
            current.append(ev)

    sessions.append(current)
    return sessions


def main() -> None:
    if len(sys.argv) != 2:
        print("usage: python main.py <events.jsonl>", file=sys.stderr)
        sys.exit(2)

    skipped = 0
    by_user: dict[str, set[Event]] = {}
    with open(sys.argv[1], encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            ev = parse_event(line)
            if ev is None:
                skipped += 1
                continue
            by_user.setdefault(ev.user_id, set()).add(ev)  # set으로 완전 중복 제거

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["user_id", "session_no", "start", "end",
                     "duration_sec", "events", "purchased"])
    for user_id in sorted(by_user):
        sessions = split_sessions(list(by_user[user_id]))
        for no, session in enumerate(sessions, start=1):
            start, end = session[0].ts, session[-1].ts
            writer.writerow([
                user_id,
                no,
                start.strftime(TS_FORMAT),
                end.strftime(TS_FORMAT),
                int((end - start).total_seconds()),
                len(session),
                1 if any(e.event == "purchase" for e in session) else 0,
            ])
    print(f"# skipped={skipped}")


if __name__ == "__main__":
    main()
