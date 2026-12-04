---
name: gift-card
description: Manage Adobe Commerce gift options over REST — gift card accounts (balance, expiry, create/update/delete) and gift wrapping designs. Use for requests like "what is the balance on gift card ABC123", "create a gift card account with 50 balance", "disable this gift card", "list gift wrapping options", "add a gift wrapping design". Adobe Commerce only; applying a gift card or message to a cart is in cart.
---

# Gift options: gift card accounts and gift wrapping (Adobe Commerce)

## Gift card accounts

Read `api-basics` first for profiles, the `--yes` dry-run rule, store scope and errors. Set `M="${CLAUDE_PLUGIN_ROOT}/scripts/mage.py"`. Use `--store all`.

Account-level gift cards (not cart-level) are documented for Adobe Commerce as a Cloud Service at `/V1/giftcardaccounts`; the token's role needs the `Magento_GiftCardAccount::giftcardaccount` resource. Check the store schema before using them on self-hosted Adobe Commerce, and do not expect them in Open Source.

```bash
python3 $M -p shop req GET "/V1/giftcardaccounts?searchCriteria[pageSize]=20"
python3 $M -p shop req GET /V1/giftcardaccounts/12
python3 $M -p shop req GET /V1/giftcardaccounts/code/ABC123
```

- **Create:** `POST /V1/giftcardaccounts` (duplicate codes are rejected). Fields: `code`, `status`, `date_expires`, `balance`, `website_id`, `is_redeemable`. Read an existing account and mirror it.
- **Update:** `PUT /V1/giftcardaccounts/{id}` merges: only non-null fields apply, and the `code` cannot change.
- **Delete:** `DELETE /V1/giftcardaccounts/{id}` (confirm).
- Balance changes are money: restate account, old and new balance, and get approval.
- Applying a gift card to a cart is covered in `cart`.

If the call returns 404, the gift card module or endpoint is not available on this store: say so rather than trying other routes.

## Gift wrapping

Wrapping designs customers can add to orders (Stores → Other Settings → Gift Wrapping). Adobe Commerce only.

```bash
python3 $M -p shop req GET "/V1/gift-wrappings/search?searchCriteria[pageSize]=20"
python3 $M -p shop req GET /V1/gift-wrappings/3
```

- **Create:** `POST /V1/gift-wrappings` `{"data":{"design":"Birthday","status":1,"base_price":5,"website_ids":[1],"image_name":"birthday.png","image_base64_content":"<base64>"}}`; **update** `PUT /V1/gift-wrappings/{id}`; **delete** `DELETE /V1/gift-wrappings/{id}` (confirm). `status` 1 enabled, 0 disabled; `base_price` is in the base currency. The image is sent base64-encoded: read it from a file the user provides, never print the base64.
- Read an existing wrapping and mirror its fields; the reference page shows `wrapping_id`, `design`, `status`, `base_price`, `image_name`, `image_base64_content`, `website_ids`.
- Per-product gift options (`gift_wrapping_available`, `gift_wrapping_price`) are product attributes changed through `catalog`.
- Cart/order gift messages: `GET/POST /V1/carts/{cartId}/gift-message` (see `cart`).
