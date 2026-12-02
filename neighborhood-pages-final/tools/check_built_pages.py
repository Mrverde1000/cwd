#!/usr/bin/env python3
"""Check the built pages in neighborhoods/ against the approved drafts and the live pages.

1. Text      every heading, paragraph and list item matches its draft word for word
2. Head      title, description, canonical address and structured data match the draft
3. Template  outside the parts the build replaces, each page is identical to its live page
4. Links     every link goes to a real page of the site, in the same order as the draft
5. Markup    tags are balanced
6. Length and shared wording, measured on the built pages

Shared wording is measured the same way as for the drafts: the share of a page's
four-word phrases that also appear on any other page. It is reported three ways:
body text only (the measure used for the drafts), the whole page content (banner,
headings and body), and the content plus the closing button band. The first two must
stay at or under 10%. The button band is part of the site template, like the menu
and the footer, so its figure is shown for information only.

Run from anywhere:  python3 tools/check_built_pages.py
"""
import json
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import build_pages as bp  # noqa: E402

MIN_WORDS = 500
MAX_SHARED = 0.10
SITE_PAGES = {"/", "/services", "/about", "/contact", "/neighborhoods/"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Node:
    def __init__(self, tag, attrs):
        self.tag, self.attrs, self.kids = tag, attrs, []

    def classes(self):
        return (self.attrs.get("class") or "").split()

    def text(self):
        parts = []
        for k in self.kids:
            parts.append(k if isinstance(k, str) else k.text())
        return "".join(parts)

    def walk(self):
        for k in self.kids:
            if isinstance(k, Node):
                yield k
                yield from k.walk()

    def find(self, tag, cls=None):
        return [n for n in self.walk() if n.tag == tag and (cls is None or cls in n.classes())]


class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {})
        self.stack = [self.root]
        self.problems = []

    def handle_starttag(self, tag, attrs):
        node = Node(tag, dict(attrs))
        self.stack[-1].kids.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].kids.append(Node(tag, dict(attrs)))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if len(self.stack) > 1 and self.stack[-1].tag == tag:
            self.stack.pop()
        else:
            self.problems.append("closing </%s> at line %d does not match <%s>" % (tag, self.getpos()[0], self.stack[-1].tag))

    def handle_data(self, data):
        self.stack[-1].kids.append(data)


def tidy(text):
    return re.sub(r"\s+", " ", text).strip()


def unlink(text):
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)


def expected_blocks(body):
    """The draft body as a list of (kind, text) in reading order."""
    blocks = [b.strip() for b in re.split(r"\n\s*\n", body) if b.strip()]
    out, seen_heading, lead_done, i = [], False, False, 0
    while i < len(blocks):
        b = blocks[i]
        nxt = blocks[i + 1] if i + 1 < len(blocks) else ""
        if b.startswith("## "):
            seen_heading = True
            out.append(("h2", tidy(unlink(b[3:]))))
        elif nxt.startswith("- "):
            out.append(("card-title", tidy(unlink(b))))
            for item in nxt.split("\n"):
                out.append(("li", tidy(unlink(item[2:]))))
            i += 1
        elif not seen_heading and not lead_done:
            out.append(("lead", tidy(unlink(b))))
            lead_done = True
        else:
            out.append(("p", tidy(unlink(b))))
        i += 1
    return out


def built_blocks(article):
    out = []
    for k in article.kids:
        if isinstance(k, str):
            if k.strip():
                out.append(("stray-text", tidy(k)))
            continue
        if k.tag == "p":
            out.append(("lead" if "nb-lead" in k.classes() else "p", tidy(k.text())))
        elif k.tag == "h2":
            out.append(("h2", tidy(k.text())))
        elif k.tag == "div" and "nb-card" in k.classes():
            for t in k.find("p", "nb-card-title"):
                out.append(("card-title", tidy(t.text())))
            for li in k.find("li"):
                out.append(("li", tidy(li.text())))
        else:
            out.append(("unexpected-" + k.tag, tidy(k.text())))
    return out


def words(text):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'&./-]*", text)


def shingles(text, n=4):
    w = [x.lower().strip(".,'") for x in words(text)]
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def shared(texts):
    sh = {s: shingles(t) for s, t in texts.items()}
    worst_pair, agg = (0.0, "", ""), {}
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
    return worst_pair, agg


def mask(text, live):
    """Blank out the parts the build is allowed to change. What is left must be identical."""
    t = text
    if live:
        t = re.sub(r"[ \t]*<!-- Intro -->.*?(?=[ \t]*<!-- CTA -->)", "BODY\n", t, flags=re.S)
        t = re.sub(r"[ \t]*<p>Contact Chicago Windows &amp; Doors today for a free, no-obligation estimate on your window or door project in [^<]*</p>\n", "", t)
    else:
        t = t.replace('<html lang="en">', "<html>")
        t = re.sub(r'\n[ \t]*<link rel="canonical" href="[^"]*">', "", t)
        t = re.sub(r"[ \t]*<style>.*?</style>\n", "", t, flags=re.S)
        t = re.sub(r"[ \t]*<!-- Article -->.*?(?=[ \t]*<!-- CTA -->)", "BODY\n", t, flags=re.S)
    t = re.sub(bp.MENU, "MENU", t, flags=re.S)
    t = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="X">', t)
    t = re.sub(r"<title>.*?</title>", "<title>X</title>", t)
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', "STRUCTURED-DATA", t, flags=re.S)
    t = re.sub(r"(Neighborhoods</a> &rsaquo; )[^<]*(</p>)", r"\1X\2", t)
    t = re.sub(r"<h1>.*?</h1>", "<h1>X</h1>", t)
    t = re.sub(r'<p class="hero-sub">.*?</p>', '<p class="hero-sub">X</p>', t)
    t = re.sub(r"(<h2>Get a Free Estimate for Your )[^<]*( Property</h2>)", r"\1X\2", t)
    return t


def main():
    slugs = sorted(f[:-3] for f in os.listdir(bp.DRAFTS)
                   if f.endswith(".md") and f not in ("README.md", "PAGE-INDEX.md"))
    built_files = sorted(f[:-5] for f in os.listdir(bp.OUT) if f.endswith(".html"))
    problems = []
    if built_files != slugs:
        problems.append("built pages and drafts do not line up: %s" % sorted(set(built_files) ^ set(slugs)))
    body_text, content_text, band_text, rows = {}, {}, {}, []
    want_menu = [("/neighborhoods/" + s, label) for s, label in bp.menu_entries(slugs)]
    # the menu must match the one the rest of the site uses, apart from the removed area
    site_menu = re.findall(r'<a class="dropdown-item" href="(/neighborhoods/[^"]+)">([^<]*)</a>',
                           open(os.path.join(os.path.dirname(bp.LIVE), "neighborhoods-index.html"), encoding="utf-8").read())
    site_menu = [(h, bp.html.unescape(l)) for h, l in site_menu if h.rsplit("/", 1)[1] not in bp.REMOVED]
    if site_menu != want_menu:
        problems.append("menu differs from the menu on the rest of the site")
    for slug in slugs:
        meta, body = bp.read_draft(slug)
        raw = open(os.path.join(bp.OUT, slug + ".html"), encoding="utf-8").read()
        live = open(os.path.join(bp.LIVE, slug + ".html"), encoding="utf-8").read()

        def bad(msg):
            problems.append("%s: %s" % (slug, msg))

        tree = Tree()
        tree.feed(raw)
        tree.close()
        for p in tree.problems:
            bad(p)
        if len(tree.stack) != 1:
            bad("unclosed tags: %s" % [n.tag for n in tree.stack[1:]])
        root = tree.root

        # head
        titles = root.find("title")
        if len(titles) != 1 or titles[0].text() != meta["title"]:
            bad("title does not match the draft")
        desc = [n.attrs.get("content") for n in root.find("meta") if n.attrs.get("name") == "description"]
        if desc != [meta["description"]]:
            bad("meta description does not match the draft")
        canon = [n.attrs.get("href") for n in root.find("link") if n.attrs.get("rel") == "canonical"]
        page_url = bp.SITE + meta["url"]
        if canon != [page_url]:
            bad("canonical address is wrong: %s" % canon)
        if root.find("html")[0].attrs.get("lang") != "en":
            bad("html tag has no language")
        ld = [n for n in root.find("script") if n.attrs.get("type") == "application/ld+json"]
        try:
            graph = json.loads(ld[0].text())["@graph"]
            svc, crumbs = graph
            if (svc["url"], svc["name"], svc["description"]) != (page_url, meta["h1"], meta["description"]):
                bad("structured data does not match the draft")
            if crumbs["itemListElement"][2] != {"@type": "ListItem", "position": 3, "name": meta["area"], "item": page_url}:
                bad("structured data breadcrumb is wrong")
        except Exception as err:  # noqa: BLE001
            bad("structured data does not parse: %s" % err)

        # banner
        h1 = root.find("h1")
        if len(h1) != 1 or tidy(h1[0].text()) != meta["h1"]:
            bad("h1 does not match the draft")
        sub = root.find("p", "hero-sub")
        if len(sub) != 1 or tidy(sub[0].text()) != meta["subhead"]:
            bad("banner line does not match the draft")
        crumb = root.find("p", "breadcrumb-bar")
        if len(crumb) != 1 or tidy(crumb[0].text()) != "Home › Neighborhoods › " + meta["area"]:
            bad("breadcrumb is wrong: %r" % (tidy(crumb[0].text()) if crumb else None))

        # menu
        menu = [(n.attrs.get("href"), tidy(n.text())) for n in root.find("a", "dropdown-item")]
        if menu != want_menu:
            bad("menu is not the expected %d entries" % len(want_menu))

        # content, word for word
        arts = root.find("div", "nb-article")
        if len(arts) != 1:
            bad("expected one content block, found %d" % len(arts))
            continue
        art = arts[0]
        want, got = expected_blocks(body), built_blocks(art)
        if want != got:
            for i in range(max(len(want), len(got))):
                w = want[i] if i < len(want) else None
                g = got[i] if i < len(got) else None
                if w != g:
                    bad("block %d differs from the draft\n      draft: %r\n      built: %r" % (i + 1, w, g))
                    break

        # links
        want_links = [(href, tidy(label)) for label, href in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", body)]
        got_all = [(a.attrs.get("href"), tidy(a.text())) for a in art.find("a")]
        got_links = [x for x in got_all if not (x[0] or "").startswith("tel:")]
        tel = [x for x in got_all if (x[0] or "").startswith("tel:")]
        if got_links != want_links:
            bad("links differ from the draft")
        if len(tel) != body.count(bp.PHONE_TEXT) or any(x != (bp.PHONE_HREF, bp.PHONE_TEXT) for x in tel):
            bad("phone links are wrong: %s" % tel)
        for href, _ in got_links:
            ok = (href in SITE_PAGES or href.startswith("/blog/blog/")
                  or (href.startswith("/neighborhoods/") and href[len("/neighborhoods/"):] in slugs))
            if not ok:
                bad("link goes somewhere unexpected: %s" % href)
            if href == meta["url"]:
                bad("page links to itself")

        # template untouched
        if mask(live, True) != mask(raw, False):
            a, b = mask(live, True).split("\n"), mask(raw, False).split("\n")
            n = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
            bad("template differs from the live page near line %d\n      live : %r\n      built: %r"
                % (n + 1, a[n] if n < len(a) else None, b[n] if n < len(b) else None))
        if raw.count("<style>") != 1 or live.count("<style>") != 0:
            bad("unexpected style blocks")
        if re.search(r"morgan-park|Beverly", raw):
            bad("removed area is still mentioned")

        # text for the measurements
        body_text[slug] = "\n".join(t for kind, t in got if kind != "h2")
        cta = root.find("div", "cta-section")
        content_text[slug] = "\n".join([tidy(crumb[0].text()), meta["h1"], meta["subhead"]] + [t for _, t in got])
        band_text[slug] = content_text[slug] + "\n" + (tidy(cta[0].text()) if cta else "")
        if len(cta) != 1 or len(cta[0].find("a", "btn-cwd-primary")) != 1 or len(cta[0].find("p")) != 0:
            bad("closing button band is not a heading and one button")
        n_words = len(words(body_text[slug]))
        if n_words < MIN_WORDS:
            bad("only %d words of body text" % n_words)
        rows.append((slug, n_words, len(words(content_text[slug])), len(got_links),
                     sum(1 for k, _ in got if k == "h2")))

    pair_b, agg_b = shared(body_text)
    pair_v, agg_v = shared(content_text)
    pair_x, agg_x = shared(band_text)
    for slug in agg_b:
        if agg_b[slug] > MAX_SHARED:
            problems.append("%s: %.1f%% of its body phrases appear on other pages" % (slug, 100 * agg_b[slug]))
        if agg_v.get(slug, 0) > MAX_SHARED:
            problems.append("%s: %.1f%% of its content phrases appear on other pages" % (slug, 100 * agg_v[slug]))

    print("%-20s %5s %7s %5s %3s %6s %8s %6s" % ("page", "body", "content", "links", "h2", "body%", "content%", "band%"))
    for slug, n_words, n_vis, n_links, n_h2 in rows:
        print("%-20s %5d %7d %5d %3d %5.1f%% %7.1f%% %5.1f%%"
              % (slug, n_words, n_vis, n_links, n_h2, 100 * agg_b[slug], 100 * agg_v[slug], 100 * agg_x[slug]))
    if rows:
        print("\n%d pages, %d body words, shortest %d, longest %d"
              % (len(rows), sum(r[1] for r in rows), min(r[1] for r in rows), max(r[1] for r in rows)))
        print("body text: most shared between two pages %.1f%% (%s vs %s), most shared with all others %.1f%%"
              % (100 * pair_b[0], pair_b[1], pair_b[2], 100 * max(agg_b.values())))
        print("content (banner, headings and body): most shared between two pages %.1f%% (%s vs %s), most shared with all others %.1f%%"
              % (100 * pair_v[0], pair_v[1], pair_v[2], 100 * max(agg_v.values())))
        over = sorted(s for s, v in agg_x.items() if v > MAX_SHARED)
        print("for information, content plus the closing button band: most shared with all others %.1f%%, %d pages over 10%%"
              % (100 * max(agg_x.values()), len(over)))
    if problems:
        print("\nPROBLEMS (%d)" % len(problems))
        for p in problems:
            print("  - " + p)
        sys.exit(1)
    print("\nNo problems found.")


if __name__ == "__main__":
    main()
