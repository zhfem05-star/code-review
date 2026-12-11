"""결제 대사(reconciliation) 리포트 — 모범 구현."""
import csv
import json
import sys
from collections import defaultdict

VALID_STATUSES = {"PAID", "CANCELLED"}
CATEGORY_ORDER = ["AMOUNT_MISMATCH", "MISSING_SETTLEMENT", "UNEXPECTED_SETTLEMENT"]


def parse_amount_text(text):
    text = text.strip()
    if not text.isdecimal():  # 빈 문자열, 음수, 콤마, 소수점 모두 거름
        return None
    return int(text)


def load_orders(path):
    """order_id -> (amount, status). 같은 order_id는 뒤의 행이 덮어쓴다."""
    orders = {}
    valid = invalid = 0
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header is None:
            return orders, 0, 0
        for row in reader:
            if not row or all(not c.strip() for c in row):
                continue
            if len(row) != 4:
                invalid += 1
                continue
            order_id, amount_text, status, _created_at = (c.strip() for c in row)
            amount = parse_amount_text(amount_text)
            if not order_id or amount is None or status not in VALID_STATUSES:
                invalid += 1
                continue
            orders[order_id] = (amount, status)
            valid += 1
    return orders, valid, invalid


def is_json_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def load_settlements(path):
    """order_id -> 정산 금액 합계."""
    settled = defaultdict(int)
    valid = invalid = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                invalid += 1
                continue
            if not isinstance(record, dict):
                invalid += 1
                continue
            order_id = record.get("order_id")
            amount = record.get("amount")
            if not isinstance(order_id, str) or not order_id.strip() \
                    or not is_json_int(amount) or amount < 0:
                invalid += 1
                continue
            settled[order_id.strip()] += amount
            valid += 1
    return dict(settled), valid, invalid


def classify(orders, settled):
    """(category, order_id, expected, settled) 목록과 카테고리별 건수."""
    counts = {"MATCHED": 0, **{c: 0 for c in CATEGORY_ORDER}}
    details = []
    for order_id in orders.keys() | settled.keys():
        amount, status = orders.get(order_id, (0, None))
        got = settled.get(order_id)
        if status == "PAID":
            expected = amount
            if got is None:
                cat = "MISSING_SETTLEMENT"
            elif got == amount:
                cat = "MATCHED"
            else:
                cat = "AMOUNT_MISMATCH"
        else:  # 주문 없음 또는 CANCELLED
            if got is None:
                continue
            expected = 0
            cat = "UNEXPECTED_SETTLEMENT"
        counts[cat] += 1
        if cat != "MATCHED":
            details.append((cat, order_id, expected, got or 0))
    details.sort(key=lambda d: (CATEGORY_ORDER.index(d[0]), d[1]))
    return counts, details


def main(argv):
    if len(argv) != 3:
        print("usage: python main.py <orders.csv> <settlements.jsonl>", file=sys.stderr)
        return 1
    try:
        orders, ov, oi = load_orders(argv[1])
        settled, sv, si = load_settlements(argv[2])
    except FileNotFoundError as e:
        print(f"error: file not found: {e.filename}", file=sys.stderr)
        return 1
    counts, details = classify(orders, settled)
    print("SUMMARY")
    print(f"orders_valid={ov} invalid_orders={oi} settlements_valid={sv} invalid_settlements={si}")
    print(" ".join(f"{k}={counts[k]}" for k in ["MATCHED", *CATEGORY_ORDER]))
    print("DETAILS")
    for cat, oid, exp, got in details:
        print(f"{cat},{oid},expected={exp},settled={got}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
