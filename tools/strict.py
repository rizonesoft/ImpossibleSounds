#!/usr/bin/env python3
"""JSON of somebody else that says one thing: one document, no name twice in one object, and no number that JSON does not have. Anything else is a ValueError.

    python3 tools/strict.py < site.json        the commit that it names, or exit 1
"""
import json
import re
import sys


def once(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("a name stands twice in one object")
    return dict(pairs)


def never(word):
    raise ValueError(f"{word} is no JSON")


def read(data):
    try:
        return json.loads(data, object_pairs_hook=once, parse_constant=never)
    except RecursionError:
        raise ValueError("it is nested too deep") from None


def commit(data):
    said = read(data)
    name = said.get("commit") if isinstance(said, dict) else None
    if not isinstance(name, str) or not re.fullmatch(r"[0-9a-f]{40}", name):
        raise ValueError("it names no commit")
    return name


if __name__ == "__main__":
    try:
        print(commit(sys.stdin.buffer.read()))
    except ValueError as error:
        sys.exit(f"no answer: {error}")
