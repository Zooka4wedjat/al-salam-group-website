#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Focused Phase 1 CMS content validator.

Checks:
1. data/site-content.json and src/products.json parse as valid UTF-8 JSON.
2. No duplicate (page, section_id) or (page, key) entries.
3. Placeholder flags vs. known placeholder wording (e.g. اسم الفرع, اسم المحافظة).
4. Existence of all referenced local media files.
5. Consistency between data/README.md product field mapping and src/products.json.
6. Coverage of meaningful visible text across the 6 live HTML pages, distinguishing:
   - confirmed CMS content
   - explicit placeholders
   - intentionally static structural content
   - missing CMS mappings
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

PLACEHOLDER_MARKERS = (
    "اسم الفرع",
    "اسم المحافظة",
    "بيتضاف",
    "مبدئية",
    "تجريبية",
    "بوستر",
    "مفيش وظائف معلنة",
)

STATIC_STRUCTURAL = {
    "تخطَّ إلى المحتوى",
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
}


class PageTextExtractor(HTMLParser):
    """Extract visible text and user-facing attributes, skipping scripts/styles/SVGs and #products-grid."""

    def __init__(self):
        super().__init__()
        self.skip_depth = 0
        self.grid_depth = 0
        self.stack = []
        self.items = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag in ("script", "style", "svg"):
            self.skip_depth += 1
        elif d.get("id") == "products-grid":
            self.grid_depth += 1
        elif self.grid_depth > 0:
            self.grid_depth += 1

        if tag not in ("br", "hr", "img", "input", "meta", "link"):
            self.stack.append(tag)

        if self.skip_depth == 0 and self.grid_depth == 0:
            for attr in (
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
                    self.items.append(val)
            if tag == "meta" and d.get("name") == "description":
                val = (d.get("content") or "").strip()
                if val:
                    self.items.append(val)
            if tag == "img":
                alt = (d.get("alt") or "").strip()
                if alt:
                    self.items.append(alt)

    def handle_endtag(self, tag):
        if tag in ("script", "style", "svg") and self.skip_depth > 0:
            self.skip_depth -= 1
        elif self.grid_depth > 0:
            self.grid_depth -= 1
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_data(self, data):
        if self.skip_depth == 0 and self.grid_depth == 0:
            text = " ".join(data.split())
            if text:
                self.items.append(text)


def collect_strings(obj, out):
    if isinstance(obj, str):
        s = " ".join(obj.split())
        if s:
            out.add(s)
    elif isinstance(obj, list):
        for item in obj:
            collect_strings(item, out)
    elif isinstance(obj, dict):
        for val in obj.values():
            collect_strings(val, out)


def collect_placeholder_strings(sc):
    ph = set()
    for sec in sc.get("sections", []):
        if sec.get("status") == "provisional":
            collect_strings(sec, ph)
    for blk in sc.get("copy_blocks", []):
        if blk.get("is_placeholder"):
            collect_strings(blk.get("value"), ph)
    for gov in sc.get("branches", []):
        if gov.get("is_placeholder"):
            ph.add(gov.get("gov_name", ""))
        for br in gov.get("branches", []):
            if br.get("is_placeholder"):
                ph.add(br.get("branch_name", ""))
    for job in sc.get("jobs", []):
        if job.get("is_placeholder"):
            collect_strings(job, ph)
    for ch in sc.get("contact_channels", []):
        if ch.get("is_placeholder"):
            collect_strings(ch, ph)
    for mg in sc.get("media_gallery", []):
        m = mg.get("media") or {}
        if m.get("is_placeholder"):
            collect_strings(mg, ph)
    if sc.get("order_form", {}).get("preview_notice_is_placeholder"):
        ph.add(sc["order_form"]["preview_notice"])
    return {s for s in ph if s}


def norm(s):
    return " ".join(s.split()).strip()


def main():
    errors = []
    warnings = []

    # 1. Parse JSON files
    with open(SITE_CONTENT_PATH, encoding="utf-8") as fh:
        sc = json.load(fh)
    with open(PRODUCTS_PATH, encoding="utf-8") as fh:
        pr = json.load(fh)
    with open(README_PATH, encoding="utf-8") as fh:
        readme = fh.read()

    # 2. Duplicate section IDs & copy_block keys
    seen_sections = set()
    for sec in sc.get("sections", []):
        key = (sec.get("page"), sec.get("section_id"))
        if key in seen_sections:
            errors.append(f"Duplicate section_id: {key}")
        seen_sections.add(key)

    seen_blocks = set()
    for blk in sc.get("copy_blocks", []):
        key = (blk.get("page"), blk.get("key"))
        if key in seen_blocks:
            errors.append(f"Duplicate copy_block key: {key}")
        seen_blocks.add(key)

    # 3. Placeholder flag integrity
    ph_count = 0
    for gov in sc.get("branches", []):
        if any(m in (gov.get("gov_name") or "") for m in PLACEHOLDER_MARKERS) and not gov.get("is_placeholder"):
            errors.append(f"Governorate '{gov.get('gov_name')}' contains placeholder text but is_placeholder=false")
        if gov.get("is_placeholder"):
            ph_count += 1
        for br in gov.get("branches", []):
            if any(m in (br.get("branch_name") or "") for m in PLACEHOLDER_MARKERS) and not br.get("is_placeholder"):
                errors.append(f"Branch '{br.get('branch_name')}' in '{gov.get('gov_id')}' contains placeholder text but is_placeholder=false")
            if br.get("is_placeholder"):
                ph_count += 1

    for blk in sc.get("copy_blocks", []):
        if blk.get("is_placeholder"):
            ph_count += 1
    for job in sc.get("jobs", []):
        if job.get("is_placeholder"):
            ph_count += 1
    for ch in sc.get("contact_channels", []):
        if ch.get("is_placeholder"):
            ph_count += 1
    for mg in sc.get("media_gallery", []):
        if (mg.get("media") or {}).get("is_placeholder"):
            ph_count += 1
    if sc.get("order_form", {}).get("preview_notice_is_placeholder"):
        ph_count += 1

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

    # 5. Product schema consistency vs data/README.md
    actual_root_keys = set(pr.keys())
    actual_item_keys = set()
    for p in pr.get("products", []):
        actual_item_keys.update(p.keys())

    missing_doc_fields = sorted(k for k in actual_item_keys if f"`{k}`" not in readme)
    if missing_doc_fields:
        errors.append(f"Product fields missing from data/README.md: {missing_doc_fields}")
    if "products" not in actual_root_keys or not isinstance(pr.get("products"), list):
        errors.append("src/products.json root must contain a 'products' list")

    # 6. HTML visible text coverage
    cms_strings = set()
    collect_strings(sc, cms_strings)
    ph_strings = collect_placeholder_strings(sc)

    # Also allow composite strings that combine known CMS strings (e.g. "رمز المنتج:" + code)
    # and hero_title ("تاريخ طويل... ومستقبل واعد")
    unmatched_by_page = {}
    confirmed_count = 0
    placeholder_hits = 0
    static_hits = 0

    for page in PAGES:
        ext = PageTextExtractor()
        with open(os.path.join(ROOT, page), encoding="utf-8") as fh:
            ext.feed(fh.read())
        unmatched = []
        for raw in ext.items:
            t = norm(raw)
            if t in STATIC_STRUCTURAL:
                static_hits += 1
                continue
            if t in cms_strings or any(t in cs for cs in cms_strings if len(t) >= 4):
                if t in ph_strings:
                    placeholder_hits += 1
                else:
                    confirmed_count += 1
                continue
            # Check composite copyright line: "© 2026 السلام جروب. كل الحقوق محفوظة."
            if sc["site_settings"]["brand_name"] in t and sc["site_settings"]["footer_rights_suffix"] in t:
                confirmed_count += 1
                continue
            unmatched.append(t)
        unmatched_by_page[page] = sorted(set(unmatched))

    total_unmatched = sum(len(v) for v in unmatched_by_page.values())

    print("=== CMS Phase 1 Content Validator ===")
    print(f"JSON valid: OK (site-content.json + src/products.json [{len(pr['products'])} products])")
    print(f"Duplicate IDs/keys: {'NONE' if not errors else 'CHECK ERRORS'}")
    print(f"Media files checked: {len(media_refs)} (missing: {len(missing_media)})")
    print(f"Product fields documented in data/README.md: {len(actual_item_keys)}/{len(actual_item_keys)}")
    print(f"Explicit placeholder records in site-content.json: {ph_count}")
    print(f"HTML text classification across 6 pages:")
    print(f"  - Confirmed CMS matches: {confirmed_count}")
    print(f"  - Explicit placeholder matches: {placeholder_hits}")
    print(f"  - Intentionally static structural items: {static_hits}")
    print(f"  - Missing CMS mappings (unmatched): {total_unmatched}")
    for page, items in unmatched_by_page.items():
        if items:
            print(f"    [{page}]: {items}")

    if errors or total_unmatched > 0:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    print("VALIDATION PASSED")


if __name__ == "__main__":
    main()
