---
name: magento-content
description: Manage Magento 2 content over REST — CMS pages, CMS static blocks, and Magefan Blog posts, categories, tags and comments. Use for requests like "update the About us page", "create a CMS block", "list disabled CMS pages", "publish a blog post", "change the title of a blog post", "add a blog category", "find blog posts about X".
---

# Magento content: CMS pages, CMS blocks, Magefan Blog

Read `magento-api-basics` first for profiles, the `--yes` dry-run rule, store scope and errors. Set `M="${CLAUDE_PLUGIN_ROOT}/scripts/mage.py"`.

Content is customer-facing and often edited in the admin by other people. Always read the current content first and show the user a before/after (title, identifier, active state, and a short diff of the body). Keep a copy of the old content in a file before overwriting (`req GET ... > ~/cms-backup-<id>.json`).

## CMS pages

```bash
python3 $M -p shop search identifier like "%about%" -e /V1/cmsPage/search --fields id,identifier,title,is_active
python3 $M -p shop search is_active eq 0 -e /V1/cmsPage/search --fields id,identifier,title
python3 $M -p shop req GET /V1/cmsPage/12
```

- **Create:** `POST /V1/cmsPage` `{"page":{"identifier":"about-us","title":"About us","content":"<h1>About</h1><p>…</p>","is_active":true,"page_layout":"1column","meta_title":"…","meta_description":"…"}}`
- **Update:** `PUT /V1/cmsPage/{id}` `{"page":{"id":12,"content":"<p>New</p>"}}` — send the changed fields only.
- **Delete:** `DELETE /V1/cmsPage/{id}` (confirm exact page).
- `identifier` is the URL key and must be unique per store assignment.

## CMS blocks

Same shape with `cmsBlock` and `block`:

```bash
python3 $M -p shop search identifier like "%footer%" -e /V1/cmsBlock/search --fields id,identifier,title,is_active
python3 $M -p shop --yes req PUT /V1/cmsBlock/7 '{"block":{"id":7,"content":"<p>New</p>"}}'
```

Create: `POST /V1/cmsBlock` `{"block":{"identifier":"promo-banner","title":"Promo banner","content":"…","is_active":true}}`.

**Cautions for CMS**
- Content built with Page Builder is stored as HTML with `data-content-type` and `data-pb-style` attributes. Editing it as plain HTML can break the layout in the Page Builder editor. For such pages, change only text inside the existing markup, keep every attribute and wrapper, and tell the user.
- The REST API may not expose or preserve store-view assignment on create/update on every Magento version. After creating a page or block, ask the user to confirm the store view assignment in the admin, or verify by reading the record. Do not assume it.
- Block widgets (`{{widget type=...}}`, `{{block ...}}`, `{{config ...}}`) in content must be preserved exactly.

## Magefan Blog

The Magefan Blog module (`magefan/module-blog`) adds REST routes under `/V1/blog/`. They exist only if the module is installed and the integration token has the module's ACL resources (`Magefan_Blog::post`, `post_save`, `post_delete`, and likewise for category, tag, comment). A 404 on `/V1/blog/version` means the module is not installed or too old for REST.

Routes (all prefixed `/V1/blog/`):

| Entity | Create | Update | Delete | Read one | List |
|---|---|---|---|---|---|
| post | POST `post` | PUT `post/:id` | DELETE `post/:id` | GET `post/:id` (or `post/:id/:store_id`) | GET `post/all/:type/:term/:store_id/:page/:limit` (admin, includes disabled) or `post/list/...` (public view) |
| category | POST `category` | PUT `category/:id` | DELETE `category/:id` | GET `category/:id` | `category/all/...` or `category/list/...` |
| tag | POST `tag` | PUT `tag/:id` | DELETE `tag/:id` | GET `tag/:id` | `tag/all/...` or `tag/list/...` |
| comment | POST `comment` | PUT `comment/:id` | DELETE `comment/:id` | GET `comment/:id` | GET `comment/:type/:term/:store_id/:page/:limit` |

The list routes use path parameters instead of searchCriteria: `:type` is the filter kind (for example `index`, `category`, `tag`, `author`, `search`), `:term` the value (use `index` for no filter), `:store_id` the store view id (0 for all), then `:page` and `:limit`. These come from the module's own `etc/webapi.xml`; the exact accepted `:type` values depend on the module version. If a list call is rejected, read the module's `webapi.xml` examples or try `index/index/0/1/20` (everything, page 1, 20 per page) first.

```bash
python3 $M -p shop req GET /V1/blog/version
python3 $M -p shop req GET /V1/blog/post/all/index/index/0/1/20
python3 $M -p shop req GET /V1/blog/post/15
python3 $M -p shop --yes req POST /V1/blog/post '{"post":{"title":"Winter care tips","identifier":"winter-care-tips","content":"<p>…</p>","is_active":true,"stores":[0]}}'
python3 $M -p shop --yes req PUT /V1/blog/post/15 '{"post":{"title":"Updated title"}}'
```

Notes:
- Post fields include `title`, `identifier` (URL key), `content`, `short_content`, `is_active`, `publish_time`, `meta_title`, `meta_description`, `featured_img`, `stores` (store ids; 0 = all), `categories` (ids), `tags` (ids), `author_id`. Field names vary slightly by edition (Magefan Blog / Plus / Extra), so read an existing post first and mirror its structure when creating.
- Images: newer module versions accept image handling through the API; if `featured_img` fails, ask the user to upload the image in the admin media gallery and reference its path.
- `is_active` false saves a draft. Publishing is a customer-visible change: ask for approval.
- Keep `identifier` unique; a duplicate URL key is the most common create error.
- Deleting a post, category or tag is permanent; confirm.
