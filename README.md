# Pro Plumbers Highland: plumbinghighland.com

Static redesign/rebuild of the existing site for Highland, Michigan, branded
**Pro Plumbers Highland** (exact name used in header, footer, schema
`WebSite`/`Organization` name, `og:site_name` and web manifest, so Google
Search shows the brand as the site name instead of the domain).
Rank-and-rent / lead-generation **connection service**: independent contractors
perform all work. Phone **(248) 607-7949** appears in the header, hero/CTAs,
footer, sticky mobile call bar and a delayed dismissible popup (once per session).

**Status: built locally, NOT deployed.** Deploy only after the publish
checklist below is complete.

## Preview locally

```bash
cd plumbinghighland-website
python3 tools/build.py      # regenerate HTML from tools/build.py data
python3 tools/check.py      # verify links/titles/schema/sitemap/phone/claims
python3 -m http.server 8000 # then open http://localhost:8000/
```

Note: local `http.server` serves files, so clean URLs like `/services/drain-cleaning`
may need the `.html` form locally (`/services/drain-cleaning.html`). Production
hosting must serve the clean form (see below).

## Architecture

- Generator: `tools/build.py` (structured service/location/guide data →
  consistent titles, meta, canonicals, schema, internal links). Generated HTML
  is committed in this folder; no build step or dependencies are needed to host it.
- Checker: `tools/check.py`. Keyword map: `docs/keyword-map.md`.
- **Cache busting:** every page links CSS/JS with a version query
  (`/assets/style.css?v=20261231a`, `/assets/site.js?v=20261231a`) from the
  `ASSET_VERSION` constant at the top of `tools/build.py`. **Bump
  `ASSET_VERSION` on every CSS/JS change** and regenerate, otherwise
  returning visitors get new HTML with old cached CSS (unstyled sections,
  double-numbered process timelines). The checker enforces the version query.
- Assets: `assets/style.css`, `assets/site.js`, `favicon.svg` (browsers),
  `favicon.ppm` (192x192 ASCII PPM, a Google Search supported favicon
  format; SVG alone does not show in Google Search results; generated
  programmatically by `tools/build.py` so text-only pushes carry it),
  `site.webmanifest`, and twelve
  photos in `assets/images/` as SVG files with embedded WebP (so text-only
  GitHub pushes deploy images too), lazy-loaded except heroes. Photos are illustrative and labelled as such in the
  footer/disclaimer. No external fonts; the only external embed is a lazy-loaded
  Google Maps iframe (no API key) near the end of location-relevant pages:
  Highland pages show Highland, MI and town/combo pages show that town, MI.
- Pages (239 indexable + 404): homepage (Highland primary, no duplicate
  `/plumber-highland-mi`) with hero image, trust bar and a "Why Homeowners
  Start With This Free Referral Service" section; `/services` hub + 21
  Highland service pages; `/service-areas` hub + 9 location pages (White
  Lake, Milford, Commerce Township, Hartland, Holly, Waterford, Davisburg,
  Fenton, Wixom) plus 189 location x service pages at
  `/service-areas/<town>-mi/<service>`; `/resources` hub + 7 guides,
  `/about`, `/contact`, `/faq`, `/hiring-guide`, `/editorial-policy`,
  `/review-testimonial-policy`, `/privacy-policy`, `/terms`, `/disclaimer`,
  plus `404.html`, `sitemap.xml`, `robots.txt`, `_redirects`.

## URL scheme (important)

Canonicals, sitemap and internal links use **clean URLs**: no `.html`, no
trailing slash (e.g. `https://plumbinghighland.com/services/drain-cleaning`).
Files on disk use `.html` (`services/drain-cleaning.html`).

Hosting requirements at deploy:
1. Serve clean URLs from the `.html` files (pretty URLs).
2. 301-redirect every `.html` URL to its clean form (see `_redirects`).
3. **Remove the existing catch-all** that renders the homepage for unknown
   URLs, `/sitemap.xml` and `/robots.txt` (soft-404). Real `sitemap.xml`,
   `robots.txt` and a true 404 status from `404.html` must be served.
4. Preserve all 11 existing clean URLs: `/`, `/service-areas`, `/resources`,
   `/about`, `/contact`, `/hiring-guide`, `/editorial-policy`,
   `/review-testimonial-policy`, `/privacy-policy`, `/terms`, `/disclaimer`.

## Lead form (placeholder, action required)

`assets/site.js` has a single config constant:

```js
const LEAD_FORM_ENDPOINT = "";
```

While empty, the form does **not** fake success: it tells visitors to call
(248) 607-7949 and sends nothing. Set it to the confirmed lead destination
(email service / CRM endpoint) before launch and test a real submission.

## Publish checklist

- [ ] Confirm lead destination and set `LEAD_FORM_ENDPOINT`; test submission end-to-end.
- [ ] Confirm who answers (248) 607-7949, answering hours, and whether any
      emergency/after-hours claim can be made. Site currently says only
      "call to check availability", no 24/7 claim anywhere.
- [ ] Confirm service-partner coverage per service and town before deploy.
      Location pages for Commerce Township, Hartland, Holly, Waterford,
      Davisburg, Fenton and Wixom were added per user request (2026-12-30)
      with "availability varies by contractor" wording, partner coverage
      for each town must still be confirmed before publishing/deploying.
- [ ] Confirm specialist coverage/credentials: gas, well pump/drilling, septic,
      backflow testing, excavation/trenchless.
- [ ] Verify septic/sewer and well facts against official sources (Highland
      Township, Oakland County Health Division) before publishing absolutes.
      Site copy is deliberately hedged ("many homes rely on septic systems").
- [ ] Legal review of `/privacy-policy`, `/terms`, `/disclaimer`, lead-sharing
      and call-recording wording, and form consent microcopy.
- [ ] Confirm Google Business Profile status/eligibility and Search Console /
      Analytics access; check existing indexation/traffic before URL changes.
- [ ] Deploy with pretty URLs + `.html` → clean 301s; remove soft-404 catch-all;
      verify real 404, `sitemap.xml`, `robots.txt` on the live domain.
- [ ] Submit sitemap in Search Console; validate schema (Rich Results Test);
      check mobile layout, popup behaviour and click-to-call on a real phone.
- [ ] No fake reviews/ratings/address/licence/hours have been added, keep it
      that way. Schema is Organization + WebSite + WebPage + Service +
      BreadcrumbList + FAQPage (visible FAQs only) + Article for guides.

## Strict content rules (checker-enforced)

- Referral framing only: no copy implying the site performs plumbing work,
  and no first-person provider voice (no standalone I/we/us/our).
- Banned everywhere: same day/same-day, discount(s), guarantee(s)/guaranteed,
  deal(s). "Free" only in free quote, free estimate, free referral service
  and no cost to call (frost-free is a technical term, exempted in checker).
- No fake testimonials, reviews or ratings. No em dashes.
- Every indexable page has a visible FAQ section with matching FAQPage
  schema, at least 4 H2s, at least 2 H3s, and minimum word counts by type.
