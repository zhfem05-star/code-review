"""대용량 접근 로그 생성기.

사용법: python gen_data.py <줄 수> <출력 파일> [seed]
예)     python gen_data.py 2000000 data/access_big.log

생성이 끝나면 엔드포인트별 정답 집계(요청 수, 5xx 수, 평균 지연)를 출력한다.
프로그램 출력과 비교해 보자.
"""
import random
import sys
from collections import defaultdict

ENDPOINTS = [("GET", "/api/orders"), ("POST", "/api/orders"), ("GET", "/api/users"),
             ("GET", "/api/products"), ("DELETE", "/api/sessions")]
STATUSES = [200] * 6 + [201, 204, 400, 404, 500, 502, 503]


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    n, out = int(sys.argv[1]), sys.argv[2]
    rng = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 42)
    stats = defaultdict(lambda: [0, 0, 0])  # requests, 5xx, latency sum
    skipped = 0
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        for i in range(n):
            ts = f"2026-12-23T{9 + i // 3_600_000 % 15:02d}:{i // 60_000 % 60:02d}:{i // 1000 % 60:02d}Z"
            method, path = rng.choice(ENDPOINTS)
            # 실제 로그처럼 프록시 타임아웃 줄이 아주 가끔 섞인다 (지연·상태 미기록)
            if rng.random() < 0.0005:
                f.write(f"{ts} {method} {path} - -\n")
                skipped += 1
                continue
            status = rng.choice(STATUSES)
            latency = rng.randint(1, 300)
            f.write(f"{ts} {method} {path} {status} {latency}\n")
            s = stats[f"{method} {path}"]
            s[0] += 1
            s[1] += 500 <= status < 600
            s[2] += latency
    print("정답 집계 (상태·지연이 기록된 줄만)")
    print("endpoint\trequests\t5xx\tavg_latency_ms")
    for ep, (req, err, lat) in sorted(stats.items(), key=lambda kv: (-kv[1][0], kv[0])):
        print(f"{ep}\t{req}\t{err}\t{lat / req:.1f}")
    print(f"(상태·지연 미기록 줄: {skipped})")


if __name__ == "__main__":
    main()
