#!/usr/bin/env python3
# Cross-level template fingerprint check for spot-the-difference verification.
# Usage:
#   fingerprint_check.py NEW.json [EXISTING.json ...]
#   fingerprint_check.py --scan DIR
# Fingerprint: ordered 8 difference types (reviewNote bracket) + tiers + mounts.
# Exact type-sequence repeat = block; >=6/8 same-position = warn, look at image.
import json, re, sys, glob, os
from collections import defaultdict

def fingerprint(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        d = json.load(fh)
    types, tiers, mounts = [], [], []
    for c in d.get("candidates", []):
        m = re.match(r"\u3010([^\u3011]+)\u3011", c.get("reviewNote", "") or "")
        types.append(m.group(1) if m else "?")
        tiers.append(c.get("difficultyTier", "?"))
        mounts.append(c.get("mountOn", "?"))
    return str(d.get("levelId", "?")).zfill(3), d.get("title", ""), tuple(types), tuple(tiers), tuple(mounts)

def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__ or "see header"); return 2
    if args[0] == "--scan":
        files = sorted(glob.glob(os.path.join(args[1], "**", "level_0*.json"), recursive=True))
        seen, groups = {}, defaultdict(list)
        for f in files:
            try:
                lid, title, types, tiers, mounts = fingerprint(f)
            except Exception:
                continue
            if lid in seen or "?" in types:
                continue
            seen[lid] = title
            groups[types].append(lid)
        print("levels with type labels:", len(seen))
        for types, lids in sorted(groups.items(), key=lambda x: -len(x[1])):
            if len(lids) > 1:
                print("REPEAT", len(lids), " ".join(sorted(lids)))
                print("  " + "/".join(types))
        return 0
    new = fingerprint(args[0])
    print("new", new[0], new[1], "/".join(new[2]))
    worst = 0
    for f in args[1:]:
        lid, title, types, tiers, mounts = fingerprint(f)
        if lid == new[0]:
            continue
        same = sum(a == b for a, b in zip(new[2], types))
        worst = max(worst, same)
        if same == 8:
            print("  BLOCK: identical type sequence to", lid, title,
                  "(tiers identical too)" if tiers == new[3] else "")
        elif same >= 6:
            print("  WARN:", same, "/8 same-position vs", lid, title)
    if worst < 6:
        print("  PASS: max same-position vs existing =", worst, "/8")
    return 1 if worst == 8 else 0

if __name__ == "__main__":
    sys.exit(main())
