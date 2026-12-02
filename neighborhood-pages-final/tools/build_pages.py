#!/usr/bin/env python3
"""Build the site-ready neighborhood pages.

Input 1: the approved drafts in ../neighborhood-pages-draft/<slug>.md
Input 2: a copy of each live page in live-backup-2026-12-02/neighborhoods/<slug>.html
Output:  neighborhoods/<slug>.html, ready to upload over the live file of the same name.

Each page is made from its own live file. The header, footer, tracking code and scripts
are left exactly as they are. Only these parts change: the title, the meta description,
the structured data, the banner heading, the content between the banner and the footer
call to action, and the Neighborhoods menu. The menu is written the same way on every
page: one entry per new page, with the names the rest of the site uses.
The script stops with an error if a live page does not have the structure it expects.

Run from anywhere:  python3 tools/build_pages.py
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
DRAFTS = os.path.join(os.path.dirname(BASE), "neighborhood-pages-draft")
LIVE = os.path.join(BASE, "live-backup-2026-12-02", "neighborhoods")
OUT = os.path.join(BASE, "neighborhoods")

SITE = "https://chicagowindowsdoors.com"
PHONE_TEXT = "(312) 899-6643"
PHONE_HREF = "tel:+13128996643"

# Areas with a live page but no new page. Their menu entry is removed from the new pages.
REMOVED = ["morgan-park"]

# Pages for places outside the city of Chicago (used for the structured data only).
SUBURBS = {"evanston", "skokie", "lincolnwood", "morton-grove", "glenview", "northbrook",
           "des-plaines", "kenilworth", "highland-park", "lake-forest", "libertyville"}

# The closing call to action names the area. Two live pages name areas the new page
# no longer covers, so those two are set here. Every other page keeps its live wording.
CTA_AREA = {"chinatown": "Chinatown", "six-corners": "Six Corners"}

STYLE = """        <style>
        /* Neighborhood article layout. Kept in the page so the shared stylesheet does not change. */
        .neighborhood-hero .container, .nb-bloc .container { max-width: 800px; padding-left: 0; padding-right: 0; }
        .nb-article p { font-size: 18px; line-height: 1.8; color: #333333 !important; margin: 0 0 20px; }
        .nb-article p.nb-lead { font-size: 20px; line-height: 1.75; }
        .nb-article h2 { margin: 48px 0 24px; line-height: 1.3; }
        .nb-article a { color: #004469 !important; text-decoration: underline; text-underline-offset: 3px; }
        .nb-article a:hover, .nb-article a:focus { color: #002a42 !important; text-decoration: underline; }
        .nb-article a[href^="tel:"] { white-space: nowrap; }
        .nb-article .nb-card { height: auto; margin: 36px 0 12px; }
        .nb-article p.nb-card-title { font-size: 20px; line-height: 1.4; font-weight: 700; color: #004469 !important; margin: 0 0 20px; padding-bottom: 12px; border-bottom: 2px solid rgba(0,68,105,0.1); }
        .nb-article .checklist-modern { margin: 0; }
        .nb-article .checklist-modern li p { font-size: 16px; line-height: 1.5; margin: 0 0 10px; }
        .nb-article .checklist-modern li:last-child p { margin-bottom: 0; }
        @media (max-width: 767px) {
            .nb-article p.nb-lead { font-size: 18px; line-height: 1.8; }
            .nb-article h2 { margin-top: 36px; }
        }
        </style>
"""


class BuildError(Exception):
    pass


def read_draft(slug):
    raw = open(os.path.join(DRAFTS, slug + ".md"), encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.S)
    if not m:
        raise BuildError(slug + ": draft has no header block")
    meta = {}
    for line in m.group(1).splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip().strip('"')
    for key in ("slug", "area", "url", "title", "description", "h1", "subhead"):
        if not meta.get(key):
            raise BuildError("%s: draft header has no %s" % (slug, key))
    if meta["slug"] != slug or meta["url"] != "/neighborhoods/" + slug:
        raise BuildError(slug + ": slug and url in the draft header do not match the file name")
    return meta, m.group(2).strip()


def esc(text):
    return html.escape(text, quote=False)


def esc_attr(text):
    return html.escape(text, quote=True)


LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def inline(text, slug):
    """Turn one paragraph of draft text into HTML: links, escaping, and a tap-to-call phone link."""
    out = []
    pos = 0
    for m in LINK.finditer(text):
        out.append(plain(text[pos:m.start()]))
        label, href = m.group(1), m.group(2)
        if not href.startswith("/"):
            raise BuildError("%s: link is not site-relative: %s" % (slug, href))
        out.append('<a href="%s">%s</a>' % (esc_attr(href), esc(label)))
        pos = m.end()
    out.append(plain(text[pos:]))
    result = "".join(out)
    if "](" in result or "[" in result or "]" in result:
        raise BuildError("%s: leftover link markup in: %s" % (slug, text[:80]))
    return result


def plain(text):
    text = esc(text)
    return text.replace(PHONE_TEXT, '<a href="%s">%s</a>' % (PHONE_HREF, PHONE_TEXT))


def article(body, slug):
    """Build the content block from the draft body: lead, headings, paragraphs and the one checklist card."""
    blocks = [b.strip() for b in re.split(r"\n\s*\n", body) if b.strip()]
    pad = " " * 24
    lines = []
    seen_heading = False
    lead_done = False
    lists = 0
    i = 0
    while i < len(blocks):
        block = blocks[i]
        nxt = blocks[i + 1] if i + 1 < len(blocks) else ""
        if block.startswith("## "):
            if "\n" in block:
                raise BuildError(slug + ": heading spans more than one line")
            seen_heading = True
            lines.append("")
            lines.append('%s<h2 class="h2-style accent-heading">%s</h2>' % (pad, inline(block[3:].strip(), slug)))
        elif block.startswith("- "):
            raise BuildError(slug + ": list without a lead-in line before it")
        elif block.startswith("#") or block.startswith(">") or block.startswith("|"):
            raise BuildError(slug + ": unsupported block: " + block[:40])
        elif nxt.startswith("- "):
            if "\n" in block or not block.endswith(":") or "[" in block:
                raise BuildError(slug + ": unexpected lead-in before the list: " + block[:60])
            items = nxt.split("\n")
            if not all(item.startswith("- ") for item in items):
                raise BuildError(slug + ": list has a line that is not an item")
            lists += 1
            lines.append('%s<div class="content-card nb-card">' % pad)
            lines.append('%s    <p class="nb-card-title">%s</p>' % (pad, inline(block, slug)))
            lines.append('%s    <ul class="checklist-modern">' % pad)
            for item in items:
                lines.append('%s        <li><p>%s</p></li>' % (pad, inline(item[2:].strip(), slug)))
            lines.append('%s    </ul>' % pad)
            lines.append('%s</div>' % pad)
            i += 1
        else:
            if "\n" in block:
                raise BuildError(slug + ": paragraph spans more than one line: " + block[:40])
            if not seen_heading and not lead_done:
                lines.append('%s<p class="nb-lead">%s</p>' % (pad, inline(block, slug)))
                lead_done = True
            else:
                lines.append('%s<p>%s</p>' % (pad, inline(block, slug)))
        i += 1
    if lists != 1 or not lead_done:
        raise BuildError("%s: expected one list and an opening paragraph, found %d list(s)" % (slug, lists))
    head = [
        "            <!-- Article -->",
        '            <div class="bloc l-bloc nb-bloc">',
        '                <div class="container bloc-lg">',
        '                    <div class="nb-article">',
    ]
    tail = [
        "                    </div>",
        "                </div>",
        "            </div>",
        "",
        "",
    ]
    return "\n".join(head + lines + tail)


def structured_data(meta, slug):
    region = "IL" if slug in SUBURBS else "Chicago, IL"
    places = [{"@type": "Place", "name": "%s, %s" % (part.strip(), region)} for part in meta["area"].split(" / ")]
    page = SITE + meta["url"]
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Service",
                "name": meta["h1"],
                "description": meta["description"],
                "provider": {"@id": SITE + "/#business"},
                "areaServed": places[0] if len(places) == 1 else places,
                "serviceType": "Window and Door Replacement",
                "url": page,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
                    {"@type": "ListItem", "position": 2, "name": "Neighborhoods", "item": SITE + "/neighborhoods/"},
                    {"@type": "ListItem", "position": 3, "name": meta["area"], "item": page},
                ],
            },
        ],
    }
    text = json.dumps(data, indent=2, ensure_ascii=False)
    if "</" in text:
        raise BuildError(slug + ": structured data contains a closing tag")
    body = "\n".join("        " + line for line in text.split("\n"))
    return '<script type="application/ld+json">\n%s\n        </script>' % body


def menu_entries(slugs):
    """One menu entry per page, in the order the rest of the site uses (A to Z, ignoring a leading The)."""
    entries = [(slug, read_draft(slug)[0]["area"]) for slug in slugs]
    return sorted(entries, key=lambda e: re.sub(r"^The ", "", e[1]).lower())


def menu_block(entries):
    pad = " " * 44
    lines = ['%s<div class="dropdown-menu neighborhood-dropdown" aria-labelledby="neighborhoodsDropdown">' % pad]
    for slug, label in entries:
        lines.append('%s    <a class="dropdown-item" href="/neighborhoods/%s">%s</a>' % (pad, slug, esc(label)))
    lines.append("%s</div>" % pad)
    return "\n".join(lines)


MENU = r'[ \t]*<div class="dropdown-menu neighborhood-dropdown" aria-labelledby="neighborhoodsDropdown">.*?</div>'


def swap(pattern, repl, text, what, slug, flags=0):
    """Replace exactly one match, or stop."""
    found = re.findall(pattern, text, flags)
    if len(found) != 1:
        raise BuildError("%s: expected one %s in the live page, found %d" % (slug, what, len(found)))
    return re.sub(pattern, lambda m: repl(m) if callable(repl) else repl, text, count=1, flags=flags)


def build(slug, slugs, entries):
    meta, body = read_draft(slug)
    t = open(os.path.join(LIVE, slug + ".html"), encoding="utf-8").read()

    t = swap(r"<html>", '<html lang="en">', t, "html tag", slug)
    t = swap(r'<meta name="description" content="[^"]*">',
             '<meta name="description" content="%s">\n        <link rel="canonical" href="%s%s">'
             % (esc_attr(meta["description"]), SITE, meta["url"]), t, "meta description", slug)
    t = swap(r"[ \t]*<title>.*?</title>", STYLE + "        <title>%s</title>" % esc(meta["title"]), t, "title", slug)
    t = swap(r'<script type="application/ld\+json">.*?</script>', structured_data(meta, slug), t,
             "structured data block", slug, re.S)

    old_menu = re.findall(r'<a class="dropdown-item" href="/neighborhoods/([^"]+)">', t)
    if sorted(old_menu) != sorted(slugs + REMOVED):
        raise BuildError(slug + ": the live menu does not list the pages expected")
    t = swap(MENU, menu_block(entries), t, "Neighborhoods menu", slug, re.S)

    t = swap(r'(<p class="breadcrumb-bar"><a href="/">Home</a> &rsaquo; <a href="/neighborhoods/">Neighborhoods</a> &rsaquo; )[^<]*(</p>)',
             lambda m: m.group(1) + esc(meta["area"]) + m.group(2), t, "breadcrumb", slug)
    t = swap(r"<h1>.*?</h1>", "<h1>%s</h1>" % esc(meta["h1"]), t, "h1", slug)
    t = swap(r'<p class="hero-sub">.*?</p>', '<p class="hero-sub">%s</p>' % esc(meta["subhead"]), t, "banner line", slug)

    t = swap(r"[ \t]*<!-- Intro -->.*?(?=[ \t]*<!-- CTA -->)", article(body, slug), t, "content area", slug, re.S)

    if slug in CTA_AREA:
        t = swap(r"(<h2>Get a Free Estimate for Your )[^<]*( Property</h2>)",
                 lambda m: m.group(1) + esc(CTA_AREA[slug]) + m.group(2), t, "call to action heading", slug)
    # The closing sentence is the same on every live page. Each new page already ends with its own
    # invitation to call or write, so the repeated sentence is dropped and the heading and button stay.
    t = swap(r"[ \t]*<p>Contact Chicago Windows &amp; Doors today for a free, no-obligation estimate on your window or door project in [^<]*</p>\n",
             "", t, "call to action sentence", slug)

    if re.search(r"morgan-park|Beverly", t):
        raise BuildError(slug + ": the removed area is still mentioned")
    return t


def main():
    slugs = sorted(f[:-3] for f in os.listdir(DRAFTS)
                   if f.endswith(".md") and f not in ("README.md", "PAGE-INDEX.md"))
    live = sorted(f[:-5] for f in os.listdir(LIVE) if f.endswith(".html"))
    if sorted(slugs + REMOVED) != live:
        raise BuildError("drafts and live pages do not line up: %s" % sorted(set(slugs + REMOVED) ^ set(live)))
    os.makedirs(OUT, exist_ok=True)
    for old in os.listdir(OUT):
        if old.endswith(".html") and old[:-5] not in slugs:
            os.remove(os.path.join(OUT, old))
    entries = menu_entries(slugs)
    for slug in slugs:
        page = build(slug, slugs, entries)
        with open(os.path.join(OUT, slug + ".html"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(page)
    print("built %d pages in %s" % (len(slugs), os.path.relpath(OUT, os.path.dirname(BASE))))


if __name__ == "__main__":
    try:
        main()
    except BuildError as err:
        sys.exit("build stopped: %s" % err)
