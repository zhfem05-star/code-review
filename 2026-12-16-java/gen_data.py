"""대용량 테스트 로그 생성기.
사용법: python gen_data.py <출력폴더> <파일 수> <파일당 줄 수> [seed]
예: python gen_data.py big 16 200000
"""
import os
import random
import sys

out, nfiles, nlines = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
random.seed(int(sys.argv[4]) if len(sys.argv) > 4 else 42)
os.makedirs(out, exist_ok=True)

codes = [200] * 80 + [201] * 5 + [404] * 8 + [500] * 5 + [503] * 2
methods = ["GET"] * 4 + ["POST"]
paths = ["/api/orders", "/api/users", "/api/items", "/health"]

for i in range(nfiles):
    with open(os.path.join(out, f"app-{i:02d}.log"), "w", encoding="utf-8") as f:
        f.write(f"# app-{i:02d}\n")
        for j in range(nlines):
            ts = f"2026-12-16T{j // 3600 % 24:02d}:{j // 60 % 60:02d}:{j % 60:02d}"
            f.write(f"{ts} {random.choice(methods)} {random.choice(paths)} "
                    f"{random.choice(codes)} {random.randint(1, 900)}ms\n")

print(f"{nfiles} files x {nlines} lines -> {out} (total {nfiles * nlines} requests)")
