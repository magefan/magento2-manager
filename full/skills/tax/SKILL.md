---
name: tax
description: Read and manage Magento 2 tax configuration over REST — tax classes, tax rates and tax rules. Use for requests like "show tax rates", "add a tax rate for California", "create a tax rule", "which tax class does this product use", "update the VAT rate".
---

# Tax classes, rates and rules

Read `api-basics` first for profiles, the `--yes` dry-run rule, store scope and errors. Set `M="${CLAUDE_PLUGIN_ROOT}/scripts/mage.py"`. Use `--store all`.

```bash
python3 $M -p shop req GET /V1/taxRates/search
python3 $M -p shop req GET /V1/taxRules/search
python3 $M -p shop req GET /V1/taxClasses/search
```

Tax rates and rules affect checkout totals for every customer. Treat edits like price changes: read first, show before/after, confirm.

Create/update shapes:
- Rate: `POST /V1/taxRates` `{"taxRate":{"tax_country_id":"US","tax_region_id":12,"tax_postcode":"*","rate":8.25,"code":"US-CA-8.25"}}`; update `PUT /V1/taxRates` with the `id`; delete `DELETE /V1/taxRates/{id}`.
- Rule: `POST /V1/taxRules` `{"taxRule":{"code":"Retail","priority":0,"customer_tax_class_ids":[3],"product_tax_class_ids":[2],"tax_rate_ids":[1]}}`; update `PUT /V1/taxRules/{id}`; delete `DELETE /V1/taxRules/{id}`.
- Classes: `GET /V1/taxClasses/search` with a `class_type` filter (`CUSTOMER` or `PRODUCT`); create `POST /V1/taxClasses`.

State the old and new rates and the countries/regions covered before asking for approval; a change applies to every order placed afterwards.

## Errors

- `403` — token lacks `Magento_Tax::manage_tax`.
- Deleting a rate that a rule uses fails until the rule is changed.
