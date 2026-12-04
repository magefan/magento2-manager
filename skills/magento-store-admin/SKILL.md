---
name: magento-store-admin
description: Read and manage other standard Magento 2 store data over REST — stores/websites/store views and configuration (read), cart price rules and coupon codes, tax classes/rates/rules, inventory sources and stocks, gift card accounts, module list, bulk operation status, and what REST cannot do (admin users, integrations, system configuration, email templates). Use for requests like "create a 10% coupon", "generate 50 coupon codes", "list store views", "disable a cart price rule", "show tax rates", "what inventory sources exist", "check bulk job status", "which modules are installed", "create a gift card account", "can I change system configuration over the API".
---

# Magento store administration

Read `magento-api-basics` first for profiles, the `--yes` dry-run rule, store scope and errors. Set `M="${CLAUDE_PLUGIN_ROOT}/scripts/mage.py"`. Use `--store all`.

Note: Magento's REST API cannot write system configuration (Stores → Configuration), cannot install or enable modules, and cannot run indexers or flush caches. For those, say so and give the user the admin path or `bin/magento` command to run themselves.

## Stores and configuration (read)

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
| Payment method settings | Not in core REST | Stores → Configuration → Sales → Payment Methods. |

Before telling the user something is unsupported, verify on their store: `req GET https://<store>/rest/all/schema?services=all` lists every service the REST API exposes there, including third-party ones. If a service exists, use it.

## Gift card accounts (Adobe Commerce)

Account-level gift cards (not cart-level) are documented for Adobe Commerce as a Cloud Service at `/V1/giftcardaccounts`; the token's role needs the `Magento_GiftCardAccount::giftcardaccount` resource. Check the store schema before using them on self-hosted Adobe Commerce, and do not expect them in Open Source.

```bash
python3 $M -p shop req GET "/V1/giftcardaccounts?searchCriteria[pageSize]=20"
python3 $M -p shop req GET /V1/giftcardaccounts/12
python3 $M -p shop req GET /V1/giftcardaccounts/code/ABC123
```

- **Create:** `POST /V1/giftcardaccounts` (duplicate codes are rejected). Fields: `code`, `status`, `date_expires`, `balance`, `website_id`, `is_redeemable`. Read an existing account and mirror it.
- **Update:** `PUT /V1/giftcardaccounts/{id}` merges: only non-null fields apply, and the `code` cannot change.
- **Delete:** `DELETE /V1/giftcardaccounts/{id}` (confirm).
- Balance changes are money: restate account, old and new balance, and get approval.
- Applying a gift card to a cart is covered in `magento-carts-payments`.

## Cart price rules and coupons

```bash
python3 $M -p shop search is_active eq 1 -e /V1/salesRules/search --fields rule_id,name,simple_action,discount_amount,uses_per_coupon
python3 $M -p shop req GET /V1/salesRules/5
python3 $M -p shop search code like "SUMMER%" -e /V1/coupons/search --fields coupon_id,rule_id,code,times_used,usage_limit
```

- **Create a rule:** `POST /V1/salesRules` `{"rule":{"name":"10% off winter","is_active":true,"website_ids":[1],"customer_group_ids":[0,1,2,3],"coupon_type":"SPECIFIC_COUPON","uses_per_coupon":100,"uses_per_customer":1,"from_date":"2026-12-05","to_date":"2026-12-31","simple_action":"by_percent","discount_amount":10,"stop_rules_processing":false}}`. `simple_action`: `by_percent`, `by_fixed`, `cart_fixed`, `buy_x_get_y`. Dates are `YYYY-MM-DD`.
- **Add a coupon code to a rule:** `POST /V1/coupons` `{"coupon":{"rule_id":5,"code":"WINTER10","usage_limit":100,"usage_per_customer":1,"is_primary":true}}`.
- **Generate many codes:** `POST /V1/coupons/generate` `{"couponSpec":{"rule_id":5,"quantity":50,"length":10,"format":"alphanum","prefix":"WIN-"}}` returns the codes.
- **Disable a rule:** `PUT /V1/salesRules/{id}` with the full rule (read it first and change `is_active`); partial bodies can reset unspecified fields on some versions, so verify afterwards.
- **Delete:** `DELETE /V1/salesRules/{id}`, `DELETE /V1/coupons/{id}` — confirm exact ids.

Discounts reduce revenue on a live store: restate the rule (amount, scope, dates, usage limits) in plain words before asking for approval, and warn if there is no end date or usage limit.

## Tax

```bash
python3 $M -p shop req GET /V1/taxRates/search
python3 $M -p shop req GET /V1/taxRules/search
python3 $M -p shop req GET /V1/taxClasses/search
```

Tax rates and rules affect checkout totals for every customer. Treat edits like price changes: read first, show before/after, confirm. Create/update shapes: `POST /V1/taxRates` `{"taxRate":{"tax_country_id":"US","tax_region_id":12,"tax_postcode":"*","rate":8.25,"code":"US-CA-8.25"}}`; `POST /V1/taxRules` `{"taxRule":{"code":"Retail","priority":0,"customer_tax_class_ids":[3],"product_tax_class_ids":[2],"tax_rate_ids":[1]}}`.

## Inventory (MSI)

```bash
python3 $M -p shop req GET "/V1/inventory/sources"
python3 $M -p shop req GET "/V1/inventory/stocks"
```

Per-product quantities are covered in `magento-catalog`. These endpoints need the `Magento_InventoryApi::*` resources; a 404 means MSI modules are disabled.

## URL rewrites and other

There is no general REST create/update for URL rewrites. Reading product/category URL keys works through the catalog entities. For unfamiliar admin data, inspect the store's schema with `req GET https://<store>/rest/all/schema?services=all` to find the service, then use `req`.

## Bulk operations

Async bulk requests (`POST /rest/all/async/bulk/V1/...`, using `--raw-prefix`) return a `bulk_uuid`. Check progress with `GET /V1/bulk/{uuid}/status` and details with `GET /V1/bulk/{uuid}/detailed-status`. If nothing moves, the message-queue consumers or cron are not running on the server; tell the user.

## Errors specific to this area

- `403` on `salesRules`/`coupons` — token lacks `Magento_SalesRule::quote`.
- `"No such entity with ruleId = N"` — wrong id or deleted rule.
- Coupon `code` already exists — codes are unique across all rules.
- Rules created over REST do not define conditions or actions beyond the basic discount fields shown above unless `condition`/`actions_condition` JSON is supplied; for complex conditions, offer to draft the rule and let the user finish it in the admin.
