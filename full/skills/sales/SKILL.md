---
name: sales
description: Look up and manage Magento 2 orders over REST — search and view orders, add order comments, cancel, hold/unhold, create invoices, shipments with tracking, and credit memos (refunds), capture or void invoices, email documents, and read invoices/shipments/credit memos and order payment data. Use for requests like "show today's orders", "find orders for this email", "ship order 100000123", "invoice this order", "cancel order X", "refund order Y", "orders stuck in pending".
---

# Magento sales: orders, invoices, shipments, refunds

Read `api-basics` first for profiles, the `--yes` dry-run rule, store scope and errors. Set `M="${CLAUDE_PLUGIN_ROOT}/scripts/mage.py"`. Use `--store all`.

Orders carry money and customer data. Prefer a read-only profile for lookups and reports. Every state-changing call below (cancel, invoice, ship, refund, comment) needs the user's approval of the exact order and amounts.

## Find and read

`entity_id` (database id, used in URLs) differs from `increment_id` (the number customers see, e.g. `000000123`). Search by `increment_id` to get the `entity_id`.

```bash
python3 $M -p shop search increment_id eq 000000123 -e /V1/orders --fields entity_id,increment_id,status,grand_total
python3 $M -p shop search status eq pending -e /V1/orders --sort created_at:DESC --size 50 --fields entity_id,increment_id,created_at,customer_email,grand_total
python3 $M -p shop search customer_email eq jane@example.com -e /V1/orders
python3 $M -p shop search created_at gteq "2026-12-01 00:00:00" --and created_at lteq "2026-12-04 23:59:59" -e /V1/orders --all-pages
python3 $M -p shop req GET /V1/orders/123                 # full order with items, payment, addresses
python3 $M -p shop search order_id eq 123 -e /V1/invoices
python3 $M -p shop search order_id eq 123 -e /V1/shipments
python3 $M -p shop search order_id eq 123 -e /V1/creditmemos
```

Common order statuses: pending, processing, complete, closed, canceled, holded, fraud, payment_review. Custom statuses exist; check by searching.

Report totals with the order currency (`order_currency_code`) and mention if several currencies appear. For sales summaries, fetch with `--all-pages` and compute in code; do not add figures in your head.

## Actions

All are POST unless noted, and all require approval and `--yes`.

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

```bash
python3 $M -p shop req GET /V1/invoices/45
python3 $M -p shop search order_id eq 123 -e /V1/invoices --fields entity_id,increment_id,grand_total,state
python3 $M -p shop req GET /V1/creditmemo/9
python3 $M -p shop search order_id eq 123 -e /V1/creditmemos --fields entity_id,increment_id,grand_total
```

Invoice `state`: 1 open, 2 paid, 3 canceled. Credit memo `state`: 1 open, 2 refunded, 3 canceled.

Writes (dry run first, approval for each):
- **Capture an open invoice:** `POST /V1/invoices/{id}/capture` (charges the customer's payment method).
- **Void:** `POST /V1/invoices/{id}/void`.
- **Email invoice / credit memo to the customer:** `POST /V1/invoices/{id}/emails`, `POST /V1/creditmemo/{id}/emails` (customer-visible).
- **Create a credit memo for an invoice:** `POST /V1/invoice/{invoiceId}/refund` (refund against an invoice) or `POST /V1/order/{orderId}/refund` (against the order). Online refunds go through the payment gateway; confirm amounts and items first.
- Payment data (method, transaction id, amount paid) sits on the order: `req GET /V1/orders/{id}` → `payment`.

Report refunded totals from `total_refunded` on the order, not by summing credit memos by hand. Compute totals in code.

After each action re-read the order (`status`, `state`, `total_invoiced`, `total_refunded`) to verify.

## Errors specific to sales

- `"The order does not allow an invoice to be created"` / `"cannot be shipped"` — already fully invoiced/shipped, on hold, or canceled. Read the order state and items before retrying.
- `403` on orders — token lacks `Magento_Sales::sales` (and children such as `Magento_Sales::actions_ship`, `actions_invoice`, `creditmemo`). Tell the user which one to enable, or use another profile.
- Orders list is empty but the admin shows orders — check `--store`; use `all`, and confirm the profile points at the right store.
- Customer personal data (emails, addresses, phone numbers) appears in orders. Share only what the task needs and do not paste bulk personal data into summaries.

## Order items and transactions

- Order items alone: `GET /V1/orders/items?searchCriteria[...]` (filter by `order_id`, `sku`, `product_id`); useful for "which orders contain SKU X" without loading whole orders. Item fields (`qty_ordered`, `qty_shipped`, `qty_invoiced`, `qty_refunded`, `price`, `row_total`) show what is still open.
- Order item by id: `GET /V1/orders/items/{id}`.
- Payment transactions: `GET /V1/transactions?searchCriteria[...]` and `GET /V1/transactions/{id}` (filter by `order_id`, `txn_id`); read-only, for gateway ids and capture/refund history. Do not print card or token data.
- Shipments, tracking numbers and shipment emails are in `shipments`; returns in `returns`.
