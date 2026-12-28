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
the mark alone — no wordmark was typeset beside it.

### Geometry

The layered architecture is drawn in CSS only — no background images, no new
dependencies — so it scales with the layout and stays crisp at any density.

- **Hero** — `.hero-geo` holds fifteen sheets (`.hs-1` … `.hs-15`): layered
  slabs at four depths across the whole hero, warm ivory and frosted with a
  faint azure tint, each carrying a fine silver border, a visible side face
  (a short grey extrusion under a bronze hairline) and a soft contact shadow,
  so they read as thick sheets stacked in space rather than tinted rectangles.
  `.hs-10` … `.hs-13` are edge-on plates that show the sheet thickness alone.
  The logo (`.hero-mark` / `.hero-logo`) sits directly on top of them with
  nothing behind it but its own soft silhouette shadow — no plate, card, tile
  or backing of any kind — and the sheets stay visible around and behind the
  mark. Slabs stop short of the Arabic headline; the text side keeps only
  faint planes at the outer edge.
- **Section seams** — a shallow tilted ledge with a bronze hairline marks the
  top of the ivory bands, and the page head of the inner pages carries the
  same ledge along its lower seam, on the side away from the heading.
- **CTA card** — one angled glass plane in the corner, behind the copy.
- **Mobile and tablet** — the composition is re-cut, not switched off: eight
  sheets are dropped and the rest are re-positioned into a tighter stack that
  crops at the frame edges, so the logo keeps slabs visible on both sides and
  the headline stays clear of every plane. The mark scales with the frame
  (280px on phones, 380px on tablets, up to 360px on desktop).

Bronze and azure stay at hairline weight throughout: bronze only on thin
edges, azure only as a glass tint and edge glow.

## Page structure

- **Home** — a light hero of layered glass sheets: the logo sitting directly on
  the sheets on one side, the brand line «تاريخ طويل... ومستقبل واعد» in deep blue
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
