#!/usr/bin/env python3
"""Verify generated site: links, titles/meta/canonical/H1, phone, JSON-LD, sitemap, forbidden claims."""
import json, re, pathlib, sys, html as htmlmod, statistics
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

SERVICE_SLUGS = ["emergency-plumber","burst-pipe-repair","drain-cleaning","camera-inspection",
 "main-drain-line-repair","water-heater-repair","water-heater-installation","tankless-water-heater",
 "leak-detection","pipe-repair-and-repiping","toilet-repair-and-installation","faucets-sinks-and-showers",
 "garbage-disposal","sump-pump","well-pump-and-pressure-tank","water-softener-and-filtration",
 "water-line-repair","water-pressure-problems","backflow-prevention","gas-line-services",
 "outdoor-and-seasonal-plumbing"]
LOCATION_SLUGS = ["white-lake-mi","milford-mi","commerce-township-mi","hartland-mi","holly-mi",
 "waterford-mi","davisburg-mi","fenton-mi","wixom-mi"]
titles, metas, canonicals = {}, {}, {}
word_counts = {}
BANNED = re.compile(r"\b(same[- ]day|discounts?|guarantee[ds]?|deals?)\b", re.I)
PRONOUN = re.compile(r"\b(we|us|our|ours|we're|let's|i)\b", re.I)
FREE_OK = re.compile(r"\b(free quote|free estimate|free referral service|no cost to call|frost-free)\b", re.I)
def visible_text(text):
    title_m = re.search(r"<title>(.*?)</title>", text, re.S|re.I)
    meta_m = re.search(r'name="description" content="(.*?)"', text)
    ld = " ".join(re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S))
    body = re.sub(r"<script.*?</script>|<style.*?</style>", "", text, flags=re.S)
    alts = " ".join(re.findall(r'alt="([^"]*)"', body))
    plain = htmlmod.unescape(re.sub(r"<[^>]+>", " ", body))
    head = (title_m.group(1) if title_m else "") + " " + (meta_m.group(1) if meta_m else "")
    return head + " " + plain + " " + alts, ld, len(plain.split())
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
    if "\u2014" in text: errors.append(f"{rel}: em dash found (site copy must not use em dashes)")
    if "tel:+12486077949" not in text: errors.append(f"{rel}: tel link missing")
    if "connection service" not in text.lower(): errors.append(f"{rel}: disclosure missing")
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S):
        try: json.loads(block)
        except Exception as e: errors.append(f"{rel}: JSON-LD parse error {e}")
    # stylesheet/script must carry the cache-busting version query
    if not re.search(r'href="/assets/style\.css\?v=[^"]+"', text):
        errors.append(f"{rel}: stylesheet missing cache-busting ?v= version")
    if not re.search(r'src="/assets/site\.js\?v=[^"]+"', text):
        errors.append(f"{rel}: script missing cache-busting ?v= version")
    # Brand: exact name everywhere; old singular brand must not remain.
    # Exceptions: quoted alternateName "Pro Plumbers", header markup
    # "Pro Plumbers <strong>Highland</strong>".
    if re.search(r'Pro Plumber(?!s Highland|s"|s <strong>Highland</strong>)', text):
        errors.append(f"{rel}: old brand 'Pro Plumber' remains (must be 'Pro Plumbers Highland')")
    if 'Pro Plumbers <strong>Highland</strong>' not in text:
        errors.append(f"{rel}: header brand text is not exactly 'Pro Plumbers Highland'")
    if '<meta property="og:site_name" content="Pro Plumbers Highland">' not in text:
        errors.append(f"{rel}: og:site_name is not 'Pro Plumbers Highland'")
    if '<link rel="icon" href="/favicon.ppm" type="image/x-portable-pixmap" sizes="192x192">' not in text:
        errors.append(f"{rel}: Google-supported PPM favicon link missing")
    if '<link rel="manifest" href="/site.webmanifest">' not in text:
        errors.append(f"{rel}: webmanifest link missing")
    # Navigation dropdowns on every page (Services/Service Areas/Resources/About)
    if text.count('class="dropdown') != 4:
        errors.append(f"{rel}: expected 4 nav dropdowns, found {text.count(chr(34)+'dropdown')}")
    if 'id="nav-toggle"' not in text:
        errors.append(f"{rel}: mobile nav toggle missing")
    # Visible breadcrumbs + BreadcrumbList schema on every page except
    # homepage and 404 (neither has a parent trail).
    if rel not in ("index.html", "404.html"):
        if 'class="breadcrumbs' not in text:
            errors.append(f"{rel}: visible breadcrumbs missing")
        if '"BreadcrumbList"' not in text:
            errors.append(f"{rel}: BreadcrumbList schema missing")
    for href in re.findall(r'href="(/[^"#]*)"', text):
        href_path = href.split("?", 1)[0]  # strip cache-busting query
        if href_path.startswith("/assets/") or href_path in ("/favicon.svg","/favicon.ppm","/site.webmanifest"):
            if not (ROOT/href_path.strip("/")).exists(): errors.append(f"{rel}: missing asset {href}")
        elif clean_to_file(href) is None:
            errors.append(f"{rel}: broken internal link {href}")
        if href.endswith(".html"): errors.append(f"{rel}: internal link uses .html form {href}")

    # images: src exists, alt present, dimensions present
    for tag in re.findall(r"<img\b[^>]*>", text):
        srcm = re.search(r'src="([^"]+)"', tag)
        altm = re.search(r'alt="([^"]*)"', tag)
        if not srcm: errors.append(f"{rel}: img without src")
        elif srcm.group(1).startswith("/assets/") and not (ROOT/srcm.group(1).split("?",1)[0].strip("/")).exists():
            errors.append(f"{rel}: missing image {srcm.group(1)}")
        if not altm or not altm.group(1).strip(): errors.append(f"{rel}: img without alt text")
        if 'width="' not in tag or 'height="' not in tag: errors.append(f"{rel}: img without width/height")
    if rel.startswith("services/") or rel.startswith("service-areas/"):
        if "<img" not in text: errors.append(f"{rel}: service/location page has no image")
    if rel == "index.html":
        if "Why Homeowners Start With This Free Referral Service" not in text: errors.append("homepage: referral-service section missing")
        if "why choose us" in text.lower(): errors.append("homepage: old Why Choose Us heading present")
        if "plumber-highland-mi-hero.svg" not in text: errors.append("homepage: hero image missing")
        if "highland-michigan-lake-home.svg" not in text: errors.append("homepage: lake image missing")
    # footer on every page links all services + locations
    for slug in SERVICE_SLUGS:
        if f'href="/services/{slug}"' not in text: errors.append(f"{rel}: missing service link {slug}")
    for slug in LOCATION_SLUGS:
        if f'href="/service-areas/{slug}"' not in text: errors.append(f"{rel}: missing location link {slug}")
    low = text.lower()
    for bad in ["24/7", "24-hour emergency service guaranteed", "our licensed plumbers", "aggregateRating".lower(),
                "★★★★★", "years in business", "licensed and insured plumbers"]:
        if bad in low: errors.append(f"{rel}: forbidden claim found: {bad}")
    vis, ld_text, wc = visible_text(text)
    word_counts[rel] = wc
    for m in BANNED.finditer(vis + " " + ld_text):
        errors.append(f"{rel}: banned phrase found: {m.group(0)}")
    for m in PRONOUN.finditer(vis):
        errors.append(f"{rel}: first-person pronoun found: {m.group(0)}")
    for m in PRONOUN.finditer(ld_text):
        errors.append(f"{rel}: first-person pronoun in JSON-LD: {m.group(0)}")
    free_scan = FREE_OK.sub("", vis + " " + ld_text)
    for m in re.finditer(r"\bfree\b", free_scan, re.I):
        errors.append(f"{rel}: disallowed free claim near: {free_scan[max(0,m.start()-40):m.start()+40]!r}")
    # FAQ section + FAQPage schema with matching Q&A count (every page incl. 404)
    faq_items = re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", text, re.S)
    if "frequently asked questions" not in vis.lower():
        errors.append(f"{rel}: FAQ section heading missing")
    if len(faq_items) < 4:
        errors.append(f"{rel}: only {len(faq_items)} visible FAQs (minimum 4)")
    schema_qs = []
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S):
        try: data = json.loads(block)
        except Exception: continue
        for node in data.get("@graph", []):
            if node.get("@type") == "FAQPage":
                schema_qs = [(q.get("name",""), q.get("acceptedAnswer",{}).get("text","")) for q in node.get("mainEntity", [])]
    if not schema_qs:
        errors.append(f"{rel}: FAQPage schema missing")
    elif len(schema_qs) != len(faq_items):
        errors.append(f"{rel}: FAQ schema count {len(schema_qs)} != visible FAQ count {len(faq_items)}")
    else:
        vis_qs = [(htmlmod.unescape(q).strip(), htmlmod.unescape(a).strip()) for q, a in faq_items]
        if vis_qs != [(q.strip(), a.strip()) for q, a in schema_qs]:
            errors.append(f"{rel}: FAQ schema Q&A does not match visible FAQ text")
    h2n = len(re.findall(r"<h2[\s>]", text)); h3n = len(re.findall(r"<h3[\s>]", text))
    if 'name="robots" content="noindex' not in text:
        if h2n < 4: errors.append(f"{rel}: only {h2n} H2s (minimum 4)")
        if h3n < 2: errors.append(f"{rel}: only {h3n} H3s (minimum 2)")
        # minimum visible word counts by page type
        if rel == "index.html": minimum = 1500
        elif rel.startswith("services/") or re.match(r"service-areas/[^/]+/[^/]+\.html", rel): minimum = 900
        elif re.match(r"service-areas/[^/]+\.html", rel): minimum = 900
        elif rel.startswith("resources/"): minimum = 800
        elif rel in ("services.html", "service-areas.html", "resources.html"): minimum = 700
        else: minimum = 500
        if wc < minimum: errors.append(f"{rel}: {wc} visible words (minimum {minimum})")
    # map embed: correct town query on all pages except legal/policy + 404
    TOWN_NAMES = {"white-lake-mi":"White+Lake","milford-mi":"Milford","commerce-township-mi":"Commerce+Township",
      "hartland-mi":"Hartland","holly-mi":"Holly","waterford-mi":"Waterford","davisburg-mi":"Davisburg",
      "fenton-mi":"Fenton","wixom-mi":"Wixom"}
    NO_MAP = {"404.html","editorial-policy.html","review-testimonial-policy.html","privacy-policy.html","terms.html","disclaimer.html"}
    if rel not in NO_MAP:
        m_town = re.match(r"service-areas/([^/]+)(?:/[^/]+)?\.html", rel)
        expected = TOWN_NAMES[m_town.group(1)] if m_town else "Highland"
        if f'src="https://www.google.com/maps?q={expected}%2C+MI&output=embed"' not in text:
            errors.append(f"{rel}: map iframe missing or wrong town (expected {expected}, MI)")
        if 'loading="lazy"' not in text or "Map of " not in text:
            errors.append(f"{rel}: map iframe missing lazy loading or title")
    if 'name="robots" content="noindex' not in text:
        indexable.append(canon)

# orphan check: every indexable page linked from at least one other page
all_text = {f.relative_to(ROOT).as_posix(): f.read_text() for f in html_files}
for canon in indexable:
    path = canon.replace(BASE, "") or "/"
    if path == "/": continue
    linked = any(f'href="{path}"' in t for r, t in all_text.items()
                 if not canon.endswith(r.replace(".html", "")))
    if not linked: errors.append(f"orphan page (no inbound internal link): {path}")
# location x service combo pages: count, files, town-page linking
combo_count = 0
for town in LOCATION_SLUGS:
    town_text = all_text.get(f"service-areas/{town}.html", "")
    for slug in SERVICE_SLUGS:
        combo_count += 1
        rel = f"service-areas/{town}/{slug}.html"
        if rel not in all_text: errors.append(f"combo page missing: {rel}")
        if f'href="/service-areas/{town}/{slug}"' not in town_text:
            errors.append(f"town page {town} does not link combo {slug}")
        svc_text = all_text.get(f"services/{slug}.html", "")
        if f'href="/service-areas/{town}/{slug}"' not in svc_text:
            errors.append(f"Highland service page {slug} does not link town variant {town}")
if combo_count != 189: errors.append(f"combo page count {combo_count} != 189")
# word-count stats
def _stats(label, rels):
    ws = [word_counts[r] for r in rels if r in word_counts]
    if ws: print(f"Words {label}: n={len(ws)} min={min(ws)} median={int(statistics.median(ws))} max={max(ws)}")
_stats("homepage", ["index.html"])
_stats("service", [r for r in word_counts if r.startswith("services/")])
_stats("town", [r for r in word_counts if re.match(r"service-areas/[^/]+\.html", r)])
_stats("combo", [r for r in word_counts if re.match(r"service-areas/[^/]+/[^/]+\.html", r)])
_stats("guide", [r for r in word_counts if r.startswith("resources/")])
_stats("hub", ["services.html", "service-areas.html", "resources.html"])
_stats("static", [r for r in word_counts if "/" not in r and r not in ("index.html","services.html","service-areas.html","resources.html","404.html")])
# Google site name: exactly one WebSite node, on homepage, exact brand name
home_text = all_text.get("index.html","")
website_nodes, org_nodes = [], []
for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', home_text, re.S):
    try: data = json.loads(block)
    except Exception: continue
    for node in data.get("@graph", []):
        if node.get("@type") == "WebSite": website_nodes.append(node)
        if node.get("@type") == "Organization": org_nodes.append(node)
if len(website_nodes) != 1:
    errors.append(f"homepage: {len(website_nodes)} WebSite schema nodes (must be exactly 1)")
else:
    ws = website_nodes[0]
    if ws.get("name") != "Pro Plumbers Highland":
        errors.append(f"homepage: WebSite name is {ws.get('name')!r}, must be 'Pro Plumbers Highland'")
    if ws.get("url") != BASE + "/":
        errors.append(f"homepage: WebSite url is {ws.get('url')!r}")
    if ws.get("alternateName") != ["Pro Plumbers", "plumbinghighland.com"]:
        errors.append(f"homepage: WebSite alternateName is {ws.get('alternateName')!r}")
for r, t in all_text.items():
    if r != "index.html" and '"@type": "WebSite"' in t:
        errors.append(f"{r}: WebSite schema node must only be on homepage")
if not org_nodes or org_nodes[0].get("name") != "Pro Plumbers Highland":
    errors.append("homepage: Organization name is not 'Pro Plumbers Highland'")
elif (org_nodes[0].get("logo") or {}).get("url") != BASE + "/favicon.ppm":
    errors.append("homepage: Organization logo does not point to /favicon.ppm")
if "<title>Plumber in Highland, MI | Pro Plumbers Highland</title>" not in home_text:
    errors.append("homepage: title does not include brand after keyword")
# Favicon PPM: valid ASCII P3, square, >=48px (Google Search supported format)
ppm_path = ROOT/"favicon.ppm"
if not ppm_path.exists():
    errors.append("favicon.ppm missing")
else:
    tokens = ppm_path.read_text().split()
    if len(tokens) < 4 or tokens[0] != "P3":
        errors.append("favicon.ppm is not ASCII P3 PPM")
    else:
        w, h, maxval = int(tokens[1]), int(tokens[2]), int(tokens[3])
        if w != h or w < 48:
            errors.append(f"favicon.ppm is {w}x{h}, must be square and at least 48x48")
        if len(tokens) != 4 + w*h*3:
            errors.append(f"favicon.ppm pixel data count {len(tokens)-4} != {w*h*3}")
        if maxval != 255:
            errors.append(f"favicon.ppm maxval {maxval} != 255")
# Web manifest
mf_path = ROOT/"site.webmanifest"
if not mf_path.exists():
    errors.append("site.webmanifest missing")
else:
    try:
        mf = json.loads(mf_path.read_text())
        if mf.get("name") != "Pro Plumbers Highland" or mf.get("short_name") != "Pro Plumbers":
            errors.append(f"site.webmanifest name/short_name wrong: {mf.get('name')!r}/{mf.get('short_name')!r}")
        if not any(i.get("src") == "/favicon.ppm" for i in mf.get("icons", [])):
            errors.append("site.webmanifest icons missing /favicon.ppm")
    except Exception as e:
        errors.append(f"site.webmanifest JSON parse error {e}")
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
