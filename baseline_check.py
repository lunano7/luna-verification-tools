#!/usr/bin/env python3
"""盲读基线核对：在已存档的定稿里查一个说法有没有前文依据。
用法: BASELINE_DIR=/path/to/finals baseline_check.py 关键词1 [关键词2 ...]
多个关键词为“同时出现”（同一行或相邻3行内）。
只查定稿文件（*.final-*.txt），不查送审稿，避免拿已被改掉的旧稿当依据。
"""
import glob, os, sys

BASE = os.environ.get("BASELINE_DIR", ".")

def main():
    terms = sys.argv[1:]
    if not terms:
        print("用法: BASELINE_DIR=/path/to/finals baseline_check.py 关键词1 [关键词2 ...]")
        return 2
    files = sorted(glob.glob(os.path.join(BASE, "*.final-*.txt")))
    hits = 0
    for path in files:
        lines = open(path, encoding="utf-8").read().splitlines()
        for i, line in enumerate(lines):
            window = "\n".join(lines[max(0, i-1):i+2])
            if all(t in window for t in terms) and any(t in line for t in terms):
                hits += 1
                if hits <= 20:
                    print(f"{os.path.basename(path)}:{i+1}: {line.strip()[:160]}")
    print(f"\n共 {hits} 处命中（查了 {len(files)} 份定稿：{', '.join(os.path.basename(f) for f in files)}）")
    if hits == 0:
        print("定稿里查不到。这个说法如果要写进反馈，先确认是不是用了同义说法，或者依据在还没存档的章节里。")
    return 0

if __name__ == "__main__":
    sys.exit(main())
