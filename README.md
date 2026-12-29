# السلام جروب — El Salam Group website

Static corporate website for **السلام جروب / El Salam Group**, a garment
manufacturing and trade company in Alexandria, Egypt. The site is **Arabic-only
(RTL)**; the earlier English (LTR) pages were permanently removed in the
approved night build (commit `ee37288`).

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

- `assets/css/style.css` — stylesheet for the Arabic (RTL) site, including light
  and dark theme tokens (`html[data-theme="dark"]`). Layout uses logical
  properties (`margin-inline`, `inset-inline-start`, …).
- `assets/js/main.js` — mobile drawer, header search panel, product filter,
  order form/gallery lightbox, theme switcher (`sg-theme`), and current year.
  Core reading and navigation degrade gracefully with JavaScript off.
- `assets/js/collage.js` — full-screen zoomable viewer for the journey collage
  on `about.html`.
- `src/` — **outdated historical generator** (`build.py` is disabled with an
  execution guard; do **not** run it).

## Structure

```
.
├── index.html            الصفحة الرئيسية        (Arabic, RTL — source of truth)
├── about.html            عن الشركة
├── careers.html          الوظائف
├── products.html         المنتجات
├── branches.html         الفروع
├── contact.html          اتصل بنا
├── 404.html              صفحة غير موجودة
├── assets/
│   ├── css/style.css
│   ├── js/
│   │   ├── main.js
│   │   └── collage.js
│   └── img/              logos (light & night), icons, products, photography
├── src/                  (historical / outdated — do not run to generate pages)
│   ├── build.py          disabled with safety guard
│   ├── content.py        outdated copy (pre-night-build)
│   ├── hero_scene.py     historical hero SVG generator
│   └── products.json     imported product records
├── robots.txt
└── README.md
```

## Editing

> **Warning — do not run `src/build.py`.** The generator in `src/` is outdated
> and disabled with a safety guard because the live site (commit `ee37288`) is
> the Arabic-only night build (dark theme, night logos, `og-image` / `app-icon`
> tags, and product order modal/lightbox). Running the old generator would
> overwrite production HTML and recreate the cancelled `en/` pages. Until `src/`
> is synchronized with the live site, edit the root HTML, CSS, and JavaScript
> files directly on a separate branch.

The root HTML files (`index.html`, `about.html`, `careers.html`,
`products.html`, `branches.html`, `contact.html`, `404.html`),
`assets/css/style.css`, and `assets/js/*.js` are the current source of truth.

Historically, copy lived in **`src/content.py`** and pages were rendered by
`src/build.py` (Python standard library only, now disabled). Do not commit
regenerated output unless `src/` has been updated and verified against `main`.

Historically, markup, layout components (header, footer, cards, sections) and
the icon set were defined in `src/build.py`. Icons remain inline SVG, so there
is no icon-font dependency.

### Local preview

```bash
python3 -m http.server 8000
# then open http://localhost:8000/
```

Opening the files directly from disk also works, except that the product
search filter reads its query from the URL.

## Design system

One set of colour tokens at the top of `assets/css/style.css` drives the whole
site (with a second set of dark-mode overrides scoped to `html[data-theme="dark"]`).
Seven base colours, nothing else is introduced:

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
reference does; nothing is typeset beside it and the navigation is untouched.
Dark-mode pages swap in the corresponding `logo-night-lockup-*.png` assets.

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
  composition is drawn for Arabic (RTL); historically it was mirrored with
  `scaleX(-1)` for the removed English (LTR) pages.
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
official details, update the corresponding root HTML files directly on a
separate branch (do **not** use the outdated `src/content.py` / `src/build.py`
workflow) and replace the placeholders.

Image assets in `assets/img/` include the supplied logo/lockup files, imported
catalogue product photos under `assets/img/products/`, and general site
photography. Verify licensing and ownership before replacing or redistributing
any image asset.

## Deployment — GitHub Pages

The site is designed for GitHub Pages:

1. Repository **Settings → Pages**
2. Source: **Deploy from a branch**, branch `main`, folder `/ (root)`
3. Save; the site is published at `https://<user>.github.io/<repo>/`

Every path in the main pages is relative (`assets/…`), so they work from a
repository subpath as well as from a custom domain. `404.html` uses
`/al-salam-group-website/…` so its styles and links resolve from any missing
URL depth on GitHub Pages. No configuration or build step is involved.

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
