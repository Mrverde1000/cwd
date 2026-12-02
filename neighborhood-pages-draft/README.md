# Neighborhood pages: draft rewrite

Status: **approved on 2 December 2026**. The finished pages built from these drafts are in [`../neighborhood-pages-final/`](../neighborhood-pages-final/), with upload steps. Nothing on chicagowindowsdoors.com has been changed yet.

This folder holds a rewrite of 42 of the 43 neighborhood pages on the site. The Beverly and Morgan Park page is left out because that area is outside your service zip codes.

## Where to start

- **`preview.html`** shows every draft in one browsable page, with the title tag and meta description laid out as a search result. Open it in any browser.
- **`PAGE-INDEX.md`** lists every page with its zip codes, title tag, main keyword, internal links, word count and uniqueness score.
- **The drafts themselves** are the `.md` files, one per page. Each file name matches the page's current address, so `lincoln-park.md` is the draft for `/neighborhoods/lincoln-park`.

## How each draft is laid out

The block at the top of each file holds the parts of the page that sit outside the body text.

| Field | Where it goes on the page |
|---|---|
| `title` | The title tag, shown as the blue link in search results |
| `description` | The meta description, shown under the link in search results |
| `h1` | The main heading in the banner |
| `subhead` | The line under the main heading |
| `zip_codes` | The zip codes you serve in that area, to be shown as a "Zip codes served" line next to the estimate button |
| `primary_keyword`, `secondary_keywords` | Planning notes. They do not appear on the page |

Everything below that block is the body. Lines starting with `##` are subheadings, and text in `[square brackets](/followed-by-an-address)` is a link.

## What changed from the live pages

| | Live pages today | These drafts |
|---|---|---|
| Body length | 225 to 303 words, 262 on average | 523 to 614 words, 575 on average |
| Structure | One template: intro, two bullet lists, one paragraph | Sections written for each area, with their own headings |
| Audience | Commercial only on 41 of the 43 live pages | Homes, condo buildings and businesses, weighted by what each area is made of |
| Links in the text | One, to the contact page | Six to eight per page |
| Wording | Stock phrases repeated from page to page | No sentence appears on two pages |
| Service area | Not stated | Each page lists the zip codes you cover there |

## How the brief was met

**At least 500 words per page.** The shortest draft has 523 words of body text. Headings, the title tag and the meta description are not counted.

**90 percent different.** No two pages share more than 3.2 percent of their wording. Measured against all 41 other pages at once, the highest figure is 9.7 percent, so every page is more than 90 percent its own. The measure is strict: it counts any run of four words that also appears elsewhere. What does repeat is mostly deliberate, such as the phone line, "more than 25 years" and the 48-hour reply promise for commercial bids, which should read the same everywhere. No full sentence is repeated on two pages.

**Humanized.** The copy is written in a plain first-person voice and built on details specific to each area: its housing stock, its streets, its landmark rules, its noise and weather. A separate style review then went through all the pages for the usual signs of machine-written text, such as stock adjectives, slogans at the end of paragraphs, headings written for effect and dashes used as all-purpose connectors, and its findings were applied.

**Interlinking.** Every page links to three nearby neighborhood pages, the services page, the contact page and one relevant blog post. Most also link to the about page, the home page or the full neighborhood list. Every page is linked from at least two other neighborhood pages. The link map is in `PAGE-INDEX.md`.

**SEO keywords.** Each page targets one main phrase, such as "window replacement Lincoln Park", and a handful of supporting ones. The main phrase or a close variant appears in the title tag, the main heading, the opening and the closing call to action. Supporting phrases cover the products you list on the site: double-hung, casement, bay, picture and slider windows, entry, patio, French and storm doors, storefront glass, and fire-rated hollow metal doors.

## Service area and zip codes

The covered zip codes come from the area question on your Calendly estimate form, read on December 1, 2026. Every draft was checked against that list.

- **Beverly and Morgan Park** (60643, 60655) is not on the list, so that page was dropped and the two pages that linked to it now link elsewhere. The live page and its entry in the site menu are still up. They should be removed, with the old address redirected to the neighborhood list.
- **Hyde Park and Kenwood** is limited to 60615. The draft covers Kenwood and Hyde Park north of 55th Street and says so. The university area south of 55th is 60637, which is not on the list.
- **Des Plaines** is limited to 60016. The draft covers downtown and the neighborhoods around it. The hotel and warehouse corridor near O'Hare that the live page is built around is 60018, which is not on the list, so it is gone.
- **Pilsen and Bridgeport** and **Lawndale** each lost one reference to a landmark that sits just outside the covered zip codes.

Two entries on the Calendly list look like typing slips: 60057, which is not a Chicago-area zip code and was probably meant to be 60657, and 60648, the old Niles code that 60714 replaced.

The list also covers places that have no page on the site yet. Each would be a natural new page: Wilmette, Winnetka and Northfield, Glencoe, Deerfield, Park Ridge, Niles, Harwood Heights and Norridge, Elmwood Park, and in the city Lincoln Square, Irving Park, Avondale, Roscoe Village, Dunning, and West Town with Ukrainian Village.

## Decisions to confirm

These are judgment calls. Each one is easy to reverse.

1. **Residential as well as commercial.** The live pages are titled "Commercial Windows & Doors in ..." almost everywhere, including places like Edgebrook that are nearly all houses. Your home page and services page sell to homeowners, condo associations and businesses alike, so the drafts do the same. Every page keeps its storefront and commercial section. If you want these pages to stay commercial only, say so and the drafts can be re-cut.
2. **New title tags and meta descriptions.** They now lead with "window and door replacement" plus the place name. The word "commercial" has left most titles, though commercial terms remain in the text.
3. **No project claims.** The live pages say things like "we've installed storefronts on Halsted" for every neighborhood. Those could not be verified, so the drafts describe how you approach each kind of building and name no past jobs. One true sentence about an actual job is worth adding wherever you have one.
4. **Services mentioned.** Beyond the products on your home page, some drafts mention glass-only replacement for fogged units, sash replacement, storm windows and storm panels over art glass, sound-reducing laminated glass, security glass, automatic door operators, and preparing drawings for landmark review. All of these appear somewhere on the current site. Strike any you do not offer.
5. **Suburban permits.** Suburb pages say you check the village's requirements before ordering. They make no claim about what any village requires.
6. **Two malls left out.** The live Lincolnwood and Northbrook pages lean on Lincolnwood Town Center and Northbrook Court. Both are being redeveloped, so the drafts do not rely on them.
7. **No energy code figure.** The drafts say you specify to the energy code in force and give no U-factor number. See the note about the services page below.

## Where the facts come from

**About your company.** Only what the live site already states: more than 25 years in business, over 5,000 projects, an A+ BBB rating, authorized dealer for Andersen, Pella, Marvin and JELD-WEN, installers who are employees and are trained by those manufacturers, a dedicated project manager and a final walkthrough, free in-person estimates, written proposals, commercial RFP replies within 48 hours, licensed, bonded and insured, manufacturer and workmanship warranties, the Washington Street office, weekday office hours, and the phone number. No prices, reviews, statistics or guarantees were added.

**About each area.** Street names, building types, dates, landmark and historic-district designations and local institutions were written from general knowledge. Three separate fact-checking passes then compared every page against public sources, and their corrections were applied. Please still read the pages for the areas you know best. You will catch things no outside check can.

## What happens after you approve

The site's files are not in this repository, so these drafts cannot be published from here as they stand. The copy was approved on 2 December 2026, and each draft has been turned into a finished HTML page in the site's existing design, with the title tag, meta description and structured data updated to match. Those pages, a backup of the live pages and the upload steps are in [`../neighborhood-pages-final/`](../neighborhood-pages-final/).

A few unrelated things came up while reading the live site, in case they are useful:

- The services page says windows here need a U-factor of 0.30 or lower under the Illinois Energy Conservation Code. The state adopted a newer base code that took effect on November 30, 2025, and Chicago enforces its own energy code, so that figure is worth checking.
- None of the pages has a canonical tag.
- There is no `sitemap.xml`, and `robots.txt` does not point to one.
- The site menu calls one page "Chinatown / South Side" while the page's own data calls it "South Side / Chinatown / Bridgeport".

## The `tools` folder

You do not need these to review the drafts. They are here so the checks can be repeated after any edit.

- `tools/check_pages.py` checks word counts, links, zip codes, title and description lengths, repeated sentences and shared wording.
- `tools/shared_phrases.py` lists the phrases that recur across the most pages.
- `tools/build_preview.py` rebuilds `preview.html` and `PAGE-INDEX.md`.
