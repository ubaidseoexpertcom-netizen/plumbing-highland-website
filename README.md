# Plumbing Highland — plumbinghighland.com

Static redesign/rebuild of the existing Pro Plumber site for Highland, Michigan.
Rank-and-rent / lead-generation **connection service**: independent contractors
perform all work. Phone **(248) 607-7949** appears in the header, hero/CTAs,
footer, sticky mobile call bar and a delayed dismissible popup (once per session).

**Status: built locally, NOT deployed, NOT pushed.** Deploy only after the
publish checklist below is complete.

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
- Assets: `assets/style.css`, `assets/site.js`, `favicon.svg` (inline SVG only,
  no external fonts/images/requests).
- Pages: homepage (Highland primary — no duplicate `/plumber-highland-mi`),
  `/services` hub + 21 service pages, `/service-areas` hub +
  White Lake/Milford location pages, `/resources` hub + 7 guides,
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

## Lead form (placeholder — action required)

`assets/site.js` has a single config constant:

```js
const LEAD_FORM_ENDPOINT = "";
```

While empty, the form does **not** fake success: it tells visitors to call
(248) 607-7949 and sends nothing. Set it to the confirmed lead destination
(email service / CRM endpoint) before launch and test a real submission.

## Publish checklist

- [ ] User creates a private GitHub repo (suggested `plumbing-highland-website`)
      and adds it to the Muse GitHub App repository selection, so Muse can push.
      (The connector cannot create repositories — 403.)
- [ ] Confirm lead destination and set `LEAD_FORM_ENDPOINT`; test submission end-to-end.
- [ ] Confirm who answers (248) 607-7949, answering hours, and whether any
      emergency/after-hours claim can be made. Site currently says only
      "call to check availability" — no 24/7 claim anywhere.
- [ ] Confirm service-partner coverage per service and town before publishing
      location pages; Commerce Township, Hartland, Holly, Waterford, Davisburg,
      Fenton and Wixom are listed as "ask about availability" only — do not add
      pages for them until coverage is confirmed.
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
- [ ] No fake reviews/ratings/address/licence/hours have been added — keep it
      that way. Schema is Organization + WebSite + WebPage + Service +
      BreadcrumbList + FAQPage (visible FAQs only) + Article for guides.
