#!/usr/bin/env python3
"""Checks the neighborhood page drafts against the brief.

Run from the neighborhood-pages-draft folder:  python3 tools/check_pages.py

Reports, for every page: body word count (headings, title and meta excluded),
title and meta description length, internal links, banned AI-style wording,
and how much of its text also appears on other pages.
"""
import glob
import itertools
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MIN_WORDS = 500
MAX_SHARED = 0.10  # at most 10% of a page's phrases may appear on other pages

SITE_PAGES = {"/", "/services", "/about", "/contact", "/neighborhoods/"}

# Zip codes the company serves, taken from the area question on its Calendly
# estimate form (calendly.com/windows/estimate) on 2026-12-01.
COVERED_ZIPS = set("""
60015 60016 60022 60025 60026 60029 60035 60043 60045 60048 60053 60062 60068 60076 60077 60082 60091 60093
60201 60202 60203 60204 60208 60601 60602 60603 60604 60605 60606 60607 60608 60610 60611 60612 60613 60614
60615 60616 60618 60622 60623 60625 60626 60630 60631 60632 60634 60640 60641 60642 60645 60646 60647 60653
60654 60656 60657 60659 60660 60661 60706 60707 60712 60714
""".split())
BLOG_PREFIX = "/blog/blog/"

BANNED = [
    "vibrant", "bustling", "thriving", "nestled", "boasts", "boast", "tapestry",
    "testament", "delve", "showcase", "showcasing", "pivotal", "crucial",
    "robust", "seamless", "seamlessly", "elevate", "landscape", "meticulous",
    "meticulously", "additionally", "furthermore", "moreover", "underscore",
    "underscores", "enhance", "enhances", "enhancing", "renowned", "stunning",
    "breathtaking", "premier", "unparalleled", "top-notch", "state-of-the-art",
    "world-class", "look no further", "when it comes to", "in today's",
    "whether you're", "whether you are", "rich history", "in the heart of",
    "not just", "not only", "not merely", "plays a key role", "stands as",
    "serves as", "commitment to", "diverse array", "ensuring", "fostering",
    "highlighting", "second to none", "one-stop", "dynamic", "charming",
    "valuable", "intricate", "garner", "interplay", "enduring", "quietly",
    "align with", "aligns with", "deep dive", "actually", "key role",
]


def parse(path):
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.S)
    if not m:
        raise SystemExit("no front matter in " + path)
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip().strip('"')
    return meta, m.group(2)


def plain(body, keep_headings=False):
    out = []
    for line in body.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("#"):
            if keep_headings:
                out.append(s.lstrip("# "))
            continue
        s = re.sub(r"^[-*]\s+", "", s)
        s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
        out.append(s)
    return "\n".join(out)


def words(text):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'&./-]*", text)


def shingles(text, n):
    w = [x.lower().strip(".,'") for x in words(text)]
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def main():
    files = sorted(glob.glob(os.path.join(ROOT, "*.md")))
    files = [f for f in files if os.path.basename(f).lower() not in ("readme.md", "page-index.md")]
    pages = {}
    for f in files:
        meta, body = parse(f)
        pages[meta["slug"]] = (meta, body, f)
    slugs = set(pages)
    problems = []
    inbound = {s: set() for s in slugs}
    rows = []
    texts = {}
    for slug, (meta, body, f) in sorted(pages.items()):
        if os.path.basename(f) != slug + ".md":
            problems.append(f"{slug}: file name does not match slug")
        text = plain(body)
        texts[slug] = text
        wc = len(words(text))
        links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", body)
        hood, other, blog = [], [], []
        for anchor, url in links:
            if url.startswith("/neighborhoods/") and url != "/neighborhoods/":
                target = url[len("/neighborhoods/"):]
                if target not in slugs:
                    problems.append(f"{slug}: link to unknown page {url}")
                if target == slug:
                    problems.append(f"{slug}: links to itself")
                hood.append(target)
                if target in inbound:
                    inbound[target].add(slug)
            elif url.startswith(BLOG_PREFIX):
                blog.append(url)
            elif url in SITE_PAGES:
                other.append(url)
            else:
                problems.append(f"{slug}: unexpected link target {url}")
        if wc < MIN_WORDS:
            problems.append(f"{slug}: only {wc} body words")
        if len(set(hood)) < 3:
            problems.append(f"{slug}: fewer than 3 neighborhood links")
        if "/services" not in other:
            problems.append(f"{slug}: no link to /services")
        if "/contact" not in other:
            problems.append(f"{slug}: no link to /contact")
        if not blog:
            problems.append(f"{slug}: no blog link")
        if "(312) 899-6643" not in body:
            problems.append(f"{slug}: phone number missing")
        zips = [z.strip() for z in meta.get("zip_codes", "").split(",") if z.strip()]
        if not zips:
            problems.append(f"{slug}: no zip codes listed")
        for z in zips:
            if z not in COVERED_ZIPS:
                problems.append(f"{slug}: zip code {z} is not on the covered list")
        tl, dl = len(meta.get("title", "")), len(meta.get("description", ""))
        if tl > 70:
            problems.append(f"{slug}: title is {tl} characters")
        if dl > 160 or dl < 110:
            problems.append(f"{slug}: meta description is {dl} characters")
        full = (body + " " + " ".join(meta.values())).lower()
        if "—" in full or "–" in full:
            problems.append(f"{slug}: contains an em or en dash")
        if "“" in full or "”" in full or "’" in full:
            problems.append(f"{slug}: contains curly quotes")
        for b in BANNED:
            if re.search(r"(?<![a-z])" + re.escape(b) + r"(?![a-z])", full):
                problems.append(f"{slug}: banned wording '{b}'")
        rows.append((slug, wc, tl, dl, len(links), len(set(hood)), len(blog)))

    # uniqueness of titles, descriptions, h1s
    for field in ("title", "description", "h1", "subhead"):
        seen = {}
        for slug, (meta, _, _) in pages.items():
            v = meta.get(field, "")
            if v in seen:
                problems.append(f"{slug}: same {field} as {seen[v]}")
            seen[v] = slug

    # identical sentences across pages
    sent_owner = {}
    for slug, text in texts.items():
        for s in re.split(r"(?<=[.!?])\s+|\n", text):
            s2 = re.sub(r"\s+", " ", s.strip().lower())
            if len(s2.split()) < 6:
                continue
            if s2 in sent_owner and sent_owner[s2] != slug:
                problems.append(f"{slug}: sentence also on {sent_owner[s2]}: {s2[:70]}")
            sent_owner.setdefault(s2, slug)

    # shared phrases: pairwise and against all other pages together
    N = 4
    sh = {s: shingles(t, N) for s, t in texts.items()}
    worst_pair = (0.0, "", "")
    agg = {}
    for a in sh:
        others = set()
        for b in sh:
            if a == b:
                continue
            others |= sh[b]
            c = len(sh[a] & sh[b]) / max(1, len(sh[a]))
            if c > worst_pair[0]:
                worst_pair = (c, a, b)
        agg[a] = len(sh[a] & others) / max(1, len(sh[a]))
        if agg[a] > MAX_SHARED:
            problems.append(f"{a}: {agg[a]:.1%} of its {N}-word phrases appear on other pages")

    print(f"{'page':20} {'words':>5} {'title':>5} {'meta':>4} {'links':>5} {'hoods':>5} {'blog':>4} {'in':>3} {'shared':>7}")
    for slug, wc, tl, dl, nl, nh, nb in rows:
        print(f"{slug:20} {wc:5d} {tl:5d} {dl:4d} {nl:5d} {nh:5d} {nb:4d} {len(inbound[slug]):3d} {agg[slug]:7.1%}")
    n = len(rows)
    if n:
        print(f"\n{n} pages, {sum(r[1] for r in rows)} body words, "
              f"shortest {min(r[1] for r in rows)}, longest {max(r[1] for r in rows)}")
        print(f"most text shared between any two pages: {worst_pair[0]:.1%} ({worst_pair[1]} vs {worst_pair[2]})")
        print(f"most text shared with all other pages combined: {max(agg.values()):.1%}")
        low = [s for s in inbound if len(inbound[s]) < 2]
        if low:
            problems.append("pages with fewer than 2 inbound neighborhood links: " + ", ".join(sorted(low)))
    print("\nPROBLEMS:" if problems else "\nNo problems found.")
    for p in problems:
        print(" -", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
