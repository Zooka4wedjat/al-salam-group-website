# Al Salam Group — Local Content Structure & CMS Preparation (Phase 1)

This directory holds the **Phase 1 local content preparation** for the future
Google Sheets + Apps Script + Google Drive CMS.

> **Status:** Local preparation only. The live static HTML pages are **not**
> connected to `data/site-content.json` yet, and no external Google Sheets,
> Apps Script, or Drive services have been created or connected.

---

## 1. Files & Data Structure

| File | Role |
| :--- | :--- |
| `data/site-content.json` | Complete structured snapshot of all editable website content (Arabic-only, exact wording from the 6 live HTML pages), with provisional flags, `pages` metadata, `order_form` copy, and media slots. |
| `src/products.json` | Canonical catalog of the 27 imported products (kept in its existing location, not duplicated). |
| `src/validate_content.py` | Focused Phase 1 validator checking JSON validity, duplicate keys/IDs, placeholder integrity, local media existence, product schema consistency, and HTML visible-text coverage. |
| `data/README.md` | Schema definitions, placeholder rules, excluded structural content, RBAC matrix, Drive workflow, Google Sheets mapping, and Phase 2 guide. |

### Top-Level Keys in `data/site-content.json`
- `site_settings` — Brand metadata, search/theme labels, navigation (`nav`), footer copy/links, `shared_cta_strip`, and `announcement_enabled` toggle.
- `pages` — Page-level `<title>`, `<meta name="description">`, and `breadcrumb_label` for all 6 pages.
- `announcements` — Optional announcement banners (currently `[]`).
- `sections` — Page sections (`page`, `section_id`, `visible`, `sort_order`, `eyebrow`, `title`, `subtitle`, `intro`, `cta_label`, `cta_href`, `status`).
- `copy_blocks` — Granular editable text blocks keyed by `(page, key)` with `is_placeholder`.
- `order_form` — Order dialog title, preview notice, field labels/placeholders, validation error messages, and confirmation copy.
- `branches` — Governorates and nested branch slots (`gov_id`, `gov_name`, `is_placeholder`, `visible`, `sort_order`, `branches[]`). Note: Alexandria (`alexandria`) is confirmed as a governorate (`is_placeholder: false`), while its unconfirmed `"اسم الفرع"` slot remains `is_placeholder: true`.
- `products_source` — Pointer to `src/products.json` plus store UI labels and category filter visibility/order.
- `jobs` — Recruitment tracks (`online`, `offline`) and future job listings with `poster` media reference.
- `contact_channels` — Phone, WhatsApp, address, and social links (all currently `is_placeholder: true`).
- `media_gallery` — About-page collage, 6 gallery slots, and careers hero artwork.

---

## 2. Intentionally Static / Structural Content (Excluded from CMS)

The following UI strings are structural accessibility/chrome elements and are intentionally excluded from CMS editing:
- Skip link (`"تخطَّ إلى المحتوى"`), menu/drawer/modal close labels (`"القائمة"`, `"إغلاق"`), breadcrumb landmark (`"breadcrumb"`) and separator (`"/"`), copyright symbol/year (`"©"`, `"2026"`).
- Lightbox zoom/navigation controls (`"تصغير"`, `"الحجم الأصلي"`, `"تكبير"`, `"إغلاق الصورة المكبرة"`, `"الصورة السابقة"`, `"الصورة التالية"`, `"تكبير الصورة"`, `"صور المنتج"`, `"صورة رحلة السلام جروب بالحجم الكامل"`, `"تكبير صورة رحلة السلام جروب"`).
- Brand logo image `alt` text (`"السلام جروب"`), inline SVG geometry, and `404.html` static error copy.

---

## 3. Canonical Product Catalog Structure (`src/products.json`)

`src/products.json` is **not** a flat array; its root is a JSON object containing import metadata and a nested `products` array:

- **Root keys:** `channel`, `imported_at`, `window_start`, `window_end`, `products` (array of 27 product objects), `price_source`.
- **Existing product record fields (`products[]`):**
  - `id`, `channel`, `message_id`, `folded_message_ids`, `post_date`, `post_date_eet`, `url`
  - `name`, `description`, `description_visible`, `images`
  - `price`, `price_old`, `price_note`, `currency`
  - `price_source` *(optional — currently present on 3 of 27 product records)*
  - `categories`, `availability`
  - `name_original`, `name_ar`, `name_en`
- **Future CMS fields (not yet in `src/products.json`; to be added in Phase 2+):**
  - `drive_file_ids`, `published_urls`, `visible`, `sort_order`

---

## 4. Media Reference Structure & Future Google Drive Workflow

Every editable image slot in `data/site-content.json` uses a consistent media reference object:

```json
{
  "local_path": "assets/img/journey-collage.jpg",
  "drive_file_id": null,
  "published_url": null,
  "alt": "كولاج صور يوثّق محطات رحلة السلام جروب",
  "is_placeholder": false
}
```

- `local_path`: Existing relative path inside `assets/img/` (preserved unchanged in Phase 1).
- `drive_file_id`: Reserved for the Google Drive file ID once uploaded in Phase 2+.
- `published_url`: Reserved for the published image URL resolved at runtime.
- `alt`: Image accessibility alt text (`null` when no `<img>` is rendered yet).
- `placeholder_text` *(optional)*: Visible placeholder text shown in empty media/poster slots when `local_path` is `null` and no `<img>` is rendered yet (`jobs[].poster`, `media_gallery[]` placeholder slots).
- **Future Upload Workflow (Phase 2+):** An authenticated admin uploads/replaces an image in the admin dashboard → Apps Script saves it to Google Drive, sets view-only link sharing, records `drive_file_id` + `published_url` in the Sheet, and keeps `local_path` as fallback.

---

## 5. Placeholder Handling

- Unconfirmed or pending business data is explicitly flagged with `"is_placeholder": true` (and `"status": "provisional"` on sections).
- Never invent phone numbers, WhatsApp numbers, street addresses, branch names/counts, or unapproved job listings.

---

## 6. Future Role & Permissions Matrix (Documentation Only)

Authentication is **not** implemented in Phase 1. In Phase 2+, Apps Script will verify the signed-in Google account against an `admins` allowlist tab:

| Role | View | Edit | Publish | Manage Users / Settings |
| :--- | :--- | :--- | :--- | :--- |
| **System Administrator** | All tabs, audit logs, orders | All tabs & `site_settings` | Yes (all + rollback) | Yes (roles, allowlist, backups) |
| **Content Editor** | `sections`, `copy_blocks`, `media_gallery`, `announcements`, `contact_channels` | `sections`, `copy_blocks`, `media_gallery`, `announcements`, `contact_channels` | Yes (content only) | No |
| **Branch Manager** | `branches`, `contact_channels` | `branches` (names, addresses, hours, phones, visibility) | Yes (branches) | No |
| **Products Manager** | `products`, `products_source` | `products` (names, prices, categories, availability, images, visibility) | Yes (catalog) | No |
| **Recruitment Manager** | `jobs` | `jobs` (tracks, posters, open roles, apply links, visibility) | Yes (jobs) | No |

*Customer order records (`El-Salam-Orders`) remain in a separate spreadsheet, isolated from CMS permissions.*

---

## 7. Google Sheets Field Mapping

| Local JSON Source | Future Google Sheet Tab | Columns |
| :--- | :--- | :--- |
| `site_settings` | `site_settings` | `key`, `value`, `note` |
| `pages[]` | `pages` | `page_id`, `file`, `title`, `meta_description`, `breadcrumb_label` |
| `announcements[]` | `announcements` | `id`, `text`, `link_label`, `link_href`, `visible`, `sort_order`, `starts_at`, `ends_at` |
| `sections[]` | `sections` | `page`, `section_id`, `visible`, `sort_order`, `eyebrow`, `title`, `subtitle`, `intro`, `cta_label`, `cta_href`, `secondary_cta_label`, `secondary_cta_href`, `status` |
| `copy_blocks[]` | `copy_blocks` | `page`, `key`, `value`, `is_placeholder` |
| `order_form` | `order_form` | `group`, `key`, `label`, `placeholder`, `required`, `value` |
| `branches[]` | `branches` | `gov_id`, `gov_name`, `gov_is_placeholder`, `branch_id`, `branch_name`, `address`, `phone`, `hours`, `is_placeholder`, `visible`, `sort_order` |
| `products_source` | `products_source` | `canonical_file`, `currency_label`, `order_button_label`, `empty_state_label`, `future_ui_labels` (`sold_out_label`), `filters[]` (`key`, `label`, `visible`, `sort_order`) |
| `src/products.json` (`products[]`) | `products` | **Existing:** `id`, `channel`, `message_id`, `folded_message_ids`, `post_date`, `post_date_eet`, `url`, `name`, `description`, `description_visible`, `images`, `price`, `price_old`, `price_note`, `price_source` *(optional, 3/27)*, `categories`, `availability`, `currency`, `name_original`, `name_ar`, `name_en` · **Future CMS:** `drive_file_ids`, `published_urls`, `visible`, `sort_order` |
| `jobs[]` | `jobs` | `id`, `track`, `title`, `summary`, `path_label`, `status_note`, `apply_url`, `poster_local_path`, `poster_drive_file_id`, `poster_published_url`, `poster_alt`, `poster_placeholder_text`, `is_placeholder`, `visible`, `sort_order` |
| `contact_channels[]` | `contact_channels` | `id`, `type`, `label`, `value`, `href`, `is_placeholder`, `visible`, `sort_order` |
| `media_gallery[]` | `media_gallery` | `page`, `slot_id`, `caption`, `internal_label`, `local_path`, `drive_file_id`, `published_url`, `alt`, `placeholder_text`, `is_placeholder`, `visible`, `sort_order` |

---

## 8. Validation & Phase 2 Connection

Run the local content validator from the repository root:

```bash
python3 src/validate_content.py
```

The validator performs:
- **JSON & Duplicate Checks:** UTF-8 JSON parsing plus duplicate `(page, section_id)` and `(page, key)` detection.
- **Placeholder Integrity:** Scans CMS content fields for placeholder markers (including `بيتضاف` / `بتتضاف`) while allowlisting explanatory meta-notices (`shared.provisional_notice`).
- **Local Media Verification:** Confirms all `local_path` and `src/products.json` `images[]` paths exist on disk.
- **Product Schema & README Consistency:** Verifies root keys, item keys (required vs. optional `price_source`), and absence of future CMS fields in `src/products.json`, scoped specifically to **Section 3** and the `products` row in **Section 7**.
- **Page-Scoped Exact HTML Coverage:** Extracts visible text and user-facing attributes (`aria-label`, `title`, `img[alt]`, `placeholder`, `meta[name="description"]`, `og:title`, `og:description`, `data-err-*`, `data-label-*`) across all 6 HTML pages, verifies balanced parser state (`grid_depth == 0`, `skip_depth == 0`), and performs exact page-scoped matching (plus shared `site_settings` / `shared` copy blocks / `home` governorates / exact copyright template). Dynamic product cards inside `#products-grid` on `products.html` are intentionally excluded from HTML text coverage and validated against `src/products.json` instead.

In **Phase 2**, Google Sheets (`El-Salam-CMS` + separate `El-Salam-Orders`), Apps Script (`doGet` / `doPost`), and progressive frontend hydration (`assets/js/cms.js`) will connect to this exact schema while keeping the static HTML as instant fallback.
