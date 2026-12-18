# Product attributes and attribute sets

Read `api-basics` first. Show every write request and get approval before the user sends it. Use the `all` store code.

## Attributes

```http
GET /rest/all/V1/products/attributes
  ?searchCriteria[filter_groups][0][filters][0][field]=attribute_code
  &searchCriteria[filter_groups][0][filters][0][value]=%color%
  &searchCriteria[filter_groups][0][filters][0][condition_type]=like
  &searchCriteria[pageSize]=20
  &fields=items[attribute_id,attribute_code,frontend_input,default_frontend_label],total_count

GET /rest/all/V1/products/attributes/color

GET /rest/all/V1/products/attributes/color/options
```

- **Create:** `POST /V1/products/attributes` `{"attribute":{"attribute_code":"material","frontend_input":"select","default_frontend_label":"Material","is_required":false,"scope":"global","options":[{"label":"Cotton"},{"label":"Wool"}]}}`. Read an existing attribute of the same kind (`GET /V1/products/attributes/color`) and mirror it; fields vary (`frontend_input`: text, textarea, select, multiselect, boolean, date, price, media_image, swatch types).
- **Update:** `PUT /V1/products/attributes/{attributeCode}` with the attribute body. Send the full attribute you read (labels and options included) with only the intended changes: an update can drop options that are left out.
- **Delete:** `DELETE /V1/products/attributes/{attributeCode}` (confirm; removes the attribute values from all products; system attributes cannot be deleted).
- **Options:** list `GET /V1/products/attributes/{code}/options`; add `POST /V1/products/attributes/{code}/options` `{"option":{"label":"Linen","sort_order":3}}`; remove `DELETE /V1/products/attributes/{code}/options/{optionValue}`. Product updates use the option ID (value), not the label.
- **Category attributes (read):** `GET /V1/categories/attributes`, `GET /V1/categories/attributes/{code}`.

## Attribute sets and groups

```http
GET /rest/all/V1/eav/attribute-sets/list?searchCriteria[pageSize]=50

GET /rest/all/V1/eav/attribute-sets/4

# attributes in a set
GET /rest/all/V1/products/attribute-sets/4/attributes
```

- **Create a set** (copied from a skeleton set, usually Default id 4): `POST /V1/eav/attribute-sets` `{"attributeSet":{"attribute_set_name":"Apparel","entity_type_id":4,"sort_order":0},"skeletonId":4}`
- **Rename:** `PUT /V1/eav/attribute-sets/{id}`.
- **Delete:** `DELETE /V1/eav/attribute-sets/{id}`. **Magento deletes every product assigned to the set.** Count them first (`GET /V1/products?searchCriteria[filter_groups][0][filters][0][field]=attribute_set_id&searchCriteria[filter_groups][0][filters][0][value]={id}&searchCriteria[pageSize]=1`, read `total_count`), show the number, and require explicit confirmation.
- **Assign an attribute to a set and group:** `POST /V1/products/attribute-sets/attributes` `{"attributeSetId":4,"attributeGroupId":7,"attributeCode":"material","sortOrder":50}`
- **Unassign:** `DELETE /V1/products/attribute-sets/{setId}/attributes/{attributeCode}`.
- **Groups:** the group routes (`/V1/products/attribute-sets/groups`, `/groups/list`) exist in core; list them with `GET /V1/products/attribute-sets/groups/list?searchCriteria[filter_groups][0][filters][0][field]=attribute_set_id&searchCriteria[filter_groups][0][filters][0][value]=4`. If a call is rejected, check the exact schema with `GET https://<store>/rest/all/schema?services=catalogProductAttributeGroupRepositoryV1`.

Attribute changes affect the admin forms and storefront filters for every product; indexers may need a run (tell the user) before layered navigation updates.
