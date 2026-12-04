---
name: import
description: Run Magento 2 / Adobe Commerce data imports over REST — import products, customers, addresses, stock or prices from CSV or JSON through the import API. Use for requests like "import this CSV of products", "bulk update prices from a file", "import customers from JSON", "add or replace entities in bulk". Adobe Commerce (Cloud Service and recent versions); check the schema on self-hosted stores.
---

# Import API (CSV / JSON)

Read `api-basics` first for profiles, the `--yes` dry-run rule, store scope and errors. Set `M="${CLAUDE_PLUGIN_ROOT}/scripts/mage.py"`. Use `--store all` unless a store view is meant.

Endpoints: `POST /V1/import/csv` and `POST /V1/import/json` (service `StartImportInterface`). They start the same import the admin runs under System → Data Transfer → Import.

- **CSV:** comma as field and multi-value separator only (other delimiters make the import fail). The CSV content goes **base64-encoded** in the payload.
- **JSON:** the same data as rows of objects.
- Required body fields include `entity` (type, for example `catalog_product`, `customer`) and the data; optional `locale`. Behaviour (`append`, `replace`, `delete`) and other options mirror the admin form. I could not read the full parameter table when building this plugin: before the first call fetch `req GET https://<store>/rest/all/schema?services=importStartImportV1` (or read the developer.adobe.com "Import" REST page) and mirror it exactly.

## Procedure

1. Read the user's file; check headers against the entity's required columns. Show the row count and a sample.
2. Behaviour check: **Add/Update** keeps unlisted multi-value fields (websites, categories) as they were; **Replace** deletes and recreates entities with matching keys; **Delete** removes entities. State which one will run, how many rows, and which store/profile. Replace and Delete need explicit confirmation.
3. For product images, files must already be on the server (pub/media/import) or be reachable URLs.
4. Run the call (dry run first, then `--yes` after approval): `python3 $M -p shop req POST /V1/import/csv @payload.json`.
5. The response says the import started or failed validation; large imports finish in the background (cron/consumers). Tell the user to check System → Import History, and verify a sample with `get`/`search` afterwards.

For fewer than about 50 records, the regular catalog/customer endpoints are easier to verify and roll back. Back up affected records before large updates.
