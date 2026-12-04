---
name: inventory
description: Manage Magento 2 multi-source inventory (MSI) over REST — sources, stocks, stock-source links, source items, salable quantity, low-quantity notifications, source selection algorithms, in-store pickup and legacy stock statuses. Use for requests like "what inventory sources exist", "which stock is linked to which website", "show stock per source for SKU X", "what is the salable quantity", "link a source to a stock", "set the low stock threshold", "which source will ship this order", "list low stock products", "notify the customer the order is ready for pickup". Setting product quantities is done in the catalog skill.
---

# Inventory (MSI)

Read `api-basics` first for profiles, the `--yes` dry-run rule, store scope and errors. Set `M="${CLAUDE_PLUGIN_ROOT}/scripts/mage.py"`. Use `--store all`.

```bash
python3 $M -p shop req GET "/V1/inventory/sources"
python3 $M -p shop req GET "/V1/inventory/stocks"
python3 $M -p shop req GET "/V1/inventory/source-items?searchCriteria[filter_groups][0][filters][0][field]=sku&searchCriteria[filter_groups][0][filters][0][value]=SKU-1"
python3 $M -p shop req GET /V1/inventory/get-product-salable-quantity/SKU-1/1
```

Setting per-product quantities (`source-items`) is covered in `catalog`; this skill is for the structure (sources and stocks) and for reading availability. Without MSI, read `GET /V1/stockItems/{sku}`.

These endpoints need the `Magento_InventoryApi::*` resources; a 404 means the MSI modules are disabled, in which case fall back to the legacy stock item endpoints.

Creating or changing sources and stocks is a structural change that affects what can be sold on which website: show what will change and get approval first.

## Stock-source links

Which sources feed which stock, with priority (lower number = used first by the source selection).

- Read: `GET /V1/inventory/stock-source-links?searchCriteria[filter_groups][0][filters][0][field]=stock_id&searchCriteria[filter_groups][0][filters][0][value]=4`
- Link: `POST /V1/inventory/stock-source-links` `{"links":[{"source_code":"central","stock_id":4,"priority":1},{"source_code":"east","stock_id":4,"priority":2}]}`
- Unlink: `POST /V1/inventory/stock-source-links-delete` `{"links":[{"source_code":"south","stock_id":4}]}` (confirm: affects salable quantity on that stock).
- Bundle and grouped products do not support multi-sourcing and stay on the default source/stock.

## Low-quantity notifications

Per source item notify threshold (the "Notify Quantity" field).

- Read one: `GET /V1/inventory/low-quantity-notification/{sourceCode}/{sku}`
- Set: `POST /V1/inventory/low-quantity-notification` `{"sourceItemConfigurations":[{"source_code":"default","sku":"SKU-1","notify_stock_qty":5}]}`
- Remove (go back to the global value): `POST /V1/inventory/low-quantity-notifications-delete` with the same shape.
- List products below their threshold (legacy stock): `GET /V1/stockItems/lowStock/?scopeId=0&qty=10&currentPage=1&pageSize=50`.

## Source selection algorithms

Which sources an order should ship from. Read-only helpers (use `--read` for the POST):

- List algorithms: `GET /V1/inventory/source-selection-algorithm-list` (default is Priority).
- Run one for an order: `POST /V1/inventory/source-selection-algorithm-result` `{"algorithmCode":"priority","inventoryRequest":{"stock_id":2,"items":[{"sku":"SKU-1","qty":2}]}}` (add `address` for distance-based algorithms). It recommends sources and quantities but changes nothing; the shipment is created in `shipments`.

## In-store pickup

- Locations: `GET /V1/inventory/in-store-pickup/pickup-locations` (searchCriteria style filters; does not need authentication).
- Notify customers that orders are ready: `POST /V1/order/notify-orders-are-ready-for-pickup` with the order ids (customer-visible email; confirm the list).

## Stock status and legacy stock

- `GET /V1/stockStatuses/{productSku}` returns legacy stock status (in stock, qty); `GET /V1/stockItems/{sku}` the legacy stock item.
- Bulk moves between sources: `POST /V1/inventory/bulk-partial-source-transfer` and the other bulk transfer routes are asynchronous bulk operations; check `req GET https://<store>/rest/all/schema?services=all` for the exact names on this store and show a dry run before using them.
