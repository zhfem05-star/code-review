"""urllib3 Retry 실험용 스크립트 (리뷰 대상 아님).

main.py 는 urllib3 2.2.3 의 retry.py 발췌라 혼자서는 실행되지 않습니다.
이 스크립트는 설치된 실제 urllib3 의 Retry 를 불러서 input.txt 의 시나리오를 돌려 봅니다.

준비:  pip install "urllib3==2.2.3"
실행:  python playground.py input.txt
"""
import sys
from unittest import mock

import urllib3
from urllib3.util.retry import Retry, RequestHistory


class FakeResponse:
    def __init__(self, headers):
        self.headers = headers


def build_history(tokens):
    # 토큰 형식: 503 (오류 응답) / 301>/next (리다이렉트, > 뒤가 이동 위치)
    history = []
    for tok in tokens:
        if ">" in tok:
            status, location = tok.split(">", 1)
            history.append(RequestHistory("GET", "/", None, int(status), location))
        else:
            history.append(RequestHistory("GET", "/", None, int(tok), None))
    return tuple(history)


def run_line(line):
    # 형식: factor=0.5 history=503,503 [retry_after=값] [jitter=0.0] [max=120]
    opts = {}
    for part in line.split():
        key, _, value = part.partition("=")
        opts[key] = value
    retry = Retry(
        total=10,
        backoff_factor=float(opts.get("factor", "0")),
        backoff_jitter=float(opts.get("jitter", "0")),
        backoff_max=float(opts.get("max", Retry.DEFAULT_BACKOFF_MAX)),
    )
    tokens = [t for t in opts.get("history", "").split(",") if t]
    retry = retry.new(history=build_history(tokens))

    response = None
    if "retry_after" in opts:
        response = FakeResponse({"Retry-After": opts["retry_after"].replace("_", " ")})

    slept = []
    with mock.patch("urllib3.util.retry.time.sleep", side_effect=slept.append):
        try:
            retry.sleep(response)
            result = f"sleep 호출: {slept if slept else '없음'}"
        except Exception as exc:  # 예외도 그대로 보여 줌
            result = f"예외: {type(exc).__name__}: {exc}"
    print(f"{line:<60} | get_backoff_time()={retry.get_backoff_time():<6} | {result}")


def main():
    if len(sys.argv) != 2:
        print("사용법: python playground.py input.txt")
        sys.exit(1)
    print(f"urllib3 {urllib3.__version__}")
    with open(sys.argv[1], encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if line and not line.startswith("#"):
                run_line(line)


if __name__ == "__main__":
    main()
