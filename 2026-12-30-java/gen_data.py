"""대용량 매출 샤드 생성기.

사용법: python gen_data.py <샤드 수> <샤드당 행 수> <출력 폴더> [seed]
예)     python gen_data.py 16 500000 data/big

각 샤드는 store_id,amount_cents 헤더 + 행으로 이뤄진다. 실제 POS처럼 환불(음수 금액) 행이
가끔 섞인다. 생성이 끝나면 매장별 정답 집계(행 수, 금액)를 프로그램과 같은 형식으로 출력하니
프로그램 출력과 비교해 보자.
"""
import random
import sys
from pathlib import Path


def fmt(cents):
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100}.{cents % 100:02d}"


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    shards, rows, out = int(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
    rng = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 42)
    out.mkdir(parents=True, exist_ok=True)
    stores = [f"S{i:02d}" for i in range(1, 21)]
    totals = {s: 0 for s in stores}
    counts = {s: 0 for s in stores}
    for i in range(shards):
        with open(out / f"shard-{i:03d}.csv", "w", encoding="utf-8", newline="\n") as f:
            f.write("store_id,amount_cents\n")
            for _ in range(rows):
                store = rng.choice(stores)
                cents = rng.randint(100, 50000)
                if rng.random() < 0.02:
                    cents = -cents
                f.write(f"{store},{cents}\n")
                totals[store] += cents
                counts[store] += 1
    print("# 정답 집계")
    print("store\trows\tamount")
    for s in stores:
        if counts[s]:
            print(f"{s}\t{counts[s]}\t{fmt(totals[s])}")
    print(f"TOTAL\t-\t{fmt(sum(totals.values()))}")


if __name__ == "__main__":
    main()
