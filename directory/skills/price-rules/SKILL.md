---
name: price-rules
description: Manage Magento 2 cart price rules, coupon codes and (where supported) catalog price rules over REST — list, read, create, update, disable and delete rules, add a coupon to a rule, generate many coupon codes, and search coupons and their usage. Use for requests like "create a 10% coupon", "generate 50 coupon codes", "disable a cart price rule", "which coupons were used", "free shipping over 100", "extend the Black Friday promotion", "catalog price rule".
---

# Cart price rules and coupons

Read `api-basics` first for the request format, the approval rule, store scope and errors. Use the `all` store code (`/rest/all/V1/...`).

```http
GET /rest/all/V1/salesRules/search
  ?searchCriteria[filter_groups][0][filters][0][field]=is_active
  &searchCriteria[filter_groups][0][filters][0][value]=1
  &searchCriteria[pageSize]=20
  &fields=items[rule_id,name,simple_action,discount_amount,uses_per_coupon],total_count

GET /rest/all/V1/salesRules/5

GET /rest/all/V1/coupons/search
  ?searchCriteria[filter_groups][0][filters][0][field]=code
  &searchCriteria[filter_groups][0][filters][0][value]=SUMMER%
  &searchCriteria[filter_groups][0][filters][0][condition_type]=like
  &searchCriteria[pageSize]=20
  &fields=items[coupon_id,rule_id,code,times_used,usage_limit],total_count
```

- **Create a rule:** `POST /V1/salesRules` `{"rule":{"name":"10% off winter","is_active":true,"website_ids":[1],"customer_group_ids":[0,1,2,3],"coupon_type":"SPECIFIC_COUPON","uses_per_coupon":100,"uses_per_customer":1,"from_date":"2026-12-05","to_date":"2026-12-31","simple_action":"by_percent","discount_amount":10,"stop_rules_processing":false}}`. `simple_action`: `by_percent`, `by_fixed`, `cart_fixed`, `buy_x_get_y`. Dates are `YYYY-MM-DD`.
- **Add a coupon code to a rule:** `POST /V1/coupons` `{"coupon":{"rule_id":5,"code":"WINTER10","usage_limit":100,"usage_per_customer":1,"is_primary":true}}`.
- **Generate many codes:** `POST /V1/coupons/generate` `{"couponSpec":{"rule_id":5,"quantity":50,"length":10,"format":"alphanum","prefix":"WIN-"}}` returns the codes.
- **Disable a rule:** `PUT /V1/salesRules/{id}` with the full rule (read it first and change `is_active`); partial bodies can reset unspecified fields on some versions, so verify afterwards.
- **Delete:** `DELETE /V1/salesRules/{id}`, `DELETE /V1/coupons/{id}` — confirm exact ids.

Discounts reduce revenue on a live store: restate the rule (amount, scope, dates, usage limits) in plain words before asking for approval, and warn if there is no end date or usage limit.

Applying a coupon to a specific cart is covered in `cart`.

## Multiple coupons on a cart

On Adobe Commerce 2.4.7+ with *Maximum number of coupons per order* above 1, carts accept several codes through the V2 routes (`/V2/carts/{cartId}/coupons`, `deleteByCodes`); the calls are in `cart`. Generating coupons for a rule stays here (`/V1/coupons/generate`).

## Catalog price rules (product-level discounts)

These are a different thing from cart price rules: they change the product's price before it reaches the cart (Marketing → Promotions → Catalog Price Rule).

- **Self-hosted Magento Open Source / Adobe Commerce:** core REST has no catalog price rule endpoints. A community thread reports that Adobe's Enterprise support confirmed there is no REST API for them (the thread is old, so check your version before saying so). Verify on the store: `GET https://<store>/rest/all/schema?services=all` and look for `catalogRule` services. If none, tell the user to create the rule in the admin, and offer to write out the exact settings (name, websites, customer groups, dates, conditions, action, discount amount) for them to enter.
- **Adobe Commerce as a Cloud Service:** documented endpoints under `/V1/catalogPriceRules` (including `GET /V1/catalogPriceRules/metadata`, a search endpoint with the standard filter syntax, and `DELETE /V1/catalogPriceRules/{id}`). They need the `Magento_CatalogRule::promo_catalog` permission, and the target websites are set with `website_ids`. I could not read the full create/update schema when building this plugin: fetch `GET /V1/catalogPriceRules/metadata` first and mirror an existing rule (search, then read one) before any write. Treat writes as price changes for many products at once: restate affected websites, customer groups, dates and discount, and get approval.
- Special price on single products is separate: use `special-price` in `catalog`.

## Errors

- `403` on `salesRules`/`coupons` — token lacks `Magento_SalesRule::quote`.
- `"No such entity with ruleId = N"` — wrong id or deleted rule.
- Coupon `code` already exists — codes are unique across all rules.
- Rules created over REST do not define conditions or actions beyond the basic discount fields shown above unless `condition`/`actions_condition` JSON is supplied; for complex conditions, offer to draft the rule and let the user finish it in the admin.
