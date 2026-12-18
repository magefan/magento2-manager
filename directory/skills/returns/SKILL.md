---
name: returns
description: Work with Adobe Commerce returns (RMA) over REST — read returns, create or update a return request, set status, read return attribute metadata. Use for requests like "show returns for order X", "create a return for these items", "approve this RMA", "list pending returns". Adobe Commerce only; Magento Open Source has no core RMA.
---

# Returns (RMA, Adobe Commerce)

Read `api-basics` first for the request format, the approval rule, store scope and errors. Use the `all` store code (`/rest/all/V1/...`) unless a store view is meant.

RMA is an Adobe Commerce feature (Cloud Service endpoint list includes `/V1/returns` and `/V1/returnsAttributeMetadata`). Magento Open Source has no core RMA: a community thread reports `/V1/returns` returning "route not found" there, and extension RMA modules use their own routes. If you get 404, say RMA is not available on this store and offer to check `GET https://<store>/rest/all/schema?services=all` for an RMA service.

## Read

```http
GET /rest/all/V1/returns
  ?searchCriteria[filter_groups][0][filters][0][field]=order_id
  &searchCriteria[filter_groups][0][filters][0][value]=123
  &searchCriteria[pageSize]=20

GET /rest/all/V1/returns/15

# custom return attributes
GET /rest/all/V1/returnsAttributeMetadata/custom

GET /rest/all/V1/returnsAttributeMetadata/reason
```

`/V1/returns` supports standard searchCriteria (status, order_id, customer_id, date_requested). Return attribute metadata lists the allowed condition, reason and resolution option ids you need when creating returns.

## Write

- **Create:** `POST /V1/returns` with an `rmaDataObject` (order id, customer id, items with `order_item_id`, `qty_requested`, `condition`, `reason`, `resolution`). Only items from **Complete** orders within the return window can be returned. Read an existing return and the attribute metadata and mirror them.
- **Update / status:** `PUT /V1/returns/{id}`. Statuses move Pending → Authorized → Received → Resolved (or Rejected); changing status can email the customer.
- **Delete:** `DELETE /V1/returns/{id}` (confirm).
- I did not read the full create/update schema when building this plugin. Before the first write fetch `GET https://<store>/rest/all/schema?services=rmaRmaRepositoryV1` and mirror it.
- Approving a return does not refund money. Refunds are credit memos in `sales`; state the amount and get approval separately.
