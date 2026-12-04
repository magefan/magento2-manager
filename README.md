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
| `magento-api-basics` | Connecting stores and tokens, store scope, search filters, safety rules, errors |
| `magento-catalog` | Products (price, status, attributes, stock, images, configurables) and categories |
| `magento-sales` | Orders, comments, hold/cancel, invoices, shipments with tracking, credit memos, payment data on orders |
| `magento-customers` | Customers, addresses, customer groups (wishlist limits explained) |
| `magento-carts-payments` | Carts, items, coupons, gift cards on carts, shipping, payment methods |
| `magento-content` | CMS pages and blocks, Magefan Blog posts/categories/tags/comments |
| `magento-store-admin` | Stores/websites/views (read), cart price rules and coupons, tax, inventory sources, gift card accounts, bulk status, modules, and what REST cannot do |
| `magento-b2b` | Adobe Commerce B2B: companies, roles, credit, negotiable quotes |

## Object coverage

| Object | Support |
|---|---|
| Customer, Customer Address | Full (address delete by id; edits through the customer record) |
| Order, Invoice, Credit Memo | Read, comment, hold, cancel, invoice, ship, refund, email |
| Product, Category | Full |
| Cart | Read, build on behalf of a customer; placing orders needs the customer's own token, so not supported |
| Payment | Read payment data and available methods; settings are not available over REST |
| Company, Negotiable Quote | Adobe Commerce B2B only |
| Gift Card Account | Account level, Adobe Commerce (documented for Cloud Service; check your version) |
| Wishlist | No core REST API; skill explains how to check for a module |
| CMS Page, CMS Block | Full |
| Store, Store Group, Store Website | Read only (no core REST writes) |
| Tax Rule, Sales Rule (and coupons) | Full |
| Bulk Action | Status and async bulk calls |
| Module | Read the module list |
| Admin User, Integration, System Configuration, Email Template | Not available in core REST; skills say what to do instead. System config and custom email templates exist for Adobe Commerce as a Cloud Service only |

## Setup

1. In each Magento admin: **System → Integrations → Add New Integration → API**, choose only the resources the token needs, Save, Activate, copy the Access Token. Create several integrations for several permission levels (for example one full-access, one orders read-only).
2. On Magento 2.4.4+ enable **Stores → Configuration → Services → OAuth → Consumer Settings → Allow OAuth Access Tokens to be used as standalone Bearer tokens**.
3. Put the token somewhere only you control, and register the store. Either:
   - set an environment variable (for example `SHOP_ADMIN_TOKEN`) and run
     `python3 scripts/mage.py add-profile shop-admin --url https://shop.example.com --token-env SHOP_ADMIN_TOKEN`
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

MIT, Copyright (c) 2026 Magefan LLC. Contact: info@magefan.com. Based on the `m2-product-manager` skill, generalized to the full store.
