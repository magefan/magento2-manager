---
name: cart
description: Work with Magento 2 shopping carts (quotes), coupons, payment data and Adobe Commerce negotiable quotes over REST — find and read carts, create a cart for a customer, add items, apply coupons (including multiple coupons) and gift cards, set shipping/billing, list payment methods, place an order from a cart, read payment details on orders, and manage negotiable quotes and quote templates. Use for requests like "show this customer's cart", "find abandoned carts", "add a product to cart 55", "apply two coupons", "what payment methods are available", "what payment method did order X use", "create a negotiable quote", "send the quote to the customer".
---

# Carts, payments and negotiable quotes

Read `api-basics` first for the request format, the approval rule, store scope and errors.

Carts (called quotes in the database) belong to customers or guests. Reading them is low risk; changing a live customer's cart is visible to the customer, so confirm before writing.

## Read carts

```http
GET /rest/all/V1/carts/search
  ?searchCriteria[filter_groups][0][filters][0][field]=is_active
  &searchCriteria[filter_groups][0][filters][0][value]=1
  &searchCriteria[pageSize]=50
  &fields=items[id,customer_email,items_qty,updated_at],total_count

GET /rest/all/V1/carts/search
  ?searchCriteria[filter_groups][0][filters][0][field]=customer_id
  &searchCriteria[filter_groups][0][filters][0][value]=42
  &searchCriteria[pageSize]=20

# cart with items and totals data
GET /rest/all/V1/carts/55

GET /rest/all/V1/carts/55/totals

GET /rest/all/V1/carts/55/items
```

Fetch every page and compute counts in code for abandoned-cart reports (for example `is_active=1`, `items_qty>0`, `updated_at` older than a date). Carts hold customer emails and addresses: share only what is needed.

## Build or change a cart (admin on behalf of a customer)

Adobe documents that an admin can create a cart on behalf of a customer, using an admin or integration token. All of these are writes: show each request and get approval first.

- **Create for a customer:** `POST /V1/customers/{customerId}/carts` returns the cart id.
- **Add an item:** `POST /V1/carts/{cartId}/items` `{"cartItem":{"quote_id":"55","sku":"SKU-1","qty":2}}`
- **Update/remove an item:** `PUT /V1/carts/{cartId}/items/{itemId}` (qty), `DELETE /V1/carts/{cartId}/items/{itemId}`
- **Coupon:** `PUT /V1/carts/{cartId}/coupons/{couponCode}`; remove `DELETE /V1/carts/{cartId}/coupons`; read `GET /V1/carts/{cartId}/coupons`.
- **Multiple coupons (Adobe Commerce 2.4.7+, when *Maximum number of coupons per order* is above 1):** the routes use `V2`. Read `GET /V2/carts/{cartId}/coupons`; append `POST /V2/carts/{cartId}/coupons` `{"couponCodes":["COUPON-2","COUPON-3"]}` (earlier coupons stay); replace all with `PUT /V2/carts/{cartId}/coupons` and the same body; remove specific codes `POST /V2/carts/{cartId}/coupons/deleteByCodes` `{"couponCodes":["COUPON-2"]}`.
- **Gift message on a cart or item:** `GET/POST /V1/carts/{cartId}/gift-message` and `/gift-message/{itemId}` (Adobe Commerce).
- **Gift card:** `PUT /V1/carts/{cartId}/giftCards` `{"giftCardAccountData":{"gift_cards":["CODE"]}}` (Adobe Commerce); remove `DELETE /V1/carts/{cartId}/giftCards/{code}`
- **Shipping methods:** `POST /V1/carts/{cartId}/estimate-shipping-methods` `{"address":{"country_id":"US","postcode":"90210"}}` (a read, nothing is saved); set both addresses and the method with `POST /V1/carts/{cartId}/shipping-information` `{"addressInformation":{"shipping_address":{…},"billing_address":{…},"shipping_carrier_code":"flatrate","shipping_method_code":"flatrate"}}`

Endpoint shapes differ slightly by version; if a call is rejected, check the store's schema (`GET https://<store>/rest/all/schema?services=quoteCartManagementV1`).

**Placing an order from a cart.** Adobe's endpoint list includes `PUT /V1/carts/{cartId}/order` and `PUT /V1/carts/{cartId}/selected-payment-method`, and the tutorials place orders with the customer's token (`POST /V1/carts/mine/payment-information`). A community thread reports that admin/integration tokens could only find the customer and guest routes, so treat admin order placement as **unverified on this store**: try it first on a staging store, and say so.
1. Set the payment method: `PUT /V1/carts/{cartId}/selected-payment-method` `{"method":{"method":"checkmo"}}`.
2. Place the order: `PUT /V1/carts/{cartId}/order` `{"paymentMethod":{"method":"checkmo"}}` returns the order id.
This creates a real order and reserves stock. Offline methods (check/money order, bank transfer) are the safe case; online gateways usually need the customer's own session and will fail or leave a pending payment. Never use `POST /V1/orders` to fabricate an order, and ask for approval with the cart contents, address, method and total before each call.

## Payments

- **Available methods for a cart:** `GET /V1/carts/{cartId}/payment-methods`
- **What a customer paid with** (read from the order): `GET /rest/all/V1/orders/123`, then read `payment.method`, `payment.additional_information`, `payment.amount_paid`, `payment.last_trans_id`. Search by method: `GET /V1/orders?searchCriteria[filter_groups][0][filters][0][field]=payment.method&searchCriteria[filter_groups][0][filters][0][value]=checkmo` works on versions that index payment as a field; otherwise fetch orders and filter in code.
- **Capture/refund:** done through invoices and credit memos, see `sales`. Online capture and refund go through the payment gateway.
- **Payment method configuration** (enabling Stripe/PayPal/COD, API keys) cannot be changed through core REST. Say so and point to Stores → Configuration → Sales → Payment Methods. Never ask for or handle gateway credentials in chat.

## Negotiable quotes (Adobe Commerce B2B)

Available only with the B2B negotiable quote module; a 404 on `/V1/negotiableQuote/...` means it is not enabled. Quote prices decide what a buyer pays, so restate quote id, buyer, items and prices before each write and get approval.

Lifecycle: buyer requests (or seller drafts) → seller edits and sets prices → seller recalculates prices → seller sends to buyer → buyer accepts and checks out, or declines.

```http
GET /rest/all/V1/negotiableQuote/31

GET /rest/all/V1/negotiableQuote/31/comments
```

- **Seller creates a draft for a buyer:** `POST /V1/negotiableQuote/draft` (empty quote in Draft state, visible only to the seller).
- **Edit** (add products, set discount, rename, change expiry): `PUT /V1/negotiableQuote/{quoteId}`. The proposed price is `negotiated_price_value`.
- **Recalculate prices after edits:** `POST /V1/negotiableQuote/pricesUpdated`.
- **Send to buyer:** `POST /V1/negotiableQuote/submitToCustomer` `{"quoteId":31,"comment":"…"}` (customer-visible).
- **Decline:** `POST /V1/negotiableQuote/decline`.
- **Buyer request** (acts as the customer, needs the customer's token, not an admin token): `POST /V1/negotiableQuote/request`.
- **Shipping method:** `PUT /V1/negotiableQuote/{quoteId}/shippingMethod`. Attachments: `GET /V1/negotiableQuote/attachmentContent`.
- **Checkout side:** `/V1/negotiable-carts/{cartId}/billing-address`, `shipping-information`, `estimate-shipping-methods`, `giftCards`, coupons.
- **Item notes:** `/V1/negotiable-cart-item-note` and `/V1/negotiable-cart-item-note/search`.
- **Quote templates:** `POST /V1/negotiableQuoteTemplate/draft`, `GET /V1/negotiableQuoteTemplate/{templateId}`, and further template routes under `/V1/negotiableQuoteTemplate/...`. I could only confirm these two in Adobe's reference; check the store's schema (`GET https://<store>/rest/all/schema?services=negotiableQuoteTemplate...`) before using others.

Request bodies for the POST actions differ by version. Before the first write, fetch the exact schema from the store (`GET https://<store>/rest/all/schema?services=negotiableQuoteNegotiableQuoteManagementV1`) and mirror it. Quote actions fail in the wrong state (for example a sent quote cannot be edited by the seller until reopened); read the quote status before retrying.

Errors: `403` means the token lacks `Magento_NegotiableQuote::all`/`manage`; companies and roles are in `b2b`.

## Errors specific to carts

- `"No such entity with cartId = N"` — wrong id, or the cart was converted/deactivated.
- `"The current user cannot perform operations on cart N"` — you used a customer-only route with an admin token.
- `403` — token lacks `Magento_Cart::manage` (or `Magento_Cart::cart`).
- Payment methods and gift cards at account level: see `gift-card`; shipments for the resulting order: `shipments`.
