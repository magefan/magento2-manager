---
name: integrations
description: Manage Adobe Commerce extensibility over REST — webhooks, Adobe I/O events (eventing), analytics link, out-of-process payment methods and shipping carriers. Use for requests like "list webhooks", "subscribe a webhook", "which events are subscribed", "register an out-of-process payment method", "check Adobe I/O events configuration". Adobe Commerce (mostly Cloud Service / App Builder); not for admin integration tokens.
---

# Integrations: webhooks, events, OOPE, analytics

Read `api-basics` first for profiles, the `--yes` dry-run rule, store scope and errors. Set `M="${CLAUDE_PLUGIN_ROOT}/scripts/mage.py"`. Use `--store all` unless a store view is meant.

Most of this is Adobe Commerce as a Cloud Service or PaaS with the Adobe Commerce Webhooks/Eventing modules. A 404 means the module is not installed: say so. These calls change how the store talks to external systems (and can block checkout), so restate the target URL, event/hook and method and get approval. Never print secrets/API keys; read them from environment variables or ask the user to enter them in the admin.

Admin integration tokens (System → Integrations) cannot be created over REST; see `stores`.

## Webhooks

```bash
python3 $M -p shop req GET /V1/webhooks/list
python3 $M -p shop req GET /V1/webhooks/supportedList     # SaaS only
```

- Subscribe: `POST /V1/webhooks/subscribe`; unsubscribe: `POST /V1/webhooks/unsubscribe`. The body needs at least `hook_name` (the event, e.g. a plugin/observer hook) and the target URL plus method, fields, rules and headers as the docs describe. Fetch the exact schema (`req GET https://<store>/rest/all/schema?services=...`) and read an existing entry from `webhooks/list` first; mirror it.
- A webhook subscribed to a checkout or order hook runs synchronously and can fail customer orders if the endpoint is slow or wrong: warn about this and prefer testing on staging.

## Eventing (Adobe I/O Events)

- Providers: `GET /V1/eventing/getEventProviders`; subscriptions: `GET /V1/eventing/getEventSubscriptions`; configuration check `GET /V1/adobe_io_events/check_configuration`.
- Subscribe: `POST /V1/eventing/eventSubscribe` `{"event":{"name":"observer.catalog_product_save_after","parent":"...","fields":[{"name":"sku"}]}}` (needs `Magento_AdobeIoEventsClient::event_subscribe`); unsubscribe `POST /V1/eventing/eventUnsubscribe/{name}`; update config `PUT /V1/eventing/updateConfiguration` (credentials: never inline, confirm with the user).

## Out-of-process extensibility (OOPE)

- Payment methods: `/V1/oope_payment_method` and `/V1/oope_payment_method/{code}`; shipping carriers: `/V1/oope_shipping_carrier` and `/V1/oope_shipping_carrier/{code}` (list, create/update, delete). They register external App Builder apps as checkout payment/shipping options and change what customers see at checkout; read existing entries and mirror them. I did not read the field schemas.

## Analytics and observability

- `GET /V1/analytics/link` returns the Advanced Reporting data link (read-only).
- Observability log subscriptions (`/V1/observability/...` per developer.adobe.com "Observability" docs) exist on newer versions; check the schema before use.

If a route is rejected or the body is unclear, show the user the server's schema rather than guessing.
