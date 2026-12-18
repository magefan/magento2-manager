# Product types: configurable, bundle, grouped, downloadable, virtual, gift card

Read `api-basics` first. Create/update calls are writes: show the request and get approval first. List type ids with `GET /V1/products/types`. Use the `all` store code.

Create the simple child products first. A product's `type_id` is set at creation and cannot change afterwards.

## Configurable

- Create the parent with `POST /V1/products` (`"type_id":"configurable"`), then define options and link children:
  - Options: `POST /V1/configurable-products/{sku}/options` `{"option":{"attribute_id":"93","label":"Color","position":0,"is_use_default":true,"values":[{"value_index":49}]}}`; read `GET /V1/configurable-products/{sku}/options/all`; change `PUT /V1/configurable-products/{sku}/options/{id}`; remove `DELETE …/options/{id}`.
  - Children: `POST /V1/configurable-products/{sku}/child` `{"childSku":"SKU-RED-M"}`; list `GET …/children`; unlink `DELETE …/children/{childSku}`.
  - `PUT /V1/configurable-products/variation` generates variation data for a set of attribute values (read-style helper; check schema).
- The configurable attribute must be global scope, a dropdown, and in the parent's attribute set. Children must each have a value for it and be simple products.

## Bundle

- Create with `POST /V1/products` (`"type_id":"bundle"`) including `extension_attributes.bundle_product_options`:
  `[{"option_id":0,"title":"RAM","type":"select","required":true,"position":1,"sku":"computer-ram","product_links":[{"sku":"RAM-12GB","option_id":1,"qty":1,"is_default":true,"can_change_quantity":0}]}]`.
- Read options `GET /V1/bundle-products/{sku}/options/all`; types `GET /V1/bundle-products/options/types`; children `GET /V1/bundle-products/{sku}/children`.
- Add option `POST /V1/bundle-products/options/add`; update `PUT /V1/bundle-products/options/{optionId}`; delete `DELETE /V1/bundle-products/{sku}/options/{optionId}`.
- Add a child to an option `POST /V1/bundle-products/{sku}/links/{optionId}` (body: `{"linkedProduct":{"sku":"...","qty":1,"position":0,"is_default":false,"can_change_quantity":0}}`); update `PUT /V1/bundle-products/{sku}/links/{id}`; remove `DELETE /V1/bundle-products/{sku}/options/{optionId}/children/{childSku}`.
- When rewriting options through a product update, send all options you want to keep, otherwise missing ones are removed.
- Bundle and grouped products do not support multi-source inventory: assign them to the default source and stock.

## Grouped

- Create the container with `POST /V1/products` (`"type_id":"grouped"`), then add members: `POST /V1/products/{sku}/links` `{"items":[{"sku":"GROUP","link_type":"associated","linked_product_sku":"24-WB01","linked_product_type":"simple","position":1,"extension_attributes":{"qty":1}}]}`.
- Add more with `PUT /V1/products/{sku}/links` (use a position not already taken); remove `DELETE /V1/products/{sku}/links/associated/{childSku}`.

## Downloadable

- Create with `POST /V1/products` (`"type_id":"downloadable"`) and `extension_attributes.downloadable_product_links` (each link: title, price, number_of_downloads, `link_type` `url` or `file`, `link_url` or file content).
- Remote link domains must be whitelisted on the server (`bin/magento downloadable:domains:add <domain>`); a "domain is not in list of downloadable_domains" error means the user must run that command. Existing links can be updated with `POST /V1/products/{sku}/downloadable-links`.

## Virtual and gift card products

- Virtual: same as simple with `"type_id":"virtual"` and no weight.
- Gift card product (Adobe Commerce): created through the same `POST /V1/products` with the gift-card attributes (`giftcard_type`, `giftcard_amounts`, `allow_message`); read an existing gift card product and mirror it. Gift card *accounts* (the codes and balances) are in `gift-card`.

After creating any complex product, re-read it with `GET /V1/products/{sku}` and show the user the option/link structure to confirm.
