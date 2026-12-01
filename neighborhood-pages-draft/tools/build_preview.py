#!/usr/bin/env python3
"""Builds preview.html and PAGE-INDEX.md from the page drafts.

Run from the neighborhood-pages-draft folder:  python3 tools/build_preview.py

preview.html is a single self-contained file for reading the drafts in a browser.
PAGE-INDEX.md lists every page with its title tag, keyword, links and check results.
Both are generated. Edit the .md drafts, then run this again.
"""
import glob
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_pages import ROOT, parse, plain, shingles, words  # noqa: E402

SITE = "https://chicagowindowsdoors.com"
GROUPS = [
    ("Downtown", ["loop", "south-loop", "west-loop", "river-north", "streeterville", "near-north-side"]),
    ("North Side", ["lincoln-park", "lakeview", "north-center", "uptown", "edgewater", "rogers-park",
                    "west-ridge", "west-rogers-park"]),
    ("Northwest Side", ["logan-square", "wicker-park", "goose-island", "albany-park", "portage-park",
                        "six-corners", "jefferson-park", "norwood-park", "edison-park", "edgebrook"]),
    ("West and South Sides", ["near-west-side", "lawndale", "pilsen", "chinatown", "bronzeville",
                              "hyde-park", "brighton-park"]),
    ("Suburbs", ["evanston", "skokie", "lincolnwood", "morton-grove", "glenview", "northbrook",
                 "des-plaines", "kenilworth", "highland-park", "lake-forest", "libertyville"]),
]


def inline(text):
    """Escape text and turn [anchor](url) into links."""
    out, pos = [], 0
    for m in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", text):
        out.append(html.escape(text[pos:m.start()], quote=False))
        anchor, url = m.group(1), m.group(2)
        if url.startswith("/neighborhoods/") and url != "/neighborhoods/":
            slug = url[len("/neighborhoods/"):]
            out.append('<a class="hood" href="#%s" data-slug="%s">%s</a>' % (slug, slug, html.escape(anchor, quote=False)))
        else:
            out.append('<a class="site" href="%s%s" target="_blank" rel="noopener">%s</a>'
                       % (SITE, html.escape(url), html.escape(anchor, quote=False)))
        pos = m.end()
    out.append(html.escape(text[pos:], quote=False))
    return "".join(out)


def to_html(body):
    blocks, items = [], []

    def flush():
        if items:
            blocks.append("<ul>" + "".join("<li>%s</li>" % i for i in items) + "</ul>")
            items.clear()

    for line in body.splitlines():
        s = line.strip()
        if not s:
            flush()
            continue
        if s.startswith("### "):
            flush()
            blocks.append("<h3>%s</h3>" % inline(s[4:]))
        elif s.startswith("## "):
            flush()
            blocks.append("<h2>%s</h2>" % inline(s[3:]))
        elif s.startswith("- "):
            items.append(inline(s[2:]))
        else:
            flush()
            blocks.append("<p>%s</p>" % inline(s))
    flush()
    return "\n".join(blocks)


def load():
    pages = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "*.md"))):
        if os.path.basename(f).upper() in ("README.MD", "PAGE-INDEX.MD"):
            continue
        meta, body = parse(f)
        pages[meta["slug"]] = (meta, body)
    sh = {s: shingles(plain(b), 4) for s, (m, b) in pages.items()}
    data = []
    for slug, (meta, body) in pages.items():
        others = set()
        worst = (0.0, "")
        for o in sh:
            if o == slug:
                continue
            others |= sh[o]
            c = len(sh[slug] & sh[o]) / max(1, len(sh[slug]))
            if c > worst[0]:
                worst = (c, o)
        links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", body)
        data.append({
            "slug": slug, "area": meta["area"], "url": meta["url"], "title": meta["title"],
            "description": meta["description"], "h1": meta["h1"], "subhead": meta["subhead"],
            "primary": meta["primary_keyword"], "secondary": meta["secondary_keywords"], "zips": meta.get("zip_codes", ""),
            "words": len(words(plain(body))),
            "shared_all": round(100 * len(sh[slug] & others) / max(1, len(sh[slug])), 1),
            "shared_pair": round(100 * worst[0], 1), "closest": worst[1],
            "hoods": [u[len("/neighborhoods/"):] for a, u in links if u.startswith("/neighborhoods/") and u != "/neighborhoods/"],
            "blog": [u for a, u in links if u.startswith("/blog/")],
            "links": len(links), "html": to_html(body),
        })
    order = [s for _, g in GROUPS for s in g]
    data.sort(key=lambda d: order.index(d["slug"]) if d["slug"] in order else 999)
    return data


CSS = """
:root{--bg:#f6f5f1;--panel:#ffffff;--ink:#1d2327;--muted:#5d666d;--line:#dcd9d0;--accent:#0b5cad;--accent-ink:#ffffff;
--soft:#eef3f8;--good:#1f7a4d;--serp-title:#1a0dab;--serp-url:#1e6b34;--code:#f1efe8}
@media (prefers-color-scheme:dark){:root{--bg:#14171a;--panel:#1c2024;--ink:#e7e9ea;--muted:#9aa3a9;--line:#30363b;
--accent:#6fb1f5;--accent-ink:#0d1114;--soft:#222a31;--good:#63c794;--serp-title:#8ab4f8;--serp-url:#7fcf97;--code:#252a2f}}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
a{color:var(--accent)}
.wrap{display:grid;grid-template-columns:290px minmax(0,1fr);min-height:100vh}
nav{border-right:1px solid var(--line);background:var(--panel);padding:20px 14px 40px;position:sticky;top:0;height:100vh;overflow:auto}
nav h1{font-size:15px;line-height:1.3;margin:0 6px 2px}
nav .sub{color:var(--muted);font-size:13px;margin:0 6px 14px}
nav input{width:100%;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit;font-size:14px;margin-bottom:10px}
nav .grp{font-size:11px;letter-spacing:.07em;text-transform:uppercase;color:var(--muted);margin:16px 6px 4px}
nav a.item{display:flex;justify-content:space-between;gap:8px;padding:6px 8px;border-radius:7px;color:var(--ink);text-decoration:none;font-size:14px}
nav a.item:hover{background:var(--soft)}
nav a.item.on{background:var(--accent);color:var(--accent-ink)}
nav a.item span{color:var(--muted);font-size:12px;font-variant-numeric:tabular-nums}
nav a.item.on span{color:inherit;opacity:.85}
main{padding:28px clamp(16px,4vw,56px) 80px;max-width:980px;min-width:0}
.mobile{display:none}
.kicker{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin:0 0 6px;overflow-wrap:anywhere}
h2.page{font-size:clamp(24px,3.4vw,34px);line-height:1.2;margin:0 0 6px}
.subhead{color:var(--muted);font-size:18px;margin:0 0 20px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin:0 0 18px}
.card h3{margin:0 0 10px;font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);font-weight:600}
.serp .u{color:var(--serp-url);font-size:13px;word-break:break-all}
.serp .t{color:var(--serp-title);font-size:20px;line-height:1.3;margin:2px 0 4px}
.serp .d{color:var(--muted);font-size:14px;line-height:1.5}
.meta{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-top:14px}
.meta div{background:var(--soft);border-radius:8px;padding:8px 10px;font-size:13px;color:var(--muted)}
.meta b{display:block;color:var(--ink);font-size:16px;font-variant-numeric:tabular-nums}
.kw{font-size:14px;color:var(--muted);margin:10px 0 0}.kw b{color:var(--ink);font-weight:600}
article{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:26px clamp(18px,3.5vw,44px) 30px}
article h2{font-size:22px;line-height:1.3;margin:30px 0 8px}
article h2:first-child{margin-top:0}
article p,article li{max-width:70ch}
article p{margin:0 0 14px}article ul{margin:0 0 16px;padding-left:22px}article li{margin:3px 0}
article a.hood{background:var(--soft);border-radius:4px;padding:0 3px;text-decoration:none;border-bottom:1px solid var(--accent)}
article a.site{text-decoration:underline;text-underline-offset:2px}
.pager{display:flex;justify-content:space-between;gap:12px;margin-top:18px}
.pager a{flex:1;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 14px;text-decoration:none;font-size:14px}
.pager a small{display:block;color:var(--muted)}.pager a:last-child{text-align:right}
table{width:100%;border-collapse:collapse;font-size:14px}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:12px;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);font-weight:600}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.scroll{overflow-x:auto}
.lead{font-size:17px;max-width:70ch}.note{color:var(--muted);font-size:14px;max-width:72ch}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:18px 0}
.stats div{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px;color:var(--muted);font-size:13px}
.stats b{display:block;font-size:26px;line-height:1.2;color:var(--ink);font-variant-numeric:tabular-nums}
.legend{font-size:13px;color:var(--muted);margin:10px 0 0}
@media (max-width:860px){.wrap{display:block}nav{display:none}.mobile{display:block;position:sticky;top:0;z-index:5;background:var(--bg);padding:10px 16px;border-bottom:1px solid var(--line)}
.mobile select{width:100%;padding:10px;border-radius:8px;border:1px solid var(--line);background:var(--panel);color:var(--ink);font:inherit}
main{padding-top:18px}}
@media print{nav,.mobile,.pager{display:none}.wrap{display:block}body{background:#fff}}
"""

JS = """
const D = JSON.parse(document.getElementById('data').textContent);
const bySlug = Object.fromEntries(D.pages.map(p => [p.slug, p]));
const order = D.pages.map(p => p.slug);
const main = document.getElementById('main');
const esc = s => s.replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function overview(){
  const rows = D.pages.map(p => `<tr><td><a href="#${p.slug}">${esc(p.area)}</a></td><td>${esc(p.title)}</td>`+
    `<td class="n">${p.words}</td><td class="n">${p.shared_all}%</td><td class="n">${p.shared_pair}%</td><td class="n">${p.links}</td></tr>`).join('');
  const w = D.pages.map(p => p.words), sa = D.pages.map(p => p.shared_all), sp = D.pages.map(p => p.shared_pair);
  main.innerHTML = `<p class="kicker">Draft for review</p><h2 class="page">Neighborhood pages, rewritten</h2>
  <p class="lead">${D.pages.length} pages for chicagowindowsdoors.com. Pick a neighborhood from the list to read its draft. Nothing on the live site has changed.</p>
  <div class="stats"><div><b>${D.pages.length}</b>pages drafted</div><div><b>${Math.min(...w)} to ${Math.max(...w)}</b>words per page, body text only</div>
  <div><b>${Math.max(...sp)}%</b>most wording any two pages share</div><div><b>${Math.max(...sa)}%</b>most wording a page shares with all others combined</div></div>
  <p class="note">Word counts leave out headings, the title tag and the meta description. The sharing figures count four-word phrases that also appear on another page. Shaded links in a draft jump to that neighborhood's draft here. Underlined links open the live site.</p>
  <div class="card"><h3>All pages</h3><div class="scroll"><table><thead><tr><th>Area</th><th>Title tag</th><th class="n">Words</th><th class="n">Shared, all pages</th><th class="n">Shared, closest page</th><th class="n">Links</th></tr></thead><tbody>${rows}</tbody></table></div></div>`;
}
function page(slug){
  const p = bySlug[slug], i = order.indexOf(slug);
  const prev = bySlug[order[(i - 1 + order.length) % order.length]], next = bySlug[order[(i + 1) % order.length]];
  main.innerHTML = `<p class="kicker">${esc(p.group)} &middot; chicagowindowsdoors.com${esc(p.url)}</p>
  <h2 class="page">${esc(p.h1)}</h2><p class="subhead">${esc(p.subhead)}</p>
  <div class="card serp"><h3>How it would look in search results</h3><div class="u">https://chicagowindowsdoors.com${esc(p.url)}</div>
  <div class="t">${esc(p.title)}</div><div class="d">${esc(p.description)}</div>
  <div class="meta"><div><b>${p.words}</b>body words</div><div><b>${p.title.length}</b>title characters</div><div><b>${p.description.length}</b>description characters</div>
  <div><b>${p.shared_all}%</b>shared with other pages</div><div><b>${p.links}</b>internal links</div></div>
  <p class="kw"><b>Zip codes served:</b> ${esc(p.zips)}<br><b>Main keyword:</b> ${esc(p.primary)}<br><b>Supporting keywords:</b> ${esc(p.secondary)}</p></div>
  <article>${p.html}</article>
  <div class="pager"><a href="#${prev.slug}"><small>Previous</small>${esc(prev.area)}</a><a href="#${next.slug}"><small>Next</small>${esc(next.area)}</a></div>`;
}
function route(){
  const slug = location.hash.slice(1);
  if (bySlug[slug]) page(slug); else overview();
  document.querySelectorAll('nav a.item').forEach(a => a.classList.toggle('on', a.dataset.slug === slug || (!bySlug[slug] && a.dataset.slug === '')));
  const sel = document.getElementById('sel'); if (sel) sel.value = bySlug[slug] ? slug : '';
  window.scrollTo(0, 0);
}
window.addEventListener('hashchange', route);
document.getElementById('sel').addEventListener('change', e => { location.hash = e.target.value; });
document.getElementById('q').addEventListener('input', e => {
  const q = e.target.value.trim().toLowerCase();
  document.querySelectorAll('nav a.item').forEach(a => { a.style.display = !q || a.textContent.toLowerCase().includes(q) ? '' : 'none'; });
});
route();
"""


def build_html(data):
    group_of = {s: g for g, ss in GROUPS for s in ss}
    for d in data:
        d["group"] = group_of.get(d["slug"], "")
    nav = ['<a class="item" data-slug="" href="#">Overview and checks</a>']
    opts = ['<option value="">Overview and checks</option>']
    for g, slugs in GROUPS:
        nav.append('<div class="grp">%s</div>' % html.escape(g))
        opts.append('<optgroup label="%s">' % html.escape(g))
        for s in slugs:
            d = next((x for x in data if x["slug"] == s), None)
            if not d:
                continue
            nav.append('<a class="item" data-slug="%s" href="#%s">%s <span>%d</span></a>' % (s, s, html.escape(d["area"]), d["words"]))
            opts.append('<option value="%s">%s</option>' % (s, html.escape(d["area"])))
        opts.append("</optgroup>")
    payload = json.dumps({"pages": data}, ensure_ascii=False).replace("</", "<\\/")
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Neighborhood pages draft</title><style>%s</style></head><body>
<div class="mobile"><select id="sel" aria-label="Choose a page">%s</select></div>
<div class="wrap"><nav aria-label="Pages"><h1>Neighborhood pages</h1><p class="sub">Draft for review</p>
<input id="q" type="search" placeholder="Filter neighborhoods" aria-label="Filter neighborhoods">%s</nav>
<main id="main"></main></div>
<script id="data" type="application/json">%s</script><script>%s</script></body></html>
""" % (CSS, "".join(opts), "".join(nav), payload, JS)


def build_index(data):
    by = {d["slug"]: d for d in data}
    w = [d["words"] for d in data]
    out = ["# Page index", "",
           "Generated by `tools/build_preview.py`. Do not edit by hand.", "",
           "%d pages. Body text runs from %d to %d words per page, %d words in total. "
           "No two pages share more than %.1f%% of their four-word phrases, and no page shares more than %.1f%% "
           "with all the other pages combined." % (len(data), min(w), max(w), sum(w),
                                                max(d["shared_pair"] for d in data), max(d["shared_all"] for d in data)), ""]
    out += ["## Titles, keywords and checks", "",
            "| Page | Zip codes served | Title tag | Main keyword | Words | Shared with all other pages | Closest page |",
            "|---|---|---|---|---:|---:|---|"]
    for d in data:
        out.append("| [%s](%s.md) | %s | %s | %s | %d | %.1f%% | %s, %.1f%% |" % (
            d["area"], d["slug"], d["zips"], d["title"].replace("|", "\\|"), d["primary"], d["words"], d["shared_all"],
            by[d["closest"]]["area"] if d["closest"] in by else "", d["shared_pair"]))
    inbound = {d["slug"]: [] for d in data}
    for d in data:
        for h in d["hoods"]:
            if h in inbound and d["slug"] not in inbound[h]:
                inbound[h].append(d["slug"])
    out += ["", "## Internal links", "",
            "Every page also links to the services page, the contact page and one blog post. "
            "Most link to the about page, the home page or the full neighborhood list as well.", "",
            "| Page | Links out to | Linked from | Blog post |", "|---|---|---|---|"]
    for d in data:
        blog = ", ".join(u.rstrip("/").split("/")[-1].replace("-", " ") for u in d["blog"])
        out.append("| %s | %s | %s | %s |" % (
            d["area"], ", ".join(by[h]["area"] for h in dict.fromkeys(d["hoods"]) if h in by),
            ", ".join(by[h]["area"] for h in inbound[d["slug"]]), blog))
    out += ["", "## Meta descriptions", "", "| Page | Characters | Meta description |", "|---|---:|---|"]
    for d in data:
        out.append("| %s | %d | %s |" % (d["area"], len(d["description"]), d["description"].replace("|", "\\|")))
    return "\n".join(out) + "\n"


def main():
    data = load()
    open(os.path.join(ROOT, "preview.html"), "w", encoding="utf-8").write(build_html(data))
    open(os.path.join(ROOT, "PAGE-INDEX.md"), "w", encoding="utf-8").write(build_index(data))
    print("wrote preview.html and PAGE-INDEX.md for", len(data), "pages")


if __name__ == "__main__":
    main()
