# AIVISOR

AI visibility intelligence — website audit MVP.

## Current MVP
- Responsive English landing page in `public/index.html`.
- Cloudflare Worker API in `worker/index.js`.
- Limited crawl of up to 10 same-origin public HTML pages.
- Checks page titles, meta descriptions, H1 structure, HTML language, JSON-LD, image alt attributes, robots.txt, and sitemap.xml.
- Browser print flow for saving the report as PDF.

## Important scope
The current score is a technical/content heuristic. It does **not** query ChatGPT, Gemini, or other answer engines and does not measure actual AI brand mentions or rankings. Those require a separate integration and test methodology.

## Deploy (Cloudflare Workers)
1. Install Node.js and Wrangler: `npm install -g wrangler`.
2. From the repository root, authenticate: `wrangler login`.
3. Deploy: `wrangler deploy`.
4. Open the workers.dev URL shown by Wrangler and test the homepage and the `/api/scan` endpoint.

The Worker serves static assets from `public/`; `/api/*` is routed through the Worker first. The current sitemap and robots.txt use the placeholder domain `aivisor.app`; replace it with the final domain before launch.

## Before public production use
This is an early prototype, not a hardened public SaaS. Before accepting arbitrary user-submitted URLs, add DNS-resolved IP/IPv6 egress validation on every redirect and connection (to prevent SSRF and DNS rebinding), request rate limits, abuse controls, stricter crawl budgets, monitoring, privacy/retention policy, and automated tests. Never treat a user-supplied URL as trusted. Add user accounts, billing, persistent reports, and AI-answer-engine integrations only after these controls are in place.
