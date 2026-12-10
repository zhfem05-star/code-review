import random
import sys

# 사용법: python gen_data.py [주문 수] [고객 수] [출력 파일]
n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
customers = int(sys.argv[2]) if len(sys.argv) > 2 else 50
out = sys.argv[3] if len(sys.argv) > 3 else "orders_gen.csv"

statuses = ["PAID"] * 80 + ["PENDING"] * 12 + ["REFUNDED"] * 8
rows = []
for i in range(n):
    oid = f"O-{100000 + i}"
    cid = f"C-{random.randint(1, customers):03d}"
    amount = random.randint(1, 300) * 100
    rows.append([oid, cid, amount, random.choice(statuses)])
    # 업스트림 재전송: 일부 주문은 나중에 상태가 바뀌어 다시 들어온다
    if random.random() < 0.1:
        rows.append([oid, cid, amount, "PAID"])

with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write("order_id,customer_id,amount,status\n")
    for r in rows:
        f.write(",".join(map(str, r)) + "\n")
print(f"{out}: {len(rows)} lines")
