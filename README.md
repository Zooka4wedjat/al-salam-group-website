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
├── products.html         المنتجات
├── careers.html          الوظائف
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

## Content status

Real, supplied by the company:

- name: السلام جروب / El Salam Group, founded **2001** ("Since 2001", and
  "أكثر من 25 عاماً في السوق" as the supporting line)
- mobile `010 70793553`, WhatsApp `+20 10 00815026`
- address: 44 Mohamed Galal Hammad St., off Gamal Abdel Nasser St., Miami,
  Alexandria
- the company does **not** use email for contact, so WhatsApp is the second
  channel everywhere and no address is invented anywhere on the site

Deliberately left as **visible placeholders** (dashed outline on the page),
because the company has not supplied them:

- product names, prices and photos (the product grid)
- the open roles list
- the number of governorates covered
- branch names, addresses and hours beyond the Miami branch
- social profile links
- the newsletter form (shown as a design; it is not connected to a service)

Nothing on the site presents placeholder data as real.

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
