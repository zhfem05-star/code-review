"""Aggregate nginx-style access logs into an endpoint latency report.

Usage: python main.py OUTPUT_JSON LOG_FILE [LOG_FILE ...]
"""
import json
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

LINE_RE = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<ts>[^\]]+)\] '
    r'"(?P<method>[A-Z]+) (?P<path>\S+) [^"]*" '
    r'(?P<status>\d{3}) (?P<size>\d+|-) (?P<elapsed_ms>\d+)$'
)
TOP_N = 5


def parse_file(path):
    """Parse one log file and return (records, line_count, malformed_count)."""
    records = []
    line_count = 0
    malformed = 0
    f = open(path, encoding="utf-8")
    for line in f:
        line_count += 1
        m = LINE_RE.match(line.rstrip("\n"))
        if m is None:
            malformed += 1
            continue
        
        size = 0
        
        if m["size"] == "-":
            size = 0
        
        else:
            size = int(m["size"])
            
        records.append({
            "endpoint": m["path"],
            "status": m["status"],
            "size": size,
            "elapsed_ms": int(m["elapsed_ms"]),
        })
    return records, line_count, malformed


def build_report(results):
    total_lines = 0
    total_malformed = 0
    total_bytes = 0
    total_ms = 0
    status_counts = Counter()
    hits = Counter()
    errors = Counter()
    latency_sum = defaultdict(int)

    for records, line_count, malformed in results:
        total_lines += line_count
        total_malformed += malformed
        for r in records:
            ep = r["endpoint"]
            hits[ep] += 1
            latency_sum[ep] += r["elapsed_ms"]
            total_ms += r["elapsed_ms"]
            total_bytes += r["size"]
            status_counts[r["status"]] += 1
            if r["status"].startswith("5"):
                errors[ep] += 1

    avg_by_ep = {ep: latency_sum[ep] / hits[ep] for ep in hits}
    slowest = sorted(avg_by_ep.items(), key=lambda kv: kv[1])[:TOP_N]

    return {
        "total_lines": total_lines,
        "malformed_lines": total_malformed,
        "total_bytes": total_bytes,
        "avg_latency_ms": round(total_ms / total_lines, 2) if total_lines else 0.0,
        "status_counts": dict(status_counts),
        "error_rate_by_endpoint": {
            ep: round(errors[ep] / hits[ep], 4) for ep in hits
        },
        "slowest_endpoints": [
            {"endpoint": ep, "avg_ms": round(ms, 2)} for ep, ms in slowest
        ],
    }


def main(argv):
    if len(argv) < 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    out_path = Path(argv[1])
    log_paths = [Path(p) for p in argv[2:]]

    with ThreadPoolExecutor(max_workers=len(log_paths)) as pool:
        results = list(pool.map(parse_file, log_paths))

    report = build_report(results)
    out_path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    print(f"wrote {out_path}: {report['total_lines']} lines, "
          f"{report['malformed_lines']} malformed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
