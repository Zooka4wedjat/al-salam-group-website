# السلام جروب — El Salam Group website

Static corporate website for **السلام جروب / El Salam Group**, a garment
manufacturing and trade company in Alexandria, Egypt. Arabic (RTL) is the
primary site; an English (LTR) version mirrors it page for page.

The design follows the approved visual direction — **Geometric Platinum &
Bronze**: warm platinum surfaces, translucent glass panels with thin silver
and bronze edges, and the deep logo blue for type and primary actions. The
official logo is used exactly as supplied, never redrawn, traced, recoloured
or filtered.

---

## Stack

Plain **HTML, CSS and JavaScript** — no framework, no bundler, no runtime
dependencies. The files in the repository root are the site; GitHub Pages (or
any static host) serves them as they are, with no build step.

- `assets/css/style.css` — one stylesheet for both languages. Layout uses
  logical properties (`margin-inline`, `inset-inline-start`, …), so the Arabic
  RTL and English LTR pages share the same rules and `<html dir>` does the
  flipping.
- `assets/js/main.js` — mobile drawer, header search panel, product filter and
  the current year. Everything degrades: with JavaScript off the site still
  navigates, reads and links out.
- `src/` — the small generator that keeps the shared furniture in one place.

## Structure

```
.
├── index.html            الصفحة الرئيسية        (Arabic, RTL)
├── about.html            عن الشركة
├── careers.html          الوظائف
├── products.html         المنتجات
├── branches.html         الفروع
├── contact.html          اتصل بنا
├── en/                   the same six pages in English (LTR)
├── assets/
│   ├── css/style.css
│   ├── js/main.js
│   └── img/              logo + photography
├── src/
│   ├── build.py          renders every page from the shared components
│   └── content.py        all copy and data, Arabic and English
├── robots.txt
└── README.md
```

## Editing

All wording lives in **`src/content.py`**. Every page is rendered from it, so
Arabic and English stay in step.

```bash
# edit src/content.py (or src/build.py for markup)
python3 src/build.py      # rewrites the 12 HTML files
```

`src/build.py` uses the Python standard library only — no `pip install`
needed. After a change, commit both the source and the regenerated HTML: the
committed HTML is what gets deployed.

Markup, layout components (header, footer, cards, sections) and the icon set
live in `src/build.py`. Icons are inline SVG, so there is no icon-font
dependency.

### Local preview

```bash
python3 -m http.server 8000
# then open http://localhost:8000/
```

Opening the files directly from disk also works, except that the product
search filter reads its query from the URL.

## Design system

One set of colour tokens at the top of `assets/css/style.css` drives the whole
site, Arabic and English alike. Seven colours, nothing else is introduced:

| token | value | role |
| --- | --- | --- |
| `--platinum` | `#F4F1EA` | warm platinum — page background |
| `--platinum-2` | `#EFECE4` | a shade deeper — alternating bands, footer |
| `--grey` | `#D6D3CD` | soft neutral grey — secondary surfaces, depth |
| `--silver` | `#C0C5CE` | brushed silver — borders, metallic hairlines |
| `--azure` | `#7DD3FC` | soft azure — glass edges and highlights only |
| `--blue` | `#123060` | deep logo blue — brand, headings, primary action |
| `--slate` | `#1E293B` | slate charcoal — body text, navigation |
| `--bronze` | `#8C6B4A` | muted bronze — fine rules and accents |

Every other tone is derived from those seven: rgb channels for tints
(`rgb(var(--silver-rgb) / .5)`), `--bronze-ink` (`#6E5338`) for bronze that has
to read as text, `--surface` / `--surface-2` for warm cards, and the ink scale
`--ink` → `--ink-2`. Glass is a token too — `--glass`, `--glass-strong`,
`--glass-border`, `--glass-blur` — so the panel treatment stays identical
everywhere instead of being retyped per component.

There are no large dark-navy surfaces and no bright gold or copper fills: dark
tone appears only as type and as small solid buttons.

### Logo

`assets/img/logo.png` is the supplied artwork, cropped to its bounding box and
alpha-trimmed; the pixels themselves are untouched. `logo-128.png` (header),
`logo-320.png` (footer) and `logo-180.png` (social/touch icon, set on a
platinum tile) are plain downscales of that master. The header and footer show
the full lockup exactly as supplied, scaled to 68px in the header (80px from
900px up) so it reads large at the trailing edge the way the approved
reference does; nothing is typeset beside it and the navigation and language
switch are untouched.

### Geometry

The hero architecture is one vector composition drawn inline in the markup —
no background images, no new dependencies — so it holds its proportions at any
width and its hairlines stay exactly one pixel.

- **Hero** — `.hero-art` holds the drawing and the mark; the copy column sits
  outside it, so no stroke, plane edge, gradient boundary or shadow can reach a
  word of the hero text at any width. Inside it, `.hero-geo` holds two `<svg>`
  compositions, each with its own gradient and filter ids (the desktop set is
  suffixed `d`, otherwise both would resolve to the mobile gradients):
  `.geo-m` (viewBox 0 18 390 384) for phones and tablets, cropped tight to the
  art so the composition fills its box, and `.geo-d` (viewBox 0 0 760 680) for
  desktop, drawn against the art column: its raked roofline runs off the top of
  the hero, its wall face fades out before the copy column and its shelf lip
  runs off the bottom, so no edge of an art box is ever visible. On screens
  under 900px the art band runs full-bleed to the viewport edges; from 900px up
  a separate `.hero-edge` layer, anchored to the hero rather than to the
  column, carries the glass fins off the side of the page at every width. Each draws the same architecture: a large ivory wall with a
  chevron top standing behind and around the logo, raised wall strips traced by
  a bronze hairline on both flanks, translucent pale-cyan glass fins running off
  the left and right edges, warm darker corner planes, and a shallow shelf lip
  under the wall. Depth comes from soft drop shadows where the planes overlap;
  every edge is a one-pixel bronze line held at one pixel at any size by
  `vector-effect="non-scaling-stroke"`. The logo (`.hero-mark` / `.hero-logo`)
  floats in the middle of the wall with nothing behind it but its own soft
  silhouette shadow — no plate, card, tile or backing of any kind — and the
  architecture stays visible around and behind the mark on both sides. The
  composition is drawn once for Arabic and mirrored with a single
  `scaleX(-1)` for English, so the wall frames the same side of the frame in
  both directions.
- **Section seams** — a shallow tilted ledge with a bronze hairline marks the
  top of the ivory bands, and the page head of the inner pages carries the
  same ledge along its lower seam, on the side away from the heading.
- **CTA card** — one angled glass plane in the corner, behind the copy.
- **Responsive** — below 900px the hero becomes one column with the mark first
  and the copy beneath it, and the phone composition carries the frame; at
  900px and up the two-column layout returns and the wide composition takes
  over. The mark scales with the frame (200px on phones, 300px on tablets, up
  to 420px on desktop).

Bronze and azure stay at hairline weight throughout: bronze only on thin
edges, azure only as a glass tint and edge glow.

## Page structure

- **Home** — a light hero of ivory walls and glass fins: the logo sitting
  directly on the architecture on one side, the brand line «تاريخ طويل... ومستقبل واعد» in deep blue
  on the other, with a short lead and two buttons (solid blue, outlined
  light). A four-pillar strip overlaps the hero from below, then section
  cards, a short about block with a figures card, a careers teaser
  (online / offline) and a closing call to action.
- **About** — who we are, the «رحلة صعود» journey (2001 → 2026) as a
  timeline, a framed space reserved for the anniversary photo composition,
  the values, and a presence band.
- **Careers** — two clearly separated tracks, **online** and **offline**, each
  with a poster placeholder and its own application path. The application
  forms themselves are a later step.
- **Products** — a structural placeholder for the catalogue. The store will
  live inside this site; there is no external redirect anywhere.
- **Branches** — governorates as cards with a branch slot each. No maps, no
  branch phone numbers, no street addresses, no direct contact buttons.
- **Contact** — kept in the navigation, contents held as neutral placeholders.

## Content status

Real, supplied by the company:

- name: السلام جروب / El Salam Group, working since **2001** in garment
  manufacturing and trade, based in Alexandria
- the brand line «تاريخ طويل... ومستقبل واعد»

Deliberately left as **visible placeholders** (dashed outline or a dashed
frame on the page), because the company has not confirmed them:

- every contact detail: phone numbers, WhatsApp numbers, street addresses,
  opening hours, social profiles — the contact page and the footer column are
  empty shells waiting for the official data
- product names, prices and photos
- the open roles and the application form fields
- the number of governorates and branch counts, branch names
- the journey stops between 2001 and 2026, and the anniversary photo
  composition
- the figures card on the home page and the about page

Nothing on the site presents placeholder data as real, and no contact detail
is published anywhere: not in the top bar, not in the footer, not in the
structured data or the meta tags. There is no `tel:` link, no `wa.me` link, no
map embed and no postal address in the markup. When the company supplies the
official details, they go into `src/content.py` and the placeholders are
replaced.

The photographs in `assets/img/` are temporary stand-ins and must be replaced
with the company's own photography before the site is treated as final.

## Deployment — GitHub Pages

The site is designed for GitHub Pages:

1. Repository **Settings → Pages**
2. Source: **Deploy from a branch**, branch `main`, folder `/ (root)`
3. Save; the site is published at `https://<user>.github.io/<repo>/`

Every path in the site is relative (`assets/…`, `en/…`), so it works from a
repository subpath as well as from a custom domain. No configuration, base URL
or build step is involved.

## Browser support

Current Chrome, Safari, Firefox and Edge, desktop and mobile. CSS logical
properties and `:focus-visible` are used throughout; older browsers fall back
to the default text direction handling and still read fine.

## Accessibility

- semantic landmarks (`header`, `nav`, `main`, `footer`), skip link, one `h1`
  per page and ordered headings
- keyboard operable navigation, search and filters; visible focus rings
- `aria-expanded` / `aria-current` state on the drawer, search toggle and nav
- `prefers-reduced-motion` respected
- colour pairs chosen for contrast on the platinum, glass and blue surfaces

## Licence

No licence file is included. Licensing is the owner's decision and has not been
made yet; add one (for example MIT for the code, with the logo and photography
remaining the company's property) once approved.

## Credits

- Fonts: Noto Sans Arabic (Arabic headings and body) and Inter (Latin), served
  by Google Fonts with system fallbacks.
- Logo: supplied by the company, used as provided.
