#!/usr/bin/env python3
"""Lists the 4-word phrases that appear on the most pages, so repeated wording can be varied.

Run from the neighborhood-pages-draft folder:  python3 tools/shared_phrases.py [page-slug]
With a slug, lists that page's phrases that also appear elsewhere.
"""
import collections
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_pages import ROOT, parse, plain, shingles  # noqa: E402

pages = {}
for f in sorted(glob.glob(os.path.join(ROOT, "*.md"))):
    if os.path.basename(f).lower() in ("readme.md", "page-index.md"):
        continue
    meta, body = parse(f)
    pages[meta["slug"]] = shingles(plain(body), 4)

count = collections.Counter()
for s in pages.values():
    count.update(s)

if len(sys.argv) > 1:
    slug = sys.argv[1]
    mine = sorted((p for p in pages[slug] if count[p] > 1), key=lambda p: -count[p])
    print(f"{slug}: {len(mine)} of {len(pages[slug])} phrases also appear elsewhere")
    for p in mine:
        print(f"  {count[p]:3d}  {p}")
else:
    for p, c in count.most_common(70):
        if c > 1:
            print(f"{c:3d}  {p}")
