---
name: catalog
description: Manage the Magento 2 catalog over REST — products (price, status, attributes, stock/qty, images), categories, product attributes and attribute sets, configurable/bundle/grouped/downloadable products, tier and special prices, related/upsell/cross-sell links, custom options, and Adobe Commerce shared catalogs. Use for requests like "change the price of SKU X", "find products without images", "disable all products in category 5", "add a new simple product", "set qty to 0", "create a category", "move products to another category", "create an attribute", "add an attribute to a set", "set tier prices", "create a bundle or grouped product", "add related products", "assign products to a shared catalog".
---

# Magento catalog: products, categories, attributes, types, pricing, shared catalogs

Read `api-basics` first for the request format, the approval rule, store scope and errors.

Extra safety for the catalog: confirm before any price change, before touching more than ~5 products, and before any store-view-scope write. Back up first for bulk edits: have the user save the current records (every page of the search) to a file.

## Products

Use the `all` store code (`/rest/all/V1/...`, global) for normal edits. A PUT on `default` or a store view code creates "Use Default Value = No" overrides of name/description/etc. Do that only when asked for a per-view value.

```http
GET /rest/all/V1/products/SKU-1

GET /rest/all/V1/products
  ?searchCriteria[filter_groups][0][filters][0][field]=name
  &searchCriteria[filter_groups][0][filters][0][value]=%shirt%
  &searchCriteria[filter_groups][0][filters][0][condition_type]=like
  &searchCriteria[pageSize]=20
  &fields=items[sku,name,price,status],total_count

# disabled
GET /rest/all/V1/products
  ?searchCriteria[filter_groups][0][filters][0][field]=status
  &searchCriteria[filter_groups][0][filters][0][value]=2
  &searchCriteria[pageSize]=20
  &fields=items[sku,name],total_count

GET /rest/all/V1/products
  ?searchCriteria[filter_groups][0][filters][0][field]=category_id
  &searchCriteria[filter_groups][0][filters][0][value]=5
  &searchCriteria[pageSize]=100

GET /rest/all/V1/products
  ?searchCriteria[filter_groups][0][filters][0][field]=type_id
  &searchCriteria[filter_groups][0][filters][0][value]=configurable
  &searchCriteria[filter_groups][1][filters][0][field]=updated_at
  &searchCriteria[filter_groups][1][filters][0][value]=2026-11-01
  &searchCriteria[filter_groups][1][filters][0][condition_type]=gt
  &searchCriteria[pageSize]=20

PUT /rest/all/V1/products/SKU-1
{"product":{"price":19.99}}

POST /rest/all/V1/products
<body: the JSON from new-product.json>
```

Status: 1 enabled, 2 disabled. Visibility: 1 not visible, 2 catalog, 3 search, 4 both. URL-encode SKUs in paths (`/` as `%2F`, a space as `%20`).

**Update fields** (send only what changes):

```json
{"product": {"name": "New name", "price": 25, "status": 1, "visibility": 4,
  "custom_attributes": [{"attribute_code": "description", "value": "<p>Text</p>"},
                        {"attribute_code": "color", "value": "49"}]}}
```

Select/multiselect attributes take option IDs (multiselect: `"12,15"`). Look them up with `GET /V1/products/attributes/{code}/options`. List attributes: `GET /V1/products/attributes?searchCriteria[pageSize]=50`.

**Create a simple product** (`POST /rest/all/V1/products`):

```json
{"product": {"sku": "NEW-1", "name": "New product", "attribute_set_id": 4, "type_id": "simple",
  "price": 10, "status": 1, "visibility": 4, "weight": 1,
  "extension_attributes": {"website_ids": [1],
    "stock_item": {"qty": 100, "is_in_stock": true},
    "category_links": [{"category_id": "3", "position": 0}]},
  "custom_attributes": [{"attribute_code": "url_key", "value": "new-product"}]}}
```

Attribute sets: `GET /V1/eav/attribute-sets/list?searchCriteria[pageSize]=50`. Websites: `GET /V1/store/websites`. A duplicate `url_key` fails the create; choose a unique one.

**Stock**
- MSI (2.3+ default): `POST /V1/inventory/source-items` `{"sourceItems":[{"sku":"S","source_code":"default","quantity":5,"status":1}]}`. Read with `GET /V1/inventory/source-items?searchCriteria[filter_groups][0][filters][0][field]=sku&searchCriteria[filter_groups][0][filters][0][value]=S`. Salable qty: `GET /V1/inventory/get-product-salable-quantity/{sku}/{stockId}`.
- Legacy: `PUT /V1/products/{sku}/stockItems/1` `{"stockItem":{"qty":5,"is_in_stock":true}}`.

**Prices in bulk:** `POST /V1/products/base-prices` `{"prices":[{"sku":"A","price":9.5,"store_id":0}]}`. Special price: `/V1/products/special-price` with `price_from`/`price_to`. Read: `POST /V1/products/base-prices-information` `{"skus":["A","B"]}` (a read, nothing is saved). Success returns `[]`; failures come back as a per-SKU list.

**Images:** list `GET /V1/products/{sku}/media`; add `POST /V1/products/{sku}/media` `{"entry":{"media_type":"image","label":"Front","position":0,"disabled":false,"types":["image","small_image","thumbnail"],"content":{"base64_encoded_data":"<base64 of the file>","type":"image/jpeg","name":"front.jpg"}}}`; delete `DELETE /V1/products/{sku}/media/{entryId}`.

**Configurables:** children `GET /V1/configurable-products/{sku}/children`; link `POST /V1/configurable-products/{sku}/child` `{"childSku":"C"}`; options `GET /V1/configurable-products/{sku}/options/all`.

**Delete:** `DELETE /V1/products/{sku}` only after the user confirms the exact SKUs.

**Many products (100+):** send them in batches, report progress and per-SKU failures at the end; or use the async bulk API `POST /rest/all/async/bulk/V1/products` (needs consumers/cron; check `GET /V1/bulk/{uuid}/status`).

## Categories

```http
# full tree
GET /rest/all/V1/categories

# one category
GET /rest/all/V1/categories/12

GET /rest/all/V1/categories/list
  ?searchCriteria[filter_groups][0][filters][0][field]=name
  &searchCriteria[filter_groups][0][filters][0][value]=%sale%
  &searchCriteria[filter_groups][0][filters][0][condition_type]=like
  &searchCriteria[pageSize]=20
```

- Create: `POST /V1/categories` `{"category":{"name":"Shoes","parent_id":2,"is_active":true,"include_in_menu":true,"custom_attributes":[{"attribute_code":"url_key","value":"shoes"}]}}`. Root category id is usually 1, default root 2; check the tree.
- Update: `PUT /V1/categories/{id}` with only the changed fields. Move: `PUT /V1/categories/{id}/move` `{"parentId":5,"afterId":0}`.
- Delete: `DELETE /V1/categories/{id}` (deletes the subtree's assignments; confirm first).
- Assign product: `POST /V1/categories/{id}/products` `{"productLink":{"sku":"S","position":0,"category_id":"{id}"}}`. Remove: `DELETE /V1/categories/{id}/products/{sku}`. List a category's products: `GET /V1/categories/{id}/products`.
- Category products via product update: `category_links` in `extension_attributes` **replaces** the full list for that product. Fetch current links first.

## Errors specific to the catalog

- `404 "The product that was requested doesn't exist"` — wrong SKU (case, spaces) or wrong store.
- 401/403 on MSI source items — the integration lacks `Magento_InventoryApi::source`; fall back to legacy `/V1/stockItems/{sku}` and tell the user which resource to tick.
- A price or stock change not showing on the storefront — indexers set to "Update by Schedule" or full-page cache; tell the user rather than re-sending the write.

## More catalog topics (read the reference file when the task needs it)

| Task | Read |
|---|---|
| Create/change attributes, options, attribute sets, groups; assign attributes to sets | `references/attributes.md` |
| Configurable, bundle, grouped, downloadable, virtual, gift card products | `references/product-types.md` |
| Tier prices, special prices, cost, related/upsell/cross-sell links, custom options | `references/pricing-links-options.md` |
| Shared catalogs (Adobe Commerce B2B): products, categories, companies | `references/shared-catalogs.md` |

The reference files live next to this skill; open them with the Read tool from this skill's folder.
