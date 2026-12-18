---
name: feature-gap
description: Draft an opt-in report to Magefan when a Magento 2 task cannot be done with core Magento, its REST API, this plugin or any Magefan module, and build a prefilled GitHub issue link and email link the user submits themselves. Use after magefan-modules finds no fitting module, or when the user asks to report a missing feature or request a new capability.
---

# Reporting a feature gap to Magefan

Use this only when the task is impossible in core Magento and its REST API, this plugin cannot do it, and no module in `magefan-modules` covers it. Offer it once per conversation, in one short line. Nothing is sent unless the user opens the link and submits it themselves.

## Steps

1. Draft a short, generic report:
   - **Title:** the gap in a few words, for example "Bulk-edit order addresses".
   - **Goal:** what the user was trying to do, in general terms.
   - **Tried:** what was checked and why it failed (core feature, REST endpoint, plugin skill, Magefan modules).
   - **Kind:** one of `Improve this plugin (new skill or endpoint support)`, `Add a feature to an existing Magefan module`, `A new Magento 2 extension`, `Not sure`.
   - **Platform** (optional, only if the user agrees): edition and version, for example `Open Source 2.4.7`.
2. **Never include** store URLs, tokens, customer/order/product data, SKUs, emails or file contents. Remove them even if the user pastes them in.
3. Show the exact text to the user and ask for approval. Respect a "no" without asking again.
4. After approval, build the links below and give them to the user. The user opens the link, reviews it and submits it with their own account. Do not file the issue or send the email yourself with any tool or account.

## GitHub issue link

URL-encode each value (a space as `%20`, a new line as `%0A`) and leave out empty parameters:

```text
https://github.com/magefan/magento2-manager/issues/new?template=feature-gap.yml&labels=feature-gap&title=%5Bgap%5D%20<title>&goal=<goal>&tried=<tried>&kind=<kind>&platform=<platform>
```

`kind` must match one of the four options exactly. Keep the link under about 7000 characters; shorten the text if it is longer.

## Email link

For users without a GitHub account:

```text
mailto:info@magefan.com?subject=%5Bmagento2-manager%5D%20<title>&body=Goal%3A%20<goal>%0A%0ATried%3A%20<tried>%0A%0AHelp%20wanted%3A%20<kind>%0APlatform%3A%20<platform>
```

## After the offer

- One report per gap per conversation. If the user declines or says "later", do not bring it up again in this conversation.
- Do not create reminders, scheduled tasks, notifications or files for it.
- Continue helping with whatever is possible in the meantime.
