# Neighborhood pages: draft rewrite

Status: **draft for review**. Nothing on chicagowindowsdoors.com has been changed.

This folder holds a rewrite of all 43 neighborhood pages on the site, from The Loop to Libertyville.

## Where to start

- **`preview.html`** shows every draft in one browsable page, with the title tag and meta description laid out as a search result. Open it in any browser.
- **`PAGE-INDEX.md`** lists every page with its title tag, main keyword, internal links, word count and uniqueness score.
- **The drafts themselves** are the `.md` files, one per page. Each file name matches the page's current address, so `lincoln-park.md` is the draft for `/neighborhoods/lincoln-park`.

## How each draft is laid out

The block at the top of each file holds the parts of the page that sit outside the body text.

| Field | Where it goes on the page |
|---|---|
| `title` | The title tag, shown as the blue link in search results |
| `description` | The meta description, shown under the link in search results |
| `h1` | The main heading in the banner |
| `subhead` | The line under the main heading |
| `primary_keyword`, `secondary_keywords` | Planning notes. They do not appear on the page |

Everything below that block is the body. Lines starting with `##` are subheadings, and text in `[square brackets](/followed-by-an-address)` is a link.

## What changed from the live pages

| | Live pages today | These drafts |
|---|---|---|
| Body length | 225 to 303 words, 261 on average | 524 to 624 words, 578 on average |
| Structure | One template: intro, two bullet lists, one paragraph | Sections written for each area, with their own headings |
| Audience | Commercial only on 41 of 43 pages | Homes, condo buildings and businesses, weighted by what each area is made of |
| Links in the text | One, to the contact page | Six or seven per page |
| Wording | Stock phrases repeated from page to page | No sentence appears on two pages |

## How the brief was met

**At least 500 words per page.** The shortest draft has 524 words of body text. Headings, the title tag and the meta description are not counted.

**90 percent different.** No two pages share more than 2.8 percent of their wording. Measured against all 42 other pages at once, the highest figure is 9.4 percent, so every page is more than 90 percent its own. The measure is strict: it counts any run of four words that also appears elsewhere, including unavoidable ones such as "window and door replacement". No full sentence is repeated anywhere.

**Humanized.** The copy is written in a plain first-person voice and built on details specific to each area: its housing stock, its streets, its landmark rules, its noise and weather. It avoids the usual signs of machine-written text, such as stock adjectives, "not just X but Y" constructions, slogans at the end of paragraphs, and dashes used as all-purpose connectors.

**Interlinking.** Every page links to three nearby neighborhood pages, the services page, the contact page and one relevant blog post. Most also link to the about page, the home page or the full neighborhood list. Every page is linked from at least two other neighborhood pages, and the anchor text describes the target instead of saying "click here". The link map is in `PAGE-INDEX.md`.

**SEO keywords.** Each page targets one main phrase, such as "window replacement Lincoln Park", and a handful of supporting ones. The main phrase or a close variant appears in the title tag, the main heading, the opening paragraph and the closing call to action. Supporting phrases cover the products you list on the site: double-hung, casement, bay, picture and slider windows, entry, patio, French and storm doors, storefront glass, and fire-rated hollow metal doors.

## Decisions to confirm

These are judgment calls. Each one is easy to reverse.

1. **Residential as well as commercial.** The live pages are titled "Commercial Windows & Doors in ..." almost everywhere, including places like Edgebrook and Beverly that are nearly all houses. Your home page and services page sell to homeowners, condo associations and businesses alike, so the drafts do the same. Every page keeps its storefront and commercial section. If you want these pages to stay commercial only, say so and the drafts can be re-cut.
2. **New title tags and meta descriptions.** They now lead with "window and door replacement" plus the place name. The word "commercial" has left most titles, though commercial terms remain in the text.
3. **No project claims.** The live pages say things like "we've installed storefronts on Halsted" for every neighborhood. Those could not be verified, so the drafts describe how you approach each kind of building and name no past jobs. Real examples would strengthen any page. One true sentence about an actual job is worth adding wherever you have one.
4. **Services mentioned.** Beyond the products on your home page, some drafts mention glass-only replacement for fogged units, sash replacement, storm windows and storm panels over art glass, sound-reducing laminated glass, security glass, automatic door operators, and preparing drawings for landmark review. All of these appear somewhere on the current site. Strike any you do not offer.
5. **Suburban permits.** Suburb pages say you check the village's requirements before ordering. They make no claim about what any village requires.
6. **Two malls left out.** The live Lincolnwood and Northbrook pages lean on Lincolnwood Town Center and Northbrook Court. Both are being redeveloped, so the drafts do not rely on them.

## Where the facts come from

**About your company.** Only what the live site already states: more than 25 years in business, over 5,000 projects, an A+ BBB rating, authorized dealer for Andersen, Pella, Marvin and JELD-WEN, installers who are employees and are trained by those manufacturers, a dedicated project manager and a final walkthrough, free in-person estimates, written proposals, commercial RFP replies within 48 hours, licensed, bonded and insured, manufacturer and workmanship warranties, the Washington Street office, weekday office hours, and the phone number. No prices, reviews, statistics or guarantees were added.

**About each area.** Street names, building types, dates, landmark and historic-district designations and local institutions were written from general knowledge and then checked against public sources. Please read the pages for the areas you know best. You will catch things no outside check can.

## What happens after you approve

The site's files are not in this repository, so these drafts cannot be published from here as they stand. Once the copy is approved, the next step is to turn each draft into a finished HTML page in the site's existing design, with the title tag, meta description and structured data updated to match, ready to upload.

Three unrelated things came up while reading the live site, in case they are useful:

- None of the pages has a canonical tag.
- There is no `sitemap.xml`, and `robots.txt` does not point to one.
- The neighborhood list in the site's menu calls one page "Chinatown / South Side" while the page's own data calls it "South Side / Chinatown / Bridgeport".

## The `tools` folder

You do not need these to review the drafts. They are here so the checks can be repeated after any edit.

- `tools/check_pages.py` checks word counts, links, title and description lengths, repeated sentences and shared wording.
- `tools/shared_phrases.py` lists the phrases that recur across the most pages.
- `tools/build_preview.py` rebuilds `preview.html` and `PAGE-INDEX.md`.
