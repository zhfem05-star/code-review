"""main.py의 _lru_cache_wrapper를 직접 돌려 보는 실험용 스크립트.

사용법: python playground.py input.txt

input.txt 명령 (한 줄에 하나, #으로 시작하면 주석):
  maxsize N          새 캐시를 만든다 (이전 캐시는 버림)
  delay 초           감싼 함수가 결과를 내기 전에 기다리는 시간 (기본 0)
  call 값            감싼 함수를 호출한다. 값은 파이썬 리터럴 (예: 3, 'a', (1, 2))
  threads N 값       N개 스레드가 같은 값으로 동시에 호출한다
  state              연결 리스트 순서와 hits/misses/cache 크기를 출력한다
"""
import ast
import sys
import threading
import time
from collections import namedtuple
from functools import _make_key  # 원본 functools.py에서 main.py 코드가 쓰는 도우미
from pathlib import Path
from threading import RLock

_CacheInfo = namedtuple("CacheInfo", ["hits", "misses", "maxsize", "currsize"])

ns = {"_make_key": _make_key, "RLock": RLock}
exec(compile(Path(__file__).with_name("main.py").read_text(encoding="utf-8"), "main.py", "exec"), ns)
_lru_cache_wrapper = ns["_lru_cache_wrapper"]

delay = 0.0
calls = 0


def user_function(x):
    global calls
    calls += 1
    print(f"    [user_function 실행] x={x!r}")
    if delay:
        time.sleep(delay)
    return f"result({x!r})"


def closure_vars(fn):
    return {name: cell.cell_contents for name, cell in zip(fn.__code__.co_freevars, fn.__closure__)}


def show(fn):
    v = closure_vars(fn)
    root, cache = v["root"], v["cache"]
    order, link = [], root[1]  # NEXT
    while link is not root:
        order.append(link[2])  # KEY
        link = link[1]
    print(f"    순서(root 다음부터): {order}")
    print(f"    hits={v['hits']} misses={v['misses']} full={v['full']} "
          f"len(cache)={len(cache)} user_function 실행 횟수={calls}")


def main(path):
    global delay
    fn = None
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        print(f"> {line}")
        cmd, _, rest = line.partition(" ")
        try:
            if cmd == "maxsize":
                fn = _lru_cache_wrapper(user_function, int(rest), False, _CacheInfo)
            elif cmd == "delay":
                delay = float(rest)
            elif cmd == "call":
                print(f"    반환: {fn(ast.literal_eval(rest))!r}")
            elif cmd == "threads":
                n, _, val = rest.partition(" ")
                arg = ast.literal_eval(val)
                ts = [threading.Thread(target=fn, args=(arg,)) for _ in range(int(n))]
                for t in ts:
                    t.start()
                for t in ts:
                    t.join()
            elif cmd == "state":
                show(fn)
            else:
                print(f"    알 수 없는 명령: {cmd}")
        except Exception as e:
            print(f"    예외: {type(e).__name__}: {e}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("사용법: python playground.py input.txt")
        sys.exit(1)
    main(sys.argv[1])
