"""main.py의 iter_content / iter_lines를 직접 돌려 보는 실험용 스크립트.

사용법: python playground.py input.txt
(requests, urllib3가 설치돼 있어야 함: pip install requests)

input.txt 명령 (한 줄에 하나, #으로 시작하면 주석):
  body 리터럴        새 응답을 만든다. 본문은 파이썬 bytes 리터럴 (예: b'a\\nb\\n')
  mode file|urllib3  다음 body부터 raw 종류: file=io.BytesIO(기본), urllib3=urllib3 HTTPResponse
  encoding 이름      다음 body부터 응답 인코딩 지정 (예: utf-8). none이면 지정 안 함(기본)
  read_all           resp.content를 먼저 읽어 본문을 메모리에 캐시한다
  content N [decode] list(resp.iter_content(N, decode_unicode=...))를 출력. N에 None 가능
  lines N [구분자] [decode]
                     list(resp.iter_lines(N, delimiter=...))를 출력. 구분자는 리터럴, 없으면 -
  take N K [구분자]  iter_lines(N, ...) 이터레이터를 만들어 앞에서 K개만 꺼내고, 이터레이터를 보관
  rest               take로 보관한 이터레이터의 나머지를 모두 꺼내 출력
"""
import ast
import io
import sys
from pathlib import Path
from typing import Generator, Iterator, cast

import urllib3
from requests.exceptions import (
    ChunkedEncodingError,
    ConnectionError,
    ContentDecodingError,
    StreamConsumedError,
)
from requests.exceptions import SSLError as RequestsSSLError
from requests.utils import iter_slices, stream_decode_response_unicode
from urllib3.exceptions import DecodeError, ProtocolError, ReadTimeoutError, SSLError

ITER_CHUNK_SIZE = 512

ns = {
    "Generator": Generator, "Iterator": Iterator, "cast": cast,
    "ProtocolError": ProtocolError, "DecodeError": DecodeError,
    "ReadTimeoutError": ReadTimeoutError, "SSLError": SSLError,
    "ChunkedEncodingError": ChunkedEncodingError, "ContentDecodingError": ContentDecodingError,
    "ConnectionError": ConnectionError, "RequestsSSLError": RequestsSSLError,
    "StreamConsumedError": StreamConsumedError, "iter_slices": iter_slices,
    "stream_decode_response_unicode": stream_decode_response_unicode,
    "ITER_CHUNK_SIZE": ITER_CHUNK_SIZE,
}
exec(compile(Path(__file__).with_name("main.py").read_text(encoding="utf-8"), "main.py", "exec"), ns)


class FakeResponse:
    """requests.Response에서 main.py가 쓰는 속성만 흉내 낸 객체."""

    iter_content = ns["iter_content"]
    iter_lines = ns["iter_lines"]

    def __init__(self, body: bytes, mode: str, encoding):
        if mode == "urllib3":
            self.raw = urllib3.response.HTTPResponse(
                body=io.BytesIO(body), preload_content=False, status=200
            )
        else:
            self.raw = io.BytesIO(body)
        self.encoding = encoding
        self._content = False          # 아직 본문을 메모리에 읽지 않음
        self._content_consumed = False

    @property
    def content(self) -> bytes:
        # requests의 Response.content를 단순화한 버전
        if self._content is False:
            self._content = b"".join(self.iter_content(10 * 1024)) or b""
        self._content_consumed = True
        return self._content


def lit(s):
    return None if s == "-" else ast.literal_eval(s)


def main(path):
    resp = None
    mode, encoding, saved = "file", None, None
    for raw_line in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        cmd, _, arg = line.partition(" ")
        print(f">>> {line}")
        try:
            if cmd == "body":
                resp, saved = FakeResponse(ast.literal_eval(arg), mode, encoding), None
            elif cmd == "mode":
                mode = arg
            elif cmd == "encoding":
                encoding = None if arg == "none" else arg
            elif cmd == "read_all":
                print("   ", repr(resp.content))
            elif cmd == "content":
                parts = arg.split()
                n = lit(parts[0]) if parts[0] != "None" else None
                print("   ", list(resp.iter_content(n, decode_unicode="decode" in parts[1:])))
            elif cmd == "lines":
                parts = arg.split()
                n = int(parts[0])
                delim = lit(parts[1]) if len(parts) > 1 else None
                dec = "decode" in parts[2:]
                print("   ", list(resp.iter_lines(n, decode_unicode=dec, delimiter=delim)))
            elif cmd == "take":
                parts = arg.split()
                n, k = int(parts[0]), int(parts[1])
                delim = lit(parts[2]) if len(parts) > 2 else None
                saved = resp.iter_lines(n, delimiter=delim)
                print("   ", [next(saved) for _ in range(k)])
            elif cmd == "rest":
                print("   ", list(saved))
            else:
                print("    알 수 없는 명령")
        except Exception as e:  # 실험용이므로 예외도 그대로 보여 준다
            print(f"    {type(e).__name__}: {e}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1])
