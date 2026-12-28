# السلام جروب — El Salam Group website

Static corporate website for **السلام جروب / El Salam Group**, a garment
manufacturing and trade company in Alexandria, Egypt. Arabic (RTL) is the
primary site; an English (LTR) version mirrors it page for page.

The design follows the company's approved visual direction: royal blue
`#153B78`, deep navy `#10233F`, metallic gold `#C8A45D` and warm ivory
`#F7F5EF`, with the official logo used as
supplied (not redrawn).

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
site, Arabic and English alike:

| token | value | role |
| --- | --- | --- |
| `--royal` | `#153B78` | royal blue: primary surfaces, buttons |
| `--navy` | `#10233F` | deep navy: header, footer, hero, dark bands |
| `--gold` | `#C8A45D` | metallic gold: accents, hairlines, primary CTA |
| `--ivory` | `#F7F5EF` | warm ivory: page background |
| `--gold-ink` | darker gold | gold text on light surfaces (contrast) |

Every other colour is a tint or shade of those four. Text pairs were checked
for contrast on both surfaces (navy/ivory 14.4:1, white/navy 15.7:1,
gold-ink/ivory 5.5:1, footer muted text 5.7:1). The gold logo keeps its
existing gradient treatment; nothing about the logo is redrawn or flattened.

## Page structure

- **Home** — hero with the brand line «السلام جروب — تاريخ طويل... ومستقبل
  واعد», a four-pillar strip, section cards, a short about block with a
  figures card, a careers teaser (online / offline), a closing call to action.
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
- colour pairs chosen for contrast on both the navy and ivory surfaces

## Licence

No licence file is included. Licensing is the owner's decision and has not been
made yet; add one (for example MIT for the code, with the logo and photography
remaining the company's property) once approved.

## Credits

- Fonts: Noto Naskh Arabic, Noto Sans Arabic and Inter, served by Google Fonts
  with system fallbacks.
- Logo: supplied by the company, used as provided.
