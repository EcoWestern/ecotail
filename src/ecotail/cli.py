from __future__ import annotations
import argparse
import os
import re
import sys
import time
from pathlib import Path

def seek_last_lines(f, n: int) -> None:
    # Best-effort: read blocks from the end until we have n newlines
    if n <= 0:
        f.seek(0, os.SEEK_END)
        return
    f.seek(0, os.SEEK_END)
    end = f.tell()
    block = 4096
    data = b""
    pos = end
    nl = 0
    while pos > 0 and nl <= n:
        pos = max(0, pos - block)
        f.seek(pos)
        chunk = f.read(end - pos if pos == 0 else block)
        data = chunk + data
        nl = data.count(b"\n")
        end = pos
    # position at start of the last n lines
    if nl > n:
        # find nth newline from the end
        idx = len(data)
        count = 0
        while idx > 0:
            idx = data.rfind(b"\n", 0, idx)
            if idx == -1:
                idx = 0
                break
            count += 1
            if count == n + 1:
                idx += 1
                break
        # adjust file pointer
        f.seek(pos + idx)
    else:
        f.seek(0)

def follow(path: Path, grep: re.Pattern[str] | None, sleep: float, last: int) -> int:
    if not path.exists():
        print(f"ecotail: not found: {path}", file=sys.stderr)
        return 2
    with path.open("rb") as f:
        seek_last_lines(f, last)
        while True:
            line = f.readline()
            if not line:
                time.sleep(sleep)
                continue
            try:
                s = line.decode("utf-8", errors="replace")
            except Exception:
                s = str(line)
            if grep and not grep.search(s):
                continue
            sys.stdout.write(s)
            sys.stdout.flush()

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="ecotail", description="Tail -f with optional regex filter.")
    p.add_argument("path", help="File to follow.")
    p.add_argument("--grep", help="Regex to filter lines.")
    p.add_argument("--sleep", type=float, default=0.2, help="Polling sleep when idle.")
    p.add_argument("--last", type=int, default=0, help="Start from the last N lines (best-effort).")
    return p

def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    grep = re.compile(args.grep) if args.grep else None
    try:
        return follow(Path(args.path), grep, args.sleep, args.last)
    except KeyboardInterrupt:
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
