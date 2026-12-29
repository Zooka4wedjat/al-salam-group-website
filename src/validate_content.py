#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Focused Phase 1 CMS content validator.

Checks:
1. data/site-content.json and src/products.json parse as valid UTF-8 JSON.
2. Duplicate (page, section_id) and (page, key) detection (reported independently).
3. Placeholder flags & statuses vs. placeholder markers (including بيتضاف / بتتضاف),
   with explicit handling for explanatory meta-notices (shared.provisional_notice).
4. Existence of all referenced local media files.
5. Section-scoped consistency between data/README.md (Sections 3 & 7) and src/products.json,
   verifying root keys, item keys (required vs. optional), and absence of future CMS fields.
6. Page-scoped exact HTML coverage across the 6 live HTML pages (excluding #products-grid),
   including user-facing attributes and balanced parser state verification.
"""

import json
import os
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_CONTENT_PATH = os.path.join(ROOT, "data", "site-content.json")
PRODUCTS_PATH = os.path.join(ROOT, "src", "products.json")
README_PATH = os.path.join(ROOT, "data", "README.md")

PAGES = [
    "index.html",
    "about.html",
    "branches.html",
    "careers.html",
    "contact.html",
    "products.html",
]

VOID_ELEMENTS = frozenset({
    "area", "base", "br", "col", "embed", "hr", "img",
    "input", "link", "meta", "param", "source", "track", "wbr",
})

PLACEHOLDER_MARKERS = (
    "اسم الفرع",
    "اسم المحافظة",
    "بيتضاف",
    "بتتضاف",
    "مبدئية",
    "تجريبية",
    "بوستر",
    "مفيش وظائف معلنة",
)

EXPLANATORY_NOTICE_KEYS = frozenset({
    ("shared", "provisional_notice"),
})

STATIC_STRUCTURAL = frozenset({
    "تخطَّ إلى المحتوى",
    "breadcrumb",
    "القائمة",
    "إغلاق",
    "/",
    "©",
    "2026",
    "تصغير",
    "الحجم الأصلي",
    "تكبير",
    "إغلاق الصورة المكبرة",
    "الصورة السابقة",
    "الصورة التالية",
    "تكبير الصورة",
    "صور المنتج",
    "صورة رحلة السلام جروب بالحجم الكامل",
    "تكبير صورة رحلة السلام جروب",
})

METADATA_KEYS = frozenset({
    "$schema_version", "status", "language", "direction",
    "href", "primary_href", "secondary_href", "cta_href", "secondary_cta_href",
    "apply_url", "id", "page_id", "section_id", "branch_id", "gov_id", "slot_id",
    "key", "file", "page", "track", "type", "local_path", "drive_file_id",
    "published_url", "canonical_file", "note", "internal_label",
})

FUTURE_PRODUCT_FIELDS = ("drive_file_ids", "published_urls", "visible", "sort_order")


def norm(s):
    return " ".join(s.split()).strip()


class PageTextExtractor(HTMLParser):
    """Extract visible text and user-facing attributes, skipping scripts/styles/SVGs and #products-grid."""

    def __init__(self):
        super().__init__()
        self.skip_depth = 0
        self.grid_depth = 0
        self.items = []  # list of (source, value)

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        is_void = tag in VOID_ELEMENTS

        if tag in ("script", "style", "svg"):
            if not is_void:
                self.skip_depth += 1
        elif d.get("id") == "products-grid":
            if not is_void:
                self.grid_depth += 1
        elif self.grid_depth > 0 and not is_void:
            self.grid_depth += 1

        if self.skip_depth == 0 and self.grid_depth == 0:
            for attr in (
                "aria-label",
                "title",
                "placeholder",
                "data-err-name",
                "data-err-phone",
                "data-err-address",
                "data-err-qty",
                "data-label-auto",
                "data-label-light",
                "data-label-dark",
            ):
                val = (d.get(attr) or "").strip()
                if val:
                    self.items.append((f"@{attr}", val))
            if tag == "meta" and d.get("name") == "description":
                val = (d.get("content") or "").strip()
                if val:
                    self.items.append(("@meta:description", val))
            if tag == "meta" and d.get("property") in ("og:title", "og:description"):
                val = (d.get("content") or "").strip()
                if val:
                    self.items.append((f"@{d['property']}", val))
            if tag == "img":
                alt = (d.get("alt") or "").strip()
                if alt:
                    self.items.append(("@img:alt", alt))

    def handle_endtag(self, tag):
        if tag in VOID_ELEMENTS:
            return
        if tag in ("script", "style", "svg") and self.skip_depth > 0:
            self.skip_depth -= 1
        elif self.grid_depth > 0:
            self.grid_depth -= 1

    def handle_data(self, data):
        if self.skip_depth == 0 and self.grid_depth == 0:
            text = norm(data)
            if text:
                self.items.append(("text", text))


def collect_user_strings(obj, out, path=""):
    """Collect user-facing strings while excluding metadata keys and form field identifiers."""
    if isinstance(obj, str):
        s = norm(obj)
        if s:
            out.add(s)
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            collect_user_strings(item, out, f"{path}[{i}]")
    elif isinstance(obj, dict):
        for k, val in obj.items():
            if k in METADATA_KEYS:
                continue
            if k == "name" and ".fields[" in path:
                continue
            if k == "future_ui_labels":
                continue
            collect_user_strings(val, out, f"{path}.{k}" if path else k)


def collect_placeholder_strings(sc):
    ph = set()
    for sec in sc.get("sections", []):
        if sec.get("status") == "provisional":
            collect_user_strings(sec, ph, "sections")
    for blk in sc.get("copy_blocks", []):
        if blk.get("is_placeholder"):
            collect_user_strings(blk.get("value"), ph, "copy_blocks")
    for gov in sc.get("branches", []):
        if gov.get("is_placeholder"):
            ph.add(norm(gov.get("gov_name", "")))
        for br in gov.get("branches", []):
            if br.get("is_placeholder"):
                ph.add(norm(br.get("branch_name", "")))
    for job in sc.get("jobs", []):
        if job.get("is_placeholder"):
            collect_user_strings(job, ph, "jobs")
    for ch in sc.get("contact_channels", []):
        if ch.get("is_placeholder"):
            collect_user_strings(ch, ph, "contact_channels")
    for mg in sc.get("media_gallery", []):
        m = mg.get("media") or {}
        if m.get("is_placeholder"):
            collect_user_strings(mg, ph, "media_gallery")
    if sc.get("order_form", {}).get("preview_notice_is_placeholder"):
        ph.add(norm(sc["order_form"]["preview_notice"]))
    return {s for s in ph if s}


def build_page_cms_strings(sc, page_file):
    """Build exact user-facing CMS string set scoped to a specific HTML page + shared content."""
    page_id = "home" if page_file == "index.html" else page_file.replace(".html", "")
    scoped = set()

    collect_user_strings(sc.get("site_settings", {}), scoped, "site_settings")
    for blk in sc.get("copy_blocks", []):
        if blk.get("page") in ("shared", page_id):
            collect_user_strings(blk.get("value"), scoped, f"copy_blocks[{blk.get('key')}]")
    for pg in sc.get("pages", []):
        if pg.get("file") == page_file:
            collect_user_strings(pg, scoped, f"pages[{page_id}]")
    for sec in sc.get("sections", []):
        if sec.get("page") == page_id:
            collect_user_strings(sec, scoped, f"sections[{sec.get('section_id')}]")

    if page_id == "home":
        for gov in sc.get("branches", []):
            if gov.get("gov_name"):
                scoped.add(norm(gov["gov_name"]))
    elif page_id == "branches":
        collect_user_strings(sc.get("branches", []), scoped, "branches")
    elif page_id == "careers":
        collect_user_strings(sc.get("jobs", []), scoped, "jobs")
        collect_user_strings(
            [m for m in sc.get("media_gallery", []) if m.get("page") == "careers"],
            scoped,
            "media_gallery",
        )
    elif page_id == "contact":
        collect_user_strings(sc.get("contact_channels", []), scoped, "contact_channels")
    elif page_id == "about":
        collect_user_strings(
            [m for m in sc.get("media_gallery", []) if m.get("page") == "about"],
            scoped,
            "media_gallery",
        )
    elif page_id == "products":
        collect_user_strings(sc.get("products_source", {}), scoped, "products_source")
        collect_user_strings(sc.get("order_form", {}), scoped, "order_form")

    return scoped


def extract_readme_product_sections(readme):
    """Return Section 3 text and the products row from Section 7."""
    s3_marker = "## 3. Canonical Product Catalog"
    s4_marker = "## 4. Media Reference"
    s7_marker = "## 7. Google Sheets Field Mapping"
    s8_marker = "## 8. Validation"

    sec3 = ""
    if s3_marker in readme and s4_marker in readme:
        sec3 = readme[readme.index(s3_marker):readme.index(s4_marker)]

    sec7_products_row = ""
    if s7_marker in readme:
        s7_end = readme.index(s8_marker) if s8_marker in readme else len(readme)
        for line in readme[readme.index(s7_marker):s7_end].splitlines():
            if "`src/products.json`" in line:
                sec7_products_row = line
                break

    return sec3, sec7_products_row


def main():
    dup_errors = []
    errors = []
    warnings = []

    # 1. Parse JSON files
    with open(SITE_CONTENT_PATH, encoding="utf-8") as fh:
        sc = json.load(fh)
    with open(PRODUCTS_PATH, encoding="utf-8") as fh:
        pr = json.load(fh)
    with open(README_PATH, encoding="utf-8") as fh:
        readme = fh.read()

    # 2. Duplicate section IDs & copy_block keys (tracked independently)
    seen_sections = set()
    for sec in sc.get("sections", []):
        key = (sec.get("page"), sec.get("section_id"))
        if key in seen_sections:
            dup_errors.append(f"Duplicate section_id: {key}")
        seen_sections.add(key)

    seen_blocks = set()
    for blk in sc.get("copy_blocks", []):
        key = (blk.get("page"), blk.get("key"))
        if key in seen_blocks:
            dup_errors.append(f"Duplicate copy_block key: {key}")
        seen_blocks.add(key)

    # 3. Placeholder flag & status integrity across all CMS sections
    ph_records = []
    explanatory_notices = []

    for sec in sc.get("sections", []):
        sec_path = f"sections[{sec.get('page')}.{sec.get('section_id')}]"
        texts = [sec.get(f) or "" for f in ("eyebrow", "title", "subtitle", "intro", "cta_label", "secondary_cta_label")]
        has_marker = any(m in t for t in texts for m in PLACEHOLDER_MARKERS)
        if has_marker and sec.get("status") != "provisional":
            errors.append(f"{sec_path} contains placeholder/pending wording but status={sec.get('status')!r}")
        if sec.get("status") == "provisional":
            ph_records.append(("provisional_section", sec_path))

    for blk in sc.get("copy_blocks", []):
        bkey = (blk.get("page"), blk.get("key"))
        bpath = f"copy_blocks[{blk.get('page')}.{blk.get('key')}]"
        val = blk.get("value")
        val_strs = val if isinstance(val, list) else ([val] if isinstance(val, str) else [])
        has_marker = any(m in str(s) for s in val_strs for m in PLACEHOLDER_MARKERS)
        if bkey in EXPLANATORY_NOTICE_KEYS:
            if blk.get("is_placeholder"):
                errors.append(f"{bpath} is an explanatory notice and should have is_placeholder=false")
            else:
                explanatory_notices.append(bpath)
        elif has_marker and not blk.get("is_placeholder"):
            errors.append(f"{bpath} contains placeholder marker but is_placeholder=false")
        if blk.get("is_placeholder"):
            ph_records.append(("copy_block", bpath))

    for gov in sc.get("branches", []):
        gpath = f"branches[{gov.get('gov_id')}]"
        if any(m in (gov.get("gov_name") or "") for m in PLACEHOLDER_MARKERS) and not gov.get("is_placeholder"):
            errors.append(f"{gpath} ('{gov.get('gov_name')}') contains placeholder text but is_placeholder=false")
        if gov.get("is_placeholder"):
            ph_records.append(("branch_gov", gpath))
        for br in gov.get("branches", []):
            bpath = f"{gpath}.{br.get('branch_id')}"
            if any(m in (br.get("branch_name") or "") for m in PLACEHOLDER_MARKERS) and not br.get("is_placeholder"):
                errors.append(f"{bpath} ('{br.get('branch_name')}') contains placeholder text but is_placeholder=false")
            if br.get("is_placeholder"):
                ph_records.append(("branch_slot", bpath))

    for job in sc.get("jobs", []):
        jpath = f"jobs[{job.get('id')}]"
        j_texts = [job.get("title") or "", job.get("summary") or "", job.get("status_note") or ""]
        if any(m in t for t in j_texts for m in PLACEHOLDER_MARKERS) and not job.get("is_placeholder"):
            errors.append(f"{jpath} contains placeholder wording but is_placeholder=false")
        if job.get("is_placeholder"):
            ph_records.append(("job", jpath))
        poster = job.get("poster") or {}
        p_texts = [poster.get("alt") or "", poster.get("placeholder_text") or ""]
        if any(m in t for t in p_texts for m in PLACEHOLDER_MARKERS) and not poster.get("is_placeholder"):
            errors.append(f"{jpath}.poster contains placeholder wording but is_placeholder=false")
        if poster.get("is_placeholder"):
            ph_records.append(("job_poster", f"{jpath}.poster"))

    for ch in sc.get("contact_channels", []):
        cpath = f"contact_channels[{ch.get('id')}]"
        if any(m in (ch.get("value") or "") for m in PLACEHOLDER_MARKERS) and not ch.get("is_placeholder"):
            errors.append(f"{cpath} contains placeholder wording but is_placeholder=false")
        if ch.get("is_placeholder"):
            ph_records.append(("contact_channel", cpath))

    for mg in sc.get("media_gallery", []):
        mpath = f"media_gallery[{mg.get('slot_id')}]"
        m = mg.get("media") or {}
        if any(m_txt in (m.get("alt") or "") for m_txt in PLACEHOLDER_MARKERS) and not m.get("is_placeholder"):
            errors.append(f"{mpath}.media contains placeholder wording but is_placeholder=false")
        if m.get("is_placeholder"):
            ph_records.append(("media_slot", mpath))

    of = sc.get("order_form", {})
    if any(m in (of.get("preview_notice") or "") for m in PLACEHOLDER_MARKERS) and not of.get("preview_notice_is_placeholder"):
        errors.append("order_form.preview_notice contains placeholder wording but preview_notice_is_placeholder=false")
    if of.get("preview_notice_is_placeholder"):
        ph_records.append(("order_preview_notice", "order_form.preview_notice"))

    # Surface provisional wording in site_settings / pages as explicit warnings
    if any(m in (sc.get("site_settings", {}).get("footer_contact_body") or "") for m in PLACEHOLDER_MARKERS):
        warnings.append("site_settings.footer_contact_body contains pending-review wording ('بتتضاف')")
    for pg in sc.get("pages", []):
        if any(m in (pg.get("meta_description") or "") for m in PLACEHOLDER_MARKERS):
            warnings.append(f"pages[{pg.get('page_id')}].meta_description contains pending-review wording ('بتتضاف')")

    # 4. Local media file existence
    media_refs = []
    for mg in sc.get("media_gallery", []):
        lp = (mg.get("media") or {}).get("local_path")
        if lp:
            media_refs.append(lp)
    for job in sc.get("jobs", []):
        lp = (job.get("poster") or {}).get("local_path")
        if lp:
            media_refs.append(lp)
    for p in pr.get("products", []):
        for img in p.get("images", []):
            media_refs.append(img)

    missing_media = [m for m in media_refs if not os.path.isfile(os.path.join(ROOT, m))]
    if missing_media:
        errors.append(f"Missing local media files: {missing_media}")

    # 5. Section-scoped product schema consistency vs data/README.md
    if "products" not in pr or not isinstance(pr.get("products"), list):
        errors.append("src/products.json root must contain a 'products' list")

    sec3_text, sec7_products_row = extract_readme_product_sections(readme)
    if not sec3_text:
        errors.append("data/README.md missing Section 3 (Canonical Product Catalog)")
    if not sec7_products_row:
        errors.append("data/README.md missing 'products' row in Section 7")

    actual_root_keys = sorted(pr.keys())
    missing_root_doc = [k for k in actual_root_keys if f"`{k}`" not in sec3_text]
    if missing_root_doc:
        errors.append(f"Product root keys missing from README Section 3: {missing_root_doc}")

    total_products = len(pr.get("products", []))
    item_key_counts = {}
    for p in pr.get("products", []):
        for k in p.keys():
            item_key_counts[k] = item_key_counts.get(k, 0) + 1

    actual_item_keys = sorted(item_key_counts.keys())
    optional_item_keys = sorted(k for k, c in item_key_counts.items() if c < total_products)

    missing_sec3_fields = [k for k in actual_item_keys if f"`{k}`" not in sec3_text]
    missing_sec7_fields = [k for k in actual_item_keys if f"`{k}`" not in sec7_products_row]
    if missing_sec3_fields:
        errors.append(f"Product item fields missing from README Section 3: {missing_sec3_fields}")
    if missing_sec7_fields:
        errors.append(f"Product item fields missing from README Section 7 products row: {missing_sec7_fields}")

    for opt_k in optional_item_keys:
        if f"`{opt_k}`" in sec3_text and "optional" not in sec3_text.lower():
            errors.append(f"Optional product field '{opt_k}' not marked optional in README Section 3")

    present_future_fields = [f for f in FUTURE_PRODUCT_FIELDS if f in item_key_counts]
    if present_future_fields:
        errors.append(f"Future CMS fields unexpectedly present in src/products.json: {present_future_fields}")

    documented_item_count = len(actual_item_keys) - len(set(missing_sec3_fields) | set(missing_sec7_fields))
    documented_root_count = len(actual_root_keys) - len(missing_root_doc)

    # 6. Page-scoped exact HTML visible text & attribute coverage
    ph_strings = collect_placeholder_strings(sc)
    expected_copyright = norm(
        f"{sc['site_settings']['brand_name']}. {sc['site_settings']['footer_rights_suffix']}"
    )

    unmatched_by_page = {}
    confirmed_count = 0
    placeholder_hits = 0
    static_hits = 0
    parser_states = {}

    for page in PAGES:
        ext = PageTextExtractor()
        with open(os.path.join(ROOT, page), encoding="utf-8") as fh:
            ext.feed(fh.read())
        parser_states[page] = (ext.grid_depth, ext.skip_depth, len(ext.items))
        if ext.grid_depth != 0 or ext.skip_depth != 0:
            errors.append(
                f"Unbalanced parser state on {page}: grid_depth={ext.grid_depth}, skip_depth={ext.skip_depth}"
            )

        page_cms = build_page_cms_strings(sc, page)
        unmatched = []
        for src, raw in ext.items:
            t = norm(raw)
            if t in STATIC_STRUCTURAL:
                static_hits += 1
                continue
            if t in page_cms or t == expected_copyright:
                if t in ph_strings:
                    placeholder_hits += 1
                else:
                    confirmed_count += 1
                continue
            unmatched.append((src, t))
        unmatched_by_page[page] = sorted(set(unmatched))

    total_unmatched = sum(len(v) for v in unmatched_by_page.values())

    print("=== CMS Phase 1 Content Validator ===")
    print(f"JSON valid: OK (site-content.json + src/products.json [{total_products} products])")
    print(f"Duplicate IDs/keys: {'NONE' if not dup_errors else f'{len(dup_errors)} FOUND'}")
    print(f"Media files checked: {len(media_refs)} (missing: {len(missing_media)})")
    print(f"Product root keys documented (README Sec 3): {documented_root_count}/{len(actual_root_keys)}")
    print(
        f"Product item fields documented (README Sec 3 & 7): "
        f"{documented_item_count}/{len(actual_item_keys)} "
        f"(optional: {', '.join(f'{k} [{item_key_counts[k]}/{total_products}]' for k in optional_item_keys) or 'none'})"
    )
    print(
        f"Placeholder/provisional records: {len(ph_records)} "
        f"(explanatory notices allowlisted: {len(explanatory_notices)})"
    )
    print("HTML coverage across 6 pages (page-scoped exact match, #products-grid excluded):")
    print(f"  - Confirmed CMS matches: {confirmed_count}")
    print(f"  - Explicit placeholder/provisional matches: {placeholder_hits}")
    print(f"  - Intentionally static structural items: {static_hits}")
    print(f"  - Missing CMS mappings (unmatched): {total_unmatched}")
    for page, items in unmatched_by_page.items():
        if items:
            print(f"    [{page}]: {items}")
    if warnings:
        print(f"Warnings ({len(warnings)}):")
        for w in warnings:
            print(f"  WARN: {w}")

    all_errors = dup_errors + errors
    if all_errors or total_unmatched > 0:
        for e in all_errors:
            print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    print("VALIDATION PASSED")


if __name__ == "__main__":
    main()
