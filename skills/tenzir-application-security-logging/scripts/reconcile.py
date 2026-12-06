"""Compare one trusted event ID per line in a bounded test window. Print counts only."""
import argparse
from collections import Counter
import json


def load(path):
    counts = Counter()
    with open(path, encoding='utf-8') as f:
        for number, line in enumerate(f, 1):
            key = line.rstrip('\n')
            if not key or len(key) > 512 or not key.isprintable() or key != key.strip():
                raise ValueError(f'invalid ID at line {number}')
            counts[key] += 1
    return counts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('expected')
    p.add_argument('retained')
    a = p.parse_args()
    try:
        expected, retained = load(a.expected), load(a.retained)
    except (OSError, UnicodeError, ValueError):
        p.error('unreadable input or invalid event ID')
    if not expected or max(expected.values()) != 1:
        p.error('expected IDs must be nonempty and unique')
    print(json.dumps(dict(expected=len(expected), retained=sum(retained.values()),
        distinct=len(retained), missing=len(expected.keys()-retained.keys()),
        unexpected=len(retained.keys()-expected.keys()),
        duplicate_rows=sum(n-1 for n in retained.values()))))
    return int(expected != retained)


if __name__ == '__main__':
    raise SystemExit(main())
