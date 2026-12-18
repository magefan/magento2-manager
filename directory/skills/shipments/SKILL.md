---
name: shipments
description: Manage Magento 2 shipments and tracking over REST — find and read shipments, create a shipment for an order (full or partial), add or remove tracking numbers, add shipment comments, email the shipment. Use for requests like "ship order 100000123", "add tracking number to this shipment", "show shipments for order X", "which orders have no shipment". Orders themselves are in sales.
---

# Shipments and tracking

Read `api-basics` first for the request format, the approval rule, store scope and errors. Use the `all` store code (`/rest/all/V1/...`) unless a store view is meant.

Orders, invoices and refunds are in `sales`. Shipping an order changes its status and stock and may email the customer: restate order, items, quantities, tracking and whether the customer is notified, and get approval before every write.

## Read

```http
GET /rest/all/V1/shipments
  ?searchCriteria[filter_groups][0][filters][0][field]=order_id
  &searchCriteria[filter_groups][0][filters][0][value]=123
  &searchCriteria[pageSize]=20

GET /rest/all/V1/shipment/45

GET /rest/all/V1/shipment/45/comments

GET /rest/all/V1/shipment/45/label
```

`GET /V1/shipments` (searchCriteria) supports filters such as `created_at` with `gteq`, `order_id`, `increment_id`. A shipment's `tracks` hold tracking numbers.

## Create

- **Preferred:** `POST /V1/order/{orderId}/ship` `{"items":[{"order_item_id":55,"qty":1}],"notify":true,"appendComment":false,"comment":{"comment":"Shipped","is_visible_on_front":0},"tracks":[{"track_number":"1Z999","title":"UPS","carrier_code":"ups"}]}`. Omit `items` to ship everything. Get `order_item_id` from the order's items (not the product id). The response is the new shipment id. Shipping all items sets the order to Complete (or Processing if unpaid items remain).
- **Direct:** `POST /V1/shipment` with a full shipment entity (needs order id and items); use only when the order-based call cannot express it.
- With Multi-Source Inventory the shipment takes stock from a source: if the order has several sources, run the source selection (`inventory`, algorithm result) first and ship per source via the `arguments`/`extension_attributes` the schema shows.
- Errors: "cannot be shipped" means already shipped, canceled or on hold; "tracking number" errors usually mean a wrong carrier code (use `custom` with a title).

## Tracking, comments, email

- Add a track: `POST /V1/shipment/track` `{"entity":{"order_id":123,"parent_id":45,"track_number":"1Z999","title":"UPS","carrier_code":"ups"}}`; remove `DELETE /V1/shipment/track/{id}`.
- Add a comment: `POST /V1/shipment/{id}/comments`; email `POST /V1/shipment/{id}/emails` (customer-visible; confirm).
- I did not read the exact schemas for comments/labels/emails; if a call is rejected, check `GET https://<store>/rest/all/schema?services=salesShipmentCommentRepositoryV1` (or the matching service) and mirror it.
- In-store pickup: after a pickup order is packed, `POST /V1/order/notify-orders-are-ready-for-pickup` emails the customer (see `inventory`).
