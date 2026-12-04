# Shared catalogs (Adobe Commerce B2B)

Read `api-basics` first. Adobe Commerce with B2B only; a 404 on `/V1/sharedCatalog/` means B2B shared catalogs are not enabled. Writes are dry runs until approved with `--yes`. Shared catalog changes control what each company can see and buy: state which companies, products and prices are affected before approval.

A store has one **public** shared catalog (default, cannot be deleted) and any number of **custom** ones.

```bash
python3 $M -p shop req GET /V1/sharedCatalog/                # list (searchCriteria supported)
python3 $M -p shop req GET /V1/sharedCatalog/2
python3 $M -p shop req GET /V1/sharedCatalog/2/products      # SKUs
python3 $M -p shop req GET /V1/sharedCatalog/2/categories    # category ids
python3 $M -p shop req GET /V1/sharedCatalog/2/companies     # company ids
```

- **Create:** `POST /V1/sharedCatalog` `{"sharedCatalog":{"name":"Wholesale","type":0,"store_id":0,"tax_class_id":3}}` (name must be unique; the response is the new id). Update `PUT /V1/sharedCatalog/{id}`; delete `DELETE /V1/sharedCatalog/{id}` (confirm).
- **Assign products:** `POST /V1/sharedCatalog/{id}/assignProducts` `{"products":[{"sku":"24-MB01"}]}`; remove `POST /V1/sharedCatalog/{id}/unassignProducts`. SKUs must exist.
- **Assign categories:** `POST /V1/sharedCatalog/{id}/assignCategories` `{"categories":[{"id":3},{"id":4}]}`; remove with `unassignCategories`. The categories must already exist and hold products. Assigning a category does **not** assign its products; assign products separately. Unassigning a category removes its products from the catalog.
- **Assign companies:** `POST /V1/sharedCatalog/{id}/assignCompanies` `{"companies":[{"id":2}]}`; remove `unassignCompanies`. Assigning a company that already has another shared catalog moves it to this one.
- **Prices:** shared-catalog prices are tier prices tied to a customer group (see `pricing-links-options.md`); the company's customer group is the link.
- Large assign/unassign operations can be slow and finish via cron or reindex; tell the user if results appear later.
