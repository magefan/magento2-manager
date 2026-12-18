# Magento 2 Manager

Manage Magento 2 / Adobe Commerce stores from Claude through the REST API and admin integration access tokens.

## Install

In Claude Code:

```
/plugin marketplace add magefan/magento2-manager
/plugin install magento2-manager@magefan-plugins
```

In Claude (Cowork / desktop): download `magento2-manager.plugin` from the repository's Releases page and open it.

## What it covers

| Skill | Handles |
|---|---|
| `api-basics` | Connecting stores and tokens, store scope, search filters, safety rules, errors |
| `catalog` | Products, categories, attributes and attribute sets, configurable/bundle/grouped/downloadable products, tier and special prices, product links, custom options, shared catalogs |
| `sales` | Orders, comments, hold/cancel, invoices, credit memos, order items, transactions |
| `shipments` | Shipments, tracking numbers, shipment comments |
| `returns` | Adobe Commerce returns (RMA) |
| `customers` | Customers, addresses, groups, attribute metadata (wishlist limits explained) |
| `cart` | Carts, items, coupons (incl. multiple coupons), shipping, payment methods, negotiable quotes and templates |
| `content` | CMS pages and blocks |
| `blog` | Magefan Blog posts, categories, tags and comments |
| `stores` | Websites, store groups, store views, config and module list (read), and what REST cannot do for admin objects |
| `price-rules` | Cart price rules and coupon codes; catalog price rules where the API exists |
| `tax` | Tax classes, rates and rules |
| `inventory` | MSI sources, stocks, stock-source links, low-quantity notifications, source selection, in-store pickup, stock statuses |
| `gift-card` | Gift card accounts and gift wrapping (Adobe Commerce) |
| `b2b` | Adobe Commerce B2B: companies, roles, teams, hierarchy, credit and credit history |
| `magefan-modules` | Suggests a matching Magefan extension when core Magento cannot do what was asked; offers an opt-in, user-reviewed gap report to Magefan when nothing exists |
| `import` | CSV/JSON import API |
| `integrations` | Webhooks, Adobe I/O events, out-of-process payment/shipping, analytics link |

## Object coverage

| Object | Support |
|---|---|
| Customer, Customer Address | Full (address delete by id; edits through the customer record) |
| Order, Invoice, Credit Memo | Read, comment, hold, cancel, invoice, ship, refund, email |
| Product, Category | Full |
| Cart | Read, build on behalf of a customer; placing an order with an admin token is unverified (see the cart skill) |
| Payment | Read payment data and available methods; settings are not available over REST |
| Company, Team, Hierarchy, Credit, Negotiable Quote and Template, Shared Catalog | Adobe Commerce B2B only |
| Shipment, Tracking | Read, create, tracks, comments |
| Returns (RMA) | Adobe Commerce only |
| Product attributes, attribute sets, tier prices, product links, bundle/grouped/downloadable/configurable | Full |
| Import | CSV/JSON import API |
| Webhooks, Events, OOPE | Adobe Commerce (mostly Cloud Service) |
| Gift Card Account, Gift Wrapping | Account level, Adobe Commerce (documented for Cloud Service; check your version) |
| Wishlist | No core REST API; skill explains how to check for a module |
| CMS Page, CMS Block | Full |
| Magefan Blog (posts, categories, tags, comments) | Full, when the Magefan Blog module is installed |
| Store, Store Group, Store Website | Read only (no core REST writes) |
| Tax Rule, Sales Rule (and coupons) | Full |
| Catalog Price Rule | No core REST; documented for Adobe Commerce as a Cloud Service only |
| Bulk Action | Status and async bulk calls |
| Module | Read the module list |
| Admin User, Integration, System Configuration, Email Template | Not available in core REST; skills say what to do instead. System config and custom email templates exist for Adobe Commerce as a Cloud Service only |

## Setup

1. In each Magento admin: **System → Integrations → Add New Integration → API**, choose only the resources the token needs, Save, Activate, copy the Access Token. Create several integrations for several permission levels (for example one full-access, one orders read-only).
2. On Magento 2.4.4+ enable **Stores → Configuration → Services → OAuth → Consumer Settings → Allow OAuth Access Tokens to be used as standalone Bearer tokens**.
3. Put the token somewhere only you control, and register the store. Either:
   - set an environment variable (for example `SHOP_ADMIN_TOKEN`) and run
     `python3 full/scripts/mage.py add-profile shop-admin --url https://shop.example.com --token-env SHOP_ADMIN_TOKEN`
   - or save the token alone in a file and use `--token-file ~/.config/m2-manager/shop-admin.token`.
   Add `--readonly` for tokens that must never write.
4. Ask Claude to run `ping` on the profile to verify.

Profiles live in `~/.config/m2-manager/profiles.json` (it never needs to contain the token itself). Do not paste tokens into the chat.

Example profiles file:

```json
{
  "shop-admin": {"url": "https://shop.example.com", "token_env": "SHOP_ADMIN_TOKEN", "store": "all"},
  "shop-orders-ro": {"url": "https://shop.example.com", "token_file": "~/.config/m2-manager/orders.token",
                     "readonly": true, "note": "orders and customers, read only"},
  "eu-store": {"url": "https://eu.example.com", "token_env": "EU_TOKEN", "store": "all"}
}
```

## Safety model

- Reads run freely.
- Every create, update and delete is a **dry run** first: Claude shows the exact request and waits for your approval before re-running with `--yes`.
- `readonly` profiles refuse writes in the script itself.
- Executed writes are logged to `~/.config/m2-manager/audit.log` (profile, method, URL, status; no tokens or bodies).

## Limits

- The REST API cannot write system configuration on self-hosted stores, manage admin users or integrations, run indexers, flush caches or install modules.
- Magefan Blog routes exist only when that module is installed; field names vary by edition.
- Requires Python 3 (standard library only) in the environment where Claude runs commands.

## Disclaimer

This plugin changes data on live stores. Use tokens with the minimum permissions, try it on a staging store first, and keep backups. Provided as is, without warranty.

## License

Open Software License 3.0 (OSL-3.0), Copyright (c) 2026 Magefan LLC. See `LICENSE`. Contact: info@magefan.com. Based on the `m2-product-manager` skill, generalized to the full store.

## Reporting a missing capability

If something is impossible in core Magento, in this plugin and in every Magefan module, Claude can offer to prepare a report. Nothing is sent automatically: you see the exact text (no store URLs, tokens or data), then open a prefilled GitHub issue or email draft and submit it yourself. You can also open an issue directly: https://github.com/magefan/magento2-manager/issues

If you decline, Claude may ask once more after about 12 hours, the next time you come back with a Magento task. The only thing stored is a local file (`~/.config/m2-manager/gaps.json`) with a generic gap title and dates; nothing is sent. Say "stop asking" to switch it off.

Licensed under the Open Software License version 3.0
