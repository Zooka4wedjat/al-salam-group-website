#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Focused Phase 1 CMS content validator.

Checks:
1. data/site-content.json and src/products.json parse as valid UTF-8 JSON.
2. Duplicate (page, section_id) and (page, key) detection (reported independently).
3. Recursive placeholder integrity across all user-facing CMS fields (with narrow
   allowlisting for explanatory meta-notices such as shared.provisional_notice)
   and accurate placeholder-only string classification.
4. Existence of all referenced local media files.
5. Subsection-scoped consistency between data/README.md (Sections 3 & 7) and
   src/products.json: Root keys, Existing item keys (with per-field optionality),
   and Future CMS fields validated independently.
6. Tag-aware HTML parser state and page-scoped exact HTML coverage across the
   6 live HTML pages (excluding #products-grid), including user-facing attributes.
"""

import json
import os
import re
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
    "footer_contact_link_href", "apply_url",
    "id", "page_id", "section_id", "branch_id", "gov_id", "slot_id",
    "key", "file", "page", "track", "type", "local_path", "drive_file_id",
    "published_url", "canonical_file", "note", "internal_label",
})

FUTURE_PRODUCT_FIELDS = ("drive_file_ids", "published_urls", "visible", "sort_order")


def norm(s):
    return " ".join(s.split()).strip()


def is_metadata_key(key, path=""):
    if key in METADATA_KEYS or key.endswith(("_href", "_url")):
        return True
    if key == "name" and ".fields[" in path:
        return True
    if key == "future_ui_labels":
        return True
    return False


class PageTextExtractor(HTMLParser):
    """Extract visible text and user-facing attributes using a tag-aware stack."""

    def __init__(self):
        super().__init__()
        self.stack = []  # list of (tag, is_grid_root, is_skip_tag)
        self.parser_errors = []
        self.items = []  # list of (source, value)

    @property
    def grid_depth(self):
        return sum(1 for _, is_grid, _ in self.stack if is_grid)

    @property
    def skip_depth(self):
        return sum(1 for _, _, is_skip in self.stack if is_skip)

    @property
    def in_grid(self):
        return any(is_grid for _, is_grid, _ in self.stack)

    @property
    def in_skip(self):
        return any(is_skip for _, _, is_skip in self.stack)

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        is_void = tag in VOID_ELEMENTS
        is_grid_root = d.get("id") == "products-grid"
        is_skip_tag = tag in ("script", "style", "svg")

        if not is_void:
            self.stack.append((tag, is_grid_root, is_skip_tag))

        if not self.in_skip and not self.in_grid:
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
        if not self.stack:
            self.parser_errors.append(f"Unmatched closing tag </{tag}> with empty element stack")
            return
        if self.stack[-1][0] != tag:
            self.parser_errors.append(
                f"Mismatched closing tag </{tag}>; expected </{self.stack[-1][0]}>"
            )
            return
        self.stack.pop()

    def handle_data(self, data):
        if not self.in_skip and not self.in_grid:
            text = norm(data)
            if text:
                self.items.append(("text", text))

    def close(self):
        super().close()
        if self.stack:
            unclosed = [t for t, _, _ in self.stack]
            self.parser_errors.append(f"Unclosed element(s) at EOF: {unclosed}")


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
            if is_metadata_key(k, path):
                continue
            collect_user_strings(val, out, f"{path}.{k}" if path else k)


def find_marker_matches(obj, path=""):
    """Recursively find all user-facing strings containing any placeholder marker."""
    hits = []
    if isinstance(obj, str):
        matched = [m for m in PLACEHOLDER_MARKERS if m in obj]
        if matched:
            hits.append((path, obj, matched))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            hits.extend(find_marker_matches(item, f"{path}[{i}]"))
    elif isinstance(obj, dict):
        for k, val in obj.items():
            if is_metadata_key(k, path):
                continue
            hits.extend(find_marker_matches(val, f"{path}.{k}" if path else k))
    return hits


def collect_placeholder_strings(sc):
    """Collect ONLY genuine placeholder values and explicitly provisional/pending strings."""
    ph = set()

    for sec in sc.get("sections", []):
        if sec.get("status") == "provisional":
            for _, text, _ in find_marker_matches(sec, "sections"):
                ph.add(norm(text))

    for blk in sc.get("copy_blocks", []):
        if (blk.get("page"), blk.get("key")) in EXPLANATORY_NOTICE_KEYS:
            continue
        if blk.get("is_placeholder"):
            collect_user_strings(blk.get("value"), ph, "copy_blocks")

    for gov in sc.get("branches", []):
        if gov.get("is_placeholder") and gov.get("gov_name"):
            ph.add(norm(gov["gov_name"]))
        for br in gov.get("branches", []):
            if br.get("is_placeholder"):
                for f in ("branch_name", "address", "phone", "hours"):
                    if br.get(f):
                        ph.add(norm(br[f]))

    for job in sc.get("jobs", []):
        if job.get("is_placeholder"):
            for _, text, _ in find_marker_matches(job, "jobs"):
                ph.add(norm(text))
        poster = job.get("poster") or {}
        if poster.get("is_placeholder"):
            for f in ("placeholder_text", "alt"):
                if poster.get(f):
                    ph.add(norm(poster[f]))

    for ch in sc.get("contact_channels", []):
        if ch.get("is_placeholder") and ch.get("value"):
            ph.add(norm(ch["value"]))

    for mg in sc.get("media_gallery", []):
        m = mg.get("media") or {}
        if m.get("is_placeholder"):
            for f in ("placeholder_text", "alt"):
                if m.get(f):
                    ph.add(norm(m[f]))
            if mg.get("caption"):
                ph.add(norm(mg["caption"]))

    of = sc.get("order_form", {})
    if of.get("preview_notice_is_placeholder") and of.get("preview_notice"):
        ph.add(norm(of["preview_notice"]))

    return {s for s in ph if s}


def build_page_cms_strings(sc, page_file):
    """Build exact user-facing CMS string set scoped to a specific HTML page + shared content."""
    page_id = "home" if page_file == "index.html" else page_file.replace(".html", "")
    scoped = set()

    collect_user_strings(sc.get("site_settings", {}), scoped, "site_settings")
    for ann in sc.get("announcements", []):
        if ann.get("visible", True):
            collect_user_strings(ann, scoped, "announcements")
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
    """Split README Section 3 & Section 7 into Root, Existing, and Future subsections."""
    s3_marker = "## 3. Canonical Product Catalog"
    s4_marker = "## 4. Media Reference"
    s7_marker = "## 7. Google Sheets Field Mapping"
    s8_marker = "## 8. Validation"

    sec3 = ""
    if s3_marker in readme and s4_marker in readme:
        sec3 = readme[readme.index(s3_marker):readme.index(s4_marker)]

    root_marker = "- **Root keys:**"
    existing_marker = "- **Existing product record fields"
    future_marker = "- **Future CMS fields"

    sec3_root = ""
    sec3_existing = ""
    sec3_future = ""
    if root_marker in sec3 and existing_marker in sec3:
        sec3_root = sec3[sec3.index(root_marker):sec3.index(existing_marker)]
    if existing_marker in sec3 and future_marker in sec3:
        sec3_existing = sec3[sec3.index(existing_marker):sec3.index(future_marker)]
    if future_marker in sec3:
        sec3_future = sec3[sec3.index(future_marker):]

    sec7_section = ""
    sec7_products_existing = ""
    sec7_products_future = ""
    if s7_marker in readme:
        s7_end = readme.index(s8_marker) if s8_marker in readme else len(readme)
        sec7_section = readme[readme.index(s7_marker):s7_end]
        for line in sec7_section.splitlines():
            if "`src/products.json`" in line:
                if "**Existing:**" in line and "**Future CMS:**" in line:
                    ex_part = line[line.index("**Existing:**"):line.index("**Future CMS:**")]
                    fu_part = line[line.index("**Future CMS:**"):]
                    sec7_products_existing = ex_part
                    sec7_products_future = fu_part
                break

    return {
        "sec3_root": sec3_root,
        "sec3_existing": sec3_existing,
        "sec3_future": sec3_future,
        "sec7_section": sec7_section,
        "sec7_products_existing": sec7_products_existing,
        "sec7_products_future": sec7_products_future,
    }


def validate_placeholder_integrity(sc):
    """Scan all user-facing CMS fields recursively for placeholder markers and flag consistency."""
    errors = []
    warnings = []
    ph_records = []
    explanatory_notices = []

    for sec in sc.get("sections", []):
        sec_path = f"sections[{sec.get('page')}.{sec.get('section_id')}]"
        hits = find_marker_matches(sec, sec_path)
        if hits and sec.get("status") != "provisional":
            markers = sorted({m for _, _, ms in hits for m in ms})
            errors.append(f"{sec_path} contains placeholder/pending wording ({markers}) but status={sec.get('status')!r}")
        if sec.get("status") == "provisional":
            ph_records.append(("provisional_section", sec_path))

    for blk in sc.get("copy_blocks", []):
        bkey = (blk.get("page"), blk.get("key"))
        bpath = f"copy_blocks[{blk.get('page')}.{blk.get('key')}]"
        hits = find_marker_matches(blk.get("value"), bpath)
        if bkey in EXPLANATORY_NOTICE_KEYS:
            if blk.get("is_placeholder"):
                errors.append(f"{bpath} is an explanatory notice and should have is_placeholder=false")
            else:
                explanatory_notices.append(bpath)
        elif hits and not blk.get("is_placeholder"):
            markers = sorted({m for _, _, ms in hits for m in ms})
            errors.append(f"{bpath} contains placeholder marker(s) {markers} but is_placeholder=false")
        if blk.get("is_placeholder"):
            ph_records.append(("copy_block", bpath))

    for gov in sc.get("branches", []):
        gpath = f"branches[{gov.get('gov_id')}]"
        gov_hits = find_marker_matches(gov.get("gov_name") or "", f"{gpath}.gov_name")
        if gov_hits and not gov.get("is_placeholder"):
            markers = sorted({m for _, _, ms in gov_hits for m in ms})
            errors.append(f"{gpath} contains placeholder marker(s) {markers} but is_placeholder=false")
        if gov.get("is_placeholder"):
            ph_records.append(("branch_gov", gpath))
        for br in gov.get("branches", []):
            bpath = f"{gpath}.{br.get('branch_id')}"
            br_hits = find_marker_matches(br, bpath)
            if br_hits and not br.get("is_placeholder"):
                markers = sorted({m for _, _, ms in br_hits for m in ms})
                fields = sorted({p for p, _, _ in br_hits})
                errors.append(f"{bpath} ({fields}) contains placeholder marker(s) {markers} but is_placeholder=false")
            if br.get("is_placeholder"):
                ph_records.append(("branch_slot", bpath))

    for job in sc.get("jobs", []):
        jpath = f"jobs[{job.get('id')}]"
        job_copy = {k: v for k, v in job.items() if k != "poster"}
        job_hits = find_marker_matches(job_copy, jpath)
        if job_hits and not job.get("is_placeholder"):
            markers = sorted({m for _, _, ms in job_hits for m in ms})
            errors.append(f"{jpath} contains placeholder marker(s) {markers} but is_placeholder=false")
        if job.get("is_placeholder"):
            ph_records.append(("job", jpath))
        poster = job.get("poster") or {}
        poster_hits = find_marker_matches(poster, f"{jpath}.poster")
        if poster_hits and not poster.get("is_placeholder"):
            markers = sorted({m for _, _, ms in poster_hits for m in ms})
            errors.append(f"{jpath}.poster contains placeholder marker(s) {markers} but is_placeholder=false")
        if poster.get("is_placeholder"):
            ph_records.append(("job_poster", f"{jpath}.poster"))

    for ch in sc.get("contact_channels", []):
        cpath = f"contact_channels[{ch.get('id')}]"
        ch_hits = find_marker_matches(ch, cpath)
        if ch_hits and not ch.get("is_placeholder"):
            markers = sorted({m for _, _, ms in ch_hits for m in ms})
            errors.append(f"{cpath} contains placeholder marker(s) {markers} but is_placeholder=false")
        if ch.get("is_placeholder"):
            ph_records.append(("contact_channel", cpath))

    for mg in sc.get("media_gallery", []):
        mpath = f"media_gallery[{mg.get('slot_id')}]"
        m = mg.get("media") or {}
        mg_hits = find_marker_matches(mg, mpath)
        if mg_hits and not m.get("is_placeholder"):
            markers = sorted({m_k for _, _, ms in mg_hits for m_k in ms})
            errors.append(f"{mpath} contains placeholder marker(s) {markers} but media.is_placeholder=false")
        if m.get("is_placeholder"):
            ph_records.append(("media_slot", mpath))

    of = sc.get("order_form", {})
    pn_hits = find_marker_matches(of.get("preview_notice") or "", "order_form.preview_notice")
    if pn_hits and not of.get("preview_notice_is_placeholder"):
        markers = sorted({m for _, _, ms in pn_hits for m in ms})
        errors.append(f"order_form.preview_notice contains placeholder marker(s) {markers} but preview_notice_is_placeholder=false")
    if of.get("preview_notice_is_placeholder"):
        ph_records.append(("order_preview_notice", "order_form.preview_notice"))
    other_of = {k: v for k, v in of.items() if k != "preview_notice"}
    for p, _, ms in find_marker_matches(other_of, "order_form"):
        errors.append(f"{p} contains unflagged placeholder marker(s) {ms}")

    ps = sc.get("products_source", {})
    for p, _, ms in find_marker_matches(ps, "products_source"):
        errors.append(f"{p} contains unflagged placeholder marker(s) {ms}")

    for idx, ann in enumerate(sc.get("announcements", [])):
        apath = f"announcements[{idx}]"
        ann_hits = find_marker_matches(ann, apath)
        if ann_hits and not ann.get("is_placeholder"):
            markers = sorted({m for _, _, ms in ann_hits for m in ms})
            errors.append(f"{apath} contains placeholder marker(s) {markers} but is_placeholder=false")
        if ann.get("is_placeholder"):
            ph_records.append(("announcement", apath))

    for p, _, ms in find_marker_matches(sc.get("site_settings", {}), "site_settings"):
        warnings.append(f"{p} contains pending-review wording (matched marker(s): {ms})")
    for pg in sc.get("pages", []):
        ppath = f"pages[{pg.get('page_id')}]"
        for p, _, ms in find_marker_matches(pg, ppath):
            warnings.append(f"{p} contains pending-review wording (matched marker(s): {ms})")

    return errors, warnings, ph_records, explanatory_notices


def validate_product_documentation(pr, readme):
    """Independently validate README Root, Existing Item, Optionality, and Future CMS sections."""
    errors = []
    if "products" not in pr or not isinstance(pr.get("products"), list):
        errors.append("src/products.json root must contain a 'products' list")

    sec = extract_readme_product_sections(readme)
    if not sec["sec3_root"] or not sec["sec3_existing"] or not sec["sec3_future"]:
        errors.append("data/README.md Section 3 must contain distinct Root, Existing, and Future CMS subsections")
    if not sec["sec7_products_existing"] or not sec["sec7_products_future"]:
        errors.append("data/README.md Section 7 'products' row must separate Existing and Future CMS fields")

    actual_root_keys = sorted(pr.keys())
    missing_root_doc = [k for k in actual_root_keys if f"`{k}`" not in sec["sec3_root"]]
    if missing_root_doc:
        errors.append(f"Product root keys missing from README Section 3 Root keys: {missing_root_doc}")

    total_products = len(pr.get("products", []))
    item_key_counts = {}
    for p in pr.get("products", []):
        for k in p.keys():
            item_key_counts[k] = item_key_counts.get(k, 0) + 1

    actual_item_keys = sorted(item_key_counts.keys())
    optional_item_keys = sorted(k for k, c in item_key_counts.items() if c < total_products)

    missing_sec3_fields = [k for k in actual_item_keys if f"`{k}`" not in sec["sec3_existing"]]
    missing_sec7_fields = [k for k in actual_item_keys if f"`{k}`" not in sec["sec7_products_existing"]]
    if missing_sec3_fields:
        errors.append(f"Product item fields missing from README Section 3 Existing fields: {missing_sec3_fields}")
    if missing_sec7_fields:
        errors.append(f"Product item fields missing from README Section 7 Existing fields: {missing_sec7_fields}")

    # Per-field optionality check: each optional field must have 'optional' on its own line in Sec 3
    # and in its own field segment in Sec 7.
    sec3_lines = sec["sec3_existing"].splitlines()
    for opt_k in optional_item_keys:
        matching_lines = [ln for ln in sec3_lines if f"`{opt_k}`" in ln]
        if not matching_lines or not any("optional" in ln.lower() for ln in matching_lines):
            errors.append(f"Optional product field '{opt_k}' must be explicitly marked optional on its own line in README Section 3")
        if not re.search(rf"`{re.escape(opt_k)}`\s*\*\(optional", sec["sec7_products_existing"], re.IGNORECASE):
            errors.append(f"Optional product field '{opt_k}' must be explicitly marked optional in README Section 7")

    # Future CMS fields must be absent from src/products.json AND documented under Future CMS in both Sec 3 & Sec 7
    present_future_fields = [f for f in FUTURE_PRODUCT_FIELDS if f in item_key_counts]
    if present_future_fields:
        errors.append(f"Future CMS fields unexpectedly present in src/products.json: {present_future_fields}")

    missing_future_sec3 = [f for f in FUTURE_PRODUCT_FIELDS if f"`{f}`" not in sec["sec3_future"]]
    missing_future_sec7 = [f for f in FUTURE_PRODUCT_FIELDS if f"`{f}`" not in sec["sec7_products_future"]]
    if missing_future_sec3:
        errors.append(f"Future CMS fields missing from README Section 3 Future CMS list: {missing_future_sec3}")
    if missing_future_sec7:
        errors.append(f"Future CMS fields missing from README Section 7 Future CMS list: {missing_future_sec7}")

    # Verify sections[].intro and media_gallery[].internal_label / placeholder_text are documented in Section 7
    sec7 = sec["sec7_section"]
    sec_row = next((l for l in sec7.splitlines() if l.startswith("| `sections[]`")), "")
    mg_row = next((l for l in sec7.splitlines() if l.startswith("| `media_gallery[]`")), "")
    if "`intro`" not in sec_row:
        errors.append("sections[].intro is not documented in README Section 7")
    if "`internal_label`" not in mg_row or "`placeholder_text`" not in mg_row:
        errors.append("media_gallery[].internal_label / placeholder_text not documented in README Section 7")

    documented_item_count = len(actual_item_keys) - len(set(missing_sec3_fields) | set(missing_sec7_fields))
    documented_root_count = len(actual_root_keys) - len(missing_root_doc)
    documented_future_count = len(FUTURE_PRODUCT_FIELDS) - len(set(missing_future_sec3) | set(missing_future_sec7))

    return {
        "errors": errors,
        "total_products": total_products,
        "actual_root_count": len(actual_root_keys),
        "documented_root_count": documented_root_count,
        "actual_item_count": len(actual_item_keys),
        "documented_item_count": documented_item_count,
        "future_count": len(FUTURE_PRODUCT_FIELDS),
        "documented_future_count": documented_future_count,
        "optional_summary": ", ".join(f"{k} [{item_key_counts[k]}/{total_products}]" for k in optional_item_keys) or "none",
    }


def main():
    dup_errors = []
    errors = []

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

    # 3. Recursive placeholder integrity
    ph_errors, warnings, ph_records, explanatory_notices = validate_placeholder_integrity(sc)
    errors.extend(ph_errors)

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

    # 5. Subsection-scoped product & schema documentation consistency
    doc_res = validate_product_documentation(pr, readme)
    errors.extend(doc_res["errors"])

    # 6. Tag-aware HTML parsing & page-scoped exact coverage
    ph_strings = collect_placeholder_strings(sc)
    expected_copyright = norm(
        f"{sc['site_settings']['brand_name']}. {sc['site_settings']['footer_rights_suffix']}"
    )

    unmatched_by_page = {}
    confirmed_count = 0
    placeholder_hits = 0
    static_hits = 0

    for page in PAGES:
        ext = PageTextExtractor()
        with open(os.path.join(ROOT, page), encoding="utf-8") as fh:
            ext.feed(fh.read())
        ext.close()
        if ext.parser_errors:
            errors.append(f"HTML parser integrity error(s) on {page}: {ext.parser_errors}")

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
    print(f"JSON valid: OK (site-content.json + src/products.json [{doc_res['total_products']} products])")
    print(f"Duplicate IDs/keys: {'NONE' if not dup_errors else f'{len(dup_errors)} FOUND'}")
    print(f"Media files checked: {len(media_refs)} (missing: {len(missing_media)})")
    print(f"Product root keys documented (README Sec 3): {doc_res['documented_root_count']}/{doc_res['actual_root_count']}")
    print(
        f"Product item fields documented (README Sec 3 & 7): "
        f"{doc_res['documented_item_count']}/{doc_res['actual_item_count']} "
        f"(optional: {doc_res['optional_summary']})"
    )
    print(f"Future CMS product fields documented (README Sec 3 & 7): {doc_res['documented_future_count']}/{doc_res['future_count']}")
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
