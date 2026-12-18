# Tier prices, special prices, product links, custom options

Read `api-basics` first. Show every write request and get approval before the user sends it. Price changes: show SKUs, old and new values and get approval; back up first for bulk edits.

## Tier prices

Bulk-friendly endpoints (no product payload needed):

- **Add or update:** `POST /V1/products/tier-prices` `{"prices":[{"price":8.5,"price_type":"fixed","website_id":0,"sku":"24-UG04","customer_group":"General","quantity":10}]}`. `price_type`: `fixed` or `discount` (percent). `customer_group` takes the group name (use `ALL GROUPS` for everyone). Success returns `[]`; failures come back as a per-item list.
- **Replace all tier prices for the given products:** `PUT /V1/products/tier-prices` (removes existing tier prices for those SKUs and sets the new ones; warn about this).
- **Read:** `POST /V1/products/tier-prices-information` `{"skus":["24-UG04"]}` (a read, nothing is saved).
- **Delete:** `POST /V1/products/tier-prices-delete` with the same item shape as the add call.
- On some versions one non-existent SKU in the payload makes the whole batch fail (a quality patch exists); if you see that, remove the bad SKU and retry.
- Shared-catalog prices are tier prices with a customer group (see `shared-catalogs.md`).

## Special prices and cost

- `POST /V1/products/special-price` `{"prices":[{"price":29.9,"store_id":0,"sku":"A","price_from":"2026-12-05 00:00:00","price_to":"2026-12-31 23:59:59"}]}`; read `POST /V1/products/special-price-information` `{"skus":[...]}` (a read); delete `POST /V1/products/special-price-delete`.
- Works with the global price scope only.
- Cost: `POST /V1/products/cost`, `/cost-information`, `/cost-delete` follow the same pattern.

## Related, up-sell and cross-sell links

```http
GET /rest/all/V1/products/SKU-1/links/related
```

- **Set links:** `POST /V1/products/{sku}/links` `{"items":[{"sku":"SKU-1","link_type":"related","linked_product_sku":"SKU-2","position":1}]}`. `link_type`: `related`, `upsell`, `crosssell` (and `associated` for grouped products). The link list for a type is treated as the full set for that product; read the current links first and send the complete list you want.
- **Remove one:** `DELETE /V1/products/{sku}/links/{type}/{linkedSku}`.

## Custom options (customer-entered options)

- List `GET /V1/products/{sku}/options`; types `GET /V1/products/options/types`.
- Create `POST /V1/products/options` `{"option":{"product_sku":"SKU-1","title":"Engraving","type":"field","sort_order":1,"is_require":false,"max_characters":30,"price":2.5,"price_type":"fixed"}}`; update `PUT /V1/products/{sku}/options/{optionId}`; delete `DELETE /V1/products/{sku}/options/{optionId}`.
- Custom options change what the customer can order; read an existing option on the same product first and mirror its structure. If a call is rejected, check `GET https://<store>/rest/all/schema?services=catalogProductCustomOptionRepositoryV1`.
