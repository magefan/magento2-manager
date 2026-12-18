---
name: sales
description: Look up and manage Magento 2 orders over REST — search and view orders, add order comments, cancel, hold/unhold, create invoices, shipments with tracking, and credit memos (refunds), capture or void invoices, email documents, and read invoices/shipments/credit memos and order payment data. Use for requests like "show today's orders", "find orders for this email", "ship order 100000123", "invoice this order", "cancel order X", "refund order Y", "orders stuck in pending".
---

# Magento sales: orders, invoices, shipments, refunds

Read `api-basics` first for the request format, the approval rule, store scope and errors. Use the `all` store code (`/rest/all/V1/...`).

Orders carry money and customer data. Prefer a read-only integration token for lookups and reports. Every state-changing call below (cancel, invoice, ship, refund, comment) needs the user's approval of the exact order and amounts.

## Find and read

`entity_id` (database id, used in URLs) differs from `increment_id` (the number customers see, e.g. `000000123`). Search by `increment_id` to get the `entity_id`.

```http
GET /rest/all/V1/orders
  ?searchCriteria[filter_groups][0][filters][0][field]=increment_id
  &searchCriteria[filter_groups][0][filters][0][value]=000000123
  &searchCriteria[pageSize]=20
  &fields=items[entity_id,increment_id,status,grand_total],total_count

GET /rest/all/V1/orders
  ?searchCriteria[filter_groups][0][filters][0][field]=status
  &searchCriteria[filter_groups][0][filters][0][value]=pending
  &searchCriteria[pageSize]=50
  &searchCriteria[sortOrders][0][field]=created_at
  &searchCriteria[sortOrders][0][direction]=DESC
  &fields=items[entity_id,increment_id,created_at,customer_email,grand_total],total_count

GET /rest/all/V1/orders
  ?searchCriteria[filter_groups][0][filters][0][field]=customer_email
  &searchCriteria[filter_groups][0][filters][0][value]=jane@example.com
  &searchCriteria[pageSize]=20

# every page: repeat with searchCriteria[currentPage]=2, 3, ... until total_count is reached
GET /rest/all/V1/orders
  ?searchCriteria[filter_groups][0][filters][0][field]=created_at
  &searchCriteria[filter_groups][0][filters][0][value]=2026-12-01 00:00:00
  &searchCriteria[filter_groups][0][filters][0][condition_type]=gteq
  &searchCriteria[filter_groups][1][filters][0][field]=created_at
  &searchCriteria[filter_groups][1][filters][0][value]=2026-12-04 23:59:59
  &searchCriteria[filter_groups][1][filters][0][condition_type]=lteq
  &searchCriteria[pageSize]=100

# full order with items, payment, addresses
GET /rest/all/V1/orders/123

GET /rest/all/V1/invoices
  ?searchCriteria[filter_groups][0][filters][0][field]=order_id
  &searchCriteria[filter_groups][0][filters][0][value]=123
  &searchCriteria[pageSize]=20

GET /rest/all/V1/shipments
  ?searchCriteria[filter_groups][0][filters][0][field]=order_id
  &searchCriteria[filter_groups][0][filters][0][value]=123
  &searchCriteria[pageSize]=20

GET /rest/all/V1/creditmemos
  ?searchCriteria[filter_groups][0][filters][0][field]=order_id
  &searchCriteria[filter_groups][0][filters][0][value]=123
  &searchCriteria[pageSize]=20
```

Common order statuses: pending, processing, complete, closed, canceled, holded, fraud, payment_review. Custom statuses exist; check by searching.

Report totals with the order currency (`order_currency_code`) and mention if several currencies appear. For sales summaries, fetch every page and compute in code; do not add figures in your head.

## Actions

All are POST unless noted, and all require the user's approval before they are sent.

- **Comment** (visible to admins; set notify/visible flags deliberately): `POST /V1/orders/{id}/comments` `{"statusHistory":{"comment":"Text","is_customer_notified":0,"is_visible_on_front":0,"status":"processing"}}`
- **Hold / unhold:** `POST /V1/orders/{id}/hold`, `POST /V1/orders/{id}/unhold`
- **Cancel:** `POST /V1/orders/{id}/cancel` — only for orders with nothing invoiced; for invoiced orders use a credit memo.
- **Invoice:** `POST /V1/order/{id}/invoice` `{"capture":true,"notify":false}`. For a partial invoice add `"items":[{"order_item_id":55,"qty":1}]`. Capturing charges the customer's payment method; make that explicit when asking for approval.
- **Ship (details in `shipments`):** `POST /V1/order/{id}/ship` `{"items":[{"order_item_id":55,"qty":1}],"notify":true,"tracks":[{"track_number":"1Z999","title":"UPS","carrier_code":"ups"}]}`. Omit `items` to ship everything. Get `order_item_id` from the order's `items`. Carrier codes: use `custom` with a `title` if unsure.
- **Refund (credit memo):** `POST /V1/order/{id}/refund` `{"items":[{"order_item_id":55,"qty":1}],"notify":false,"arguments":{"shipping_amount":0,"adjustment_positive":0,"adjustment_negative":0}}`. Refunds can return real money; state the amount and items and get explicit approval. Online refunds go through the payment gateway.
- **Resend order email:** `POST /V1/orders/{id}/emails` (customer-visible; confirm).
- **Edit order fields directly:** `POST /V1/orders` with `{"entity":{"entity_id":123,"status":"processing"}}` overrides state without the normal workflow (no payment, stock or email side effects). Avoid unless the user insists, and warn them it bypasses Magento's checks. If the user wants to edit placed orders properly (items, methods), see `magefan-modules` (Order Editor).

## Invoices and credit memos

Read one or list (use `order_id`, `state`, `created_at` filters):

```http
GET /rest/all/V1/invoices/45

GET /rest/all/V1/invoices
  ?searchCriteria[filter_groups][0][filters][0][field]=order_id
  &searchCriteria[filter_groups][0][filters][0][value]=123
  &searchCriteria[pageSize]=20
  &fields=items[entity_id,increment_id,grand_total,state],total_count

GET /rest/all/V1/creditmemo/9

GET /rest/all/V1/creditmemos
  ?searchCriteria[filter_groups][0][filters][0][field]=order_id
  &searchCriteria[filter_groups][0][filters][0][value]=123
  &searchCriteria[pageSize]=20
  &fields=items[entity_id,increment_id,grand_total],total_count
```

Invoice `state`: 1 open, 2 paid, 3 canceled. Credit memo `state`: 1 open, 2 refunded, 3 canceled.

Writes (show the request and get approval for each):
- **Capture an open invoice:** `POST /V1/invoices/{id}/capture` (charges the customer's payment method).
- **Void:** `POST /V1/invoices/{id}/void`.
- **Email invoice / credit memo to the customer:** `POST /V1/invoices/{id}/emails`, `POST /V1/creditmemo/{id}/emails` (customer-visible).
- **Create a credit memo for an invoice:** `POST /V1/invoice/{invoiceId}/refund` (refund against an invoice) or `POST /V1/order/{orderId}/refund` (against the order). Online refunds go through the payment gateway; confirm amounts and items first.
- Payment data (method, transaction id, amount paid) sits on the order: `GET /V1/orders/{id}` → `payment`.

Report refunded totals from `total_refunded` on the order, not by summing credit memos by hand. Compute totals in code.

After each action re-read the order (`status`, `state`, `total_invoiced`, `total_refunded`) to verify.

## Errors specific to sales

- `"The order does not allow an invoice to be created"` / `"cannot be shipped"` — already fully invoiced/shipped, on hold, or canceled. Read the order state and items before retrying.
- `403` on orders — token lacks `Magento_Sales::sales` (and children such as `Magento_Sales::actions_ship`, `actions_invoice`, `creditmemo`). Tell the user which one to enable, or to use a token that has it.
- Orders list is empty but the admin shows orders — check the store code in the URL; use `all`, and confirm the base URL is the right store.
- Customer personal data (emails, addresses, phone numbers) appears in orders. Share only what the task needs and do not paste bulk personal data into summaries.

## Order items and transactions

- Order items alone: `GET /V1/orders/items?searchCriteria[...]` (filter by `order_id`, `sku`, `product_id`); useful for "which orders contain SKU X" without loading whole orders. Item fields (`qty_ordered`, `qty_shipped`, `qty_invoiced`, `qty_refunded`, `price`, `row_total`) show what is still open.
- Order item by id: `GET /V1/orders/items/{id}`.
- Payment transactions: `GET /V1/transactions?searchCriteria[...]` and `GET /V1/transactions/{id}` (filter by `order_id`, `txn_id`); read-only, for gateway ids and capture/refund history. Do not print card or token data.
- Shipments, tracking numbers and shipment emails are in `shipments`; returns in `returns`.
