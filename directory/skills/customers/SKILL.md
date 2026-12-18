---
name: customers
description: Manage Magento 2 customers over REST — search and view customers, create and update accounts, manage addresses and customer groups, and delete customers. Use for requests like "find the customer with email X", "change this customer's group", "create a wholesale customer", "update a customer's phone or address", "list customers who signed up this month".
---

# Magento customers

Read `api-basics` first for the request format, the approval rule, store scope and errors. Use the `all` store code (`/rest/all/V1/...`).

Customer records are personal data. Prefer a read-only integration token for lookups, return only the fields the task needs, and never pile bulk emails/addresses into a summary or a file the user did not ask for.

## Find and read

```http
GET /rest/all/V1/customers/search
  ?searchCriteria[filter_groups][0][filters][0][field]=email
  &searchCriteria[filter_groups][0][filters][0][value]=jane@example.com
  &searchCriteria[pageSize]=20

GET /rest/all/V1/customers/search
  ?searchCriteria[filter_groups][0][filters][0][field]=email
  &searchCriteria[filter_groups][0][filters][0][value]=%@acme.com
  &searchCriteria[filter_groups][0][filters][0][condition_type]=like
  &searchCriteria[pageSize]=20
  &fields=items[id,email,firstname,lastname,group_id],total_count

# every page: repeat with searchCriteria[currentPage]=2, 3, ... until total_count is reached
GET /rest/all/V1/customers/search
  ?searchCriteria[filter_groups][0][filters][0][field]=created_at
  &searchCriteria[filter_groups][0][filters][0][value]=2026-12-01 00:00:00
  &searchCriteria[filter_groups][0][filters][0][condition_type]=gteq
  &searchCriteria[pageSize]=100
  &fields=items[id,email],total_count

GET /rest/all/V1/customers/42

# group ids and names (searchCriteria optional)
GET /rest/all/V1/customerGroups/search
```

Customer fields: `id`, `email`, `firstname`, `lastname`, `group_id`, `website_id`, `store_id`, `addresses[]`, `custom_attributes[]`, `created_at`.

## Change

All writes need the user's approval before they are sent.

- **Create:** `POST /V1/customers` `{"customer":{"email":"a@b.com","firstname":"A","lastname":"B","website_id":1,"group_id":1},"password":"<strong password>"}`. Omit `password` to let Magento send a set-password email. Do not invent passwords; ask the user, or omit.
- **Update:** `PUT /V1/customers/{id}` `{"customer":{"id":42,"email":"a@b.com","firstname":"A","lastname":"B","website_id":1,"group_id":3}}`. Magento requires `email`, `firstname`, `lastname` and `website_id` on every update even if they do not change: read the customer first and copy those four values, then add the changed field.
- **Addresses are replaced, not merged.** A customer PUT with an `addresses` array overwrites all of the customer's addresses. To change one address, fetch the full list, modify that entry, and send the whole list back (include each address `id`). Show the user the before/after list.
- **Delete:** `DELETE /V1/customers/{id}` — permanent; confirm the exact customer and note that their orders remain as guest-style records.
- **Groups:** `POST /V1/customerGroups` `{"group":{"code":"Wholesale","tax_class_id":3}}`; update `PUT /V1/customerGroups/{id}`; delete `DELETE /V1/customerGroups/{id}` (customers in it fall back to the default group; confirm). Find tax class ids with `GET /V1/taxClasses/search?searchCriteria[filter_groups][0][filters][0][field]=class_type&searchCriteria[filter_groups][0][filters][0][value]=CUSTOMER`.
- **Check email availability:** `POST /V1/customers/isEmailAvailable` `{"customerEmail":"a@b.com","websiteId":1}` (a read, nothing is saved).

- **Delete a single address:** `DELETE /V1/addresses/{addressId}` (listed in Adobe's REST reference; confirm the address id belongs to the right customer first). Prefer this over rewriting the whole `addresses` array when you only need to remove one.
- **Default billing/shipping:** set `default_billing` / `default_shipping` on the address object inside the customer PUT, using the replace-the-whole-list rule above.
- **B2B company addresses** are separate: see `b2b` (`PUT /V1/company-address/{id}`).

After a change, re-read the customer to verify.

## Attribute metadata

What fields exist on customers and addresses, including custom attributes and their option ids (check before setting a custom attribute).

- `GET /V1/attributeMetadata/customer` (all), `GET /V1/attributeMetadata/customer/attribute/{code}`
- `GET /V1/attributeMetadata/customerAddress` (and `/attribute/{code}`)
- Validate data before saving: `PUT /V1/customers/validate` with a customer body returns validation errors without saving (a read, nothing is saved).
- Resend/confirm account: `POST /V1/customers/confirm`; single address `GET /V1/customers/addresses/{addressId}`.

## Wishlist

Core Magento has **no REST API for wishlists**; only GraphQL, which needs the customer's own token. Community threads and vendor articles confirm that REST wishlist routes exist only through extra modules (for example `/V1/wishlist` in third-party modules, which differ per vendor and expect a customer token). So do not guess endpoints. If the user asks for wishlist work:
1. Say that core REST cannot read or change wishlists with an admin/integration token.
2. Check whether a module adds it: `GET https://<store>/rest/all/schema?services=all` and look for wishlist services. If one exists, use its documented routes and treat all writes as customer-visible.
3. Otherwise suggest the admin (Customers → customer → Wishlist tab shows contents) or a custom API module.

## Errors specific to customers

- `"A customer with the same email address already exists in an associated website."` — email is taken for that website; look the customer up instead.
- `"\"email\" is required"` etc. on update — the four required fields above were left out.
- `403` — token lacks `Magento_Customer::customer` (or `Magento_Customer::group` for groups).
- Multi-website stores: `website_id` matters. List websites with `GET /V1/store/websites` and ask which one when unclear.
