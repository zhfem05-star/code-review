# compile.py : dbt compile 흉내 — query.sql의 {{ ref('모델') }}을 analytics.모델 로 바꿔 compiled.sql을 만든다.
# 사용법: python compile.py query.sql   → compiled.sql 생성
import re
import sys
from pathlib import Path

src = Path(sys.argv[1] if len(sys.argv) > 1 else "query.sql")
sql = src.read_text(encoding="utf-8")
compiled = re.sub(r"\{\{\s*ref\('([^']+)'\)\s*\}\}", r"analytics.\1", sql)
out = src.with_name("compiled.sql")
out.write_text(compiled, encoding="utf-8")
print(f"생성 완료: {out}")
