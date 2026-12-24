#!/usr/bin/env python3
"""Check the index (ii. 431–437) against the text: for each page an entry cites, look for its heading word on that
page (or on the pages "ff." covers). A page number takes the volume (i. or ii.) last named in its entry. A miss is
worth a look on the scan; it is not always a mistake, since an entry can name a matter the page treats in other
words.

    python3 scripts/index_check.py     # lists the misses
"""
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_epub import INDEX_VOLUME  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "proofreading" / "text-final.md"
INDEX = ROOT / "proofreading" / "index.md"


def fold(s):
    s = unicodedata.normalize("NFKD", s)
    return re.sub(r"[^a-z]", "", "".join(c for c in s if not unicodedata.combining(c)).lower())


def pages():
    """Each page's text, by its volume and printed page: ("i", 185)."""
    t = TEXT.read_text(encoding="utf-8")
    return {("ii" if int(n) > 1000 else "i", int(n) % 1000 - 20): fold(b)
            for n, b in re.findall(r"<!-- Page (\d+) -->\n(.*?)(?=<!-- Page |\Z)", t, re.S)}


def main():
    text = pages()
    src = re.sub(r"<!--.*?-->", "", INDEX.read_text(encoding="utf-8"), flags=re.S)
    entries = []
    for line in src.splitlines():
        if line.startswith("+ "):
            entries[-1] += " " + line[2:]
        elif line.strip():
            entries.append(line)
    misses, refs = [], 0
    for line in entries:
        head = re.match(r"[‘*“]*([^,;:(*’]+)", line).group(1).strip()
        key = fold(head.split()[0])[:6]
        vol = next((v for k, v in INDEX_VOLUME.items() if line.startswith(k)), None)
        for m in re.finditer(r"(?<![\w.])(i{1,2})\. (?=\d)|(?<![\w.(])(?<!ch\. )(\d{1,3})(?![\w)])( ff\.)?", line):
            if m.group(1):
                vol = m.group(1)
                continue
            a = int(m.group(2))
            refs += 1
            last = a + 3 if m.group(3) else a
            if not any(key in text.get((vol, p), "") for p in range(a, last + 1)):
                misses.append(f"{head}: {vol}. {m.group(0)}")
    print(f"{refs} references; {len(misses)} where the heading's word isn't found:")
    for x in misses:
        print("  " + x)


if __name__ == "__main__":
    main()
