import os
import random
import sys

out_dir = sys.argv[1] if len(sys.argv) > 1 else "logs"
files = int(sys.argv[2]) if len(sys.argv) > 2 else 8
lines_per_file = int(sys.argv[3]) if len(sys.argv) > 3 else 200000

services = ["payment-api", "order-api", "user-api", "search-api"]
levels = ["INFO", "INFO", "WARN", "ERROR"]
messages = ["timeout", "db connection refused", "ok", "retry", "slow query"]

os.makedirs(out_dir, exist_ok=True)
random.seed(42)
expected = {}
for i in range(files):
    with open(os.path.join(out_dir, f"app-{i:02d}.log"), "w", encoding="utf-8") as f:
        for j in range(lines_per_file):
            svc = random.choice(services)
            lvl = random.choice(levels)
            f.write(f"2026-12-09T10:{(j // 60) % 60:02d}:{j % 60:02d} {svc} {lvl} {random.choice(messages)}\n")
            if lvl == "ERROR":
                expected[svc] = expected.get(svc, 0) + 1

print("expected ERROR counts:")
for svc, n in sorted(expected.items(), key=lambda x: -x[1]):
    print(f"{svc:<20} {n}")
print("TOTAL:", sum(expected.values()))
