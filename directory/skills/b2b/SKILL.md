---
name: b2b
description: Manage Adobe Commerce B2B data over REST — companies (profile, status, admin user), company roles and permissions, teams and hierarchy, company credit and credit history, and company relations. Use for requests like "approve this company", "list companies", "reject company X", "create a company role", "company credit balance", "company credit history", "create a team", "move a user in the hierarchy". Negotiable quotes are in the cart skill. Adobe Commerce with the B2B module only; not available in Open Source.
---

# Adobe Commerce B2B: companies, roles, teams, credit

Read `api-basics` first for the request format, the approval rule, store scope and errors.

These endpoints exist only on Adobe Commerce with the B2B modules installed. A 404 on `/V1/company/` means B2B is not installed or enabled: say so and stop. Company data includes legal and contact details; negotiated prices change what a buyer pays. Show before/after and get approval for every write.

## Companies

```http
# list (searchCriteria supported)
GET /rest/all/V1/company/

GET /rest/all/V1/company/
  ?searchCriteria[filter_groups][0][filters][0][field]=company_name
  &searchCriteria[filter_groups][0][filters][0][value]=%acme%
  &searchCriteria[filter_groups][0][filters][0][condition_type]=like
  &searchCriteria[pageSize]=20
  &fields=items[id,company_name,status,super_user_id],total_count

GET /rest/all/V1/company/5
```

- **Create:** `POST /V1/company/` `{"company":{"company_name":"Acme","company_email":"a@acme.com","telephone":"…","street":["…"],"city":"…","country_id":"US","region":"…","postcode":"…","customer_group_id":1,"super_user_id":42}}`. `company_name` and `telephone` are documented as required; others vary by configuration, so read an existing company and mirror its fields. The company admin (`super_user_id`) must be an existing customer id.
- **Update:** `PUT /V1/company/{id}` with the changed fields. Status: 2 = rejected (a `reject_reason` can be supplied); read an existing company to see the other status codes used by your version.
- **Delete:** `DELETE /V1/company/{id}` (confirm; this affects every company user).
- **Roles:** `GET /V1/company/role/`, `GET /V1/company/role/{roleId}`, `POST /V1/company/role/`, `PUT /V1/company/role/{id}`, `DELETE /V1/company/role/{roleId}`, users of a role `GET /V1/company/role/{roleId}/users`, assign `PUT /V1/company/assignRoles`. Permissions are ACL resource ids (for example `Magento_NegotiableQuote::view_quotes`, `Magento_Company::users_view`); unspecified resources are denied and `Magento_Company::index` must be included in every role.
- **Relations (parent/child companies):** `GET /V1/company/relations`, `POST /V1/company/{parentId}/relations`, `DELETE /V1/company/{parentId}/relations/{companyId}`.
- **Credit:** `GET /V1/companyCredits/`, `GET /V1/companyCredits/{creditId}`, `GET /V1/companyCredits/company/{companyId}`; change the limit `PUT /V1/companyCredits/{id}` `{"creditLimit":{"id":2,"company_id":2,"credit_limit":1000,"currency_code":"USD"}}` (a new company starts at 0); `POST /V1/companyCredits/{creditId}/increaseBalance` and `/decreaseBalance`. Credit changes are financial; state the amount and company and get explicit approval.
- **Credit history:** `GET /V1/companyCredits/history` (searchCriteria supported, filter by `company_credit_id`), `PUT /V1/companyCredits/history/{historyId}` (edit a history entry's comment/data; confirm).
- **Teams:** `GET /V1/team/`, `GET /V1/team/{teamId}`, `POST /V1/team/{companyId}` `{"team":{"name":"Western Region","description":"…"}}`, `PUT /V1/team/{teamId}`, `DELETE /V1/team/{teamId}`. A new team sits under the company admin in the hierarchy.
- **Hierarchy:** `GET /V1/hierarchy/{id}` (company structure), `PUT /V1/hierarchy/move/{id}` (move a user or team to another place; confirm, it changes who manages whom).
- **Company address:** `PUT /V1/company-address/{addressId}`.

## Errors specific to B2B

- `404` on `/V1/company/` — B2B not installed/enabled.
- `403` — token lacks `Magento_Company::index` (companies) or the credit/team resources.
- Shared catalogs are in the catalog skill (`references/shared-catalogs.md`); negotiable quotes are in the cart skill.
