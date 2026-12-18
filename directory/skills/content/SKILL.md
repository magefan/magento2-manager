---
name: content
description: Manage Magento 2 CMS content over REST — CMS pages and CMS static blocks (list, read, create, update, delete). Use for requests like "update the About us page", "create a CMS block", "list disabled CMS pages", "change the footer block". For Magefan Blog use the blog skill.
---

# Magento content: CMS pages and blocks

Read `api-basics` first for the request format, the approval rule, store scope and errors.

Content is customer-facing and often edited in the admin by other people. Always read the current content first and show the user a before/after (title, identifier, active state, and a short diff of the body). Keep a copy of the old content in a file before overwriting (the user saves the `GET` response).

## CMS pages

```http
GET /rest/all/V1/cmsPage/search
  ?searchCriteria[filter_groups][0][filters][0][field]=identifier
  &searchCriteria[filter_groups][0][filters][0][value]=%about%
  &searchCriteria[filter_groups][0][filters][0][condition_type]=like
  &searchCriteria[pageSize]=20
  &fields=items[id,identifier,title,is_active],total_count

GET /rest/all/V1/cmsPage/search
  ?searchCriteria[filter_groups][0][filters][0][field]=is_active
  &searchCriteria[filter_groups][0][filters][0][value]=0
  &searchCriteria[pageSize]=20
  &fields=items[id,identifier,title],total_count

GET /rest/all/V1/cmsPage/12
```

- **Create:** `POST /V1/cmsPage` `{"page":{"identifier":"about-us","title":"About us","content":"<h1>About</h1><p>…</p>","is_active":true,"page_layout":"1column","meta_title":"…","meta_description":"…"}}`
- **Update:** `PUT /V1/cmsPage/{id}` `{"page":{"id":12,"content":"<p>New</p>"}}` — send the changed fields only.
- **Delete:** `DELETE /V1/cmsPage/{id}` (confirm exact page).
- `identifier` is the URL key and must be unique per store assignment.

## CMS blocks

Same shape with `cmsBlock` and `block`:

```http
GET /rest/all/V1/cmsBlock/search
  ?searchCriteria[filter_groups][0][filters][0][field]=identifier
  &searchCriteria[filter_groups][0][filters][0][value]=%footer%
  &searchCriteria[filter_groups][0][filters][0][condition_type]=like
  &searchCriteria[pageSize]=20
  &fields=items[id,identifier,title,is_active],total_count

PUT /rest/all/V1/cmsBlock/7
{"block":{"id":7,"content":"<p>New</p>"}}
```

Create: `POST /V1/cmsBlock` `{"block":{"identifier":"promo-banner","title":"Promo banner","content":"…","is_active":true}}`.

**Cautions for CMS**
- Content built with Page Builder is stored as HTML with `data-content-type` and `data-pb-style` attributes. Editing it as plain HTML can break the layout in the Page Builder editor. For such pages, change only text inside the existing markup, keep every attribute and wrapper, and tell the user.
- The REST API may not expose or preserve store-view assignment on create/update on every Magento version. After creating a page or block, ask the user to confirm the store view assignment in the admin, or verify by reading the record. Do not assume it.
- Block widgets (`{{widget type=...}}`, `{{block ...}}`, `{{config ...}}`) in content must be preserved exactly.

Magefan Blog posts, categories, tags and comments are covered by the `blog` skill.
