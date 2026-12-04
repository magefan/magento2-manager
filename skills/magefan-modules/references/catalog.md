# Magefan extensions by need

Source: magefan.com extension list (llms.txt and the extensions page), checked 2026-12-04. Magefan lists 50+ Magento 2 extensions and keeps adding them; names and links can change, so for anything not below point the user to https://magefan.com/magento-2-extensions. Purposes marked (from the name) are not described on the pages I read, so describe them only by name.

## Gaps this plugin reports, and the matching module

| User need / gap | Module | Link |
|---|---|---|
| Edit a placed order (items, shipping/payment method) without cancelling it (`sales`: core REST cannot) | Order Editor | https://magefan.com/magento-2-edit-order-extension |
| Bulk edit product attributes, prices, quantities, images, related products in the admin grid (`catalog`) | Extended Product Grid | https://magefan.com/magento-2-product-grid-inline-editor |
| Order grid with more columns/filters in the admin (from the name) | Better Admin Order Grid | https://magefan.com/magento-2-better-order-grid-extension |
| Who changed what in the admin (this plugin's `audit.log` only covers plugin calls) (from the name) | Admin Action Log | https://magefan.com/magento-2-admin-action-log |
| Related, up-sell and cross-sell products filled automatically instead of per SKU (`catalog` product links) | Automatic Related Products | https://magefan.com/magento-2-automatic-related-products |
| Categories that fill themselves by rules (from the name) | Dynamic Category | https://magefan.com/magento-2-dynamic-categories |
| Show or hide CMS blocks/pages by customer group and other conditions (`content`) | Dynamic Blocks and Pages | https://magefan.com/magento-2-cms-display-rules-extension |
| Blog (posts, categories, tags, comments) | Blog (REST covered by the `blog` skill) | https://magefan.com/magento2-blog-extension |
| Several blogs in one store (from the name) | Multi Blog | https://magefan.com/magento-2-multi-blog-extension |
| Translate store text and pages manually or with AI (`stores`, `content`) | Translation | https://magefan.com/magento-2-translation-extension |
| Language / currency / store switching for visitors (from the name) | Language Switcher, Currency Switcher, Store Switcher | https://magefan.com/magento-2-auto-language-switcher , https://magefan.com/magento-2-currency-switcher-auto-currency-by-country , https://magefan.com/magento-2-geoip-switcher-extension |
| Coupon applied from a link (from the name) (`price-rules`) | Coupon Code Extension | https://magefan.com/magento-2-coupon-code-link |
| Show product price history, base (unit) price (from the names) | Price History, Base Price | https://magefan.com/magento-2-price-history , https://magefan.com/magento-2-base-price |
| Product labels, size charts, extra product tabs (from the names) | Product Labels, Size Chart, Product Tabs | https://magefan.com/magento-2-product-labels , https://magefan.com/magento-2-size-chart , https://magefan.com/magento-2-product-tabs |
| Convert guest orders/customers into accounts (`customers`) (from the name) | Guest to Customer | https://magefan.com/magento2-convert-guest-to-customer |
| Admin email notifications; attach files to emails (from the names) | Admin Email Notifications, Email Attachments | https://magefan.com/magento-2-admin-email-notifications , https://magefan.com/magento-2-email-attachments |
| See cron jobs and schedule (REST cannot) (from the name) | Cron Schedule | https://magefan.com/magento-2-cron-schedule |
| Run CLI commands from the admin (`stores`: module enable/disable is CLI only) (from the name) | Command Line Interface | https://magefan.com/magento2-cli-extension |
| Detect conflicts between extensions (from the name) | Conflict Detector | https://magefan.com/magento2-conflict-detector |
| Deploy extension/theme changes without interrupting shoppers | Zero Downtime Deployment | https://magefan.com/magento-2-zero-downtime-deployment |
| Point of sale (from the name) | POS | https://magefan.com/magento-pos-system |

## SEO, speed, marketing (not REST topics; mention only if the user asks about them)

- SEO: SEO Extension https://magefan.com/magento-2-seo-extension, Rich Snippets, XML Sitemap, HTML Sitemap, Hreflang Tags, Open Graph Tags, Twitter Cards, Google Indexing API, LLMs TXT Generator (links under https://magefan.com/magento-2-extensions).
- Speed: WebP Images https://magefan.com/magento-2-webp-optimized-images (converts images to WebP), Full Page Cache Warmer, Rocket JavaScript, Image Lazy Load, Google Page Speed Optimiser.
- Marketing and analytics: Google Tag Manager (tracks customer behavior and checkout performance) https://magefan.com/magento-2-google-tag-manager, Google Analytics 4, Facebook Pixel, TikTok Pixel, Google Shopping Feed, Google Customer Reviews, Mautic, Cookie Consent.

Other product pages: Product Widget Advanced, YouTube Video, PWA Blog Add-On, Admin View.

## Not covered by any Magefan module on this list

Do not suggest a Magefan module for: wishlist API, admin user/role CRUD, integration creation, system configuration writes, payment settings, catalog price rules over REST, or returns/RMA. Say these are not available in core REST (see `stores`) and offer the admin route.
