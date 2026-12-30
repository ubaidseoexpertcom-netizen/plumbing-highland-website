#!/usr/bin/env python3
"""Verify generated site: links, titles/meta/canonical/H1, phone, JSON-LD, sitemap, forbidden claims."""
import json, re, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://plumbinghighland.com"
PHONE = "(248) 607-7949"
errors, warnings = [], []
html_files = sorted(p for p in ROOT.rglob("*.html"))
def clean_to_file(url):
    if url == "/": return ROOT/"index.html"
    p = url.strip("/")
    for cand in (ROOT/(p+".html"), ROOT/p/"index.html"):
        if cand.exists(): return cand
    return None
titles, metas, canonicals = {}, {}, {}
indexable = []
for f in html_files:
    rel = f.relative_to(ROOT).as_posix()
    text = f.read_text()
    def grab(pat):
        m = re.search(pat, text, re.S|re.I); return m.group(1).strip() if m else None
    title = grab(r"<title>(.*?)</title>"); meta = grab(r'name="description" content="(.*?)"')
    canon = grab(r'rel="canonical" href="(.*?)"')
    h1s = re.findall(r"<h1[\s>]", text)
    if not title: errors.append(f"{rel}: missing title")
    elif title in titles: errors.append(f"{rel}: duplicate title with {titles[title]}")
    else: titles[title] = rel
    if not meta: errors.append(f"{rel}: missing meta description")
    elif meta in metas: errors.append(f"{rel}: duplicate meta with {metas[meta]}")
    else: metas[meta] = rel
    if not canon: errors.append(f"{rel}: missing canonical")
    else:
        if canon in canonicals: errors.append(f"{rel}: duplicate canonical {canon}")
        canonicals[canon] = rel
        if ".html" in canon or (canon != BASE+"/" and canon.endswith("/")):
            errors.append(f"{rel}: canonical not clean form: {canon}")
    if len(h1s) != 1: errors.append(f"{rel}: {len(h1s)} H1s")
    if PHONE not in text: errors.append(f"{rel}: phone missing")
    if "tel:+12486077949" not in text: errors.append(f"{rel}: tel link missing")
    if "connection service" not in text.lower(): errors.append(f"{rel}: disclosure missing")
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S):
        try: json.loads(block)
        except Exception as e: errors.append(f"{rel}: JSON-LD parse error {e}")
    for href in re.findall(r'href="(/[^"#]*)"', text):
        if href.startswith("/assets/") or href == "/favicon.svg":
            if not (ROOT/href.strip("/")).exists(): errors.append(f"{rel}: missing asset {href}")
        elif clean_to_file(href) is None:
            errors.append(f"{rel}: broken internal link {href}")
        if href.endswith(".html"): errors.append(f"{rel}: internal link uses .html form {href}")
    low = text.lower()
    for bad in ["24/7", "24-hour emergency service guaranteed", "our licensed plumbers", "aggregateRating".lower(),
                "★★★★★", "years in business", "licensed and insured plumbers"]:
        if bad in low: errors.append(f"{rel}: forbidden claim found: {bad}")
    if 'name="robots" content="noindex' not in text:
        indexable.append(canon)
# sitemap match
sm = (ROOT/"sitemap.xml").read_text()
sm_urls = re.findall(r"<loc>(.*?)</loc>", sm)
if sorted(sm_urls) != sorted(indexable):
    errors.append(f"sitemap mismatch: sitemap {len(sm_urls)} vs indexable {len(indexable)}; "
                  f"only-sitemap={sorted(set(sm_urls)-set(indexable))} only-pages={sorted(set(indexable)-set(sm_urls))}")
robots = (ROOT/"robots.txt").read_text()
if "Sitemap: "+BASE+"/sitemap.xml" not in robots: errors.append("robots.txt missing sitemap line")
for p in ["/","/service-areas","/resources","/about","/contact","/hiring-guide","/editorial-policy",
          "/review-testimonial-policy","/privacy-policy","/terms","/disclaimer"]:
    if BASE+p not in canonicals: errors.append(f"preserved URL missing: {p}")
if BASE+"/plumber-highland-mi" in canonicals: errors.append("duplicate Highland page exists")
print(f"HTML files: {len(html_files)} | indexable: {len(indexable)} | sitemap URLs: {len(sm_urls)}")
if warnings: print("WARNINGS:\n"+"\n".join(warnings))
if errors:
    print(f"FAILED ({len(errors)} errors):"); [print(" -",e) for e in errors]; sys.exit(1)
print("ALL CHECKS PASSED")
