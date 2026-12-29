#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the El Salam Group static site.

Runs on the Python standard library only, with no dependencies:

    python3 src/build.py

It writes the Arabic pages to the repository root and the English pages to
``en/``. The output is plain HTML that GitHub Pages serves directly, so the
deployed site never needs a build step; this script only exists to keep the
header, footer, navigation and page furniture in one place.

Every piece of copy comes from ``src/content.py``.
"""

import io
import json
import os
import re
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import content as C
import hero_scene  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FONT_HREF = (
    "https://fonts.googleapis.com/css2?"
    "family=Inter:wght@400;500;600;700;800&"
    "family=Noto+Sans+Arabic:wght@400;500;600;700;800&display=swap"
)

# --------------------------------------------------------------------------- #
# Icons (inline SVG, stroke based, inherit currentColor)
# --------------------------------------------------------------------------- #
ICONS = {
    "pin": '<path d="M12 21s7-6.1 7-11a7 7 0 1 0-14 0c0 4.9 7 11 7 11Z"/><circle cx="12" cy="10" r="2.6"/>',
    "briefcase": '<rect x="3" y="7.5" width="18" height="12.5" rx="2.2"/><path d="M9 7.5V6a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v1.5"/><path d="M3 12.5h18"/>',
    "box": '<path d="M21 8.2 12 3.5 3 8.2v7.6l9 4.7 9-4.7V8.2Z"/><path d="M3 8.2 12 13l9-4.8"/><path d="M12 13v7.5"/>',
    "shield": '<path d="M12 3.5 5 6v5.2c0 4.2 2.9 7.7 7 9.3 4.1-1.6 7-5.1 7-9.3V6l-7-2.5Z"/><path d="m9 12 2.2 2.2L15.2 10"/>',
    "users": '<circle cx="9" cy="8.5" r="3.2"/><path d="M3 20c0-3.2 2.7-5.3 6-5.3s6 2.1 6 5.3"/><path d="M16.5 5.6a3.1 3.1 0 0 1 0 5.9"/><path d="M18 14.9c2 .6 3.3 2.1 3.3 4.1"/>',
    "phone": '<path d="M6.6 3.5h2.6l1.4 3.6-2 1.3a11.5 11.5 0 0 0 5.5 5.5l1.3-2 3.6 1.4v2.6a2 2 0 0 1-2.2 2A15.6 15.6 0 0 1 4.6 5.7a2 2 0 0 1 2-2.2Z"/>',
    "whatsapp": '<path d="M20.5 11.6a8.4 8.4 0 0 1-12.3 7.5L3.5 20.5l1.4-4.6A8.4 8.4 0 1 1 20.5 11.6Z"/><path d="M8.9 8.3c.4-.9 1-.9 1.3-.2l.6 1.2c.2.4 0 .7-.3 1l-.4.4a6.3 6.3 0 0 0 2.9 2.8l.4-.4c.3-.3.6-.4 1-.2l1.2.6c.7.3.7.9-.1 1.3-1.6.8-3.4 0-4.9-1.4s-2.3-3.4-1.7-5.1Z"/>',
    "clock": '<circle cx="12" cy="12" r="8.4"/><path d="M12 7.4V12l3.2 2"/>',
    "search": '<circle cx="11" cy="11" r="6.4"/><path d="m16 16 4.2 4.2"/>',
    "menu": '<path d="M4 7h16"/><path d="M4 12h16"/><path d="M4 17h16"/>',
    "close": '<path d="m6 6 12 12"/><path d="m18 6-12 12"/>',
    "home": '<path d="M4 10.6 12 4l8 6.6V20a1 1 0 0 1-1 1h-4.5v-5.5h-5V21H5a1 1 0 0 1-1-1v-9.4Z"/>',
    "truck": '<path d="M3 6.5h10.5V17H3z"/><path d="M13.5 10h4l3 3.2V17h-7z"/><circle cx="7" cy="18.6" r="1.7"/><circle cx="17.4" cy="18.6" r="1.7"/>',
    "star": '<path d="m12 4 2.5 5.2 5.5.8-4 3.9 1 5.6L12 16.8 7 19.5l1-5.6-4-3.9 5.5-.8L12 4Z"/>',
    "check": '<path d="m5 12.5 4.4 4.4L19 7.3"/>',
    "arrow": '<path d="M4 12h15"/><path d="m13.5 6.2 5.8 5.8-5.8 5.8"/>',
    "mail": '<rect x="3" y="5.5" width="18" height="13" rx="2.2"/><path d="m4 7 8 5.6L20 7"/>',
    "info": '<circle cx="12" cy="12" r="8.4"/><path d="M12 11v5.4"/><path d="M12 7.9h.01"/>',
    "play": '<circle cx="12" cy="12" r="8.6"/><path d="M10.2 8.7 15.4 12l-5.2 3.3V8.7Z"/>',
    "image": '<rect x="3.2" y="5" width="17.6" height="14" rx="2.2"/><circle cx="8.6" cy="10" r="1.5"/>'
             '<path d="m4.5 17.5 4.6-4.3 3.3 3 2.6-2.4 4.5 4.2"/>',
    "plus": '<path d="M12 5.2v13.6"/><path d="M5.2 12h13.6"/>',
    "minus": '<path d="M5.2 12h13.6"/>',
    "fit": '<path d="M9.2 4.6H4.6v4.6"/><path d="M14.8 4.6h4.6v4.6"/>'
           '<path d="M19.4 14.8v4.6h-4.6"/><path d="M4.6 14.8v4.6h4.6"/>',
}


def icon(name, size=20, cls=""):
    body = ICONS[name]
    extra = ' class="ico %s"' % cls if cls else ' class="ico"'
    return (
        '<svg%s width="%d" height="%d" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true">%s</svg>' % (extra, size, size, body)
    )


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


def ph(text, block=False):
    """A visibly provisional value: dashed, never dressed up as real data."""
    cls = "ph ph-block" if block else "ph"
    return '<span class="%s">%s</span>' % (cls, esc(text))


# --------------------------------------------------------------------------- #
# URL helpers
# --------------------------------------------------------------------------- #
def assets(lang):
    return "" if lang == "ar" else "../"


def other_lang(lang, file):
    return ("en/" + file) if lang == "ar" else ("../" + file)


def brand_href(lang):
    return "index.html"


# --------------------------------------------------------------------------- #
# Page furniture
# --------------------------------------------------------------------------- #
def header(lang, page):
    c = C.CONTENT[lang]
    h = c["header"]
    a = assets(lang)

    def links(cls=""):
        out = []
        for key, ar_label, en_label, file in C.NAV:
            label = ar_label if lang == "ar" else en_label
            active = ' aria-current="page" class="is-active"' if key == page else ""
            out.append('<li><a href="%s"%s>%s</a></li>' % (file, active, esc(label)))
        return "\n        ".join(out)

    page_file = dict((k, f) for k, _a, _e, f in C.NAV).get(page, "index.html")
    lang_link = other_lang(lang, page_file)
    return """
<header class="site-header" id="site-header">
  <div class="container header-in">
    <a class="brand" href="{home}" aria-label="{brand}">
      <img class="brand-logo" src="{a}assets/img/logo-128.png" width="128" height="136" alt="{brand}">
    </a>

    <nav class="main-nav" aria-label="{navlabel}">
      <ul>
        {nav}
      </ul>
    </nav>

    <div class="header-actions">
      <a class="lang-switch" href="{langlink}" title="{langtitle}" hreflang="{otherlang}">{langlabel}</a>
      <button class="icon-btn" type="button" data-search-toggle aria-label="{search}" aria-expanded="false">{sico}</button>
      <button class="icon-btn menu-btn" type="button" data-drawer-open aria-label="{menu}" aria-expanded="false" aria-controls="drawer">{mico}</button>
    </div>
  </div>

  <div class="search-panel" id="search-panel" hidden>
    <div class="container">
      <form class="search-form" action="products.html" method="get" role="search">
        <label class="sr-only" for="q">{search}</label>
        <input id="q" name="q" type="search" placeholder="{hint}" autocomplete="off">
        <button class="btn btn-primary btn-sm" type="submit">{sico}<span>{search}</span></button>
      </form>
    </div>
  </div>
</header>

<div class="drawer" id="drawer" aria-hidden="true">
  <div class="drawer-head">
    <span class="drawer-title">{brand}</span>
    <button class="icon-btn drawer-close" type="button" data-drawer-close aria-label="{close}">{x}</button>
  </div>
  <nav class="drawer-nav" aria-label="{navlabel}">
    <ul>
        {nav}
    </ul>
  </nav>
  <div class="drawer-foot">
    <a class="btn btn-secondary btn-sm" href="{langlink}">{langlabel}</a>
  </div>
</div>
<div class="drawer-scrim" id="drawer-scrim" hidden></div>""".format(
        home=brand_href(lang),
        a=a,
        wordmark=esc(c["brand"]),
        since="Since 2001",
        brand=esc(c["brand"]),
        navlabel=esc(h["menu"]),
        nav=links(),
        close=esc(h["menu"]),
        x=icon("close", 20),
        langlink=lang_link,
        langlabel=esc(h["lang"]),
        langtitle=esc(h["lang_title"]),
        otherlang="en" if lang == "ar" else "ar",
        search=esc(h["search"]),
        sico=icon("search", 19),
        hint=esc(h["search_hint"]),
        menu=esc(h["menu"]),
        mico=icon("menu", 22),
    )


def footer(lang):
    c = C.CONTENT[lang]
    f = c["footer"]
    a = assets(lang)
    quick = "\n          ".join(
        '<li><a href="%s">%s</a></li>' % (href, esc(label)) for label, href in f["quick_items"]
    )
    services = "\n          ".join(
        '<li><a href="%s">%s</a></li>' % (href, esc(label)) for label, href in f["services_items"]
    )
    return """
<footer class="site-footer">
  <div class="container footer-grid">
    <div class="footer-brand">
      <a class="brand brand-foot" href="{home}">
        <img src="{a}assets/img/logo-320.png" width="320" height="341" alt="{brand}">
      </a>
      <p>{about}</p>
    </div>

    <nav class="footer-col" aria-label="{quick}">
      <h2>{quick}</h2>
      <ul>
          {quick_items}
      </ul>
    </nav>

    <nav class="footer-col" aria-label="{services_l}">
      <h2>{services_l}</h2>
      <ul>
          {services_items}
      </ul>
    </nav>

    <div class="footer-col footer-contact">
      <h2>{contact_title}</h2>
      <p>{contact_body}</p>
      <a class="link-more" href="contact.html">{contact_link} {arrow}</a>
    </div>
  </div>

  <div class="container footer-bottom">
    <p>© <span data-year>2026</span> {brand}. {rights}.</p>
    <a href="{contact}">{contact_l}</a>
  </div>
</footer>""".format(
        home=brand_href(lang),
        a=a,
        wordmark=esc(c["brand"]),
        since="Since 2001",
        brand=esc(c["brand"]),
        about=esc(f["about"]),
        quick=esc(f["quick"]),
        quick_items=quick,
        services_l=esc(f["services"]),
        services_items=services,
        contact_title=esc(f["contact_title"]),
        contact_body=esc(f["contact_body"]),
        contact_link=esc(f["contact_link"]),
        arrow=icon("arrow", 15, "ico-arrow"),
        rights=esc(f["rights"]),
        contact="contact.html",
        contact_l=esc("اتصل بنا" if lang == "ar" else "Contact"),
    )


def shell(lang, page, title, description, body, body_class="", extra=""):
    c = C.CONTENT[lang]
    a = assets(lang)
    page_file = dict((k, f) for k, _ar, _en, f in C.NAV).get(page, "index.html")
    ar_href = page_file if lang == "ar" else "../" + page_file
    en_href = "en/" + page_file if lang == "ar" else page_file
    full_title = "%s | %s" % (title, c["brand"])
    return """<!DOCTYPE html>
<html lang="{lang}" dir="{dir}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#F4F1EA">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:image" content="{a}assets/img/logo-180.png">
<link rel="icon" href="{a}assets/img/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="{a}assets/img/logo-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{fonts}">
<link rel="alternate" hreflang="ar" href="{ar_href}">
<link rel="alternate" hreflang="en" href="{en_href}">
<link rel="stylesheet" href="{a}assets/css/style.css">
</head>
<body class="{bodyclass}">
<a class="skip-link" href="#main">{skip}</a>
{header}
<main id="main">
{body}
</main>
{footer}
<script src="{a}assets/js/main.js" defer></script>
{extra}</body>
</html>
""".format(
        lang=lang,
        dir=c["dir"],
        title=esc(full_title),
        desc=esc(description),
        a=a,
        fonts=FONT_HREF,
        ar_href=ar_href,
        en_href=en_href,
        bodyclass=body_class,
        skip=esc(c["header"]["skip"]),
        header=header(lang, page),
        body=body,
        footer=footer(lang),
        extra=(extra + "\n") if extra else "",
    )


def page_head(c, title, lead, note=None):
    n = '<p class="page-note">%s %s</p>' % (icon("info", 16), esc(note)) if note else ""
    return """
<section class="page-head">
  <div class="container">
    <nav class="crumbs" aria-label="breadcrumb"><a href="index.html">%s</a> <span>/</span> <span>%s</span></nav>
    <h1>%s</h1>
    <p class="lead">%s</p>
    %s
  </div>
</section>""" % (esc(c["nav_home"]), esc(title), esc(title), esc(lead), n)


def facts_card(title, facts, note):
    rows = "\n        ".join(
        '<li%s><strong>%s</strong><span>%s</span></li>'
        % (' class="is-ph"' if item[2] else "", esc(item[0]), esc(item[1]))
        for item in facts
    )
    return """
      <div class="stats-card">
        <h3>%s</h3>
        <ul class="stats">
        %s
        </ul>
        <p class="stats-note">%s</p>
      </div>""" % (esc(title), rows, esc(note))


# --------------------------------------------------------------------------- #
# Home
# --------------------------------------------------------------------------- #
GEO_DEFS = """<defs>
      <linearGradient id="gw" x1="0" y1="0" x2=".35" y2="1">
        <stop offset="0" stop-color="#fffdf8"/><stop offset=".45" stop-color="#faf6ec"/><stop offset="1" stop-color="#efeade"/>
      </linearGradient>
      <linearGradient id="gd" x1="0" y1="0" x2=".3" y2="1">
        <stop offset="0" stop-color="#f4efe5"/><stop offset=".5" stop-color="#ebe5d6"/><stop offset="1" stop-color="#dcd4c2"/>
      </linearGradient>
      <linearGradient id="gwd" x1="0" y1="0" x2=".35" y2="1">
        <stop offset="0" stop-color="#fbf7ee"/><stop offset=".45" stop-color="#f6f1e6"/><stop offset="1" stop-color="#ede8dd"/>
      </linearGradient>
      <linearGradient id="gg" x1="0" y1="0" x2=".35" y2="1">
        <stop offset="0" stop-color="#ffffff" stop-opacity=".9"/>
        <stop offset=".42" stop-color="#86d5f7" stop-opacity=".18"/>
        <stop offset="1" stop-color="#c2cad2" stop-opacity=".62"/>
      </linearGradient>
      <linearGradient id="gg2" x1="0" y1="0" x2=".3" y2="1">
        <stop offset="0" stop-color="#ffffff" stop-opacity=".84"/>
        <stop offset=".46" stop-color="#86d5f7" stop-opacity=".22"/>
        <stop offset="1" stop-color="#b9c3cc" stop-opacity=".7"/>
      </linearGradient>
      <filter id="soft" x="-25%" y="-25%" width="150%" height="150%">
        <feDropShadow dx="0" dy="9" stdDeviation="11" flood-color="#123060" flood-opacity=".12"/>
      </filter>
      <filter id="soft2" x="-25%" y="-25%" width="150%" height="150%">
        <feDropShadow dx="0" dy="9" stdDeviation="10" flood-color="#123060" flood-opacity=".16"/>
      </filter>
    </defs>"""

# phone composition, drawn for RTL and mirrored for LTR
GEO_M = """<svg class="geo-m" viewBox="0 18 390 384" preserveAspectRatio="none" aria-hidden="true" focusable="false">
    """ + GEO_DEFS + """
    <g>
      <polygon points="-24,-24 150,-24 62,64 -24,150" fill="url(#gd)"/>
      <polygon points="250,-24 414,-24 414,150 300,104" fill="url(#gd)"/>
      <polygon points="52,64 152,34 300,58 322,70 322,352 52,352" fill="url(#gw)"/>
      <g filter="url(#soft2)">
        <polygon points="52,64 152,34 300,58 322,70 322,118 52,118" fill="#fffefa" opacity=".5"/>
        <polygon points="52,118 66,118 66,352 52,352" fill="#f7f2e7" opacity=".85"/>
        <polygon points="308,122 322,126 322,352 308,352" fill="#f7f2e7" opacity=".8"/>
      </g>
      <g filter="url(#soft2)">
        <polygon points="-30,72 96,34 96,366 -30,394" fill="url(#gg)"/>
        <polygon points="300,32 420,10 420,372 300,348" fill="url(#gg2)"/>
        <polygon points="-30,158 46,124 46,374 -30,400" fill="url(#gg)" opacity=".55"/>
        <polygon points="286,104 420,78 420,378 286,354" fill="url(#gg2)" opacity=".5"/>
      </g>
      <g opacity=".5">
        <polygon points="-30,72 96,34 96,74 -30,114" fill="#fff"/>
        <polygon points="300,32 420,10 420,44 300,68" fill="#fff"/>
      </g>
      <polygon points="52,352 262,352 262,364 52,358" fill="#e7e0d2" filter="url(#soft2)"/>
    </g>
    <g fill="none" stroke="#9c7245" stroke-opacity=".8" stroke-width="1" vector-effect="non-scaling-stroke">
      <path d="M-24 152 L52 66 L152 34 L300 58 L322 70 L416 96"/>
      <path d="M-24 166 L52 80 L152 48 L300 72 L322 84 L416 110" stroke-opacity=".3"/>
      <path d="M52 66 L52 352"/><path d="M66 118 L66 352" stroke-opacity=".55"/>
      <path d="M322 70 L322 352"/><path d="M308 122 L308 352" stroke-opacity=".55"/>
      <path d="M52 118 L322 118" stroke-opacity=".3"/>
      <path d="M-30 74 L96 34"/><path d="M300 32 L420 10"/>
      <path d="M-30 116 L96 76" stroke-opacity=".4"/><path d="M300 70 L420 48" stroke-opacity=".4"/>
      <path d="M96 34 L96 368"/><path d="M300 32 L300 350"/>
      <path d="M46 124 L46 376" stroke-opacity=".5"/><path d="M286 104 L286 356" stroke-opacity=".5"/>
      <path d="M52 352 L262 352"/>
      <path d="M-30 396 L96 368" stroke-opacity=".4"/>
      <path d="M300 350 L420 374" stroke-opacity=".4"/>
    </g>
  </svg>"""

# desktop composition, drawn for RTL and mirrored for LTR
GEO_D = """<svg class="geo-d" viewBox="0 0 760 680" preserveAspectRatio="none" aria-hidden="true" focusable="false">
    """ + GEO_DEFS + """
    <defs>
      <linearGradient id="wgd" x1="0" y1="0" x2=".72" y2=".62">
        <stop offset="0" stop-color="#fbf7ee"/><stop offset=".45" stop-color="#f6f1e5"/>
        <stop offset="1" stop-color="#efe9db"/>
      </linearGradient>
      <linearGradient id="wmfd" x1="0" y1="0" x2=".62" y2=".55">
        <stop offset="0" stop-color="#fff"/><stop offset=".42" stop-color="#fff"/>
        <stop offset=".78" stop-color="#fff" stop-opacity=".45"/>
        <stop offset="1" stop-color="#fff" stop-opacity="0"/>
      </linearGradient>
      <mask id="wmaskd" maskUnits="userSpaceOnUse" x="-520" y="-260" width="1400" height="1300">
        <rect x="-520" y="-260" width="1400" height="1300" fill="url(#wmfd)"/>
      </mask>
    </defs>
    <g>
      <polygon points="-460,-60 120,-60 -80,150 -460,340" fill="url(#gdd)"/>
      <polygon points="-460,520 -150,470 -150,760 -460,760" fill="url(#gdd)"/>
      <path d="M-460 900 L-460 210 L380 62 L620 -60 L900 -60 L900 900 Z" fill="url(#wgd)" mask="url(#wmaskd)"/>
      <g filter="url(#soft2d)">
        <polygon points="-480,120 -150,34 -150,700 -480,790" fill="url(#ggd)"/>
        <polygon points="-480,246 -300,196 -300,724 -480,800" fill="url(#ggd)" opacity=".55"/>
      </g>
      <g opacity=".5">
        <polygon points="-480,120 -150,34 -150,74 -480,160" fill="#fff"/>
      </g>
      <polygon points="-460,210 -380,196 -380,760 -460,760" fill="#f7f2e7" opacity=".7"/>
      <polygon points="-460,600 250,562 250,590 -460,632" fill="#e7e0d2" filter="url(#soft2d)" mask="url(#wmaskd)"/>
    </g>
    <g fill="none" stroke="#9c7245" stroke-opacity=".8" stroke-width="1" vector-effect="non-scaling-stroke">
      <path d="M-460 218 L380 70 L620 -52"/>
      <path d="M-460 242 L380 94 L620 -28" stroke-opacity=".28"/>
      <path d="M-150 40 L-150 700"/><path d="M-380 200 L-380 760"/>
      <path d="M-480 122 L-150 36"/><path d="M-480 248 L-300 198" stroke-opacity=".45"/>
      <path d="M-480 792 L-150 702" stroke-opacity=".4"/><path d="M-480 802 L-300 726" stroke-opacity=".3"/>
      <path d="M-460 300 L-80 214" stroke-opacity=".25"/>
      <path d="M-460 604 L250 566"/><path d="M-460 622 L250 584" stroke-opacity=".35"/>
    </g>
  </svg>"""

# the two compositions each carry their own copy of the shared defs, so the
# second one gets its own ids and never competes with the first for a paint server
GEO_D = re.sub(r"(#|id=\")(gwd|gg2|gg|gw|gd|soft2|soft)\b",
               lambda m: "%s%sd" % (m.group(1), m.group(2)), GEO_D)


# edge composition: the glass fins that run off the side of the page on the art
# side of the hero at desktop widths. It is anchored to the hero itself, not to
# the art column, so the fins always reach the viewport edge at any width.
EDGE_D = """<svg class="geo-edge" viewBox="0 0 200 800" preserveAspectRatio="none" aria-hidden="true" focusable="false">
    <defs>
      <linearGradient id="gge" x1="0" y1="0" x2=".35" y2="1">
        <stop offset="0" stop-color="#ffffff" stop-opacity=".92"/>
        <stop offset=".42" stop-color="#86d5f7" stop-opacity=".22"/>
        <stop offset="1" stop-color="#c2cad2" stop-opacity=".66"/>
      </linearGradient>
      <linearGradient id="gge2" x1="0" y1="0" x2=".3" y2="1">
        <stop offset="0" stop-color="#ffffff" stop-opacity=".86"/>
        <stop offset=".46" stop-color="#86d5f7" stop-opacity=".26"/>
        <stop offset="1" stop-color="#b9c3cc" stop-opacity=".72"/>
      </linearGradient>
      <linearGradient id="gde" x1="0" y1="0" x2=".3" y2="1">
        <stop offset="0" stop-color="#f4efe5"/><stop offset=".5" stop-color="#ebe5d6"/><stop offset="1" stop-color="#dcd4c2"/>
      </linearGradient>
      <filter id="softe" x="-30%" y="-30%" width="160%" height="160%">
        <feDropShadow dx="0" dy="9" stdDeviation="11" flood-color="#123060" flood-opacity=".14"/>
      </filter>
    </defs>
    <g>
      <polygon points="-30,-60 150,-60 40,150 -30,300" fill="url(#gde)"/>
      <polygon points="-30,560 120,500 120,860 -30,860" fill="url(#gde)"/>
      <g filter="url(#softe)">
        <polygon points="-30,-70 92,-130 92,880 -30,940" fill="url(#gge)"/>
        <polygon points="-30,150 168,74 168,860 -30,930" fill="url(#gge2)" opacity=".9"/>
      </g>
      <g opacity=".55">
        <polygon points="-30,-70 92,-130 92,-92 -30,-32" fill="#fff"/>
        <polygon points="-30,150 168,74 168,110 -30,186" fill="#fff"/>
      </g>
    </g>
    <g fill="none" stroke="#9c7245" stroke-opacity=".72" stroke-width="1" vector-effect="non-scaling-stroke">
      <path d="M92 -130 L92 880"/>
      <path d="M168 74 L168 860"/>
      <path d="M-30 152 L168 76"/><path d="M-30 -68 L92 -128" stroke-opacity=".45"/>
      <path d="M-30 188 L168 112" stroke-opacity=".28"/>
      <path d="M120 502 L120 860" stroke-opacity=".35"/>
    </g>
  </svg>"""


def hero(lang):
    c = C.CONTENT[lang]
    h = c["hero"]
    a = assets(lang)
    raw = h["title_2"]
    if "..." in raw:
        l1, l2 = raw.split("...", 1)
        l1 += "..."
    elif "\u2026" in raw:
        l1, l2 = raw.split("\u2026", 1)
        l1 += "\u2026"
    else:
        l1, l2 = raw, ""
    return """
<section class="hero">
  <div class="hero-art">
    <div class="hero-geo" aria-hidden="true">
      {geo}
    </div>
    <div class="hero-mark">
      <img class="hero-logo" src="{a}assets/img/logo.png" width="752" height="801" alt="{brand}">
    </div>
  </div>
  <div class="container hero-in">
    <div class="hero-copy">
      <p class="hero-kicker">{kicker}</p>
      <h1 class="hero-line"><span>{l1}</span> <span>{l2}</span></h1>
      <p class="hero-lead">{lead}</p>
      <div class="hero-cta">
        <a class="btn btn-primary" href="about.html">{cta1} {arrow}</a>
        <a class="btn btn-secondary" href="branches.html">{cta2}</a>
      </div>
    </div>
  </div>
</section>""".format(
        kicker=esc(h["title"]),
        l1=esc(l1),
        l2=esc(l2),
        lead=esc(h["lead"]),
        cta1=esc(h["cta1"]),
        arrow=icon("arrow", 18, "ico-arrow"),
        cta2=esc(h["cta2"]),
        a=a,
        wordmark=esc(c["brand"]),
        since="Since 2001",
        brand=esc(c["brand"]),
        geo=hero_scene.mobile() + hero_scene.desktop(),
    )



def cards(lang):
    c = C.CONTENT[lang]["cards"]
    icos = {"products": "box", "careers": "briefcase",
            "branches": "pin", "about": "users"}
    out = []
    for key, title, sub, href in c["items"]:
        out.append("""
    <li class="card">
      <a class="card-link" href="%s">
        <span class="card-ico">%s</span>
        <span class="card-body">
          <strong>%s</strong>
          <span class="card-sub">%s</span>
          <span class="card-more">%s %s</span>
        </span>
      </a>
    </li>""" % (href, icon(icos[key], 30), esc(title), esc(sub),
                esc("اعرف أكثر" if lang == "ar" else "Learn more"), icon("arrow", 16, "ico-arrow")))
    return """
<section class="cards">
  <div class="container">
    <div class="section-head">
      <h2>%s</h2>
      <a class="link-more" href="about.html">%s %s</a>
    </div>
    <ul class="cards-grid">
    %s
    </ul>
  </div>
</section>""" % (esc(c["title"]), esc(c["more"]), icon("arrow", 16, "ico-arrow"), "".join(out))


def about_block(lang):
    c = C.CONTENT[lang]
    ab = c["about_block"]
    a = assets(lang)
    points = "\n        ".join("<li>%s %s</li>" % (icon("check", 16), esc(p)) for p in ab["points"])
    return """
<section class="about-block">
  <div class="container about-in">
    <div class="about-media">
      <img src="{a}assets/img/about.jpg" width="1200" height="800" alt="{brand}" loading="lazy">
      {facts}
    </div>
    <div class="about-copy">
      <p class="section-eyebrow">{eyebrow}</p>
      <h2>{title}</h2>
      <p>{body}</p>
      <ul class="check-list">
        {points}
      </ul>
      <a class="btn btn-primary" href="about.html">{cta} {arrow}</a>
    </div>
  </div>
</section>""".format(
        a=a,
        wordmark=esc(c["brand"]),
        since="Since 2001",
        brand=esc(c["brand"]),
        facts=facts_card(c["pages"]["about"].get("stats_title", ""), ab["facts"], ab["facts_note"]),
        eyebrow=esc(ab["eyebrow"]),
        title=esc(ab["title"]),
        body=esc(ab["body"]),
        points=points,
        cta=esc(ab["cta"]),
        arrow=icon("arrow", 17, "ico-arrow"),
    )


def careers_teaser(lang):
    c = C.CONTENT[lang]["careers_teaser"]
    items = "\n      ".join(
        '<li class="mini-panel"><span class="mini-ico">%s</span>'
        '<span class="mini-text"><strong>%s</strong><span>%s</span></span></li>'
        % (icon(ic, 20), esc(t), esc(d)) for ic, t, d in c["items"]
    )
    return """
<section class="section">
  <div class="container careers-teaser">
    <div class="careers-teaser-copy">
      <p class="section-eyebrow">%s</p>
      <h2>%s</h2>
      <p>%s</p>
      <a class="btn btn-primary" href="careers.html">%s %s</a>
    </div>
    <ul class="mini-panels">
      %s
    </ul>
  </div>
</section>""" % (
        esc(c["eyebrow"]), esc(c["title"]), esc(c["body"]),
        esc(c["cta"]), icon("arrow", 17, "ico-arrow"), items,
    )


def cta_strip(lang):
    c = C.CONTENT[lang]["cta_strip"]
    return """
<section class="cta-strip">
  <div class="container cta-in">
    <div>
      <h2>%s</h2>
      <p>%s</p>
    </div>
    <div class="cta-actions">
      <a class="btn btn-primary" href="about.html">%s %s</a>
      <a class="btn btn-secondary" href="branches.html">%s</a>
    </div>
  </div>
</section>""" % (esc(c["title"]), esc(c["body"]), esc(c["btn"]),
                 icon("arrow", 17, "ico-arrow"), esc(c["btn2"]))


def home_branches(lang):
    c = C.CONTENT[lang]["home_branches"]
    tags = "\n      ".join(
        '<li class="tag-pill%s">%s</li>' % (" is-ph" if ph else "", esc(name))
        for name, ph in c["govs"]
    )
    return """
<section class="section section-ivory">
  <div class="container home-strip">
    <p class="section-eyebrow">%s</p>
    <h2>%s</h2>
    <p class="home-strip-lead">%s</p>
    <ul class="tag-row" aria-label="%s">
      %s
    </ul>
    <a class="btn btn-primary" href="branches.html">%s %s</a>
  </div>
</section>""" % (
        esc(c["eyebrow"]), esc(c["title"]), esc(c["body"]), esc(c["title"]), tags,
        esc(c["cta"]), icon("arrow", 17, "ico-arrow"),
    )


def home_products(lang):
    c = C.CONTENT[lang]["home_products"]
    tags = "\n      ".join('<li class="tag-pill">%s</li>' % esc(t) for t in c["cats"])
    return """
<section class="section section-ivory">
  <div class="container home-strip">
    <p class="section-eyebrow">%s</p>
    <h2>%s</h2>
    <p class="home-strip-lead">%s</p>
    <ul class="tag-row" aria-label="%s">
      %s
    </ul>
    <a class="btn btn-primary" href="products.html">%s %s</a>
  </div>
</section>""" % (
        esc(c["eyebrow"]), esc(c["title"]), esc(c["body"]), esc(c["title"]), tags,
        esc(c["cta"]), icon("arrow", 17, "ico-arrow"),
    )


def build_home(lang):
    c = C.CONTENT[lang]
    body = "\n".join([hero(lang), home_branches(lang),
                      careers_teaser(lang), home_products(lang), cards(lang)])
    return shell(lang, "home", c["nav_home"], c["hero"]["lead"], body, "page-home")


# --------------------------------------------------------------------------- #
# About
# --------------------------------------------------------------------------- #
START_YEAR = 2001
# The company approved "26 years of success and excellence". That number is the
# floor: from 2027 on the figure follows the calendar by itself, so the approved
# copy never has to be rewritten as the years pass.
APPROVED_YEARS = 26


def years_of_success():
    return max(APPROVED_YEARS, date.today().year - START_YEAR)


def build_about(lang):
    c = C.CONTENT[lang]
    p = c["pages"]["about"]
    intro, chair, gal = p["intro"], p["chair"], p["gallery"]
    years = years_of_success()
    end_year = date.today().year
    facts = "\n        ".join(
        '<li><strong>%s</strong><span>%s</span></li>'
        % (esc(num.format(years=years)), esc(label)) for _, num, label in intro["facts"]
    )
    slots = "\n        ".join(
        '<li class="gallery-slot">%s<span>%s</span><em>%s</em></li>'
        % (icon("image", 26), esc(name), esc(gal["slot_note"])) for name in gal["slots"]
    )
    body = """
%s
<section class="section">
  <div class="container about-intro">
    <div class="about-intro-copy">
      <p class="section-eyebrow">%s</p>
      <h2>%s</h2>
      <p class="about-tagline">%s</p>
      <p class="about-lede">%s</p>
      <p class="about-since">%s</p>
    </div>
    <ul class="fact-cards">
        %s
    </ul>
  </div>
</section>

<section class="section section-ivory">
  <div class="container chair">
    <div class="chair-copy">
      <p class="section-eyebrow">%s</p>
      <h2>%s</h2>
      <p class="chair-role">%s</p>
      <div class="chair-msg ph-frame"><p>%s</p></div>
    </div>
    <figure class="video-slot">
      <div class="video-frame ph-frame"><span class="video-play">%s</span></div>
      <figcaption>%s <span class="video-note">%s</span></figcaption>
    </figure>
  </div>
</section>

<section class="section">
  <div class="container">
    <p class="section-eyebrow">%s</p>
    <h2 class="section-title">%s</h2>
    <p class="section-lead">%s</p>
    <figure class="journey-collage">
      <button class="collage-open" type="button" aria-haspopup="dialog"
              aria-controls="collageLightbox" aria-label="%s">
        <img src="%sassets/img/journey-collage.jpg" width="1066" height="1280" alt="%s" loading="lazy">
      </button>
    </figure>
    <ul class="gallery-grid">
        %s
    </ul>
    <p class="gallery-range">%s</p>
  </div>
</section>

<section class="closing-band">
  <div class="container">
    <p class="closing-line">%s</p>
    <p class="closing-brand">%s</p>
  </div>
</section>""" % (
        page_head(c, p["title"], p["lead"], c["ph_note"]),
        esc(intro["eyebrow"]), esc(intro["name"]), esc(intro["tagline"]),
        esc(intro["body"]), esc(intro["since"]), facts,
        esc(chair["eyebrow"]), esc(chair["name"]), esc(chair["role"]), esc(chair["msg_ph"]),
        icon("play", 26), esc(chair["video_ph"]), esc(chair["video_note"]),
        esc(gal["eyebrow"]), esc(gal["title"]), esc(gal["lead"].format(end=end_year)),
        esc(gal["collage_open"]),
        assets(lang), esc(gal["collage_alt"]),
        slots, esc(gal["range"].format(end=end_year)),
        esc(p["closing"]["line"]), esc(p["closing"]["brand"]),
    )
    lightbox = """
<div class="collage-lightbox" id="collageLightbox" role="dialog" aria-modal="true"
     aria-label="%s" hidden>
  <div class="cl-stage" data-stage>
    <img class="cl-img" data-img src="%sassets/img/journey-collage.jpg"
         width="1066" height="1280" alt="%s" draggable="false">
  </div>
  <div class="cl-tools">
    <button class="cl-btn" type="button" data-zoom-out aria-label="%s">%s</button>
    <button class="cl-btn" type="button" data-reset aria-label="%s">%s</button>
    <button class="cl-btn" type="button" data-zoom-in aria-label="%s">%s</button>
  </div>
  <button class="cl-close" type="button" data-close aria-label="%s">%s</button>
</div>
<script src="%sassets/js/collage.js" defer></script>""" % (
        esc(gal["collage_dialog"]), assets(lang), esc(gal["collage_alt"]),
        esc(gal["zoom_out"]), icon("minus", 20),
        esc(gal["zoom_reset"]), icon("fit", 20),
        esc(gal["zoom_in"]), icon("plus", 20),
        esc(gal["close"]), icon("close", 22),
        assets(lang),
    )
    return shell(lang, "about", p["title"], p["lead"], body, "", lightbox)


# --------------------------------------------------------------------------- #
# Products
# --------------------------------------------------------------------------- #
PRODUCTS_JSON = os.path.join(ROOT, "src", "products.json")
CAT_KEYS = ["men", "women", "kids"]
FILTER_KEYS = ["all", "men", "women", "kids"]
NUM_RUN = re.compile(r'(\d+(?:-\d+)+)')


def load_products():
    """Product records imported from the company catalogue, if any."""
    try:
        with io.open(PRODUCTS_JSON, encoding="utf-8") as fh:
            data = json.load(fh)
    except (IOError, OSError, ValueError):
        return []
    items = [p for p in data.get("products", []) if p.get("images")]
    return items


def product_card(lang, item, a, p):
    """One store card, built from an imported product record."""
    name = (item.get("name_%s" % lang) or item.get("name_ar") or item.get("name") or "")
    cats = [c for c in (item.get("categories") or []) if c in CAT_KEYS]
    cat_label = " · ".join(p["filters"][CAT_KEYS.index(c) + 1] for c in cats)
    cur = p["price_cur"]
    images = item["images"]
    price = (item.get("price") or "").strip()
    old = (item.get("price_old") or "").strip()

    price_html = ""
    if price:
        old_html = ""
        try:
            if old and int(old) > int(price):
                old_html = ' <s class="price-old">%s %s</s>' % (esc(old), esc(cur))
        except ValueError:
            old_html = ""
        price_html = '<p class="product-price"><span class="price-now">%s %s</span>%s</p>' % (
            esc(price), esc(cur), old_html)

    sold_out = item.get("availability") == "sold_out"
    if sold_out:
        price_html += '<span class="product-soldout">%s</span>' % esc(p["sold_out"])

    thumbs = ""
    if len(images) > 1:
        thumbs = '<div class="product-thumbs">%s</div>' % "".join(
            '<button class="product-thumb" type="button" aria-label="%s">'
            '<img src="%s" alt="" loading="lazy" decoding="async"></button>'
            % (esc(name), esc(a + img)) for img in images[1:])

    name_html = NUM_RUN.sub(r'<span dir="ltr">\1</span>', esc(name))

    return """
      <li class="product-card%s" data-cat="%s" data-name="%s">
        <div class="product-media has-img">
          <img src="%s" alt="%s" loading="lazy" decoding="async">
        </div>%s
        <div class="product-body">
          %s<strong class="product-name">%s</strong>%s
        </div>
      </li>""" % (
        " is-sold-out" if sold_out else "",
        esc(" ".join(cats)),
        esc(name),
        esc(a + images[0]),
        esc(name),
        thumbs,
        ('<span class="product-cat">%s</span>' % esc(cat_label)) if cat_label else "",
        name_html,
        price_html,
    )


def build_products(lang):
    c = C.CONTENT[lang]
    p = c["pages"]["products"]
    a = assets(lang)
    real = load_products()
    if real:
        cards_html = [product_card(lang, item, a, p) for item in real]
    else:
        cats = ["men", "women", "kids", "men", "women", "kids"]
        cards_html = []
        for i, cat in enumerate(cats):
            cards_html.append("""
      <li class="product-card ph-card" data-cat="%s" data-name="%s %s">
        <div class="product-media">%s</div>
        <div class="product-body">
          <span class="product-cat">%s</span>
          <strong class="product-name">%s</strong>
          <span class="product-soon">%s</span>
        </div>
      </li>""" % (
                cat, esc(p["item_name"]), i + 1,
                icon("box", 34),
                esc(p["filters"][cats.index(cat) + 1] if cats.index(cat) + 1 < len(p["filters"]) else p["item_cat"]),
                ph("%s %d" % (p["item_name"], i + 1)),
                esc(p["soon"]),
            ))
    hidden = set(p.get("hidden_filters") or [])
    chips = "".join(
        '<button class="chip%s" type="button" data-filter="%s" aria-pressed="%s">%s</button>'
        % (" is-active" if i == 0 else "", FILTER_KEYS[i],
           "true" if i == 0 else "false", esc(f))
        for i, f in enumerate(p["filters"])
        if FILTER_KEYS[i] not in hidden
    )
    body = """
%s
<section class="section">
  <div class="container">
    <div class="products-bar">
      <div class="chips" role="group" aria-label="%s">%s</div>
      <p class="products-count" data-count></p>
    </div>
    <ul class="products-grid" id="products-grid">
      %s
    </ul>
    <p class="empty-state" id="products-empty" hidden>%s</p>
    <p class="note">%s</p>
  </div>
</section>
%s""" % (
        page_head(c, p["title"], p["lead"], None if real else c["ph_note"]),
        esc(p["title"]), chips,
        "".join(cards_html),
        esc(p["empty"]),
        esc(p["note"]),
        cta_strip(lang),
    )
    return shell(lang, "products", p["title"], p["lead"], body)


def career_panel(panel, anchor):
    return """
    <article class="career-panel" id="%s">
      <h2>%s</h2>
      <p>%s</p>
      <div class="poster ph-frame"><span>%s</span></div>
      <p class="career-path">%s</p>
      <p class="career-soon">%s</p>
    </article>""" % (
        anchor, esc(panel["title"]), esc(panel["body"]),
        esc(panel["poster_ph"]), esc(panel["path"]), esc(panel["soon"]),
    )


def apply_block(p, key, title, soon):
    fields = "".join('<li>%s</li>' % esc(f) for f in p["fields"])
    return """
      <article class="apply-card" id="apply-%s">
        <h3>%s</h3>
        <ul class="fields-grid">%s</ul>
        <p class="career-soon">%s</p>
      </article>""" % (key, esc(title), fields, esc(soon))


def careers_hero(c, p, prefix):
    """The careers opening: the company's tree artwork first, then the page
    title, then the slogan, as one composition."""
    return """
<section class="careers-hero">
  <div class="container">
    <nav class="crumbs" aria-label="breadcrumb"><a href="index.html">%s</a> <span>/</span> <span>%s</span></nav>
    <figure class="careers-hero-figure">
      <img src="%sassets/img/salam-tree.jpg" width="1280" height="1024" alt="%s">
    </figure>
    <div class="careers-hero-copy">
      <h1>%s</h1>
      <p class="careers-slogan">%s</p>
      <p class="careers-intro">%s</p>
    </div>
  </div>
</section>""" % (
        esc(c["nav_home"]), esc(p["title"]),
        prefix, esc(p["hero_alt"]),
        esc(p["title"]), esc(p["slogan"]),
        esc(p["lead"]),
    )


def build_careers(lang):
    c = C.CONTENT[lang]
    p = c["pages"]["careers"]
    body = """
%s
<section class="section careers-paths">
  <div class="container">
    <div class="careers-split">
      %s
      %s
    </div>
  </div>
</section>

<section class="section section-ivory">
  <div class="container">
    <p class="careers-note">%s %s</p>
  </div>
</section>
%s""" % (
        careers_hero(c, p, assets(lang)),
        career_panel(p["online"], "online"),
        career_panel(p["offline"], "offline"),
        icon("info", 18), esc(p["note"]),
        cta_strip(lang),
    )
    return shell(lang, "careers", p["title"], p["lead"], body)


# --------------------------------------------------------------------------- #
# Branches
# --------------------------------------------------------------------------- #
def build_branches(lang):
    c = C.CONTENT[lang]
    p = c["pages"]["branches"]
    govs = []
    for name, is_ph, branches in p["govs"]:
        slots = "".join(
            '<li class="branch-slot%s">%s</li>'
            % (" is-ph" if bph else "", esc(bname))
            for bname, bph in branches
        )
        govs.append("""
      <li class="gov-card%s">
        <div class="gov-head">
          <span class="gov-name">%s</span>
        </div>
        <ul class="gov-branches">%s</ul>
      </li>""" % (" is-ph" if is_ph else "", esc(name), slots))
    body = """
%s
<section class="section">
  <div class="container">
    <h2 class="section-title">%s</h2>
    <ul class="gov-grid">
      %s
    </ul>
    <p class="note">%s</p>
  </div>
</section>
%s""" % (
        page_head(c, p["title"], p["lead"], c["ph_note"]),
        esc(p["gov_title"]),
        "".join(govs),
        esc(p["note"]),
        cta_strip(lang),
    )
    return shell(lang, "branches", p["title"], p["lead"], body)


# --------------------------------------------------------------------------- #
# Contact
# --------------------------------------------------------------------------- #
def build_contact(lang):
    c = C.CONTENT[lang]
    p = c["pages"]["contact"]
    tiles = "\n      ".join(
        '<li class="contact-card is-ph"><span class="feature-ico">%s</span>'
        '<span class="contact-label">%s</span><strong>%s</strong></li>'
        % (icon(ic, 22), esc(label), esc(value))
        for ic, label, value in p["tiles"]
    )
    socials = "".join(
        '<span class="social ph-social" title="%s" aria-label="%s">%s</span>'
        % (esc(c["footer"]["social_ph"]), esc(c["footer"]["social_ph"]), icon("star", 18))
        for _ in range(3)
    )
    body = """
%s
<section class="section">
  <div class="container">
    <ul class="contact-grid">
      %s
    </ul>

    <div class="contact-social">
      <h2>%s</h2>
      <div class="socials">%s</div>
    </div>

    <p class="note">%s</p>
  </div>
</section>
%s""" % (
        page_head(c, p["title"], p["lead"], c["ph_note"]),
        tiles,
        esc(p["social_t"]), socials,
        esc(p["note"]),
        cta_strip(lang),
    )
    return shell(lang, "contact", p["title"], p["lead"], body)


# --------------------------------------------------------------------------- #
# Write
# --------------------------------------------------------------------------- #
BUILDERS = {
    "index.html": build_home,
    "about.html": build_about,
    "products.html": build_products,
    "careers.html": build_careers,
    "branches.html": build_branches,
    "contact.html": build_contact,
}


def write(path, html):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full) or ROOT, exist_ok=True)
    with open(full, "w", encoding="utf-8") as fh:
        fh.write(html)
    print("wrote %s (%d bytes)" % (path, len(html.encode("utf-8"))))


def main():
    sys.stderr.write(
        "ERROR: src/build.py is outdated and disabled for safety.\n"
        "The live site (commit ee37288) uses the Arabic-only night build with\n"
        "dark theme, night logos, og/app icons, and the product order gallery.\n"
        "Running this script would overwrite production HTML and recreate the\n"
        "cancelled en/ pages. Edit the root HTML/CSS/JS files directly until\n"
        "src/build.py is synchronized with the live site.\n"
    )
    sys.exit(1)

    for file, fn in BUILDERS.items():
        write(file, fn("ar"))
        write("en/" + file, fn("en"))

    robots = "User-agent: *\nAllow: /\n"
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as fh:
        fh.write(robots)
    print("wrote robots.txt")


if __name__ == "__main__":
    main()
