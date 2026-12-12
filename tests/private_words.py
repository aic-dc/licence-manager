"""Checks that no file git tracks contains a word from the local private list.

The pattern is one regular expression (case-sensitive) on the first line of
.briefs/private-words.txt, a folder git ignores. Where that file is absent the
walk is skipped and passes.
"""
import os
import re
import subprocess
import sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pattern_file = os.path.join(root, ".briefs", "private-words.txt")

if not os.path.exists(pattern_file):
    print("skipped: no .briefs/private-words.txt in this clone")
    sys.exit(0)

with open(pattern_file, encoding="utf-8") as f:
    line = f.readline().strip()
if not line:
    print("skipped: .briefs/private-words.txt is empty")
    sys.exit(0)
pattern = re.compile(line)

files = subprocess.run(
    ["git", "ls-files", "-z"], cwd=root, check=True, capture_output=True
).stdout.decode("utf-8").split("\0")

checked = 0
hits = 0
for name in files:
    if not name:
        continue
    path = os.path.join(root, name)
    if not os.path.isfile(path):
        continue
    with open(path, "rb") as f:
        data = f.read()
    if b"\0" in data:
        continue  # binary
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        continue  # not text
    checked += 1
    for n, row in enumerate(text.splitlines(), 1):
        for m in pattern.finditer(row):
            print("FAIL %s:%d: %s" % (name, n, m.group(0)))
            hits += 1

print("checked %d tracked text files, %d matches" % (checked, hits))
sys.exit(1 if hits else 0)
