#!/usr/bin/env python3
"""Many exact replacements in one file, at once. `b edit composition/index.html` reads them from standard input:

  <<<<
  the old text, exactly as it is in the file
  ====
  the new text
  >>>>

Each old text must be in the file once. If any isn't, nothing is written and it says which.
"""
import re
import sys


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    text = open(path, encoding="utf-8").read()
    edits = re.findall(r"^<<<<[^\n]*\n(.*?)\n====[^\n]*\n(.*?)\n?^>>>>", sys.stdin.read(), re.S | re.M)
    if not edits:
        sys.exit("edit: no edits given: each is <<<<, the old text, ====, the new text, >>>>, every mark on a line of its own")
    bad = 0
    for i, (old, new) in enumerate(edits, 1):
        n = text.count(old)
        if n != 1:
            bad += 1
            print(f"edit {i}: {'not found' if not n else f'found {n} times'}: {old.strip().splitlines()[0][:100]}")
        else:
            text = text.replace(old, new)
    if bad:
        sys.exit("edit: nothing written")
    open(path, "w", encoding="utf-8").write(text)
    print(f"edited    {path}, {len(edits)} place{'s' if len(edits) > 1 else ''}")


if __name__ == "__main__":
    main()
