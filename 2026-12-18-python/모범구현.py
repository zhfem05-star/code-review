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
    """JSON Lines 한 줄을 Event로 바꾼다. 요구사항의 유효 조건을 하나라도 어기면 None."""
    try:
        obj = json.loads(line)
    except json.JSONDecodeError:
        return None
    if not isinstance(obj, dict):
        return None
    user_id = obj.get("user_id")
    ts_raw = obj.get("ts")
    event = obj.get("event")
    if not isinstance(user_id, str) or user_id == "":
        return None
    if not isinstance(ts_raw, str):
        return None
    try:
        ts = datetime.strptime(ts_raw, TS_FORMAT)
    except ValueError:
        return None
    if not isinstance(event, str) or event not in ALLOWED_EVENTS:
        return None
    return Event(user_id, ts, event)


def split_sessions(events: list[Event]) -> list[list[Event]]:
    """한 사용자의 이벤트(순서 보장 없음)를 시간순 세션 목록으로 나눈다."""
    sessions: list[list[Event]] = []
    for ev in sorted(events, key=lambda e: e.ts):
        if sessions and ev.ts - sessions[-1][-1].ts <= SESSION_GAP:
            sessions[-1].append(ev)
        else:
            sessions.append([ev])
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
