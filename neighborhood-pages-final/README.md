# Neighborhood pages, ready to upload

These are the 42 rewritten neighborhood pages as finished HTML, built in the live site's own template and tested. **They are not on the server yet.** The Claude session that built them runs in the cloud and can only load the public website. It cannot open SSH, FTP or the Plesk panel, so it has no way to use a server login. The upload has to be done in Plesk, over SSH, or by Claude running on a computer that has server access.

## What is in this folder

| Item | What it is |
| --- | --- |
| `neighborhoods-upload.zip` | The 42 new pages, ready to unpack into the site's `neighborhoods` folder |
| `neighborhoods/` | The same 42 pages as separate files |
| `live-backup-2026-12-02.zip` | The 43 pages as they were on the live site on 2 December 2026, for undoing the change |
| `live-backup-2026-12-02/` | The same backup as separate files, plus the neighborhoods index page |
| `tools/` | The scripts that build, check and pack the pages |

## How to put the pages on the server

There are two ways. Use whichever you are more comfortable with.

### In Plesk

1. Open **Files** for chicagowindowsdoors.com and go to `httpdocs/neighborhoods`. You should see `loop.html`, `evanston.html` and the other pages there. If the folder looks different, stop there, because the zip is made for that layout.
2. Make a backup on the server: select all the files, click **Add to Archive** and give the archive a name.
3. Click **Upload** and choose `neighborhoods-upload.zip`.
4. Tick the box next to the uploaded zip, click **Extract Files**, tick **Replace existing files** and confirm.
5. Delete `neighborhoods-upload.zip` from the folder.

Then open one or two pages, for example https://chicagowindowsdoors.com/neighborhoods/loop. If the old version still shows, reload the page.

Plesk describes these File Manager steps in [Uploading Content with File Manager](https://docs.plesk.com/en-US/obsidian/administrator-guide/website-management/websites-and-domains/website-content/uploading-content-with-file-manager.74105/).

### Over SSH

If you have SSH access to the server, one command does the same job. The server downloads the tested zip straight from this repository, checks that it arrived intact, saves a backup of the current pages in your home folder, and replaces the 42 files.

```bash
cd /var/www/vhosts/chicagowindowsdoors.com/httpdocs/neighborhoods \
  && tar czf ~/neighborhoods-backup-$(date +%F).tar.gz *.html \
  && curl -fsSL -o /tmp/neighborhoods-upload.zip https://raw.githubusercontent.com/Mrverde1000/cwd/81ec493f3c9fd9513927059cd0eb1bf512a8ba4a/neighborhood-pages-final/neighborhoods-upload.zip \
  && echo "7c4fc12387f052494b9d6e809ac824fee0328360861924e077af7997583ef428  /tmp/neighborhoods-upload.zip" | sha256sum -c - \
  && unzip -o /tmp/neighborhoods-upload.zip \
  && chown --reference=morgan-park.html *.html \
  && rm /tmp/neighborhoods-upload.zip
```

The command stops at the first step that fails. If the very first step fails, the site's folder is somewhere else on your server and nothing has been changed. The download address and the checksum are pinned to the tested build, so they need updating if the pages are rebuilt.

### After either way

The file names and page addresses do not change, so nothing else on the site has to be updated for the new pages to work.

## How to undo it

In Plesk, upload `live-backup-2026-12-02.zip` to the same folder and extract it the same way, with **Replace existing files** ticked. That puts back all 43 pages exactly as they were.

Over SSH, go to the same folder and unpack the backup the command made, using the date in its file name:

```bash
cd /var/www/vhosts/chicagowindowsdoors.com/httpdocs/neighborhoods && tar xzf ~/neighborhoods-backup-2026-12-04.tar.gz
```

## What changes on each page

- **Title, meta description, banner heading and banner line** come from the approved draft.
- **The content** between the banner and the closing button band is replaced with the new text. Headings use the site's existing heading style, and the list of services uses the site's existing checklist card.
- **Links in the text** are navy and underlined. The site's stylesheet makes every link black with no underline, which would have hidden them. The phone number is a tap-to-call link.
- **A short style block in each page** sets the text column to 800 pixels wide and lines the banner up with it. The shared stylesheet is not touched, so no other page is affected.
- **A canonical address** is added to each page, and the page language is declared.
- **The structured data** (the description search engines read) is rewritten to match the new page. The old data named some suburbs as parts of Chicago, for example "Skokie, Chicago".
- **The Neighborhoods menu** is the same on all 42 pages and matches the menu on the rest of the site, without Morgan Park / Beverly. On the live site, 30 of these pages carry an older version of the menu with different names for the Chinatown and Six Corners pages.
- **The closing button band** keeps its heading and button. The sentence under the heading, which was the same on every page, is removed, because each new page already ends with its own invitation to call or write. The headings on the Chinatown and Six Corners pages now name only those areas.

## What stays the same

The header, logo, footer, tracking code, stylesheets, scripts, file names and addresses. `tools/check_built_pages.py` compares each new page with its live page and fails if anything outside the list above is different.

## Checks run on the built pages

| Check | Result |
| --- | --- |
| Text matches the approved draft word for word | 42 of 42 pages |
| Body text per page | 523 to 614 words |
| Wording a page shares with all other pages, counting banner, headings and body | 9.7% at most |
| Wording any two pages share | 3.2% at most |
| Internal links that load on the live site | 90 of 90 |
| Layout at phone, tablet, desktop and wide-screen widths | 168 renders, no problems |
| Template outside the changed parts identical to the live page | 42 of 42 pages |

Shared wording is counted on the page's own content. If the closing button band is counted too, eight pages come out between 10.2% and 10.7%, because its heading follows the same pattern on every page, as the menu and footer do.

## Things noticed on the live site and left alone

- **Morgan Park / Beverly.** The old page is not replaced or removed by this upload, so it stays live at `/neighborhoods/morgan-park`. The home, services, about, contact, privacy and neighborhoods index pages still list it in their menus, and the index page still shows it. Those pages were outside this job.
- **X conversion tracking code.** 14 of the live neighborhood pages do not have it: Chinatown, Edgewater, Hyde Park, Libertyville, Lincoln Park, Lincolnwood, Logan Square, Morton Grove, Near North Side, Near West Side, North Center, Northbrook, South Loop and West Ridge. The Uptown page has it twice. Each new page keeps exactly what its live page has.
- **The neighborhoods index page** still describes each area with its old one-line summary.

## Rebuilding

The pages are generated, so edit the drafts in `../neighborhood-pages-draft/` and run:

```
python3 tools/build_pages.py
python3 tools/check_built_pages.py
python3 tools/make_zips.py
```

`build_pages.py` reads each draft and the matching file in `live-backup-2026-12-02/neighborhoods/`, and stops with an error if a live page does not have the structure it expects.
