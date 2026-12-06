import random
import sys
from datetime import datetime, timedelta

# 사용법: python gen_data.py [줄 수] [출력 파일]
n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
out = sys.argv[2] if len(sys.argv) > 2 else "input.txt"

paths = ["/api/users", "/api/orders", "/api/products", "/api/cart",
         "/api/login", "/api/search", "/health"]
weights = [30, 20, 18, 12, 8, 10, 2]
methods = {"/api/orders": ["GET", "POST"], "/api/cart": ["GET", "POST", "DELETE"],
           "/api/login": ["POST"]}
statuses = [200] * 85 + [201] * 4 + [304] * 3 + [404] * 3 + [500, 502, 503, 504, 500]

random.seed(42)
start = datetime(2026, 12, 3, 0, 0, 0)
with open(out, "w", encoding="utf-8", newline="\n") as f:
    for i in range(n):
        ts = (start + timedelta(milliseconds=i * 37)).strftime("%Y-%m-%dT%H:%M:%S")
        p = random.choices(paths, weights)[0]
        m = random.choice(methods.get(p, ["GET"]))
        st = random.choice(statuses)
        lat = max(1, int(random.gauss(60, 25)) + (300 if st >= 500 else 0))
        f.write(f"{ts} {m} {p} {st} {lat}\n")
print(f"{n}줄 생성: {out}")
