"""클릭스트림 세션화 리포트 (모범 구현).

사용법: python 모범구현.py <events.jsonl>
"""
import json
import sys
from datetime import datetime, timezone

SESSION_GAP_SEC = 1800
TS_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def parse_event(line):
    try:
        data = json.loads(line)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    user_id = data.get("user_id")
    ts_raw = data.get("ts")
    event = data.get("event")
    if not isinstance(user_id, str) or user_id == "":
        return None
    if not isinstance(event, str) or event == "":
        return None
    if not isinstance(ts_raw, str):
        return None
    try:
        ts = datetime.strptime(ts_raw, TS_FORMAT).replace(tzinfo=timezone.utc)
    except ValueError:
        return None
    return (user_id, ts, event)


def split_sessions(timestamps):
    ordered = sorted(timestamps)
    sessions = []
    for ts in ordered:
        if sessions and (ts - sessions[-1][-1]).total_seconds() < SESSION_GAP_SEC:
            sessions[-1].append(ts)
        else:
            sessions.append([ts])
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


if __name__ == "__main__":
    main()
