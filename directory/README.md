# Magento 2 Manager

Skills for working with Magento 2 and Adobe Commerce stores through the REST API: products, categories, attributes, stock, orders, invoices, shipments, refunds, customers, carts and coupons, CMS pages and blocks, Magefan Blog, tax, inventory sources, B2B companies, returns, imports and more.

Claude does not connect to your store. For each task it gives you the exact REST request (method, URL, `searchCriteria`, JSON body) or the admin path, explains what it will change, and you send it with your own HTTP client and integration token. Claude never asks for, prints or stores your token.

## What you need

- A Magento 2 or Adobe Commerce store.
- An integration access token: **System → Integrations → Add New Integration → API**, choose only the resources the token needs, Save, Activate, copy the Access Token. On Magento 2.4.4+ also enable **Stores → Configuration → Services → OAuth → Consumer Settings → Allow OAuth Access Tokens to be used as standalone Bearer tokens**.
- An HTTP client such as Postman or Insomnia.

## Safety

- Every change is shown as a full request for your approval before you send it.
- Claude asks you to read the current record first, send only changed fields, back up before bulk edits and re-read after writes.
- Deletes, price, order and customer-data changes need explicit confirmation of the exact records.

## Magefan extensions

When core Magento cannot do a task, the plugin may mention one fitting paid Magefan extension, once, and say that Magefan publishes this plugin. If nothing fits, it can prepare a feature request you submit yourself on GitHub or by email.

## License

OSL-3.0. Published by Magefan LLC, https://magefan.com.
