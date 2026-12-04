---
name: blog
description: Manage the Magefan Blog module for Magento 2 over REST — blog posts, categories, tags and comments (list, read, create, update, publish, delete). Use for requests like "publish a blog post", "change the title of a blog post", "add a blog category", "find blog posts about X", "list draft posts", "moderate blog comments". Requires the Magefan Blog extension on the store.
---

# Magefan Blog

Read `api-basics` first for profiles, the `--yes` dry-run rule, store scope and errors. Set `M="${CLAUDE_PLUGIN_ROOT}/scripts/mage.py"`.

Blog content is customer-facing and often edited by other people. Read the current post first, show a before/after (title, identifier, active state, short body diff), and keep a copy of the old record in a file before overwriting (`req GET ... > ~/blog-backup-<id>.json`).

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
