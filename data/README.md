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
| `data/site-content.json` | Complete structured snapshot of all editable website content (Arabic-only, exact wording from the live HTML), with provisional flags and media slots. |
| `src/products.json` | Canonical catalog of the 27 imported products (kept in its existing location, not duplicated). |
| `data/README.md` | Schema definitions, placeholder rules, RBAC permissions matrix, Google Drive media workflow, Google Sheets column mapping, and Phase 2 connection guide. |

### Top-Level Keys in `data/site-content.json`
- `site_settings` — Brand metadata, founded year, footer copy, search placeholder, and `announcement_enabled` toggle.
- `announcements` — Optional announcement banners (currently `[]`).
- `sections` — Page sections (`page`, `section_id`, `visible`, `sort_order`, `eyebrow`, `title`, `subtitle`, `cta_label`, `cta_href`, `status`).
- `copy_blocks` — Granular editable text blocks keyed by `(page, key)` with `is_placeholder`.
- `branches` — Governorates and nested branch slots (`gov_id`, `gov_name`, `is_placeholder`, `visible`, `sort_order`, `branches[]`).
- `products_source` — Reference to `src/products.json` plus store UI labels and category filter visibility/order.
- `jobs` — Recruitment tracks (`online`, `offline`) and future job listings with `poster` media reference.
- `contact_channels` — Phone, WhatsApp, address, and social links (all currently `is_placeholder: true`).
- `media_gallery` — About-page collage, 6 gallery slots, and careers hero artwork.

---

## 2. Media Reference Structure & Future Google Drive Workflow

Every editable image slot uses a consistent media reference object:

```json
{
  "local_path": "assets/img/journey-collage.jpg",
  "drive_file_id": null,
  "published_url": null,
  "alt": "كولاج صور يوثّق محطات رحلة السلام جروب",
  "is_placeholder": false
}
```

- `local_path`: Existing relative path inside `assets/img/` (used as fallback/baseline; never altered in Phase 1).
- `drive_file_id`: Reserved for the Google Drive file ID once uploaded in Phase 2+.
- `published_url`: Reserved for the public CDN/Drive image URL (`https://lh3.googleusercontent.com/d/<FILE_ID>` or equivalent) resolved at runtime.
- **Future Upload Workflow (Phase 2+):** An authenticated admin uploads/replaces an image in the admin dashboard → Apps Script saves it to a designated Google Drive folder, sets view-only public link sharing, records `drive_file_id` + `published_url` in the Sheet, and keeps `local_path` intact as fallback.

---

## 3. Placeholder Handling

- Any unconfirmed or pending business item is explicitly flagged with `"is_placeholder": true` (and `"status": "provisional"` on sections).
- **Never** invent phone numbers, WhatsApp numbers, street addresses, branch counts, or unapproved job listings.
- When `is_placeholder` is `true`, the frontend renders dashed placeholder styling (`.is-ph` / `.ph-frame`); when an authorized editor supplies verified data and sets `is_placeholder` to `false`, the live component renders normal confirmed styling.

---

## 4. Future Role & Permissions Matrix (Documentation Only)

Authentication is **not** implemented in Phase 1. In Phase 2+, Apps Script will verify the signed-in Google account against an `admins` allowlist tab and enforce:

| Role | View | Edit | Publish | Manage Users / Settings |
| :--- | :--- | :--- | :--- | :--- |
| **System Administrator** | All tabs, audit logs, orders | All tabs & `site_settings` | Yes (all + rollback) | Yes (roles, allowlist, backups) |
| **Content Editor** | `sections`, `copy_blocks`, `media_gallery`, `announcements`, `contact_channels` | `sections`, `copy_blocks`, `media_gallery`, `announcements`, `contact_channels` | Yes (content only) | No |
| **Branch Manager** | `branches`, `contact_channels` | `branches` (names, addresses, hours, phones, visibility) | Yes (branches) | No |
| **Products Manager** | `products`, `products_source` | `products` (names, prices, categories, availability, images, visibility) | Yes (catalog) | No |
| **Recruitment Manager** | `jobs` | `jobs` (tracks, posters, open roles, apply links, visibility) | Yes (jobs) | No |

*Customer order records (`El-Salam-Orders`) remain in a separate spreadsheet, isolated from CMS permissions.*

---

## 5. Google Sheets Field Mapping

| Local JSON Source | Future Google Sheet Tab | Columns |
| :--- | :--- | :--- |
| `site_settings` | `site_settings` | `key`, `value`, `note` |
| `announcements[]` | `announcements` | `id`, `text`, `link_label`, `link_href`, `visible`, `sort_order`, `starts_at`, `ends_at` |
| `sections[]` | `sections` | `page`, `section_id`, `visible`, `sort_order`, `eyebrow`, `title`, `subtitle`, `cta_label`, `cta_href`, `secondary_cta_label`, `secondary_cta_href`, `status` |
| `copy_blocks[]` | `copy_blocks` | `page`, `key`, `value`, `is_placeholder` |
| `branches[]` | `branches` | `gov_id`, `gov_name`, `branch_id`, `branch_name`, `address`, `phone`, `hours`, `is_placeholder`, `visible`, `sort_order` |
| `src/products.json` (`products[]`) | `products` | `id`, `message_id`, `name_ar`, `price`, `price_old`, `currency`, `categories`, `availability`, `images_local`, `drive_file_ids`, `published_urls`, `visible`, `sort_order` |
| `jobs[]` | `jobs` | `id`, `track`, `title`, `summary`, `path_label`, `status_note`, `apply_url`, `poster_local_path`, `poster_drive_file_id`, `poster_published_url`, `poster_alt`, `is_placeholder`, `visible`, `sort_order` |
| `contact_channels[]` | `contact_channels` | `id`, `type`, `label`, `value`, `href`, `is_placeholder`, `visible`, `sort_order` |
| `media_gallery[]` | `media_gallery` | `page`, `slot_id`, `caption`, `local_path`, `drive_file_id`, `published_url`, `alt`, `is_placeholder`, `visible`, `sort_order` |

---

## 6. How Phase 2 Connects This Data

1. **Create the Google Sheet** (`El-Salam-CMS`) with the 9 tabs above and seed them from `data/site-content.json` and `src/products.json`.
2. **Deploy a Google Apps Script Web App**:
   - `doGet`: Returns cached public JSON matching the exact `data/site-content.json` + `products` structure (no PII, no credentials).
   - `doPost`: Validates OAuth/session identity against the RBAC table, writes draft/published edits, handles Drive image uploads, and saves rollback snapshots.
3. **Add Progressive Hydration (`assets/js/cms.js`)**:
   - Existing static HTML remains the instant, zero-JS fallback.
   - `cms.js` fetches the published JSON and updates `data-cms` targets, section visibility/order, and dynamic lists without altering the visual identity, Almarai typography, RTL layout, or light/dark theme.
4. **Keep Orders Separate**: Connect `#order-form` in `assets/js/main.js` to a separate `El-Salam-Orders` Apps Script `doPost` endpoint.
