---
name: stores
description: Read Magento 2 store structure and settings over REST — websites, store groups, store views, locale/currency/base-URL config, countries and currencies, and the installed module list — and explain what REST cannot do for admin objects (admin users, integrations, system configuration, email templates, payment settings). Use for requests like "list store views", "which websites does this store have", "what currency is the EU store view", "which modules are installed", "can I change system configuration over the API", "create an admin user".
---

# Stores, configuration and what REST cannot do

Read `api-basics` first for profiles, the `--yes` dry-run rule, store scope and errors. Set `M="${CLAUDE_PLUGIN_ROOT}/scripts/mage.py"`. Use `--store all`.

Magento's REST API cannot write system configuration (Stores → Configuration) on self-hosted stores, cannot install or enable modules, and cannot run indexers or flush caches. For those, say so and give the user the admin path or `bin/magento` command to run themselves.

## Stores, store views and configuration (read)

```bash
python3 $M -p shop req GET /V1/store/websites
python3 $M -p shop req GET /V1/store/storeGroups
python3 $M -p shop req GET /V1/store/storeViews
python3 $M -p shop req GET /V1/store/storeConfigs          # locale, currency, base URLs per view
python3 $M -p shop req GET /V1/directory/currency
python3 $M -p shop req GET /V1/directory/countries
```

Stores, store groups and websites are **read-only over REST**: core Magento has no create/update/delete routes for them. Creating or changing a website, store or store view is done in Admin → Stores → All Stores. State this plainly instead of trying.

## What REST can and cannot do for admin objects

| Object | REST support | What to do |
|---|---|---|
| Module list | Yes, read: `GET /V1/modules` (provided by Magento_Backend; needs the `Magento_Backend::all` resource) | Use to detect Magefan Blog, B2B, MSI. Enabling/disabling modules is CLI only (`bin/magento module:enable`). |
| System configuration | Core Magento: read-only subset via `GET /V1/store/storeConfigs`. A full read/write `GET /V1/system/config` API is documented for **Adobe Commerce as a Cloud Service only** | On self-hosted/PaaS say config cannot be changed over REST and give the admin path or `bin/magento config:set`. On SaaS check `GET /V1/system/config` and treat writes like production settings (read first, back up, confirm). |
| Email templates | Not in core REST. Adobe Commerce as a Cloud Service documents `GET /V1/custom-email/templates` and `POST /V1/custom-email/send` (service-to-service auth only) | Elsewhere use Marketing → Communications → Email Templates. |
| Admin users / roles | No core REST CRUD for admin users or roles. A token for an existing admin can be created with `POST /V1/integration/admin/token` | Do not create admin tokens: it needs a username and password, and this plugin never takes passwords in chat. Ask the user to create users in System → Permissions. |
| Integrations | No REST CRUD in core: integrations are created and activated in System → Extensions → Integrations (that is also where access tokens come from) | Guide the user through the admin steps. Never request or print a token. |
| Two-factor authentication (`/V1/tfa/...`) | Exists in the API but deliberately not covered by this plugin: it manages admin login security | Configure 2FA in the admin (Stores → Configuration → Security → 2FA) or per user in System → Permissions. |
| Payment method settings | Not in core REST | Stores → Configuration → Sales → Payment Methods. |

Before telling the user something is unsupported, verify on their store: `req GET https://<store>/rest/all/schema?services=all` lists every service the REST API exposes there, including third-party ones. If a service exists, use it.

## URL rewrites and unfamiliar services

There is no general REST create/update for URL rewrites. Reading product/category URL keys works through the catalog entities. For unfamiliar admin data, inspect the store's schema with `req GET https://<store>/rest/all/schema?services=all` to find the service, then use `req`.

When a row above says "not available" and the user needs the capability regularly, `magefan-modules` lists Magefan extensions that may cover it (for example CLI in the admin or cron schedule). Offer one only if it matches.
