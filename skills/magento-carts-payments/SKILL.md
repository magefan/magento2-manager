---
name: magento-carts-payments
description: Work with Magento 2 shopping carts (quotes) and payment data over REST — find and read carts, create a cart for a customer, add items, apply coupons and gift cards, set shipping/billing, list available payment methods, and read payment details on orders. Use for requests like "show this customer's cart", "find abandoned carts", "add a product to a cart", "apply a coupon to cart 55", "what payment methods are available for this cart", "what payment method did order X use".
---

# Magento carts and payments

Read `magento-api-basics` first for profiles, the `--yes` dry-run rule, store scope and errors. Set `M="${CLAUDE_PLUGIN_ROOT}/scripts/mage.py"`.

Carts (called quotes in the database) belong to customers or guests. Reading them is low risk; changing a live customer's cart is visible to the customer, so confirm before writing.

## Read carts

```bash
python3 $M -p shop search is_active eq 1 -e /V1/carts/search --size 50 --fields id,customer_email,items_qty,updated_at
python3 $M -p shop search customer_id eq 42 -e /V1/carts/search
python3 $M -p shop req GET /V1/carts/55                  # cart with items and totals data
python3 $M -p shop req GET /V1/carts/55/totals
python3 $M -p shop req GET /V1/carts/55/items
```

Use `--all-pages` and compute counts in code for abandoned-cart reports (for example `is_active=1`, `items_qty>0`, `updated_at` older than a date). Carts hold customer emails and addresses: share only what is needed.

## Build or change a cart (admin on behalf of a customer)

Adobe documents that an admin can create a cart on behalf of a customer, using an admin or integration token. All of these are writes: dry run first.

- **Create for a customer:** `POST /V1/customers/{customerId}/carts` returns the cart id.
- **Add an item:** `POST /V1/carts/{cartId}/items` `{"cartItem":{"quote_id":"55","sku":"SKU-1","qty":2}}`
- **Update/remove an item:** `PUT /V1/carts/{cartId}/items/{itemId}` (qty), `DELETE /V1/carts/{cartId}/items/{itemId}`
- **Coupon:** `PUT /V1/carts/{cartId}/coupons/{couponCode}`; remove `DELETE /V1/carts/{cartId}/coupons`
- **Gift card:** `PUT /V1/carts/{cartId}/giftCards` `{"giftCardAccountData":{"gift_cards":["CODE"]}}` (Adobe Commerce); remove `DELETE /V1/carts/{cartId}/giftCards/{code}`
- **Shipping methods:** `POST /V1/carts/{cartId}/estimate-shipping-methods` `{"address":{"country_id":"US","postcode":"90210"}}` (use `--read`); set both addresses and the method with `POST /V1/carts/{cartId}/shipping-information` `{"addressInformation":{"shipping_address":{…},"billing_address":{…},"shipping_carrier_code":"flatrate","shipping_method_code":"flatrate"}}`

Endpoint shapes differ slightly by version; if a call is rejected, check the store's schema (`req GET https://<store>/rest/all/schema?services=quoteCartManagementV1`).

**Placing an order from a cart is not available to admin tokens in the documented flow.** Magento's tutorial places orders with the customer's own token (`POST /V1/carts/mine/payment-information`) or a guest cart; a community thread asks the same question and finds only those two. So this plugin does not place orders from carts. If the user needs an order created on their behalf, explain the limitation and suggest creating it in the admin (Sales → Orders → Create New Order). Do not use `POST /V1/orders` to fabricate orders.

## Payments

- **Available methods for a cart:** `GET /V1/carts/{cartId}/payment-methods`
- **What a customer paid with** (read from the order): `python3 $M -p shop req GET /V1/orders/123`, then read `payment.method`, `payment.additional_information`, `payment.amount_paid`, `payment.last_trans_id`. Search by method: `search payment.method eq checkmo -e /V1/orders` works on versions that index payment as a field; otherwise fetch orders and filter in code.
- **Capture/refund:** done through invoices and credit memos, see `magento-sales`. Online capture and refund go through the payment gateway.
- **Payment method configuration** (enabling Stripe/PayPal/COD, API keys) cannot be changed through core REST. Say so and point to Stores → Configuration → Sales → Payment Methods. Never ask for or handle gateway credentials in chat.

## Errors specific to carts

- `"No such entity with cartId = N"` — wrong id, or the cart was converted/deactivated.
- `"The current user cannot perform operations on cart N"` — you used a customer-only route with an admin token.
- `403` — token lacks `Magento_Cart::manage` (or `Magento_Cart::cart`).
