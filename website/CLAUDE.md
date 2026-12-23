# The Builder's Arms website: handover for Claude Code

Read this first. It's everything from the earlier Claude chats (Nov to Dec 2026), so you don't need to ask the owner to explain it all again.

---

## 1. The business

| | |
|---|---|
| Name | The Builder's Arms (apostrophe before the s, matching the pub sign, the logo and the printed menu. Changed from "Builders'" on 23 Dec 2026, see section 12) |
| What it is | A Desi gastropub: sizzling mixed grills, homemade Punjabi curries, Indo-Chinese, a proper bar, live sport, beer garden, function room |
| Address | 36 Derry St, Wolverhampton WV2 1EY |
| Phone | 01902 352027 (`tel:01902352027`, schema `+441902352027`) |
| Facebook | https://www.facebook.com/thebuildersarmswolves/ |
| Messenger | https://m.me/thebuildersarmswolves |
| Instagram | https://www.instagram.com/thebuildersarm/ (confirmed by the owner, note there's **no "s"** and it's not the same handle as Facebook) |
| Website | https://www.thebuildersarms.com |
| Brand | Navy and gold, everyday. Christmas adds pine green, claret and gold foil |

Booking is by **phone or Messenger only**. There's no online booking system, no ordering and no forms. Every call to action on the site goes to a call, Messenger or Google Maps directions.

### Normal opening hours (pub and kitchen open together)
| Day | Hours |
|---|---|
| Mon to Thu | 4pm to 10pm |
| Friday | 3pm to 10:30pm |
| Saturday | 2pm to 10:30pm |
| Sunday | 2pm to 10pm |

### Festive hours 2026 (the card is Christmas only, but both builds know these hours)
| Day | Hours |
|---|---|
| Christmas Eve, Thu 24 Dec | Open from 3pm |
| Christmas Day, Fri 25 Dec | 11:30am to 4pm. **Drinks only, kitchen closed** |
| Boxing Day, Sat 26 Dec | Open from 12pm |
| Bank Holiday Mon 28 Dec | Open from 2pm |
| New Year's Eve, Thu 31 Dec | Open from 3pm |
| New Year's Day, Fri 1 Jan | Open from 2pm |

The pub and the kitchen open at the same time on all of these days except Christmas Day.

---

## 2. Working with the owner (Ritiz)

- **Tone:** talk like a mate, not a corporate assistant. Casual, swearing is fine. Keep it simple.
- **No em dashes. Ever.** Not in chat, not in website copy, not in files. Use commas, full stops, colons or "to" (e.g. "4pm to 10pm"). Note: the site displays hour ranges with an **en dash** ("4pm – 10pm") and that's fine. Never use a long em dash.
- **Be honest.** Challenge bad ideas and call out anything that won't work. Don't just agree. If something on the site is weak, say so and fix it.
- He usually checks the site **on his phone first**. Most customers will see it on a phone too, so phone quality matters as much as desktop.
- He's on **Windows**. His files are in `C:\Users\Ritiz\Downloads\The Builders Arms Website\`, and the organised folder is `...\Content for site\` (see section 9).
- He sends menu changes as photos with handwriting on them. Expect spelling slips in his messages ("chilly", "maslas", "daar"). Use the correct spelling on the site, but ask if the meaning is unclear.

---

## 3. Live site and deploying

- Hosted on **Netlify**, deployed by **drag and drop**: Netlify dashboard, open the site, Deploys, then drag the built folder onto the page. There's no Git or CI connected to Netlify (as of Dec 2026). He was planning to upgrade to Netlify paid.
- What to drag: a folder containing `index.html`, `assets/`, `netlify.toml`, `robots.txt` and `sitemap.xml`. That's exactly what `dist/christmas/` or `dist/everyday/` is after a build, as long as `assets` is a **real folder, not a symlink** (see section 5).
- **Two versions of the same site:**
  - **Christmas:** live from 1 December 2026.
  - **Everyday:** goes back up in January.
- **Switch back to the everyday site on or after 2 January.** Since 23 Dec 2026 the everyday build also knows the festive hours, so its hours are right whichever day you switch.
- `netlify.toml` sets cache headers:
  - `/assets/*`: 30 days.
  - Fonts: 1 year, immutable.
  - `index.html`: no cache.
  - **If you replace a photo or video, give the new file a new name** so it isn't served from cache.

---

## 4. Project layout

```
builders-arms-website/
├── CLAUDE.md               ← this file
├── build.py                ← the generator, plus ALL the content data (menu, hours, festive hours, links)
├── src/
│   ├── styles.css          ← base styles (both versions)
│   ├── app.js              ← base JS: nav, menu tabs, lightbox, lazy video, "open now" status, reveals
│   ├── xmas.css            ← Christmas theme CSS (has placeholders, see section 7)
│   ├── xmas.js             ← Christmas JS: curtain intro, countdown, snow
│   ├── xmas_parts.py       ← Christmas SVG/HTML builders: garland, baubles, bokeh, intro, invite corners, textures
│   ├── video_dims.json     ← width/height of every video (used for tall vs wide layout)
│   └── netlify.toml        ← stray copy, unused. The real one is at the root
├── assets/                 ← photos, videos (.mp4), posters/ (video poster jpgs), fonts/, logos, favicons, og.jpg
├── netlify.toml, robots.txt, sitemap.xml   ← copied into each build
├── release/                ← ready-to-upload zips from `build.py --zip` (generated, not in Git)
├── tools/                  ← check.js (main checks, both builds) plus older Playwright scripts (shoot.py, phone.py, interact.py)
├── menu/                   ← the FINAL menu PDF (source of truth) + plain-text copy of the menu as shown on site
└── dist/                   ← build output (generated, don't hand-edit)
    ├── everyday/index.html
    └── christmas/index.html
```

Everything is **one self-contained `index.html` per version**: CSS and JS are inlined, icons are an inline SVG sprite, and fonts are self-hosted woff2. There are no frameworks and nothing to npm install. The only outside links are to Facebook, Instagram, Messenger and Google Maps.

---

## 5. Building

```bash
python build.py          # Windows: py build.py   (Python 3.8+, standard library only)
```

Output:
```
everyday 110 KB | menu items: 114
christmas 184 KB | menu items: 114
```

- It writes `dist/everyday/index.html` and `dist/christmas/index.html` and copies in netlify.toml, robots.txt and sitemap.xml.
- `dist/<theme>/assets`:
  - The build tries to make a **symlink** to `../../assets`.
  - On Windows without symlink rights, it **copies** the folder instead (about 28 MB).
  - If it's a copied folder, rebuilding refreshes it.
- **Easiest way to get something to upload:** `python build.py --zip` writes `release/builders-arms-christmas.zip` and `release/builders-arms-everyday.zip`. Unzip, then drag the folder inside onto Netlify. They hold real files, and only the photos and videos the page uses.
- If you drag from `dist/` instead, make sure `dist/<theme>/assets` is a real folder. If it's a symlink, replace it with a copy first, or just zip a copied version.
- One generator makes both versions: `build(theme)` sets `X = theme == 'christmas'`, and every Christmas-only piece is wrapped in `{... if X else ''}`.

### Hard rule: Christmas changes must not change the everyday output
When the Christmas theme was added, we checked the everyday HTML byte for byte against the version before. To keep that true:
- Put Christmas-only template expressions **on the same line** as neighbouring markup. A `{... if X else ''}` on its own line leaves a stray blank line in the everyday build.
- To check after an edit:
  1. Before editing, copy `dist/everyday/index.html` to `everyday_before.html`.
  2. Make the edit and rebuild.
  3. Run `fc /b everyday_before.html dist\everyday\index.html` on Windows, or `cmp` on Mac/Linux.
- If the change is *meant* to affect both versions (like menu or price changes), the everyday output will change. That's fine.

---

## 6. Content: where everything lives in `build.py`

All copy and data live in `build.py`. There's no CMS.

| What | Where |
|---|---|
| Phone, Facebook, Instagram, Messenger, Maps links | `PHONE, TEL, FB, IG, MSG, MAPS` at the top |
| Icons | `ICONS` dict (SVG paths), rendered with `ic('name')` |
| Menu | `NV_STARTERS, VEG_STARTERS, GRILLS, INDO, MAINS, RECS, VEG_MAINS, BIRYANI, WRAPS, RICE, CHIPS, NAAN, EXTRAS, KIDS` |
| Spice level note | `SPICE` (shown under Non Veg Mains and Veg Mains) |
| Menu tabs and layout | `menu_html()` |
| Normal hours (shown) | `HOURS_ROWS` |
| Normal hours (for "open now" logic) | `HOURS_JS` as `{weekday: [open_min, close_min]}`. Sunday=0, minutes after midnight, so 960 = 4pm and 1350 = 10:30pm |
| Festive hours | `FESTIVE`: `(day, date text, hours text, note, 'YYYY-MM-DD', {'o': open_min, 'c': close_min, 'note': ...})`. Leave out `c` for "open from X" days |
| Page title, meta, JSON-LD (schema.org Restaurant) | top of `build(theme)` |
| Sections | inside `build(theme)`, in page order (below) |

### Page sections (in order, with anchor ids)
1. **Header:**
   - Top info bar, then the sticky nav with the logo.
   - Christmas: claret bar plus a garland hanging under the nav. The garland hides on scroll.
2. **`#top` hero:**
   - Rotating hero images (`hero1-3.webp`) and quick-info tiles (open today, book, find us).
   - Christmas: big gold script "Merry Christmas", "Eat, Drink & Be Merry.", the countdown, bokeh lights and hanging baubles.
   - Main buttons. Christmas: **Book a Christmas Table** → `#christmas` and **Festive Opening Hours** → `#festive-hours`.
3. **Marquee** strip.
4. **`#christmas` (Christmas only):**
   - "The Christmas Table": large table bookings focus.
   - Four wreath cards and a CTA.
   - The **`#festive-hours`** invitation card: wax seal with the B logo, gold filigree corners, dotted-leader rows.
5. **`#food`:** signature dishes with photos and videos.
6. **`#menu`:**
   - Full menu in tabs (`#t-<id>` buttons, `#m-<id>` panels).
   - Allergen key, and the "Special Requests" call-us card.
7. **`#inside`:** the bar, rooms and atmosphere.
8. **`#sport`:** live sport, match nights.
9. **`#gallery`:** photo and video grid with a lightbox. Filter categories use `data-cat`, and featured tiles use `data-feat`.
10. **`#functions`:** private parties and the function room.
11. **`#contact`:** address, hours with an "open now" badge, map link, call and message buttons.
12. **Footer** (Christmas adds the finale "Merry Christmas & a Happy New Year" with a garland, and a ❄ snow on/off toggle).
13. **Always on screen:**
    - Phone bottom bar (`.mbar`: Call to Book, Message, Directions).
    - Desktop floating buttons (`.fab`).
    - Lightbox (`#lb`).

### Owner's rules for Christmas copy
- **Focus on regular table bookings and large groups. They can book any day.**
- **Don't** split weekday and weekend (e.g. "private hire weekdays only"). He explicitly rejected that.
- **Do** mention private parties exist, but as a secondary thing. At Christmas the push is normal and large table bookings.
- There's **no set Christmas menu**. The full normal menu is served all through the festive season.

---

### Added 23 Dec 2026
- **Photo card prices** come from the menu data with `price_of('Dish Name')`. Never type a price into a card by hand (Lamb Chops once showed 12.00 on its card and 13.00 on the menu).
- **`NEW`** in `build(theme)`: the four "You Asked. We Cooked." cards. Text sits under the photo, never over it. Swap dishes there.
- **Menu search** (`#find`, in `app.js`): matches names and descriptions and copes with common misspellings. It deliberately ignores allergen badges, so nobody mistakes a search for "gluten" for a gluten free list.
- **Hours logic**: the weekly table shows the real hours for the coming 7 days, festive days included. Days listed as "open from" never say "open now", because we have no confirmed closing time.
- **`ny('Christmas text', 'New Year text')`** and `data-ny`: from 27 December the Christmas site swaps to New Year wording by itself.
- **`POSTERS`**: replacement cover frames for videos whose first frame was blurry or black.
- **Not used on the site any more:** `venue2.mp4` (private party guests, including a child, clearly visible) and `party_hall.mp4` (CapCut watermark, replaced by the cropped `hall_dressed.mp4`). Don't put them back.

---

## 7. The menu (be careful here, prices are money)

**Source of truth:** `menu/Builders Arms Food Menu FINAL.pdf` (29 Nov 2026). The website matches it item for item and price for price: **114 items** (count includes the 3 grills).

### Data format
```python
(name, price, description, markers)        # most sections; price as a string without £, e.g. '10.95'
GRILLS: (name, desc, (size1, price1), (size2, price2))
MAINS:  (name, chicken_price, lamb_price, prawn_price, desc, markers)
```
**Markers** are space-separated:
| Marker | Meaning |
|---|---|
| `g` | Gluten (G badge) |
| `d` | Dairy (D badge) |
| `n` | Nuts (N badge) |
| `h` | Spicy (1 red chilli) |
| `hh` | Hot (2 chillies, Madras) |
| `hhh` | Very hot (3 chillies, Vindaloo) |

The owner asked for the label "Spicy" with a single chilli, not "Hot dish". The 2 and 3 chilli levels copy the printed FINAL menu.

### Decisions already made (don't undo them)
- **Removed:** Ashiki / Romeo Kebab ("there is no Romeo kebab") and Jira Rice.
- "Mushroom Bhaji", not "Mushroom Paneer". "Bhindi Masala", not "Bhindi Maslas". "South Indian Garlic Chilli Chicken" (chilli, not "clilli").
- **Masaladar Soya Curry** is in **The Builder's Recommendations**, not Veg Mains. It has gluten (G).
- Methi Chicken and Shahi Bhuna have dairy (D).
- Name spellings that follow the FINAL PDF: Tadka Lamb Chops, Tadka Daal, Cheesy Chips, Labadar, Peshwari Naan.
- The printed menu has a typo: the Masaladar Soya Curry says "a rich, aromatic Indian with traditional spices". The site says "**Indian sauce**". The owner was told to fix the printed one.
- Allergen footnote: "All our food may contain traces of nuts."
- Grills note: "Medium serves 2. Large and Full Platter serve 3. All grills are served with fresh salad, mint sauce and chilli sauce."

### How to verify prices after any menu change
Run `pdftotext -layout "menu/Builders Arms Food Menu FINAL.pdf" menu.txt` (poppler) or use any PDF text extractor. Then check every `(name, price)` in the data appears on the same line in the PDF text, and every MAINS row ends with `£chicken £lamb £prawn`. Do it with a script, not by eye. Then regenerate `menu/Menu and prices as shown on the website.txt` so it matches.

If he sends a **new** menu, it replaces the FINAL PDF as the source of truth. Diff it against the current data, list every change back to him (prices, names, allergens, items added or removed), flag anything that looks like a typo on his printed menu, and only then update.

---

## 8. Christmas theme internals

Christmas-only output comes from three files, and the everyday build never includes them:

**`src/xmas_parts.py`** (Python that returns SVG/HTML strings):
- `defs()` adds gradients and symbols (baubles `bb-claret/goldball/emerald`, `bow`, `corner`, `spark`) to the sprite.
- `garland(cls, width, swag, dip, seed, baubles)` draws the pine garland: layered dashed strokes for needles, fairy lights, baubles at the dips, bows at the peaks.
  - Header garland: `baubles=False`, so it doesn't clash with the hero eyebrow.
  - Phone variant: `cls='garland garland-m', width=800, swag=200, dip=40`.
- `hanging_baubles(mobile=False)`: the swaying baubles in the hero. The mobile set (`hangers-m`) shows at 1180px wide and below.
- `bokeh()`: soft gold lights in the hero.
- `intro()`: the curtain intro markup.
- `invite_corners()`: filigree for the festive hours card.
- `apply_css(css)` swaps the placeholders in `xmas.css`: `FLOURISH_URL`, `TRELLIS_DARK`, `TRELLIS_LIGHT`, `CORNERS` (data-URI SVGs).

**`src/xmas.css`:**
- Fonts: Pinyon Script (script) and Cinzel 500 (engraved small caps). Both are in `assets/fonts`, preloaded in the Christmas `<head>`.
- Theme variables on `body.xmas`: `--pine, --pine-deep, --claret, --claret-deep, --champ, --foil, --foil-ink`.
- Gold foil text uses `background-clip:text` with a slow shimmer animation.
- Mobile tweaks are at `max-width:720px` (phone garland, bigger script headline, shorter eyebrow, extra panel padding so the gold menu corners don't overlap text).
- Respects `prefers-reduced-motion` (no intro, no snow, no animation).

**`src/xmas.js`:**
- **Curtain intro:**
  - Plays once per browser session. A head script adds `show-intro` unless `sessionStorage['ba-intro']` is set or reduced motion is on.
  - Lasts about 3.2s. A click, key press, wheel or touch skips it.
  - There's a CSS safety timeout, so it can never trap the page.
- **Countdown:**
  - Before 25 Dec: counts down to Christmas Day.
  - On 25 Dec: shows "Merry Christmas".
  - 26 to 31 Dec: counts down to the New Year.
  - In January: shows "Happy New Year".
  - Uses UTC, which is fine because the UK is on GMT in winter.
- **Snow:**
  - Canvas snow with about 12% gold sparkles. Pauses when the tab is hidden.
  - The footer toggle saves the on/off choice in `localStorage['ba-snow']`.

### Hard-coded "2026" to update next Christmas
In `build.py`, search for `2026`:
- The hero eyebrow "Christmas 2026".
- The `#christmas` eyebrow "Christmas 2026".
- The invite `.sub` "Christmas & New Year 2026".
- All the `FESTIVE` dates (keys like `'2026-12-24'` **and** the weekday text, since weekdays change every year).
- The footer © year updates itself.

The countdown works out the year by itself.

---

## 9. The owner's "Content for site" folder

What was handed to him as `Content for site.zip`, meant to sit at `C:\Users\Ritiz\Downloads\The Builders Arms Website\Content for site\`:
```
01 Website - Christmas (go live 1 December)/builders-arms-christmas/   ← drag to Netlify
02 Website - Everyday (go back in January)/builders-arms-everyday/     ← drag to Netlify in January
03 Website source (for future edits)/     ← build.py + src (NO assets, so use this project folder instead)
04 Menu/        ← FINAL PDF, menu-as-on-website .txt, Older versions/ (earlier PDFs, handwritten-correction photos)
05 Photos/      ← original food and bar photos
06 Logos/       ← board logo, B monogram, outside sign photo
07 Briefs and notes/   ← written briefs (Archive/ has superseded ones)
README.txt
```
The raw phone videos (about 550 MB) aren't in it. The site uses compressed versions in `assets/`.

**This project folder is now the master copy.** When you make changes, rebuild, then refresh folders 01 and 02 (and 04 if the menu changed) so his folder stays in sync.

---

## 10. Assets notes

- **Videos:**
  - Lazy loaded: `<video data-src=... poster="assets/posters/<name>.jpg" preload="none">`, started by IntersectionObserver.
  - Every video needs:
    1. `assets/<name>.mp4`, H.264, muted, no audio track needed, around 720 to 960px on the long side.
    2. `assets/posters/<name>.jpg`, a frame grab.
    3. A `[width, height]` entry in `src/video_dims.json` (decides tall vs wide layout).
  - Example ffmpeg commands:
    ```
    ffmpeg -i in.mov -vf "scale='min(960,iw)':-2" -an -c:v libx264 -preset veryfast -crf 26 -movflags +faststart assets/name.mp4
    ffmpeg -ss 1 -i assets/name.mp4 -frames:v 1 -q:v 4 assets/posters/name.jpg
    ```
- **Hero images:** `hero1-3.webp`. Social share image: `og.jpg`. Logos: `logo_b.png` (B monogram, also used in the intro and the wax seal) and `logo_board.png`.
- **Fonts** are self-hosted: Fraunces (display, variable, plus italic) and Inter (body, variable) for both versions. Pinyon Script and Cinzel are Christmas only.
- **Base design tokens** in `styles.css` `:root`:
  - `--navy-950 #060f24`, `--navy-800 #0d234f`, `--gold #c9921a`, `--gold-soft #e6bd6a`, `--gold-ink #8a6410`, `--cream #f8f3e9`.
  - `--bar-h:38px; --nav-h:84px; --wrap:1220px`.

---

## 11. Testing (do this before handing anything back)

Main check, about 15 seconds, both builds: `python build.py`, then `node tools/check.js` (needs Node with playwright). It covers layout at four widths, errors, festive hours on 11 dates, New Year wording, search, tabs, gallery, intro and snow. Set `DIST=<folder>` to test another copy.

Serve `dist/` locally, then check in a real browser and/or Playwright:
```bash
cd dist && python -m http.server 8801
# open http://127.0.0.1:8801/christmas/  and  /everyday/
```
The scripts in `tools/` need `pip install playwright` then `playwright install chromium`. Run them from the project root with the server running. They save screenshots to `shots/`.
- `tools/shoot.py`: desktop 1440 and phone 390. Checks the intro plays and disappears.
- `tools/phone.py`: iPhone 390x844 and small Android 360x780 at 2x. Screenshots every section.
- `tools/interact.py`: intro skip, no intro on reload, menu tabs, lightbox, snow toggle.
- The scripts pass `--no-proxy-server` for the old sandbox. That's harmless, so remove it if you like.

**Checklist that every change so far has passed:**
- [ ] No horizontal scroll at 1440, 820, 390 and 360 widths (`document.documentElement.scrollWidth - innerWidth === 0`).
- [ ] No JS errors in the console.
- [ ] Intro plays once, skip works, no intro on reload, no intro or snow with reduced motion.
- [ ] Menu tabs switch, chillies and allergen badges show, the spice note isn't covered by the gold panel corners on phone.
- [ ] Countdown modes (mock the date: 20 Dec, 25 Dec, 27 Dec, 1 Jan).
- [ ] "Open now" badge on festive days (25 Dec should say 11:30am to 4pm, drinks only, kitchen closed).
- [ ] Everyday output unchanged when only Christmas code changed.
- [ ] Prices match the PDF (script check, section 7).
- [ ] **Look at the phone screenshots yourself.** The phone hero was once "fine but plain" next to desktop, and the owner noticed.

---

## 12. History, so you know why things are the way they are

- **Before Nov 2026:** the original site went through several amendment rounds (V7 final revision, V8 opening hours tidy-up, pre-launch polish). Those briefs are in the owner's folder under `07 Briefs and notes`.
- **10 Nov 2026:**
  - Rebuilt as an "elevated" everyday site plus a Christmas version from one generator.
  - The owner's direction: "classy and festive but also very Christmas", "elevate what works", Christmas focus on large table bookings.
  - Menu moved to the new Nov 2026 menu, with his handwritten corrections (allergen letters, Spicy + 1 chilli, name fixes, 3 cheese naans added, Jira rice removed, Masaladar moved to Recommendations).
- **29 Nov 2026:**
  - "Extravagant, elegant, grand" Christmas redesign, keeping the same layout. Added:
    - Curtain intro, gold foil type, pine garlands with bows and fairy lights, swaying baubles, bokeh.
    - Countdown, claret header, wreath cards, the festive hours invitation card with wax seal, framed menu panels, the finale sign-off, and gold-glint snow.
  - Then a phone pass: phone-specific garland and baubles, bigger script, shorter eyebrow.
  - Then the **FINAL menu PDF** arrived. Changes:
    - Prices: Fish Pakora 8.95, Tadka Lamb Chops 14.00, Lamb Chops 13.00, Onion Bhaji 6.00, Saag Paneer 9.50, Pilau and Garlic Rice 3.25, Peshwari 3.75 (+N), Indian Salad 3.95.
    - Wraps repriced. Cheese naans priced 3.95/3.95/4.00.
    - Madras 2 chillies, Vindaloo 3. Veg and Fish Fingers marked G.
    - Romeo Kebab removed. Spice level note added.
  - Instagram switched to @thebuildersarm.
- **1 Dec 2026:** the Christmas site was due to go live.
- **23 Dec 2026:** moved to Claude Code with this handover. `build.py` now falls back to copying `assets` when Windows won't allow symlinks. Output is unchanged.

- **23 Dec 2026, later:** the owner asked to "fix everything you think needs fixing and make the site much better".
  - Fixed: Lamb Chops card price, normal Friday hours showing in the hours table on Christmas Day, blurry and black video covers, phone layout clashes, name now matches the sign.
  - Added: new dishes strip, menu search, New Year wording, Google review link, upload zips, `tools/check.js`.
- **23 Dec 2026, last change:** the owner moved Boxing Day to 12pm (was 1pm) and Bank Holiday Monday to 2pm (was 3pm).

---

## 13. Open items / to-do

1. **Now:** upload the new Christmas build. **January:** deploy the everyday site **on or after 2 Jan 2027** (see section 3).
2. **Printed menu typo:** "rich, aromatic Indian with traditional spices" is missing "sauce". The owner needs to fix it before the next print run (the site already says "sauce").
3. **Folder sync:** earlier sessions couldn't write directly to his PC. Make sure `Content for site` on his machine has the 29 Nov builds and the FINAL menu, or refresh it from here.
4. **Next Christmas (2027):** update the hard-coded 2026 bits and the `FESTIVE` dates and weekdays (section 8), confirm festive hours with the owner, and check the menu is still current.
5. **Nice to have, not asked for:** possibly an everyday-site refresh in the new year, putting the project in Git for change history, and connecting Netlify to Git so pushes deploy instead of drag and drop. Suggest these, don't just do them.
