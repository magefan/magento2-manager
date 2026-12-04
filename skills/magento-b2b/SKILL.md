---
name: magento-b2b
description: Manage Adobe Commerce B2B data over REST — companies (profile, status, admin user), company roles and permissions, company credit, company relations, and negotiable quotes (draft, update, send to buyer, decline, comments). Use for requests like "approve this company", "list companies", "reject company X", "create a company role", "company credit balance", "create a negotiable quote for buyer 12", "send the quote to the customer". Adobe Commerce with the B2B module only; not available in Open Source.
---

# Adobe Commerce B2B: companies and negotiable quotes

Read `magento-api-basics` first for profiles, the `--yes` dry-run rule, store scope and errors. Set `M="${CLAUDE_PLUGIN_ROOT}/scripts/mage.py"`.

These endpoints exist only on Adobe Commerce with the B2B modules installed. A 404 on `/V1/company/` means B2B is not installed or enabled: say so and stop. Company data includes legal and contact details; negotiated prices change what a buyer pays. Show before/after and get approval for every write.

## Companies

```bash
python3 $M -p shop req GET /V1/company/                         # list (searchCriteria supported)
python3 $M -p shop search company_name like "%acme%" -e /V1/company/ --fields id,company_name,status,super_user_id
python3 $M -p shop req GET /V1/company/5
```

- **Create:** `POST /V1/company/` `{"company":{"company_name":"Acme","company_email":"a@acme.com","telephone":"…","street":["…"],"city":"…","country_id":"US","region":"…","postcode":"…","customer_group_id":1,"super_user_id":42}}`. `company_name` and `telephone` are documented as required; others vary by configuration, so read an existing company and mirror its fields. The company admin (`super_user_id`) must be an existing customer id.
- **Update:** `PUT /V1/company/{id}` with the changed fields. Status: 2 = rejected (a `reject_reason` can be supplied); read an existing company to see the other status codes used by your version.
- **Delete:** `DELETE /V1/company/{id}` (confirm; this affects every company user).
- **Roles:** `GET /V1/company/role/`, `GET /V1/company/role/{roleId}`, `POST /V1/company/role/`, `PUT /V1/company/role/{id}`, `DELETE /V1/company/role/{roleId}`, users of a role `GET /V1/company/role/{roleId}/users`, assign `PUT /V1/company/assignRoles`. Permissions are ACL resource ids (for example `Magento_NegotiableQuote::view_quotes`, `Magento_Company::users_view`); unspecified resources are denied and `Magento_Company::index` must be included in every role.
- **Relations (parent/child companies):** `GET /V1/company/relations`, `POST /V1/company/{parentId}/relations`, `DELETE /V1/company/{parentId}/relations/{companyId}`.
- **Credit:** `GET /V1/companyCredits/`, `GET /V1/companyCredits/{creditId}`, `POST /V1/companyCredits/{creditId}/decreaseBalance`. Credit changes are financial; state the amount and company and get explicit approval.
- **Company address:** `PUT /V1/company-address/{addressId}`.

## Negotiable quotes

A quote lifecycle: buyer requests (or seller drafts) → seller edits and sets prices → seller recalculates prices → seller sends to buyer → buyer accepts and checks out, or declines.

```bash
python3 $M -p shop req GET /V1/negotiableQuote/31/comments
python3 $M -p shop req GET /V1/negotiableQuote/31          # quote + negotiable data
```

- **Seller creates a draft for a buyer:** `POST /V1/negotiableQuote/draft` (empty quote in Draft state, visible only to the seller).
- **Edit** (add products, set discount, rename, change expiry): `PUT /V1/negotiableQuote/{quoteId}`. The proposed price is the `negotiated_price_value` field.
- **Recalculate prices after edits:** `POST /V1/negotiableQuote/pricesUpdated`.
- **Send to buyer:** `POST /V1/negotiableQuote/submitToCustomer` `{"quoteId":31,"comment":"…"}` (customer-visible; confirm).
- **Decline:** `POST /V1/negotiableQuote/decline`.
- **Buyer request** (on behalf of a customer, needs the customer's token, not an admin token): `POST /V1/negotiableQuote/request`.
- **Shipping method:** `PUT /V1/negotiableQuote/{quoteId}/shippingMethod`.
- **Checkout side:** `/V1/negotiable-carts/{cartId}/billing-address`, `shipping-information`, `estimate-shipping-methods`, `giftCards`, coupons.

Request bodies for the POST actions differ by version. Before the first write, check the exact schema from the store (`req GET https://<store>/rest/all/schema?services=negotiableQuoteNegotiableQuoteManagementV1`) and mirror it.

## Errors specific to B2B

- `404` on `/V1/company/` — B2B not installed/enabled.
- `403` — token lacks `Magento_Company::index` (companies) or `Magento_NegotiableQuote::all` / `manage` (quotes).
- Quote actions fail in the wrong state (a sent quote cannot be edited by the seller until reopened); read the quote status before retrying.
