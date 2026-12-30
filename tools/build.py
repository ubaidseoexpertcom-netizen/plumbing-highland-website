#!/usr/bin/env python3
"""Generate plumbinghighland.com static site. Clean canonical URLs (no .html, no trailing slash).
File layout uses .html files; hosting must serve pretty URLs and 301 .html -> clean (see README)."""
import json, html, os, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://plumbinghighland.com"
PHONE = "(248) 607-7949"; TEL = "tel:+12486077949"
DISCLOSURE = "Pro Plumber is a connection service. Independent contractors perform and manage all plumbing work. Verify licence, insurance and permit plans before you hire."
AREAS = ["Highland, MI","White Lake, MI","Milford, MI","Commerce Township, MI","Hartland, MI","Holly, MI","Waterford, MI","Davisburg, MI","Fenton, MI","Wixom, MI"]
PAGES = []  # (path, title, intent)

IMAGES={
 "hero":("/assets/images/plumber-highland-mi-hero.svg",1600,760,"Plumber repairing kitchen sink plumbing in a Michigan home"),
 "tankless":("/assets/images/tankless-water-heater-installation-highland-mi.svg",1600,1200,"Tankless water heater installation on a basement wall"),
 "drain":("/assets/images/drain-camera-inspection-sump-pump-highland-mi.svg",1600,1200,"Drain camera inspection and sump pump equipment in a basement"),
 "lake":("/assets/images/highland-michigan-lake-home.svg",1600,760,"Lake home in Highland, Michigan at golden hour"),
 "why":("/assets/images/plumber-why-choose-us-highland-mi.svg",1400,1750,"Plumber smiling and holding a wrench in a Michigan home"),
 "bathroom":("/assets/images/bathroom-faucet-shower-repair-highland-mi.svg",1400,1050,"Plumber repairing a bathroom faucet and shower fixture"),
 "well":("/assets/images/well-pressure-tank-water-softener-highland-mi.svg",1400,1050,"Well pressure tank and water softener system in a Michigan home"),
 "sump":("/assets/images/sump-pump-replacement-highland-mi.svg",1400,1050,"Plumber replacing a sump pump in a basement pit"),
}
def img(key,cls="photo",eager=False,alt=None):
    src,w,h,defalt=IMAGES[key]
    load='fetchpriority="high"' if eager else 'loading="lazy"'
    return '<img class="%s" src="%s" alt="%s" width="%s" height="%s" %s decoding="async">' % (cls,src,esc(alt or defalt),w,h,load)
SERVICE_IMAGE={
 "emergency-plumber":"hero","leak-detection":"hero","pipe-repair-and-repiping":"hero",
 "burst-pipe-repair":"sump","sump-pump":"sump","outdoor-and-seasonal-plumbing":"sump",
 "drain-cleaning":"drain","camera-inspection":"drain","main-drain-line-repair":"drain",
 "water-heater-repair":"tankless","water-heater-installation":"tankless","tankless-water-heater":"tankless","gas-line-services":"tankless",
 "toilet-repair-and-installation":"bathroom","faucets-sinks-and-showers":"bathroom","garbage-disposal":"bathroom",
 "well-pump-and-pressure-tank":"well","water-softener-and-filtration":"well","water-line-repair":"well",
 "water-pressure-problems":"well","backflow-prevention":"well",
}
# Card rotation: all 8 photos across the 21 cards, none more than 3 times, neighbours differ.
CARD_IMAGE={
 "emergency-plumber":"hero","burst-pipe-repair":"sump","drain-cleaning":"drain","camera-inspection":"why",
 "main-drain-line-repair":"drain","water-heater-repair":"tankless","water-heater-installation":"hero",
 "tankless-water-heater":"tankless","leak-detection":"lake","pipe-repair-and-repiping":"hero",
 "toilet-repair-and-installation":"bathroom","faucets-sinks-and-showers":"why","garbage-disposal":"bathroom",
 "sump-pump":"sump","well-pump-and-pressure-tank":"well","water-softener-and-filtration":"lake",
 "water-line-repair":"well","water-pressure-problems":"why","backflow-prevention":"well",
 "gas-line-services":"tankless","outdoor-and-seasonal-plumbing":"lake",
}
def card_image(slug): return CARD_IMAGE.get(slug,"hero")
def service_image(slug): return SERVICE_IMAGE.get(slug,"hero")
WHY_POINTS=[
 ("Highland-focused local knowledge","Wells, septic systems, lake homes, crawl spaces and frozen pipes are everyday Highland plumbing realities, our guides and hiring checks are written for them."),
 ("Transparent connection-service model","We say it plainly: independent contractors perform all work. No pretending to be a plumbing company, no invented reviews or ratings."),
 ("Licence, insurance & permit guidance","We teach you to verify a Michigan licence through LARA, check insurance, and confirm Highland Township permits before anyone starts."),
 ("One call to talk it through","Call (248) 607-7949, describe the problem and your ZIP code, and check contractor availability for your project."),
 ("Clear written-scope advice","Scope, materials, timeline, payment schedule and warranty terms in writing, before work begins, not after."),
 ("Highland + nearby towns","Highland is our primary focus, with White Lake, Milford, Commerce Township, Hartland, Holly, Waterford, Davisburg, Fenton and Wixom pages linked on this site. Availability varies by contractor."),
]
WHY_ICONS=[
 '<path d="M12 21s-7-5.5-7-11a7 7 0 1 1 14 0c0 5.5-7 11-7 11z"/><circle cx="12" cy="10" r="2.6"/>',
 '<path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
 '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 12l2 2 4-4M9 7h6"/>',
 '<path d="M5 4h4l2 5-2.5 1.5a12 12 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
 '<path d="M4 20h4L19.5 8.5a2.1 2.1 0 0 0-3-3L5 17z"/><path d="M13.5 6.5l3 3"/>',
 '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
]
def why_icon(i):
    return ('<span class="why-icon" aria-hidden="true"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">%s</svg></span>' % WHY_ICONS[i])
def why_section(compact=False):
    if compact:
        cards="".join('<div class="why-mini">%s<div><h3>%s</h3><p>%s</p></div></div>' % (why_icon(i),esc(t),esc(d))
                      for i,(t,d) in enumerate(WHY_POINTS[:4]))
        return ('<section class="section why-strip"><div class="wrap">'
                '<div class="sec-head"><p class="eyebrow">Why homeowners start here</p><h2>Why Choose Us</h2></div>'
                '<div class="why-mini-grid">%s</div>'
                '<p class="why-strip-cta"><a class="btn btn-outline" href="/#why-choose-us">More reasons homeowners start here</a> '
                '<a class="btn" href="%s">Call %s</a></p></div></section>' % (cards,TEL,PHONE))
    cards="".join('<div class="card why-card">%s<h3>%s</h3><p>%s</p></div>' % (why_icon(i),esc(t),esc(d))
                  for i,(t,d) in enumerate(WHY_POINTS))
    return ('<section class="section alt why-band" id="why-choose-us"><div class="wrap">'
            '<div class="sec-head"><p class="eyebrow">Why homeowners start here</p><h2>Why Choose Us</h2>'
            '<p class="sec-sub">A Highland-first connection service built around wells, septic systems, lake homes and frozen-pipe country, honest about what we do, and what independent contractors do.</p></div>'
            '<div class="why-layout"><figure class="why-media">%s'
            '<figcaption class="why-overlay"><span class="why-chip">Highland, MI \u00b7 48356 / 48357</span>'
            '<span class="why-chip">21 services \u00b7 9 nearby towns</span>'
            '<span class="why-caption">Photos on this site are illustrative.</span></figcaption></figure>'
            '<div class="grid why-grid">%s</div></div>'
            '<div class="cta-row why-cta"><a class="btn btn-lg" href="%s">Call %s</a>'
            '<a class="btn btn-outline btn-lg" href="/hiring-guide">Read the hiring guide</a></div>'
            '<p class="disclosure">%s</p></div></section>'
            % (img("why","photo why-img"),cards,TEL,PHONE,DISCLOSURE))
def all_services_links():
    return '<ul class="link-cloud">' + "".join(
        '<li><a href="/services/%s">%s</a></li>' % (x["slug"],esc(x["name"])) for x in SERVICES) + '</ul>'
def all_locations_links(current=None):
    items=['<li><a href="/">Plumber in Highland, MI</a></li>']
    for l in LOCATIONS:
        if l["slug"]==current: continue
        items.append('<li><a href="/service-areas/%s">Plumber in %s, MI</a></li>' % (l["slug"],esc(l["name"])))
    return '<ul class="link-cloud">' + "".join(items) + '</ul>'


def esc(s): return html.escape(s, quote=True)
def org():
    return {"@type":"Organization","@id":BASE+"/#organization","name":"Pro Plumber","url":BASE+"/",
      "telephone":"+1-248-607-7949",
      "description":"Connection service helping Highland, Michigan homeowners connect with independent plumbing contractors. Independent contractors perform and manage all work.",
      "areaServed":[{"@type":"City","name":a} for a in AREAS]}
def schema_graph(path,title,desc,extra=None,faqs=None,crumbs=None):
    g=[org()]
    if path=="/":
        g.append({"@type":"WebSite","@id":BASE+"/#website","url":BASE+"/","name":"Pro Plumber: Plumbing Highland","publisher":{"@id":BASE+"/#organization"}})
    g.append({"@type":"WebPage","@id":BASE+path+"#webpage","url":BASE+path,"name":title,"description":desc,"isPartOf":{"@id":BASE+"/#website"},"about":{"@id":BASE+"/#organization"}})
    if crumbs:
        g.append({"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":BASE+u} for i,(n,u) in enumerate(crumbs)]})
    if extra: g += extra if isinstance(extra,list) else [extra]
    if faqs:
        g.append({"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs]})
    return json.dumps({"@context":"https://schema.org","@graph":g},indent=1)

NAV=[("Services","/services"),("Service Areas","/service-areas"),("Resources","/resources"),("Hiring Guide","/hiring-guide"),("About","/about"),("Contact","/contact")]
def header():
    links="".join(f'<a href="{u}">{n}</a>' for n,u in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap header-in">
<a class="brand" href="/" aria-label="Pro Plumber home"><svg width="38" height="38" viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="22" fill="#f97316"/><path d="M14 30c6-1 9-5 10-11l4-5 6 6-5 4c-6 1-10 4-11 10l-4-4z" fill="#fff"/></svg><span>Pro<strong>Plumber</strong><small>Highland, Michigan</small></span></a>
<nav aria-label="Main navigation">{links}</nav>
<a class="btn btn-call" href="{TEL}">Call {PHONE}</a>
</div></header>'''
def footer():
    svc_items=['<li><a href="/services/%s">%s</a></li>' % (x["slug"],esc(x["name"])) for x in SERVICES]
    svc1="".join(svc_items[:11]); svc2="".join(svc_items[11:])
    locs="".join('<li><a href="/service-areas/%s">Plumber in %s, MI</a></li>' % (l["slug"],esc(l["name"])) for l in LOCATIONS)
    parts=[]
    parts.append('<footer class="site-footer"><div class="wrap foot-grid">')
    parts.append('<div><p class="foot-brand">Pro Plumber</p><p>%s</p>' % DISCLOSURE)
    parts.append('<p><a class="foot-phone" href="%s">%s</a><br>Call to check availability in Highland, MI (48356, 48357) and nearby communities.</p>' % (TEL,PHONE))
    parts.append('<p class="microcopy">Photos on this site are illustrative and do not depict specific contractors or jobs.</p></div>')
    parts.append('<div><h2>All plumbing services</h2><ul>%s</ul></div>' % svc1)
    parts.append('<div><h2>More services</h2><ul>%s</ul></div>' % svc2)
    parts.append('<div><h2>Service areas</h2><ul><li><a href="/">Plumber in Highland, MI</a></li>%s<li><a href="/service-areas">All service areas</a></li></ul></div>' % locs)
    parts.append('<div><h2>Company &amp; trust</h2><ul>'
      '<li><a href="/about">About</a></li><li><a href="/contact">Contact</a></li>'
      '<li><a href="/faq">FAQs</a></li><li><a href="/resources">Resources</a></li>'
      '<li><a href="/hiring-guide">Hiring guide</a></li>'
      '<li><a href="/editorial-policy">Editorial policy</a></li>'
      '<li><a href="/review-testimonial-policy">Review &amp; testimonial policy</a></li>'
      '<li><a href="/privacy-policy">Privacy policy</a></li>'
      '<li><a href="/terms">Terms</a></li><li><a href="/disclaimer">Disclaimer</a></li></ul></div>')
    parts.append('</div><div class="wrap foot-base"><p>\u00a9 2026 Pro Plumber. A connection service, independent contractors perform all work. Availability varies by contractor and area.</p></div></footer>')
    parts.append('<div class="sticky-call"><a href="%s">Call %s</a><a href="/contact">Request a callback</a></div>' % (TEL,PHONE))
    parts.append('<div class="popup" id="call-popup" role="dialog" aria-modal="false" aria-labelledby="popup-title" hidden>')
    parts.append('<button class="popup-close" id="popup-close" aria-label="Close popup">\u00d7</button>')
    parts.append('<p class="eyebrow">Plumbing problem in Highland?</p><h2 id="popup-title">Talk through your project</h2>')
    parts.append('<p>Call <a href="%s"><strong>%s</strong></a> to check availability. %s</p>' % (TEL,PHONE,DISCLOSURE))
    parts.append('<a class="btn" href="%s">Call %s</a></div>' % (TEL,PHONE))
    parts.append('<script src="/assets/site.js" defer></script>')
    return "\n".join(parts)
FOOTER_SERVICES=[("emergency-plumber","Emergency plumber"),("drain-cleaning","Drain cleaning"),("water-heater-repair","Water heater repair"),("burst-pipe-repair","Burst pipe repair"),("sump-pump","Sump pumps"),("well-pump-and-pressure-tank","Well pump & pressure tank"),("leak-detection","Leak detection"),("gas-line-services","Gas line services")]
def cta(heading="Have a plumbing project in Highland?"):
    return f'''<section class="cta-band"><div class="wrap"><h2>{heading}</h2>
<p class="cta-sub">Call to check availability, or request a callback and describe the project.</p><div class="cta-row cta-center"><a class="btn btn-lg" href="{TEL}">Call {PHONE}</a><a class="btn btn-ghost btn-lg" href="/contact">Request a callback</a></div>
<p class="disclosure">{DISCLOSURE}</p></div></section>'''
def faq_html(faqs):
    items="".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q,a in faqs)
    return f'<section class="section faq-band"><div class="wrap narrow"><div class="sec-head"><p class="eyebrow">Good to know</p><h2>Frequently asked questions</h2></div>{items}</div></section>'
def form_html():
    opts="".join("<option>%s</option>" % esc(x["name"]) for x in SERVICES)+"<option>Other plumbing project</option>"
    return f'''<form class="lead-form" id="lead-form" novalidate>
<div><label for="f-name">Your name</label><input id="f-name" name="name" autocomplete="name" required></div>
<div><label for="f-phone">Phone number</label><input id="f-phone" name="phone" type="tel" autocomplete="tel" required></div>
<div><label for="f-zip">ZIP code</label><input id="f-zip" name="zip" inputmode="numeric" autocomplete="postal-code" required></div>
<div><label for="f-service">Service needed</label><select id="f-service" name="service">{opts}</select></div>
<div class="full"><label for="f-msg">Describe the problem</label><textarea id="f-msg" name="message" rows="4"></textarea></div>
<p class="full microcopy">By submitting, you agree we may share your details with independent plumbing contractors who may contact you about your project, including by phone or text. Message/data rates may apply. See our <a href="/privacy-policy">privacy policy</a>. {DISCLOSURE}</p>
<button class="btn full" type="submit">Request a callback</button>
<p class="full form-status" id="form-status" role="status" aria-live="polite"></p></form>'''
def page(path,file,title,meta,intent,body,extra=None,faqs=None,crumbs=None,noindex=False,ogtype="website",og_image="hero"):
    canonical=BASE+path
    robots='<meta name="robots" content="noindex,follow">' if noindex else ""
    crumb_html=""
    if crumbs:
        crumb_html='<nav class="breadcrumbs wrap" aria-label="Breadcrumb">'+ " › ".join(f'<a href="{u}">{esc(n)}</a>' if u!=path else f'<span aria-current="page">{esc(n)}</span>' for n,u in crumbs)+"</nav>"
    doc=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(meta)}">{robots}
<link rel="canonical" href="{canonical}"><link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="{ogtype}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(meta)}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="Pro Plumber"><meta property="og:image" content="{BASE}{IMAGES[og_image][0]}"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/assets/style.css">
<script type="application/ld+json">{schema_graph(path,title,meta,extra,faqs,crumbs)}</script></head>
<body>{header()}<main id="main">{crumb_html}{body}</main>{footer()}</body></html>'''
    out=ROOT/file; out.parent.mkdir(parents=True,exist_ok=True); out.write_text(doc)
    if not noindex: PAGES.append((path,title,intent))
    return doc

CSS=r"""
:root{--navy:#0a2540;--navy2:#103a63;--orange:#f97316;--copper:#c2410c;--ink:#17212b;--muted:#52616e;--bg:#f6f8fa;--line:#dbe4ec;--radius:16px}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;font-family:system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:var(--ink);line-height:1.65;background:#fff}
a{color:var(--navy2)}a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible,summary:focus-visible{outline:3px solid var(--orange);outline-offset:2px}
.wrap{max-width:1180px;margin:0 auto;padding:0 20px}.narrow{max-width:820px}.skip{position:absolute;left:-9999px}.skip:focus{left:12px;top:12px;background:#fff;padding:10px;z-index:99}
.site-header{position:sticky;top:0;z-index:50;background:var(--navy);color:#fff;box-shadow:0 2px 14px rgba(0,0,0,.2)}
.header-in{display:flex;align-items:center;gap:26px;padding-top:12px;padding-bottom:12px}
.brand{display:flex;gap:10px;align-items:center;color:#fff;text-decoration:none;font-size:1.35rem;line-height:1.1}.brand strong{color:var(--orange)}.brand small{display:block;font-size:.72rem;letter-spacing:.12em;text-transform:uppercase;color:#c7d6e6}
nav[aria-label='Main navigation']{display:flex;gap:20px;margin-left:auto}nav[aria-label='Main navigation'] a{color:#e8f0f8;text-decoration:none;font-weight:600}nav[aria-label='Main navigation'] a:hover{color:#ffb27a}
.btn{display:inline-block;background:var(--orange);color:#fff!important;text-decoration:none;font-weight:800;padding:13px 22px;border-radius:999px;border:0;cursor:pointer;font-size:1rem}.btn:hover{background:var(--copper)}
.btn-ghost{background:transparent;border:2px solid #fff}
.hero{background:linear-gradient(135deg,var(--navy) 55%,var(--navy2));color:#fff;padding:72px 0 64px}
.hero h1{font-size:clamp(2.1rem,5vw,3.6rem);line-height:1.08;margin:.2em 0}.hero p{max-width:720px;font-size:1.13rem;color:#dbe8f5}
.eyebrow{text-transform:uppercase;letter-spacing:.14em;font-weight:800;color:var(--orange);font-size:.82rem}
.disclosure{background:rgba(249,115,22,.14);border-left:4px solid var(--orange);padding:12px 16px;border-radius:8px}
.hero .disclosure{color:#ffe3cd}.cta-row{display:flex;gap:14px;flex-wrap:wrap;margin:26px 0}
.section{padding:56px 0}.section.alt{background:var(--bg)}h1{line-height:1.15}h2{color:var(--navy);line-height:1.25}
.page-hero{background:linear-gradient(135deg,var(--navy),var(--navy2));color:#fff;padding:52px 0}.page-hero h1{font-size:clamp(1.9rem,4vw,2.9rem);margin:.2em 0}.page-hero p{color:#dbe8f5;max-width:760px}.page-hero .disclosure{color:#ffe3cd}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:20px}
.card{background:#fff;border:1px solid var(--line);border-radius:var(--radius);padding:24px;box-shadow:0 4px 18px rgba(10,37,64,.06)}.card h3{margin-top:0}.card a{font-weight:800;text-decoration:none}
.breadcrumbs{padding-top:16px;font-size:.92rem;color:var(--muted)}
details{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 20px;margin:12px 0}summary{font-weight:800;cursor:pointer;color:var(--navy)}
.cta-band{background:var(--navy);color:#fff;padding:52px 0;text-align:center}.cta-band h2{color:#fff}.cta-band a{color:#ffb27a}.cta-band .disclosure{max-width:760px;margin:18px auto 0;color:#ffe3cd;text-align:left}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:20px;counter-reset:step}.step{background:#fff;border-radius:var(--radius);padding:24px;border:1px solid var(--line)}
.lead-form{display:grid;grid-template-columns:1fr 1fr;gap:16px;background:#fff;border:1px solid var(--line);border-radius:var(--radius);padding:26px;box-shadow:0 8px 28px rgba(10,37,64,.08)}
.lead-form label{font-weight:700;display:block;margin-bottom:6px}.lead-form input,.lead-form select,.lead-form textarea{width:100%;padding:12px;border:1px solid #aebfcf;border-radius:10px;font:inherit}.full{grid-column:1/-1}.microcopy{font-size:.88rem;color:var(--muted)}.form-status{font-weight:700}
.site-footer{background:#071a2e;color:#c7d6e6;padding:52px 0 90px}.foot-grid{display:grid;grid-template-columns:2fr 1fr 1fr 1fr;gap:30px}.site-footer h2{color:#fff;font-size:1.05rem}.site-footer ul{list-style:none;padding:0}.site-footer a{color:#e8f0f8;text-decoration:none}.foot-brand{font-size:1.4rem;font-weight:900;color:#fff}.foot-phone{font-size:1.35rem;font-weight:900;color:var(--orange)!important}.foot-base{border-top:1px solid #1d3c5c;margin-top:30px;padding-top:18px;font-size:.9rem}
.sticky-call{display:none}
.popup{position:fixed;right:18px;bottom:18px;z-index:80;max-width:360px;background:#fff;border-radius:18px;box-shadow:0 18px 50px rgba(0,0,0,.3);padding:24px;border-top:6px solid var(--orange)}.popup h2{margin:.2em 0}.popup-close{position:absolute;top:8px;right:12px;background:none;border:0;font-size:1.6rem;cursor:pointer}
table{width:100%;border-collapse:collapse}th,td{border:1px solid var(--line);padding:10px;text-align:left}
@media(max-width:900px){nav[aria-label='Main navigation']{display:none}.foot-grid{grid-template-columns:1fr 1fr}.lead-form{grid-template-columns:1fr}
.sticky-call{display:grid;grid-template-columns:1.4fr 1fr;position:fixed;left:0;right:0;bottom:0;z-index:60}.sticky-call a{background:var(--orange);color:#fff;text-align:center;padding:15px 8px;font-weight:900;text-decoration:none}.sticky-call a:last-child{background:var(--navy2)}.popup{bottom:76px;left:14px;right:14px;max-width:none}}
.photo{width:100%;height:auto;display:block;border-radius:var(--radius);object-fit:cover}
.photo.tall{height:100%;min-height:340px}
.caption{font-size:.85rem;color:var(--muted)}
.hero-grid{display:grid;grid-template-columns:1.05fr .95fr;gap:36px;align-items:center}
.hero-media img{border-radius:20px;box-shadow:0 24px 60px rgba(0,0,0,.35);aspect-ratio:1600/760}
.trust-bar{background:var(--orange);color:#fff;font-weight:800}
.trust-bar .wrap{display:flex;gap:14px;flex-wrap:wrap;justify-content:center;padding-top:12px;padding-bottom:12px;text-align:center}
.trust-bar a{color:#fff}
.split{display:grid;grid-template-columns:.9fr 1.1fr;gap:30px;align-items:start}
.why-grid{grid-template-columns:1fr 1fr}.why-card{border-top:4px solid var(--orange)}
.card{transition:transform .15s ease,box-shadow .15s ease}
.card:hover{transform:translateY(-3px);box-shadow:0 12px 30px rgba(10,37,64,.14)}
.card-img{margin:-24px -24px 16px}.card-img img{border-radius:16px 16px 0 0;aspect-ratio:16/9;object-position:center 30%}
.town-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:16px}
.town-card{background:#fff;border:1px solid var(--line);border-left:6px solid var(--orange);border-radius:12px;padding:18px}
.town-card a{font-weight:900;text-decoration:none;font-size:1.05rem}
.link-cloud{columns:3;column-gap:28px}.link-cloud li{break-inside:avoid;margin:6px 0}
.btn-outline{background:transparent;border:2px solid var(--navy);color:var(--navy)!important}
.page-hero-img{margin-top:26px}.page-hero-img img{aspect-ratio:1600/760;max-height:380px}
.foot-grid{grid-template-columns:1.6fr 1fr 1fr 1fr 1fr}
@media(max-width:900px){.hero-grid,.split{grid-template-columns:1fr}.why-grid{grid-template-columns:1fr}.link-cloud{columns:2}.foot-grid{grid-template-columns:1fr 1fr}}

/* ===== Section polish v2 ===== */
.section{padding:72px 0}
.sec-head{max-width:760px;margin-bottom:34px}
.sec-head .eyebrow{display:flex;align-items:center;gap:12px;margin:0 0 10px}
.sec-head .eyebrow::before{content:"";width:38px;height:3px;border-radius:2px;background:var(--orange);flex:none}
.sec-head h2{font-size:clamp(1.7rem,3.4vw,2.4rem);margin:0 0 10px;letter-spacing:-.01em}
.sec-sub,.sec-intro{color:var(--muted);font-size:1.05rem;margin:0}
.sec-intro{margin:-18px 0 28px;max-width:760px}
.sec-head-light h2{color:#fff}.sec-head-light .sec-sub{color:#cfe0f0}
.eyebrow-red{color:#ffb27a}
.btn-lg{padding:16px 30px;font-size:1.08rem;box-shadow:0 10px 26px rgba(249,115,22,.35)}
.btn{transition:transform .15s ease,background .15s ease,box-shadow .15s ease}
.btn:hover{transform:translateY(-2px)}
/* Why Choose Us */
.why-band{background:linear-gradient(180deg,#eef3f8,#f8fafc)}
.why-layout{display:grid;grid-template-columns:.82fr 1.18fr;gap:28px;align-items:stretch}
.why-media{position:relative;margin:0;border-radius:20px;overflow:hidden;box-shadow:0 22px 50px rgba(10,37,64,.22);min-height:420px}
.why-media .why-img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center top;border-radius:0}
.why-overlay{position:absolute;left:0;right:0;bottom:0;padding:56px 20px 18px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;background:linear-gradient(180deg,transparent,rgba(7,26,46,.88))}
.why-chip{background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.45);color:#fff;font-weight:800;font-size:.85rem;padding:6px 13px;border-radius:999px;backdrop-filter:blur(4px)}
.why-caption{width:100%;color:#c7d6e6;font-size:.8rem}
.why-grid{gap:18px;align-content:stretch}
.why-card{border:1px solid var(--line);border-top:0;padding:26px 24px;background:linear-gradient(180deg,#fff,#fbfcfe);box-shadow:0 6px 22px rgba(10,37,64,.07)}
.why-card h3{font-size:1.12rem;margin:14px 0 8px;color:var(--navy)}
.why-card p{margin:0;color:var(--muted);font-size:.98rem}
.why-icon{display:inline-flex;align-items:center;justify-content:center;width:52px;height:52px;border-radius:50%;color:#fff;background:linear-gradient(135deg,var(--orange),var(--copper));box-shadow:0 8px 20px rgba(249,115,22,.35)}
.why-card:nth-child(even) .why-icon{background:linear-gradient(135deg,var(--navy2),var(--navy));box-shadow:0 8px 20px rgba(10,37,64,.3)}
.why-cta{margin-top:34px}
.why-strip{background:linear-gradient(180deg,#eef3f8,#f8fafc)}
.why-mini-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px}
.why-mini{display:flex;gap:16px;background:#fff;border:1px solid var(--line);border-radius:var(--radius);padding:22px;box-shadow:0 6px 22px rgba(10,37,64,.06);transition:transform .15s ease,box-shadow .15s ease}
.why-mini:hover{transform:translateY(-3px);box-shadow:0 14px 32px rgba(10,37,64,.13)}
.why-mini .why-icon{width:46px;height:46px;flex:none}
.why-mini h3{margin:2px 0 6px;font-size:1.02rem;color:var(--navy)}
.why-mini p{margin:0;color:var(--muted);font-size:.94rem}
.why-strip-cta{display:flex;gap:14px;flex-wrap:wrap;margin-top:26px}
/* Emergency band */
.emergency-band{background:linear-gradient(135deg,#071a2e 0%,var(--navy) 55%,#5c1a10 130%);color:#fff;padding:76px 0;position:relative;overflow:hidden}
.emergency-band::before{content:"";position:absolute;inset:0;background:radial-gradient(640px 300px at 85% -60px,rgba(249,115,22,.32),transparent 65%)}
.emergency-band .wrap{position:relative}
.em-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(235px,1fr));gap:18px}
.em-card{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.18);border-top:4px solid var(--orange);border-radius:var(--radius);padding:26px 22px;backdrop-filter:blur(3px);transition:transform .15s ease,background .15s ease}
.em-card:hover{transform:translateY(-4px);background:rgba(255,255,255,.11)}
.em-num{display:inline-flex;align-items:center;justify-content:center;width:42px;height:42px;border-radius:50%;background:var(--orange);color:#fff;font-weight:900;font-size:1.15rem;box-shadow:0 8px 20px rgba(249,115,22,.45)}
.em-card h3{color:#fff;margin:16px 0 8px;font-size:1.12rem}
.em-card p{margin:0;color:#d7e5f2;font-size:.97rem}
.em-cta{display:flex;gap:14px;flex-wrap:wrap;align-items:center;margin-top:36px}
.em-chip{color:#fff;text-decoration:none;font-weight:800;border:2px solid rgba(255,255,255,.55);padding:13px 20px;border-radius:999px;transition:background .15s ease,border-color .15s ease}
.em-chip:hover{background:rgba(255,255,255,.12);border-color:#fff}
.em-note{color:#b9cbdd;font-size:.9rem;margin-top:22px;max-width:820px}
@keyframes pulse-ring{0%{box-shadow:0 0 0 0 rgba(249,115,22,.55)}70%{box-shadow:0 0 0 16px rgba(249,115,22,0)}100%{box-shadow:0 0 0 0 rgba(249,115,22,0)}}
.btn-pulse{animation:pulse-ring 2.2s ease-out infinite}
@media(prefers-reduced-motion:reduce){.btn-pulse{animation:none}.card,.btn,.em-card,.why-mini{transition:none}}
/* Cards, towns, steps, FAQ, CTA */
.card h3{color:var(--navy)}
.town-card{transition:transform .15s ease,box-shadow .15s ease;box-shadow:0 4px 16px rgba(10,37,64,.05)}
.town-card:hover{transform:translateY(-3px);box-shadow:0 12px 28px rgba(10,37,64,.13)}
.town-card p{margin:4px 0 0;color:var(--muted);font-size:.92rem}
.steps{position:relative;gap:22px}
.step{position:relative;padding:30px 26px;box-shadow:0 6px 22px rgba(10,37,64,.06)}
.step-num{display:inline-flex;align-items:center;justify-content:center;width:48px;height:48px;border-radius:50%;background:linear-gradient(135deg,var(--navy2),var(--navy));color:#fff;font-weight:900;font-size:1.2rem;box-shadow:0 8px 20px rgba(10,37,64,.28)}
.step h3{color:var(--navy);margin:16px 0 8px}
.step p{margin:0;color:var(--muted)}
@media(min-width:901px){.steps::before{content:"";position:absolute;top:54px;left:12%;right:12%;border-top:3px dashed #c3d3e2;z-index:0}.step{z-index:1}}
.faq-band{background:var(--bg)}
.faq-band details{box-shadow:0 4px 16px rgba(10,37,64,.05);border-radius:14px}
.faq-band summary{list-style:none;display:flex;justify-content:space-between;gap:16px;align-items:center}
.faq-band summary::-webkit-details-marker{display:none}
.faq-band summary::after{content:"+";flex:none;width:30px;height:30px;border-radius:50%;background:var(--orange);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:1.15rem;font-weight:900}
.faq-band details[open] summary::after{content:"\2212"}
.faq-band details p{color:var(--muted);margin-bottom:4px}
.cta-band{background:linear-gradient(135deg,var(--navy) 30%,var(--navy2) 75%,#7a2d0c 140%);padding:72px 0}
.cta-band h2{font-size:clamp(1.7rem,3.4vw,2.4rem);margin:0 0 10px}
.cta-sub{color:#dbe8f5;font-size:1.08rem;margin:0}
.cta-center{justify-content:center;margin:28px 0 6px}
@media(max-width:900px){.section{padding:52px 0}.why-layout{grid-template-columns:1fr}.why-media{min-height:300px}.emergency-band{padding:56px 0}}

"""
JS=r"""
// CONFIG: set this to the confirmed lead destination endpoint before launch.
// While empty, the form must NOT fake success; it directs people to call instead.
const LEAD_FORM_ENDPOINT = "";
document.addEventListener('DOMContentLoaded',()=>{
  const form=document.getElementById('lead-form');
  if(form){form.addEventListener('submit',async(e)=>{e.preventDefault();
    const status=document.getElementById('form-status');
    if(!form.checkValidity()){form.reportValidity();return;}
    if(!LEAD_FORM_ENDPOINT){status.textContent='Online requests are not switched on yet. Please call (248) 607-7949 to check availability, your details have not been sent.';return;}
    status.textContent='Sending…';
    try{const r=await fetch(LEAD_FORM_ENDPOINT,{method:'POST',body:new FormData(form)});
      status.textContent=r.ok?'Thank you, your request has been sent.':'Something went wrong. Please call (248) 607-7949.';}
    catch(_){status.textContent='Something went wrong. Please call (248) 607-7949.';}
  });}
  // Dismissible call popup: delayed, once per session, never blocks initial content.
  try{
    if(!sessionStorage.getItem('ph-popup-seen')){
      setTimeout(()=>{const p=document.getElementById('call-popup');if(!p)return;p.hidden=false;
        const close=()=>{p.hidden=true;sessionStorage.setItem('ph-popup-seen','1');};
        document.getElementById('popup-close').addEventListener('click',close);
        setTimeout(close,45000);},20000);
    }
  }catch(_){}
});
"""
FAVICON='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><circle cx="24" cy="24" r="22" fill="#0a2540"/><path d="M14 30c6-1 9-5 10-11l4-5 6 6-5 4c-6 1-10 4-11 10l-4-4z" fill="#f97316"/></svg>'

def S(slug,name,cat,intro,signs,causes,process,options,local,faqs,related):
    return dict(slug=slug,name=name,cat=cat,intro=intro,signs=signs,causes=causes,process=process,options=options,local=local,faqs=faqs,related=related)
SERVICES=[
S("emergency-plumber","Emergency Plumber","Emergency plumbing",
"When water is actively damaging your Highland home, a burst pipe, a sewer backup, or a water heater leaking across the floor, the first job is to limit damage, then connect with an independent contractor who handles urgent work. Call (248) 607-7949 to check availability; hours and response depend on the contractor, so ask directly what they can commit to before you agree to anything.",
["Water spraying or pooling that you cannot stop with a fixture valve","Sewage backing up into tubs, showers or floor drains","No water at all, or a sudden loss of pressure throughout the house","A water heater leaking from the tank body rather than a fitting","Frozen pipes with no flow at exterior-wall fixtures in a cold snap"],
["Freeze damage in crawl spaces, garages and lake-cottage walls","Aged supply lines, failed valves and corroded water-heater tanks","Main drain blockages from roots, grease or a collapsed section","Sump pump failure during snowmelt or heavy rain"],
["Shut off the main water valve if a pipe has burst; keep clear of wet electrical areas and call 911 if anyone is in danger.","Describe the problem, your ZIP code (48356 or 48357) and whether your home is on a well and septic system.","Ask the contractor about licence, insurance, arrival window and how pricing is set before work begins.","Get the scope in writing, including what happens if hidden damage is found."],
"Emergency work often means a temporary repair to make the home safe, followed by a planned permanent fix. Ask whether the visit covers both, and what the permanent repair would involve. Cost depends on access, time of day, parts and how much water damage control is needed, get the basis for pricing in writing rather than relying on a verbal estimate.",
"Highland's lake cottages, seasonal homes and crawl-space plumbing freeze more readily than slab-built suburban housing, and many homes rely on private wells and septic systems, so an emergency plan differs from a city-water home. Knowing your main valve, well pressure tank and septic cleanout locations before an emergency saves critical minutes.",
[("What should I do first during a major leak?","Shut off the main water valve, keep clear of wet electrical areas, and call 911 if anyone is in danger. Then call (248) 607-7949 to check contractor availability."),
("Can you guarantee same-day or overnight service?","No. Availability varies by independent contractor. Call to check availability and ask the contractor directly what arrival window they can commit to."),
("Is Pro Plumber the company that will do the repair?","No. Pro Plumber is a connection service. Independent contractors perform and manage all work, and you should verify their licence and insurance before hiring.")],
["burst-pipe-repair","leak-detection","drain-cleaning"]),
S("burst-pipe-repair","Burst Pipe & Frozen Pipe Repair","Emergency plumbing",
"A burst pipe can release a damaging amount of water in minutes, and in Highland the usual culprit is freezing: pipes in crawl spaces, exterior walls, unheated garages and seasonal lake homes are exposed when temperatures drop and wind finds gaps in insulation. Call (248) 607-7949 to connect with an independent contractor who repairs burst and frozen pipes, and ask what they can do to prevent a repeat.",
["No water, or only a trickle, at one fixture on a cold morning","Frost or bulging on a visible pipe, or a pipe that feels unusually cold","Water stains, bubbling paint or a musty smell after a thaw","A sudden drop in well pressure or a pump that runs constantly","Hissing behind a wall or under a floor"],
["Water expanding as it freezes inside an uninsulated or poorly insulated pipe","Hose bibs left connected to garden hoses over winter","Seasonal homes left unheated, or heat turned too low between visits","Old galvanised or thin-wall pipe weakened by corrosion"],
["Shut off the main valve and open faucets to drain the line; never use an open flame to thaw a pipe.","A contractor locates the split, cuts out the damaged section and replaces it with suitable material.","Ask about insulating, relocating or heat-tracing the vulnerable run, and about frost-free hose bibs.","Check nearby pipes for freeze damage before walls are closed up."],
"A short repair suits a single split in otherwise sound pipe. Repeated bursts, widespread corrosion or a vulnerable routing may justify replacing a longer run or repiping. Cost factors include access (finished wall vs open basement), pipe material and length, and any drying or restoration handled by others.",
"Many Highland homes sit on larger, wooded lots where wind exposure and long service runs matter, and lake cottages converted to year-round use often have plumbing routed through spaces never meant to stay warm. Tell the contractor if the home is seasonal, on a well, or has a crawl space.",
[("Should I thaw a frozen pipe myself?","You can try gentle warmth from a hair dryer on an accessible pipe with the faucet open, but never an open flame. If you cannot find the freeze, or a pipe has already split, shut off the water and call (248) 607-7949."),
("Will my well pump be damaged by a burst pipe?","A pump running continuously against a major leak can overheat or lose prime. Shutting off the main valve and, if needed, power to the pump protects it, ask the contractor to check the pressure tank and switch after repair."),
("How do I stop it happening again?","Insulation, sealing air leaks, frost-free hose bibs, disconnecting hoses, and keeping heat on in seasonal homes all help. See our frozen-pipe prevention guide in Resources.")],
["emergency-plumber","pipe-repair-and-repiping","outdoor-and-seasonal-plumbing"]),
S("drain-cleaning","Drain Cleaning","Drains & main lines",
"Slow drains, gurgling fixtures and backups usually mean a partial blockage that will only get worse. Connect with an independent contractor who offers drain cleaning in Highland by calling (248) 607-7949, and be clear about whether the problem is one fixture, a branch line, or the main drain running to your septic tank, because each needs a different approach.",
["Water draining slowly from a sink, tub or shower","Gurgling sounds from drains or toilets when other fixtures run","Sewage odour near floor drains or the septic cleanout","Multiple fixtures backing up at once, suggesting a main-line problem","Recurring clogs in the same line despite plunging"],
["Grease, soap scum and hair building up in branch lines","Tree roots entering joints in the main drain line","Flushed items that should never enter a septic system","A sagging, cracked or collapsed section of pipe trapping debris"],
["A contractor confirms which line is blocked and whether the septic tank itself needs attention.","Mechanical augering clears most clogs; hydro-jetting may be offered for grease and root buildup where pipe condition allows.","Camera inspection can verify the line is clear and reveal damage worth repairing.","Ask what was found and what maintenance would prevent recurrence."],
"Cleaning suits a blockage in sound pipe. If cameras show roots, cracks or a collapsed section, repair or replacement of that section is the lasting fix. Cost depends on access points, line length, method used and whether excavation is needed, ask for the scope in writing.",
"Many Highland homes rely on septic systems rather than a municipal sewer, so drain care is also septic care: what goes down the drain affects the tank and drain field. Distinguish drain clearing inside the house from septic tank pumping and septic system repair, different providers and permits may apply, with Oakland County Health Division overseeing septic matters.",
[("Will drain chemicals fix a clog?","Chemical cleaners rarely clear serious blockages, can damage pipes and septic biology, and should never be mixed. Mechanical clearing by a contractor is safer and more reliable."),
("How do I know if it is the septic tank, not the drain?","Backups at the lowest fixtures, odours outdoors and a tank overdue for pumping point toward the septic system. A contractor can check the cleanout to see where the blockage sits."),
("How often should drains be cleaned?","It depends on use, trees and pipe condition. Recurring clogs are a sign to inspect with a camera rather than clean repeatedly.")],
["camera-inspection","main-drain-line-repair","garbage-disposal"]),
S("camera-inspection","Sewer & Main Drain Camera Inspection","Drains & main lines",
"Guessing at an underground drain problem is expensive. A camera inspection lets an independent contractor see inside the main drain line, roots, cracks, sags, scale or a collapsed section, before anyone digs. Call (248) 607-7949 to connect with a contractor who offers camera inspection for Highland homes, most of which drain to a septic tank rather than a city sewer.",
["Recurring main-line backups after cleaning","Slow drainage throughout the house","Sewage odour in the yard or near the cleanout","Buying or selling a home and wanting the drain line checked","Planning a remodel that adds load to an old line"],
["Root intrusion at pipe joints","Bellied (sagging) pipe holding water and debris","Cracked, offset or collapsed older pipe materials","Heavy scale or grease narrowing the line"],
["The contractor accesses the line through a cleanout or other entry point.","A camera travels the line while the operator notes defects and approximate locations.","You receive findings, ask for the recording or report and a written explanation.","Repair options are scoped from evidence rather than guesswork."],
"Inspection is diagnostic, not a repair. It tells you whether cleaning, spot repair, lining-type methods or replacement make sense. Cost factors include access, line length and whether cleaning must happen first so the camera can pass.",
"On Highland's larger lots, the main drain run to the septic tank can be long and pass under landscaping, driveways or trees. Locating a defect precisely before digging protects wells, septic fields and lakefront setbacks, and any excavation should start with a MISS DIG 811 call.",
[("Can a camera inspect the line to my septic tank?","Yes, the main drain line from the house toward the tank can usually be inspected from a cleanout. The tank and drain field themselves are assessed differently, often by a septic provider."),
("Do I need cleaning before inspection?","Often yes, if the line is fully blocked. A contractor can advise after checking the cleanout."),
("Will I get a copy of the video?","Ask before booking. A recording or written report helps you compare repair quotes.")],
["drain-cleaning","main-drain-line-repair","leak-detection"]),
S("main-drain-line-repair","Main Drain Line Repair & Replacement","Drains & main lines",
"The main drain line carries everything from your Highland home to the septic tank. When it cracks, sags or fills with roots, cleaning alone stops working. Call (248) 607-7949 to connect with an independent contractor who repairs or replaces main drain lines, and ask how they distinguish a drain-line problem from a septic tank or drain-field problem.",
["Backups at the lowest fixtures in the home","Camera footage showing cracks, roots or a collapsed section","Wet or unusually green areas over the line route","Sewage odour outdoors that persists after cleaning","An older home with original drain materials reaching end of life"],
["Root intrusion and joint separation","Ground movement, frost heave or poor bedding causing sags","Corrosion or deterioration of older pipe materials","Damage from excavation or heavy loads over the line"],
["Camera inspection and locating confirm where and what the defect is.","Options range from spot repair to replacing a section or the full run.","Permits, inspections and MISS DIG 811 locating are arranged as required.","Ask how the septic tank connection and cleanouts will be handled."],
"Spot repair fits a localised defect in otherwise sound pipe; full replacement suits widespread deterioration. Trenchless-type methods may be offered by some contractors where conditions allow, but excavation is sometimes the honest answer. Cost depends on depth, length, surface restoration and access.",
"Because many Highland properties use septic systems, 'sewer replacement' language from city marketing often does not match reality here. What matters is the line from house to tank, the tank itself, and the drain field, each with different providers and Oakland County permit considerations. Tight lake lots also mean setbacks from wells and water need care.",
[("Is this the same as septic system replacement?","No. The main drain line is the pipe from the house to the tank. Tank and drain-field work is separate and overseen through Oakland County Health Division processes."),
("Do I need a permit?","Drain line replacement typically involves permits and inspections. Ask the contractor who obtains them and confirm with Highland Township before work starts."),
("What about digging near my well or septic field?","Setbacks matter. A reputable contractor will locate utilities via MISS DIG 811 and plan the route around well and septic components.")],
["camera-inspection","drain-cleaning","water-line-repair"]),
S("water-heater-repair","Water Heater Repair","Water heaters",
"No hot water, rumbling noises or a puddle under the tank usually mean your water heater needs diagnosis before it fails completely. Call (248) 607-7949 to connect with an independent contractor who repairs tank and tankless water heaters in Highland, where well-water minerals make heater maintenance especially important.",
["Water that runs lukewarm or cold too quickly","Rumbling, popping or banging from the tank","Rusty or discoloured hot water","Leaks at valves, fittings or the base of the unit","Pilot or ignition problems on gas models"],
["Sediment and scale from hard well water insulating the burner or elements","Failed heating elements, thermostats or gas controls","A worn anode rod allowing tank corrosion","Pressure or expansion problems stressing the tank"],
["The contractor tests power or gas supply, controls and elements before condemning the unit.","Sediment flushing, element or valve replacement may restore performance.","If the tank body is leaking, replacement is usually the only safe option.","Ask about flushing intervals for your water conditions."],
"Repair suits younger units with a failed component; a leaking tank, heavy corrosion or repeated failures point to replacement. Cost factors include fuel type, parts, access and whether code updates are needed. Ask for repair and replacement figures side by side.",
"Highland homes on private wells often have harder water with iron and scale that shorten water-heater life. If your heater struggles, ask whether softening or filtration would protect the next unit, and whether the contractor checks pressure and expansion control at the same visit.",
[("Why is my water heater rumbling?","Usually sediment and scale on the tank bottom, common with hard well water. Flushing may help; a contractor can assess whether the tank is still sound."),
("Is a leaking water heater an emergency?","A tank-body leak can worsen suddenly. Shut off water and power or gas to the unit if safe, and call (248) 607-7949 to check availability."),
("Should I repair or replace?","Age, tank condition and repair cost decide. Ask the contractor to explain the remaining-life case for each option in writing.")],
["water-heater-installation","tankless-water-heater","water-softener-and-filtration"]),
S("water-heater-installation","Water Heater Installation & Replacement","Water heaters",
"Replacing a water heater is a chance to size the unit correctly, address well-water scale, and bring venting, pressure control and safety devices up to current requirements. Call (248) 607-7949 to connect with an independent contractor who installs tank water heaters in Highland, and ask what is included beyond simply swapping the tank.",
["A tank leaking from the body or heavily corroded","Hot water that cannot keep up with household demand","A unit well beyond its expected service life","Repeated repairs in a short period","A remodel or added bathroom increasing demand"],
["Normal end-of-life tank corrosion, accelerated by hard water","Undersizing for a growing household or large soaking tub","Venting, gas supply or electrical capacity limiting options"],
["Sizing based on household demand, fuel type and recovery rate.","Removal of the old unit, new connections, expansion and pressure checks.","Permits and inspection arranged as required; gas work by appropriately credentialed contractors.","Ask about anode-rod and flushing maintenance for well water."],
"Tanks remain the straightforward choice for many homes; tankless suits some households with the right gas supply and water treatment. Cost depends on size, fuel, venting changes, location and code updates, compare written scopes, not just unit prices.",
"In Highland, seasonal and lake homes may need freeze protection, drain-down planning or different sizing than year-round houses. Well-water hardness should be part of the conversation, because scale is a leading reason heaters underperform here.",
[("How long does replacement usually take?","A like-for-like swap is often completed in one visit, but venting, gas or location changes extend it. Ask the contractor for a realistic schedule."),
("Do I need a permit for a water heater?","Typically yes, with inspection. Confirm who pulls the permit, be cautious if asked to pull it yourself for a contractor."),
("What size do I need?","It depends on occupants, fixtures and simultaneous use. A contractor should size from demand, not just match the old tank.")],
["water-heater-repair","tankless-water-heater","gas-line-services"]),
S("tankless-water-heater","Tankless Water Heater Services","Water heaters",
"Tankless water heaters heat water on demand and can suit Highland households that want continuous hot water and freed-up space, but only when gas supply, venting and water quality are right. Call (248) 607-7949 to connect with an independent contractor who installs and services tankless units, and ask the hard questions about descaling before you commit.",
["Running out of hot water during back-to-back showers","A failing tank you would rather not replace like-for-like","Error codes, ignition faults or fluctuating temperatures on an existing tankless unit","Limited mechanical-room space in a lake cottage or remodel"],
["Scale buildup from hard well water restricting the heat exchanger","Undersized gas line or venting for the unit's demand","Flow-sensor, ignition or control faults","Freezing exposure in unheated spaces"],
["Assessment of gas capacity, vent route, condensate and water hardness.","Installation with isolation valves so descaling can be done properly.","Annual or periodic descaling, especially on well water.","Ask what maintenance the warranty requires."],
"Tankless is not automatically better: high simultaneous demand, hard untreated water or limited gas supply can make a quality tank the smarter buy. Cost factors include gas-line upsizing, venting, water treatment and maintenance over time.",
"Well water in the Highland area can carry hardness and iron that punish tankless heat exchangers. Pairing tankless with softening or filtration, and committing to descaling, is usually part of an honest recommendation here.",
[("Does tankless work with well water?","It can, but water quality must be assessed. Hardness and iron may require treatment and more frequent descaling."),
("Why does my tankless unit fluctuate in temperature?","Scale, flow issues, gas supply or sensor faults are common causes. A contractor can test rather than guess."),
("Is tankless more efficient?","It avoids standby losses, but savings depend on usage patterns and installation cost. Ask for a whole-cost comparison.")],
["water-heater-installation","water-heater-repair","water-softener-and-filtration"]),
S("leak-detection","Leak Detection","Pipes & leaks",
"Hidden leaks waste water, damage floors and, in well homes, can make a pump run itself to exhaustion. Call (248) 607-7949 to connect with an independent contractor who offers leak detection in Highland, using pressure testing, listening equipment, moisture checks or camera work as the situation requires.",
["A well pump cycling when no water is being used","Unexplained pressure loss or higher-than-usual water use","Damp spots, warped flooring or musty odours","Water stains on ceilings or walls with no obvious source","A meter or pressure gauge moving with all fixtures off"],
["Corroded or freeze-damaged supply lines","Failed fixture valves, supply connectors or appliance lines","Leaking drain joints inside walls or under floors","Water-heater, softener or pressure-tank leaks"],
["Isolation testing narrows the leak to a branch, fixture or underground run.","Acoustic, thermal or moisture tools pinpoint the likely spot before opening surfaces.","Repair is scoped once the source is confirmed.","Ask how the contractor verifies the leak is fully resolved."],
"Detection first, demolition second: a good diagnosis limits how much wall or floor is opened. Cost depends on access, tools required and whether the leak is supply-side, drain-side or underground. Slab-leak framing is less relevant in basement-region Highland homes; crawl spaces and finished basements are the usual battlegrounds.",
"Lake cottages with plumbing in exterior walls, crawl spaces and seasonal additions hide leaks well. In well homes, a constantly cycling pump is an early warning worth acting on before the pump or pressure tank is damaged.",
[("How can I tell if I have a hidden leak?","In a well home, watch for pump cycling with no water use. Check under sinks, around the water heater and softener, and look for damp or musty areas."),
("Will you have to tear open walls?","A careful contractor narrows the location first so any opening is small and targeted. Ask about their process before work begins."),
("What if the leak is underground?","Pressure testing and locating can isolate the section. Excavation planning should include a MISS DIG 811 call.")],
["pipe-repair-and-repiping","burst-pipe-repair","water-pressure-problems"]),
S("pipe-repair-and-repiping","Pipe Repair & Repiping","Pipes & leaks",
"Pinpoint repairs fix single failures; repiping replaces a system that keeps failing. Call (248) 607-7949 to connect with an independent contractor who repairs and replaces water pipes in Highland, and ask whether your home's pipe material, age and water chemistry justify repair or a larger replacement.",
["Repeated pinhole leaks in the same piping system","Rusty water, low pressure from internal corrosion, or metallic taste","Visible corrosion, green staining or flaking on pipes","Freeze splits in multiple locations","A remodel opening walls anyway, the economical moment to repipe"],
["Age and material limits of galvanised or older copper systems","Acidic or mineral-heavy well water attacking pipe walls","Freeze damage and poor original routing through cold spaces","High or fluctuating pressure stressing joints"],
["Assessment of pipe material, condition and pressure throughout the home.","Repair, partial replacement or full repipe scoped in writing with material options.","Permits and inspection as required; ask about drywall patching responsibility.","Pressure regulation and water treatment discussed where relevant."],
"Repair suits isolated damage in sound pipe. Repiping suits systemic corrosion, repeated leaks or major remodels. Cost depends on home size, stories, access, material choice and finish restoration, compare scopes carefully.",
"Highland's mix of older lake cottages, additions and rural homes means mixed pipe materials are common. A contractor who maps what you actually have, rather than assuming, will give a more honest scope.",
[("What pipe material should I choose?","Copper and PEX each have strengths depending on water chemistry, freeze exposure and access. Ask the contractor to explain the trade-offs for your home."),
("How disruptive is repiping?","It involves planned openings and water shutoffs. Ask about schedule, patching and how they protect finishes."),
("Will repiping fix low pressure?","If corrosion has narrowed the pipes, yes. If the cause is the well, pump or regulator, that must be addressed instead, diagnosis first.")],
["leak-detection","burst-pipe-repair","water-line-repair"]),
S("toilet-repair-and-installation","Toilet Repair & Installation","Fixtures",
"A running, leaking or rocking toilet wastes water and can quietly rot the floor beneath it. Call (248) 607-7949 to connect with an independent contractor who repairs and installs toilets in Highland, and ask whether the flange, supply line and shutoff valve will be checked as part of the job.",
["A toilet that runs, refills by itself or flushes weakly","Water pooling at the base or a toilet that rocks","Frequent clogging despite a clear drain line","Cracks in the tank or bowl","A remodel or an older high-water-use toilet you want to replace"],
["Worn flappers, fill valves and flush mechanisms","Failed wax rings or damaged closet flanges","Mineral buildup from hard well water narrowing passages","Supply-line or shutoff-valve failure"],
["Diagnosis of tank components, flange condition and floor integrity.","Repair with quality parts, or replacement with correct rough-in sizing.","New supply line and valve considered at the same visit.","Ask about water-saving models that still flush reliably on well pressure."],
"Component repair is economical when the porcelain and flange are sound. Replacement makes sense for cracks, chronic clogs, floor damage or remodels. Cost depends on model choice, flange repair and floor condition.",
"In septic homes, what is flushed matters as much as the fixture: wipes and chemicals harm septic systems. Well-water mineral buildup also affects flush performance, so descaling passages may be part of the fix.",
[("Why does my toilet run constantly?","Usually a worn flapper or fill-valve issue. It wastes water and can cycle a well pump, so it is worth fixing promptly."),
("Is water at the base an emergency?","It suggests a wax-ring or flange failure leaking into the floor. Stop using it if possible and call (248) 607-7949 to check availability."),
("What should never be flushed on septic?","Wipes (even 'flushable' ones), grease, chemicals and hygiene products. Only human waste and toilet paper belong in a septic system.")],
["faucets-sinks-and-showers","drain-cleaning","water-pressure-problems"]),
]
SERVICES += [
S("faucets-sinks-and-showers","Faucets, Sinks & Showers","Fixtures",
"Dripping faucets, weak showers and leaking sink traps are small problems that waste water and damage cabinets and floors. Call (248) 607-7949 to connect with an independent contractor who repairs and installs faucets, sinks, showers and tubs in Highland, where hard well water is hard on cartridges and finishes.",
["A faucet that drips, leaks at the base or is stiff to operate","Low shower pressure or temperature swings","Leaks under sinks, at traps or supply connections","Staining, mineral crust or corrosion on fixtures","A bathroom or kitchen remodel needing fixture installation"],
["Worn cartridges, washers and seals, accelerated by hard water","Mineral-clogged aerators and showerheads","Corroded supply lines, valves and trap assemblies","Pressure problems elsewhere in the system"],
["Identification of cartridge type and whether parts are still available.","Repair, or replacement with quality fixtures suited to your water.","Shutoff valves and supply lines renewed where needed.","Ask about pressure-balancing shower valves for well-system swings."],
"Repair suits quality fixtures with available parts; replacement suits corroded, obsolete or remodel situations. Cost depends on fixture choice, access behind walls and valve condition. Supplying your own fixture is sometimes possible, ask who warranties what.",
"Well-water hardness and iron stain and clog fixtures across Highland. If fixtures fail repeatedly, ask whether softening or filtration would protect new installations, and choose finishes that tolerate your water.",
[("Why do my faucets keep failing?","Hard water wears cartridges and seals faster. A contractor can check hardness and discuss treatment alongside repair."),
("Can low shower pressure be fixed?","Often yes, clogged heads, cartridges or pressure issues are common causes. Diagnosis separates fixture problems from well or regulator problems."),
("Should I buy my own fixtures?","Ask first. Contractor-supplied fixtures usually carry clearer warranty responsibility.")],
["toilet-repair-and-installation","water-softener-and-filtration","garbage-disposal"]),
S("garbage-disposal","Garbage Disposal Repair & Installation","Fixtures",
"A jammed, leaking or humming garbage disposal quickly makes a kitchen unusable, and in septic homes, disposal use deserves extra thought. Call (248) 607-7949 to connect with an independent contractor who repairs and installs garbage disposals in Highland.",
["A disposal that hums but does not grind, or will not start","Leaks under the sink from the disposal body or connections","Frequent jams, loud grinding or vibration","Slow kitchen drainage when the disposal runs","A remodel or a unit at end of life"],
["Foreign objects or fibrous food jamming the impellers","Worn seals, cracked housings or corroded grinding components","Electrical or switch problems","Grease buildup in the connected drain line"],
["Safety check, jam clearing and leak inspection before condemning the unit.","Repair where sensible, or replacement sized to household use.","Drain connections and dishwasher hookup checked at the same visit.","Ask about septic considerations for your home."],
"Minor jams and connection leaks are repairable; a leaking body or worn motor means replacement. Cost depends on horsepower, noise insulation and electrical or drain changes needed.",
"Many Highland homes are on septic systems, and heavy disposal use adds solids and grease to the tank. Some septic providers advise limiting or avoiding disposals, ask, and never pour grease down the drain regardless.",
[("Can I use a disposal with a septic system?","Opinions vary; heavy use increases tank solids. Ask your septic provider, pump on schedule, and keep grease out of the drain."),
("Why does my disposal hum?","It is usually jammed. Turn it off, never reach inside, and call a contractor if the reset and wrench method do not clear it."),
("What size disposal do I need?","It depends on household size and use. A contractor can match power and noise level to your kitchen.")],
["drain-cleaning","faucets-sinks-and-showers","camera-inspection"]),
S("sump-pump","Sump Pump Repair, Installation & Battery Backup","Sump pumps & basement water",
"In Highland, sump pumps earn their keep during spring snowmelt, heavy rain and high water tables around the lakes. A failed pump can flood a finished basement in hours. Call (248) 607-7949 to connect with an independent contractor who repairs, installs and backs up sump pumps, and ask about battery backup before the next storm, not after it.",
["A pump that runs constantly, cycles rapidly or never runs","Water rising in the pit during rain","Unusual noise, vibration or a pump that hums without moving water","A wet basement or musty smell after storms","An ageing pump with no backup during power outages"],
["Worn motors, switches or check valves","Undersized pumps for the water volume and lift height","Blocked or frozen discharge lines","Power loss during the very storms that fill the pit"],
["Testing of pump, switch, check valve and discharge route.","Correct sizing by inflow and vertical lift, not guesswork.","Battery backup or secondary pump options explained.","Ask where discharge water goes and whether it can freeze or recirculate."],
"Repair suits a sound pump with a failed switch or valve; replacement suits age, undersizing or repeated failures. Battery backup is insurance for outages. Cost depends on pump capacity, pit condition, discharge work and backup choice.",
"Lake-area water tables, snowmelt and spring rain make Highland basements and crawl spaces vulnerable. Discharge lines must carry water away without freezing shut in winter or dumping it where it flows straight back to the foundation.",
[("How often should a sump pump be replaced?","Lifespan varies with use and water conditions. Testing before spring melt and replacing an ageing primary pump proactively is cheaper than a flood."),
("Do I need battery backup?","If your basement is finished or outages coincide with storms, backup is strongly worth discussing. Ask about runtime and alarms."),
("Why does my pump run so often?","High water table, a failed check valve, recirculating discharge or an undersized pit can all cause it. A contractor can diagnose rather than just swap parts.")],
["emergency-plumber","water-pressure-problems","outdoor-and-seasonal-plumbing"]),
S("well-pump-and-pressure-tank","Well Pump & Pressure Tank Services","Well water & treatment",
"For Highland homes on private wells, the pump and pressure tank are the water system: when pressure fades or the pump cycles constantly, everything from showers to the water heater suffers. Call (248) 607-7949 to connect with an independent contractor who works on well pumps and pressure tanks, and confirm their credentials, well work carries separate state and county requirements from general plumbing.",
["Low or fluctuating water pressure throughout the house","A pump that cycles rapidly or runs continuously","Air sputtering from faucets","No water, or pressure that collapses when a second fixture opens","A waterlogged pressure tank or a tank that feels heavy and full"],
["Pressure-tank bladder failure or lost air charge","Pressure-switch faults or incorrect cut-in/cut-out settings","Pump wear, electrical faults or a dropping well water level","Leaks in the drop pipe, pitless adapter or supply line"],
["Pressure, tank charge, switch settings and pump performance tested as a system.","Distinguishing plumbing-side faults from well-side faults before digging or pulling a pump.","Permits and credentialed well work arranged where required.","Ask about water testing after any well work."],
"A pressure tank or switch replacement is very different in scope from pulling and replacing a submersible pump. Cost depends on well depth, pump type, access and whether the problem is above or below ground. Get the diagnosis in writing.",
"Highland Township advises regular well testing and proper septic maintenance, with Oakland County Health Division as an authority for septic matters. Seasonal lake homes add freeze and start-up considerations for well systems left idle over winter.",
[("Is well work the same licence as plumbing?","No. Well drilling and pump work involve separate credentials and permits. Ask the contractor what credentials apply to your job and verify them."),
("Why does my pump cycle on and off rapidly?","A waterlogged pressure tank or switch problem is a common cause and can destroy a pump if ignored. Prompt diagnosis matters."),
("Should I test my well water after repairs?","Testing after well work is prudent. Ask the contractor and your county health division about recommended tests.")],
["water-pressure-problems","water-softener-and-filtration","water-line-repair"]),
S("water-softener-and-filtration","Water Softener & Filtration Systems","Well water & treatment",
"Hard water, iron staining and sediment are facts of life for many Highland well homes, and they quietly damage water heaters, fixtures and appliances. Call (248) 607-7949 to connect with an independent contractor who installs and services water softeners and filtration, starting with an actual water test rather than a sales pitch.",
["White scale on fixtures, showerheads and kettles","Orange or rusty staining in tubs, toilets and laundry","Dry skin, dull laundry and soap that will not lather","Sediment in aerators or a gritty feel to the water","Water heaters and tankless units failing early from scale"],
["Naturally hard groundwater in the Highland area","Iron, manganese or sediment in well water","An old softener that no longer regenerates correctly","Incorrect sizing or settings for household demand"],
["Water testing for hardness, iron and other relevant parameters first.","System sizing based on occupants, flow and test results.","Drain and brine arrangements that respect septic considerations.","Ask about maintenance, salt use and regeneration settings."],
"Softening addresses hardness; iron filtration, sediment filters and other treatment address different problems. Buying the wrong box wastes money. Cost depends on system type, size, plumbing changes and ongoing consumables, ask for the whole picture.",
"On septic systems, softener regeneration discharge is part of the conversation, as is where backwash water goes. Highland lake homes with seasonal use also need systems that tolerate sitting idle and restarting.",
[("Do I need a water test first?","Yes. Treatment without testing is guessing. Ask what was tested and how the recommended system matches the results."),
("Will a softener help my water heater last longer?","Reducing scale generally helps heaters, tankless units and fixtures. It is one reason treatment is discussed alongside heater replacement."),
("Is softened water safe for septic systems?","Properly set systems are commonly used with septic, but regeneration volume and settings matter. Ask the installer to address it explicitly.")],
["well-pump-and-pressure-tank","water-heater-repair","tankless-water-heater"]),
S("water-line-repair","Water Line Repair & Replacement","Water lines & pressure",
"The water line bringing water into your Highland home, from a well or a municipal connection, is buried, pressurised and easy to forget until it leaks. Call (248) 607-7949 to connect with an independent contractor who repairs and replaces water lines, with MISS DIG 811 locating before any digging.",
["Unexplained wet areas, sinking soil or greener grass over the line route","Pressure loss throughout the house","A well pump cycling with no water being used","Sediment or discoloured water after ground movement","An older line material reaching end of life"],
["Corrosion, joint failure or freeze damage","Tree-root pressure or ground shifting","Damage from excavation or heavy loads","Age-related deterioration of older materials"],
["Pressure testing and locating to isolate the leaking section.","Spot repair versus full replacement scoped from evidence.","MISS DIG 811, permits and setbacks from well and septic components respected.","Ask about material choice and burial depth for frost protection."],
"Spot repair fits a single failure in sound pipe; replacement fits repeated leaks or deteriorated material. Cost depends on length, depth, surface restoration and access on larger rural lots.",
"Highland lots are often larger, with long runs from well to house passing trees, driveways and septic components. Route planning and frost depth matter as much as the pipe itself.",
[("How do I know the leak is in the buried line?","Pump cycling, pressure loss and wet ground are clues. A contractor can isolate sections by testing rather than digging blindly."),
("What is MISS DIG 811?","Michigan's free utility-locating service. Call 811 before digging so buried utilities are marked."),
("Will digging affect my septic system or well?","Setbacks and careful routing protect both. Ask the contractor to show the planned route.")],
["leak-detection","well-pump-and-pressure-tank","pipe-repair-and-repiping"]),
S("water-pressure-problems","Water Pressure Problems","Water lines & pressure",
"Low pressure makes showers miserable and appliances struggle; pressure that is too high quietly destroys valves, hoses and water heaters. Call (248) 607-7949 to connect with an independent contractor who diagnoses water pressure problems in Highland well and municipal-water homes alike.",
["Weak flow at showers and faucets, worse when other fixtures run","Pressure that surges or fluctuates","Banging pipes, running toilets or frequent valve failures suggesting excess pressure","Pressure fine at one fixture but poor at another","A well pump cycling frequently"],
["Pressure-tank, switch or pump problems in well systems","A failing or incorrectly set pressure regulator","Corroded or undersized piping restricting flow","Clogged aerators, cartridges or filters at individual fixtures"],
["Static and running pressure measured, not guessed.","Well components, regulator and piping assessed as one system.","Regulator installation or adjustment where excess pressure is the issue.","Ask what pressure range your home should run at and why."],
"Fixing pressure means fixing its cause: tank, pump, regulator, piping or fixtures. Cost depends entirely on which component is at fault, which is why measurement comes before parts.",
"In well homes, pressure is a system: pump, tank, switch and plumbing must agree. In Highland's older lake homes, mixed pipe sizes and corrosion often masquerade as a well problem, and vice versa.",
[("What pressure should my home have?","A contractor can measure yours and explain the suitable range for your fixtures and appliances. Both extremes cause problems."),
("Can high pressure damage my home?","Yes. It stresses supply lines, valves and water heaters and can contribute to leaks and noise."),
("Is low pressure always the well's fault?","No. Regulators, piping, filters and fixtures are frequent culprits. Diagnosis separates them.")],
["well-pump-and-pressure-tank","leak-detection","faucets-sinks-and-showers"]),
S("backflow-prevention","Backflow Prevention & Testing","Water lines & pressure",
"Backflow preventers stop contaminated water from being siphoned back into drinking water, from irrigation systems, boilers, hose bibs and other cross-connections. Call (248) 607-7949 to connect with an independent contractor who offers backflow prevention and testing, and confirm the tester is certified and results are reported as your water authority requires.",
["A notice requiring backflow testing for your property or irrigation system","A leaking or dripping backflow assembly","Installing irrigation, a boiler or other cross-connection","Discoloured water after pressure drops in the supply"],
["Pressure drops or back-siphonage in the supply system","Worn check valves or relief components in the assembly","Freeze damage to exposed assemblies, including irrigation units"],
["Identification of cross-connections and the correct assembly type.","Testing with calibrated equipment by a certified tester where required.","Repair or replacement of failed assemblies.","Ask who files the test results and keeps records."],
"Testing verifies protection; repair or replacement follows a failed test. Cost depends on assembly type, size, access and reporting requirements. Annual testing is commonly required for irrigation and commercial assemblies, confirm what applies to you.",
"Highland properties with irrigation, lake-water systems, boilers or outbuildings have more cross-connections than a typical subdivision home. Winterising exposed assemblies before freeze season prevents spring surprises.",
[("Who can test a backflow preventer?","Testing generally requires a certified tester using calibrated equipment, with results reported as required. Ask for credentials before booking."),
("How often is testing needed?","Often annually for irrigation and commercial assemblies, but requirements vary. Confirm with your water authority."),
("What happens if it fails?","The assembly is repaired or replaced and retested. Ask for documentation of the passing result.")],
["water-pressure-problems","outdoor-and-seasonal-plumbing","water-line-repair"]),
S("gas-line-services","Gas Line Repair & Installation","Specialist services",
"Gas line work is specialist work with no margin for error. Call (248) 607-7949 to connect with an independent contractor who offers gas line repair and installation in Highland, confirm their mechanical/plumbing credentials for the job, and insist on permits, pressure testing and inspection where required. If you smell gas, leave the home, then call your utility or 911, do not operate switches or hunt for the leak.",
["A rotten-egg smell near gas appliances or piping, leave and call for help first","A new gas appliance, generator, fireplace or outdoor kitchen needing a line","An ageing or corroded gas line flagged during other work","Appliances that will not stay lit or perform poorly"],
["Corrosion, joint leaks or physical damage to piping","Undersized lines for added appliances","Improper past installation without permits or testing"],
["Leak investigation with proper instruments by credentialed contractors.","Sizing calculations for total appliance load and line length.","Permits, pressure testing and inspection as required.","Ask who is credentialed for gas work and verify it."],
"Repair, extension or replacement depends on condition, sizing and code requirements. Cost factors include line length, material, appliance load, permits and restoration. Never accept gas work without testing documentation.",
"Highland homes adding standby generators, gas fireplaces or converting appliances need load calculations that account for existing furnaces and water heaters, especially in larger rural homes with long runs.",
[("What should I do if I smell gas?","Leave the home immediately, avoid switches and flames, then call your gas utility or 911 from outside."),
("Do gas lines need permits?","Typically yes, with pressure testing and inspection. Ask the contractor to show the process before work begins."),
("Can any plumber do gas work?","Gas work may require specific mechanical-contractor classification. Verify the contractor's credentials for your exact job.")],
["water-heater-installation","tankless-water-heater","emergency-plumber"]),
S("outdoor-and-seasonal-plumbing","Outdoor & Seasonal Plumbing","Outdoor & seasonal",
"Highland's lake cottages, seasonal homes and larger lots come with plumbing that city homes never think about: hose bibs that freeze, outdoor lines, winterising and spring start-ups. Call (248) 607-7949 to connect with an independent contractor who handles outdoor and seasonal plumbing before the first hard freeze does the scheduling for you.",
["A hose bib that leaks, drips inside the wall or will not shut off","Pipes that froze in a seasonal home over winter","Planning to close a cottage for winter or reopen in spring","Outdoor kitchens, showers or water lines to outbuildings","Irrigation connections needing backflow protection"],
["Garden hoses left connected, trapping water in hose bibs","Unheated crawl spaces and exterior-wall piping","Seasonal homes left with water in lines and fixtures","Ageing outdoor valves and exposed piping"],
["Frost-free hose bib installation and repair.","Winterising: draining lines, protecting traps and water heaters, well-system steps.","Spring start-up checks for freeze damage before full pressurisation.","Ask about insulation and heat-trace options for vulnerable runs."],
"Prevention is far cheaper than burst-pipe repair. Cost depends on the number of fixtures, access and whether systems need repair after freeze damage. A written seasonal checklist tailored to your home is worth asking for.",
"With 25-plus lakes in the Highland area, seasonal and lakefront homes are a defining feature, and a defining plumbing risk. Cottages converted to year-round use often have plumbing in spaces that were never heated, which is exactly where freezes happen.",
[("When should I winterise a seasonal home?","Before the first hard freeze. Disconnect hoses, drain vulnerable lines and follow a checklist for your well, heater and traps."),
("What is a frost-free hose bib?","A valve whose shutoff sits inside the heated wall, so the exposed section drains and is far less likely to freeze and split."),
("What should I check at spring start-up?","Pressurise slowly and inspect crawl spaces, walls and fixtures for freeze splits before leaving the system unattended.")],
["burst-pipe-repair","backflow-prevention","sump-pump"]),
]

BY_SLUG={s["slug"]:s for s in SERVICES}
def bullets(items): return "<ul>"+"".join(f"<li>{esc(i)}</li>" for i in items)+"</ul>"
def service_page(s):
    path=f"/services/{s['slug']}"
    title=f"{s['name']} in Highland, MI | Pro Plumber"
    meta=f"Connect with an independent contractor for {s['name'].lower()} in Highland, MI. Call {PHONE} to check availability. Pro Plumber is a connection service."
    related="".join(f'<div class="card"><div class="card-img">{img(card_image(r))}</div><h3><a href="/services/{r}">{BY_SLUG[r]["name"]}</a></h3><p>Related service for Highland homes.</p></div>' for r in s["related"])
    ikey=service_image(s["slug"])
    body=f'''<section class="page-hero"><div class="wrap"><p class="eyebrow">{esc(s["cat"])} \u00b7 Highland, MI</p>
<h1>{esc(s["name"])} in Highland, MI</h1><p>{esc(s["intro"])}</p>
<div class="cta-row"><a class="btn" href="{TEL}">Call {PHONE}</a><a class="btn btn-ghost" href="/contact">Request a callback</a></div>
<p class="disclosure">{DISCLOSURE}</p>
<div class="page-hero-img">{img(ikey,"photo",eager=True)}</div>
</div></section>
<section class="section"><div class="wrap narrow">
<h2>Signs you may need {esc(s["name"].lower())}</h2>{bullets(s["signs"])}
<h2>Common causes</h2>{bullets(s["causes"])}
<h2>What an independent contractor may do</h2>{bullets(s["process"])}
<h2>Options and cost factors</h2><p>{esc(s["options"])}</p>
<h2>Highland, MI considerations</h2><p>{esc(s["local"])}</p>
<p>Serving Highland (48356, 48357) and, subject to contractor availability, nearby towns. Read the <a href="/hiring-guide">hiring guide</a> before you hire.</p>
<h2>{esc(s["name"])} in nearby towns</h2>{all_locations_links()}
</div></section>
{why_section(compact=True)}
<section class="section alt"><div class="wrap"><h2>Related services</h2><div class="grid">{related}</div>
<h2>All plumbing services</h2>{all_services_links()}</div></section>
{faq_html(s["faqs"])}{cta()}'''
    extra={"@type":"Service","@id":BASE+path+"#service","name":s["name"],"serviceType":s["name"],
      "provider":{"@id":BASE+"/#organization"},
      "areaServed":[{"@type":"City","name":a} for a in AREAS],
      "description":f"Connection service helping Highland, MI homeowners connect with independent contractors who offer {s['name'].lower()}. Independent contractors perform all work."}
    page(path,f"services/{s['slug']}.html",title,meta,f"{s['name']}, Highland, MI",body,extra=extra,faqs=s["faqs"],
         crumbs=[("Home","/"),("Services","/services"),(s["name"],path)],og_image=ikey)
def services_hub():
    cards="".join(f'<div class="card"><div class="card-img">{img(card_image(s["slug"]))}</div><p class="eyebrow">{esc(s["cat"])}</p><h3><a href="/services/{s["slug"]}">{esc(s["name"])}</a></h3><p>{esc(s["intro"][:150])}\u2026</p></div>' for s in SERVICES)
    body=f'''<section class="page-hero"><div class="wrap"><p class="eyebrow">Services</p><h1>Plumbing Services in Highland, MI</h1>
<p>Connect with independent contractors for the plumbing work Highland homes actually need, from burst pipes and sump pumps to well systems, septic-aware drain care and water heaters. Call <a href="{TEL}" style="color:#ffb27a"><strong>{PHONE}</strong></a> to check availability.</p>
<p class="disclosure">{DISCLOSURE}</p>
<div class="page-hero-img">{img("hero","photo",eager=True)}</div></div></section>
<section class="section"><div class="wrap"><h2>All 21 plumbing services</h2><div class="grid">{cards}</div>
<h2>Plumbing services in nearby towns</h2>{all_locations_links()}</div></section>
{why_section(compact=True)}{cta()}'''
    page("/services","services.html","Plumbing Services in Highland, MI | Pro Plumber",
      f"Browse all plumbing services for Highland, MI homes and connect with an independent contractor. Call {PHONE} to check availability.",
      "Plumbing services hub, Highland, MI",body,crumbs=[("Home","/"),("Services","/services")])
HOME_FAQS=[("Is Pro Plumber a plumbing company?","No. Pro Plumber is a connection service. Independent contractors perform and manage all work, and you should verify their licence, insurance and permit plan before hiring."),
("How do I check a Michigan plumbing licence?","Ask the contractor for their name and licence number, then search the Michigan LARA licence lookup. Our hiring guide walks through the steps."),
("Which areas can I ask about?","Highland Township, including ZIP codes 48356 and 48357, plus nearby communities such as White Lake and Milford. Availability varies by contractor, call (248) 607-7949 to check."),
("Can I get help with a well or septic issue?","You can ask. Well and septic work involve separate credentials and permits, so confirm the contractor is properly credentialed for that specific work."),
("What should I do during a major leak?","Shut off the main water valve, keep clear of wet electrical areas, and call 911 if anyone is in danger. Then call (248) 607-7949 to check contractor availability.")]
def homepage():
    cards="".join(f'<div class="card"><div class="card-img">{img(card_image(s["slug"]))}</div><h3><a href="/services/{s["slug"]}">{esc(s["name"])}</a></h3><p>{esc(s["cat"])}</p></div>' for s in SERVICES)
    towns='<div class="town-card"><a href="/">Plumber in Highland, MI</a><p>Primary area \u00b7 48356, 48357</p></div>' + "".join(
        f'<div class="town-card"><a href="/service-areas/{l["slug"]}">Plumber in {esc(l["name"])}, MI</a><p>{esc(l["zips"])}</p></div>' for l in LOCATIONS)
    body=f'''<section class="hero"><div class="wrap hero-grid"><div>
<p class="eyebrow">Highland, Michigan \u00b7 48356 \u00b7 48357</p>
<h1>Find an Independent Local Plumber in Highland, MI</h1>
<p>From burst pipes in lake cottages to well pumps, septic-aware drain care, sump pumps and water heaters, connect with an independent plumbing contractor serving Highland homes. Call to check availability and talk through your project.</p>
<div class="cta-row"><a class="btn" href="{TEL}">Call {PHONE}</a><a class="btn btn-ghost" href="/contact">Request a callback</a></div>
<p class="disclosure">{DISCLOSURE}</p></div>
<div class="hero-media">{img("hero","photo",eager=True)}<p class="caption" style="color:#c7d6e6">Photos are illustrative.</p></div>
</div></section>
<div class="trust-bar"><div class="wrap"><span>Highland, MI</span><span>\u00b7 Wells &amp; Septic</span><span>\u00b7 Lake Homes</span><span>\u00b7 Frozen-Pipe Country</span><span>\u00b7 Call <a href="{TEL}">{PHONE}</a></span></div></div>
<section class="section"><div class="wrap"><div class="sec-head"><p class="eyebrow">Plumbing services \u00b7 Highland, MI</p><h2>All plumbing services Highland homes ask about</h2></div>
<p class="sec-intro">Each contractor decides which work they accept. Every service below links to its own detailed page.</p>
<div class="grid">{cards}</div></div></section>
{why_section()}
<section class="emergency-band"><div class="wrap">
<div class="sec-head sec-head-light"><p class="eyebrow eyebrow-red">Plumbing emergency in Highland, MI</p>
<h2>Emergency? Limit the damage first</h2>
<p class="sec-sub">Burst pipe, major leak or sewage backup? Do these four things before you call, they stop a bad hour becoming a ruined floor.</p></div>
<div class="em-grid">
<div class="em-card"><span class="em-num">1</span><h3>Shut off the water</h3><p>Close the main water valve if a pipe has burst. On a well system, switching off power to the pump stops it refilling the line.</p></div>
<div class="em-card"><span class="em-num">2</span><h3>Stay clear of electrics</h3><p>Keep out of wet electrical areas and standing water near outlets. Call <strong>911</strong> if anyone is in danger.</p></div>
<div class="em-card"><span class="em-num">3</span><h3>Smell gas? Get out</h3><p>Leave the home first, then call your gas utility or <strong>911</strong> from outside. Do not touch switches or appliances.</p></div>
<div class="em-card"><span class="em-num">4</span><h3>Never mix chemicals</h3><p>Do not combine drain-cleaning chemicals or pour them into a backed-up drain, the reaction can injure you and damage pipes.</p></div>
</div>
<div class="em-cta"><a class="btn btn-lg btn-pulse" href="{TEL}">Call {PHONE}</a>
<a class="em-chip" href="/services/emergency-plumber">Emergency plumber guidance \u2192</a>
<a class="em-chip" href="/services/burst-pipe-repair">Burst &amp; frozen pipe repair \u2192</a></div>
<p class="em-note">Call to check contractor availability. {DISCLOSURE}</p>
</div></section>
<section class="section alt"><div class="wrap"><div class="split">
<div>{img("lake","photo tall")}<p class="caption">A Highland-area lake home. Photo illustrative.</p></div>
<div><div class="sec-head"><p class="eyebrow">Local knowledge</p><h2>Built for Highland homes: lakes, wells and septic systems</h2></div>
<p>Highland is a rural, lake-heavy township in western Oakland County. Homes range from lakefront cottages and seasonal properties to larger rural lots, and many rely on private wells and septic systems rather than municipal water and sewer. That changes the plumbing: pressure tanks and softeners matter, drain care affects the septic tank, sump pumps fight snowmelt and high water tables, and crawl-space pipes freeze in hard winters.</p>
<p>Our <a href="/resources">resources</a> and <a href="/hiring-guide">hiring guide</a> are written for that reality, including how to verify a Michigan licence through LARA, check insurance, and confirm permits with Highland Township before work starts.</p>
<p><a href="/services/well-pump-and-pressure-tank">Well pump &amp; pressure tank</a> \u00b7 <a href="/services/sump-pump">Sump pumps</a> \u00b7 <a href="/services/water-softener-and-filtration">Water softener &amp; filtration</a> \u00b7 <a href="/resources/septic-safe-drain-care">Septic-safe drain care</a></p>
</div></div></div></section>
<section class="section"><div class="wrap"><div class="sec-head"><p class="eyebrow">Simple process</p><h2>How it works</h2></div><div class="steps">
<div class="step"><span class="step-num">1</span><h3>Describe the project</h3><p>Call <a href="{TEL}">{PHONE}</a> or request a callback. Note the problem, its location and your ZIP code, and mention if you are on a well or septic system.</p></div>
<div class="step"><span class="step-num">2</span><h3>Speak with a contractor</h3><p>Discuss the work with an available independent contractor, including scope, pricing basis and schedule.</p></div>
<div class="step"><span class="step-num">3</span><h3>Verify, then decide</h3><p>Check licence, insurance and written scope before agreeing. You stay in control of who you hire.</p></div></div>
<p class="disclosure">{DISCLOSURE}</p></div></section>
<section class="section alt"><div class="wrap"><div class="sec-head"><p class="eyebrow">Service areas</p><h2>Service areas near Highland, MI</h2></div>
<p class="sec-intro">Highland is our primary focus. Each nearby town below has its own page with local plumbing considerations, availability varies by contractor, so call <a href="{TEL}">{PHONE}</a> to check your ZIP code.</p>
<div class="town-grid">{towns}</div>
<p><a href="/service-areas">See all service areas</a></p></div></section>
<section class="section"><div class="wrap narrow"><div class="sec-head"><p class="eyebrow">Get started</p><h2>Request a callback</h2></div>{form_html()}</div></section>
{faq_html(HOME_FAQS)}{cta()}'''
    page("/","index.html","Plumbers in Highland, MI | Pro Plumber",
      f"Connect with an independent plumber in Highland, MI for repairs, drains, water heaters, wells and sump pumps. Call {PHONE} to check availability.",
      "Plumber in Highland, MI (primary)",body,faqs=HOME_FAQS,og_image="hero")


LOCATIONS=[
 dict(slug="white-lake-mi",name="White Lake",zips="48383 and 48386",image="lake",
  intro="White Lake Township, just east of Highland, shares much of Highland's plumbing character: lakefront homes, seasonal cottages turned year-round, private wells and septic systems on many properties, and crawl spaces that freeze in hard winters. Call (248) 607-7949 to check whether an independent contractor is available for your White Lake project.",
  local="Homes around White Lake and the township's other lakes often have plumbing routed through additions and former seasonal spaces, where freeze protection is weakest. Well-water hardness and iron affect water heaters and fixtures, sump pumps work hard during snowmelt, and drain care has to respect the septic system. Tell the contractor your ZIP code (48383 or 48386), whether you are on a well and septic, and whether the home is seasonal.",
  faqs=[("Which White Lake ZIP codes can I ask about?","White Lake addresses in 48383 and 48386 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Are White Lake homes on septic systems?","Many are, particularly lakefront and older properties. Confirm your system type before drain or main-line work, because septic work involves different providers and permits."),
        ("Who performs the work in White Lake?","Independent contractors. Pro Plumber is a connection service and does not perform plumbing work.")]),
 dict(slug="milford-mi",name="Milford",zips="48380 and 48381",image="bathroom",
  intro="Milford, south of Highland, mixes a historic village core with newer subdivisions and rural properties toward the township edges. That mix means plumbing needs range from older-home repiping and drain problems to water-heater, sump-pump and fixture work in newer builds. Call (248) 607-7949 to check whether an independent contractor is available for your Milford project.",
  local="Village homes may have older drain and supply materials, while outlying Milford properties can be on private wells and septic systems like their Highland neighbours. Either way, permits, licence verification and a written scope matter. Mention your ZIP code (48380 or 48381), home age, and whether you are on well/septic or municipal services when you call.",
  faqs=[("Which Milford ZIP codes can I ask about?","Milford addresses in 48380 and 48381 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Can I get help with an older Milford home's plumbing?","You can ask about repiping, drain camera inspection, water-heater replacement and fixture work. A contractor can assess pipe materials and condition before scoping."),
        ("Who performs the work in Milford?","Independent contractors. Pro Plumber is a connection service and does not perform plumbing work.")]),
 dict(slug="commerce-township-mi",name="Commerce Township",zips="48382",image="lake",
  intro="Commerce Township, east of Highland, is lake country too, Commerce Lake, Long Lake and a string of smaller lakes ringed by homes that range from updated lakefront houses to older cottages. Call (248) 607-7949 to check whether an independent contractor is available for your Commerce Township project; availability varies by contractor.",
  local="Many Commerce Township properties near the lakes sit on private wells and septic systems, while other neighbourhoods connect to municipal services, so the first question on any job is which system your home actually uses. Lake-level groundwater keeps sump pumps busy in spring, crawl spaces and additions freeze first in winter, and hard well water wears on water heaters and fixtures. Mention ZIP 48382, your water and sewer/septic setup, and whether the home is seasonal when you call.",
  problems=["Sump pumps struggling with spring snowmelt and high lake-area water tables","Frozen pipes in crawl spaces and converted cottage additions","Well pressure and pressure-tank problems on private-well properties","Water-heater scale from hard well water","Drain and main-line root intrusion on wooded lake lots"],
  faqs=[("Which Commerce Township ZIP code can I ask about?","Commerce Township addresses in 48382 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Are Commerce Township homes on well and septic?","Many lake-area properties are, while others use municipal services. Confirm your setup before drain, well or water-heater work so the right contractor and permits are involved."),
        ("Who performs the work in Commerce Township?","Independent contractors. Pro Plumber is a connection service and does not perform plumbing work.")]),
 dict(slug="hartland-mi",name="Hartland",zips="48353",image="well",
  intro="Hartland, northwest of Highland in Livingston County, blends a historic village, newer subdivisions and larger rural parcels. Plumbing needs follow that mix: older-home drains and repiping in the village, water heaters and sump pumps in subdivisions, and well and septic systems on rural lots. Call (248) 607-7949 to check contractor availability in Hartland; availability varies by contractor.",
  local="Rural Hartland properties commonly rely on private wells and septic systems, so pressure tanks, softeners, septic-aware drain care and freeze protection matter. Newer subdivision homes more often need fixture, water-heater and sump-pump work. Permits run through Hartland Township and Livingston County processes rather than Highland's, so ask the contractor who obtains them. Mention ZIP 48353 and your well/septic or municipal setup when you call.",
  problems=["Well pump cycling and pressure-tank failure on rural properties","Septic-safe drain care and main drain line root problems","Frozen pipes in outbuildings, garages and crawl spaces","Sump pump failure during snowmelt in subdivision basements","Ageing water heaters struggling with hard well water"],
  faqs=[("Which Hartland ZIP code can I ask about?","Hartland addresses in 48353 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Who issues plumbing permits in Hartland?","Hartland Township and Livingston County processes apply, not Highland Township's. Ask the contractor who pulls permits and schedules inspections."),
        ("Who performs the work in Hartland?","Independent contractors. Pro Plumber is a connection service and does not perform plumbing work.")]),
 dict(slug="holly-mi",name="Holly",zips="48442",image="hero",
  intro="Holly, north of Highland, pairs a historic downtown and older housing stock with lakes, rural roads and larger lots toward Holly Township's edges. Older pipes, well and septic systems, and freeze-prone additions shape most plumbing calls here. Call (248) 607-7949 to check whether an independent contractor is available for your Holly project; availability varies by contractor.",
  local="Village homes may have ageing galvanised or mixed-material piping and older drain lines, while outlying Holly properties often run on private wells and septic systems. Winter freezes hit crawl spaces and exterior-wall plumbing, and sump pumps matter in low-lying basements near the lakes and Shiawassee River headwaters. Mention ZIP 48442, home age, and your water/septic setup when you call.",
  problems=["Repiping and leak repair in older village homes","Frozen and burst pipes in crawl spaces and additions","Well pressure, softener and iron-staining problems","Main drain line roots and recurring backups","Sump pump and battery-backup needs in low basements"],
  faqs=[("Which Holly ZIP code can I ask about?","Holly addresses in 48442 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Can I get help with an older Holly home's pipes?","You can ask about leak detection, pipe repair and repiping. A contractor can assess pipe materials before scoping the work."),
        ("Who performs the work in Holly?","Independent contractors. Pro Plumber is a connection service and does not perform plumbing work.")]),
 dict(slug="waterford-mi",name="Waterford",zips="48327, 48328 and 48329",image="bathroom",
  intro="Waterford Township, southeast of Highland, is one of Oakland County's lake-rich communities, with dense neighbourhoods around its many lakes alongside more suburban streets. That density means plenty of water-heater, drain, fixture and sump-pump work, and plenty of older lake-home plumbing. Call (248) 607-7949 to check contractor availability in Waterford; availability varies by contractor.",
  local="Waterford homes range from lakefront cottages to post-war subdivisions. Some properties use municipal water and sewer while others, particularly older lake homes, may still rely on wells or septic systems, so confirm your setup before work is scoped. High water tables keep sump pumps and battery backups relevant, and hard water affects heaters and fixtures where wells are in use. Mention your ZIP code (48327, 48328 or 48329) when you call.",
  problems=["Sump pump failure and basement water during heavy rain","Water-heater replacement in older lake and subdivision homes","Drain cleaning and camera inspection for recurring backups","Fixture, toilet and faucet repairs worn by hard water","Frozen pipes in seasonal and lakefront properties"],
  faqs=[("Which Waterford ZIP codes can I ask about?","Waterford addresses in 48327, 48328 and 48329 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Is Waterford on municipal water and sewer?","It varies by property. Confirm whether your home uses municipal services or a well/septic system before drain or water-line work is scoped."),
        ("Who performs the work in Waterford?","Independent contractors. Pro Plumber is a connection service and does not perform plumbing work.")]),
 dict(slug="davisburg-mi",name="Davisburg",zips="48350",image="well",
  intro="Davisburg, in Springfield Township northeast of Highland, is a small community of rural lots, lakes and older homes along the Dixie Highway corridor. Private wells, septic systems and freeze-prone plumbing are the local norm. Call (248) 607-7949 to check whether an independent contractor is available for your Davisburg project; availability varies by contractor.",
  local="Davisburg properties commonly depend on well pumps, pressure tanks and septic systems, so pressure problems, softener needs and septic-aware drain care come up often. Larger lots mean longer water and drain runs, more trees over lines, and outbuildings with plumbing that freezes first. Mention ZIP 48350, your well/septic setup and whether the property is seasonal when you call.",
  problems=["Well pump and pressure-tank diagnosis on rural lots","Frozen pipes in outbuildings, garages and crawl spaces","Main drain line roots on wooded properties","Water softener and iron-filtration needs","Sump pump backup for spring snowmelt"],
  faqs=[("Which Davisburg ZIP code can I ask about?","Davisburg addresses in 48350 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Are Davisburg homes usually on well and septic?","Many rural Davisburg properties are. Confirm your system type so well, septic and permit requirements are handled by properly credentialed contractors."),
        ("Who performs the work in Davisburg?","Independent contractors. Pro Plumber is a connection service and does not perform plumbing work.")]),
 dict(slug="fenton-mi",name="Fenton",zips="48430",image="lake",
  intro="Fenton, northwest of Highland across the county line, combines a lively downtown, lake neighbourhoods around Lake Fenton and Long Lake, and rural properties toward its edges. Plumbing work spans older-home repairs, lake-home winterising, and well and septic systems outside the city core. Call (248) 607-7949 to check contractor availability in Fenton; availability varies by contractor.",
  local="City properties may connect to municipal water and sewer, while lake and rural Fenton homes often use private wells and septic systems, confirm which applies before scoping drain, water-line or treatment work. Seasonal lake homes need freeze protection and careful spring start-ups, and hard well water shortens water-heater and fixture life. Mention ZIP 48430 and your system setup when you call.",
  problems=["Winterising and spring start-up of lake homes","Water-heater and tankless problems from hard well water","Drain and main-line backups in older neighbourhoods","Sump pump and battery-backup installation","Outdoor plumbing and frost-free hose bibs"],
  faqs=[("Which Fenton ZIP code can I ask about?","Fenton addresses in 48430 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Is Fenton on municipal services or well/septic?","Both exist depending on the property. Confirm your setup so permits, credentials and drain/septic distinctions are handled correctly."),
        ("Who performs the work in Fenton?","Independent contractors. Pro Plumber is a connection service and does not perform plumbing work.")]),
 dict(slug="wixom-mi",name="Wixom",zips="48393",image="hero",
  intro="Wixom, south of Highland, is a more suburban community with established subdivisions, some lake properties and a mix of residential and light-commercial buildings. Most plumbing calls here involve water heaters, drains, fixtures, sump pumps and pressure problems in subdivision homes. Call (248) 607-7949 to check contractor availability in Wixom; availability varies by contractor.",
  local="Many Wixom homes connect to municipal water and sewer, while some properties toward the edges may still use wells or septic systems, so confirm your setup before work is scoped. Basement sump pumps, ageing water heaters, garbage disposals and fixture repairs are common, and backflow testing applies where irrigation systems are installed. Mention ZIP 48393 and whether the job is residential or a small commercial property when you call.",
  problems=["Water-heater repair and replacement in subdivision homes","Sump pump failure and battery-backup upgrades","Drain cleaning for kitchen and main-line clogs","Backflow testing for irrigation systems","Faucet, toilet and shower repairs and remodel fixtures"],
  faqs=[("Which Wixom ZIP code can I ask about?","Wixom addresses in 48393 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Can I ask about a small commercial property in Wixom?","You can ask. Commercial coverage depends on the contractor, so describe the property and job when you call."),
        ("Who performs the work in Wixom?","Independent contractors. Pro Plumber is a connection service and does not perform plumbing work.")]),
]

def location_page(loc):
    path=f"/service-areas/{loc['slug']}"
    ikey=loc.get("image","lake")
    problems=loc.get("problems",["Frozen and burst pipes in crawl spaces and seasonal spaces","Well pressure and pressure-tank problems","Sump pump failure during snowmelt and heavy rain","Drain and main-line backups, including root intrusion","Water-heater problems from hard well water"])
    svc_cards="".join(f'<div class="card"><div class="card-img">{img(card_image(x["slug"]))}</div><h3><a href="/services/{x["slug"]}">{esc(x["name"])}</a></h3><p>{esc(x["cat"])}</p></div>' for x in SERVICES)
    body=f'''<section class="page-hero"><div class="wrap"><p class="eyebrow">Service area \u00b7 {esc(loc["zips"])}</p>
<h1>Plumber in {esc(loc["name"])}, MI</h1><p>{esc(loc["intro"])}</p>
<div class="cta-row"><a class="btn" href="{TEL}">Call {PHONE}</a><a class="btn btn-ghost" href="/contact">Request a callback</a></div>
<p class="disclosure">{DISCLOSURE}</p>
<div class="page-hero-img">{img(ikey,"photo",eager=True)}</div>
</div></section>
<section class="section"><div class="wrap narrow"><h2>Plumbing in {esc(loc["name"])}: local considerations</h2><p>{esc(loc["local"])}</p>
<h2>Common plumbing problems in {esc(loc["name"])}</h2>{bullets(problems)}
<p>Before hiring anyone, read our <a href="/hiring-guide">hiring guide</a> on verifying Michigan licences, insurance and permits. Highland remains our primary focus, see the <a href="/">Highland homepage</a> and all <a href="/service-areas">service areas</a>. Availability in {esc(loc["name"])} varies by contractor; call <a href="{TEL}">{PHONE}</a> to check your ZIP code.</p></div></section>
{why_section(compact=True)}
<section class="section alt"><div class="wrap"><h2>All plumbing services you can ask about in {esc(loc["name"])}</h2>
<div class="grid">{svc_cards}</div>
<h2>Other service areas</h2>{all_locations_links(current=loc["slug"])}</div></section>
{faq_html(loc["faqs"])}{cta(f"Have a plumbing project in {loc['name']}?")}'''
    page(path,f"service-areas/{loc['slug']}.html",f"Plumber in {loc['name']}, MI | Pro Plumber",
      f"Connect with an independent plumber in {loc['name']}, MI ({loc['zips']}). Call {PHONE} to check availability. Pro Plumber is a connection service.",
      f"Plumber in {loc['name']}, MI",body,faqs=loc["faqs"],
      crumbs=[("Home","/"),("Service Areas","/service-areas"),(loc["name"]+", MI",path)],og_image=ikey)
def areas_hub():
    faqs=[("What is your primary service area?","Highland Township, Michigan, including ZIP codes 48356 and 48357."),
          ("Do you guarantee a contractor in nearby towns?","No. Coverage depends on each independent contractor. Call (248) 607-7949 to check availability for your ZIP code."),
          ("What local details should I mention?","Whether you are on a private well or municipal water, septic or sewer, your foundation type, and whether the property is seasonal or lakefront.")]
    towns='<div class="town-card"><a href="/">Plumber in Highland, MI</a><p>Primary area \u00b7 48356, 48357</p></div>' + "".join(
        f'<div class="town-card"><a href="/service-areas/{l["slug"]}">Plumber in {esc(l["name"])}, MI</a><p>{esc(l["zips"])}</p></div>' for l in LOCATIONS)
    body=f'''<section class="page-hero"><div class="wrap"><p class="eyebrow">Service areas</p><h1>Plumber Service Areas Near Highland, MI</h1>
<p>Our focus is Highland, MI. Independent contractors may also serve the nearby communities below, call <a href="{TEL}" style="color:#ffb27a"><strong>{PHONE}</strong></a> to check availability for your ZIP code.</p>
<p class="disclosure">{DISCLOSURE}</p>
<div class="page-hero-img">{img("lake","photo",eager=True)}</div></div></section>
<section class="section"><div class="wrap">
<h2>Highland Township, primary area</h2>
<p class="narrow">Highland is a charter township in western Oakland County, including ZIP codes <strong>48356</strong> and <strong>48357</strong>, and communities such as Highland, East Highland, West Highland, Clyde and Hickory Ridge. Many homes rely on private wells and septic systems, and lakefront and seasonal properties are common. Start on the <a href="/">Highland homepage</a>.</p>
<h2>Nearby communities</h2>
<p>Each town has its own page with local plumbing considerations. Availability varies by contractor.</p>
<div class="town-grid">{towns}</div>
<div class="narrow" style="margin-top:36px">
<h2>Local details worth mentioning</h2>
<ul><li>Private well or municipal water</li><li>Septic system or sewer connection</li><li>Basement, crawl space or slab foundation</li><li>Seasonal or lakefront property</li></ul>
<h2>All plumbing services</h2>{all_services_links()}
<h2>Local contacts</h2>
<ul><li>Building permits: <a href="https://www.highlandtwp.net" rel="noopener">Highland Township</a>, 205 N. John Street, (248) 887-3791, extension 8.</li>
<li>Septic permits: <a href="https://www.oakgov.com" rel="noopener">Oakland County Health Division</a>, 248-858-1280.</li></ul>
</div></div></section>
{why_section(compact=True)}{faq_html(faqs)}{cta()}'''
    page("/service-areas","service-areas.html","Plumber Service Areas Near Highland, MI | Pro Plumber",
      f"Highland, MI is our primary area (48356, 48357), with White Lake, Milford, Commerce Township, Hartland, Holly, Waterford, Davisburg, Fenton and Wixom nearby. Call {PHONE} to check contractor availability.",
      "Plumbing service areas near Highland, MI",body,faqs=faqs,crumbs=[("Home","/"),("Service Areas","/service-areas")],og_image="lake")
GUIDES=[
 ("prevent-frozen-pipes-michigan","How to Prevent Frozen Pipes in Michigan Homes","Frozen pipe prevention for Michigan lake cottages, crawl spaces and seasonal homes, before a burst pipe floods the house.",
  ["Frozen pipes are a defining winter risk in Highland, where lake cottages, crawl spaces, garages and exterior-wall plumbing sit closer to the cold than in a typical subdivision home. Water expanding as it freezes can split a pipe, and the flood often arrives at thaw, when nobody is watching.",
   "Start outside: disconnect garden hoses before the first hard freeze, because a connected hose traps water in the hose bib. Frost-free hose bibs, whose shutoff sits inside the heated wall, are worth installing on vulnerable walls. Seal air leaks around pipes entering the house, and insulate exposed runs in crawl spaces and unheated spaces.",
   "Inside, keep heat on in seasonal homes even between visits, open cabinet doors under sinks on exterior walls during cold snaps, and let a faucet drip slowly when extreme cold threatens a known weak run. Know where your main water valve is, and make sure everyone in the house knows too.",
   "If a pipe does freeze, open the faucet and apply gentle warmth such as a hair dryer to an accessible section, never an open flame. If you cannot find the freeze, or a pipe has split, shut off the main valve and call (248) 607-7949 to check contractor availability."],
  ["burst-pipe-repair","outdoor-and-seasonal-plumbing"]),
 ("signs-you-need-drain-cleaning","Signs You Need Professional Drain Cleaning","Slow drains, gurgling and recurring clogs in Highland homes, and why septic systems change the drain-cleaning conversation.",
  ["A single slow sink is usually a local clog. But patterns matter: multiple fixtures draining slowly, gurgling when the toilet flushes, or sewage odour near floor drains suggest the problem sits deeper, possibly in the main drain line running to your septic tank.",
   "Recurring clogs are the clearest sign to stop plunging and start diagnosing. Grease, hair and soap scum narrow branch lines, while roots invade main-line joints on wooded Highland lots. Chemical cleaners rarely solve either, can harm septic biology, and should never be mixed.",
   "Professional cleaning matches method to problem: augering for most clogs, hydro-jetting for grease and roots where pipe condition allows, and camera inspection when clogs keep returning. The camera turns guesswork into evidence about cracks, sags or root intrusion.",
   "In septic homes, remember that drain clearing, septic pumping and septic system repair are different jobs. If backups occur at the lowest fixtures and the tank is overdue for pumping, the tank may be the real culprit. Call (248) 607-7949 to connect with an independent contractor who can tell the difference."],
  ["drain-cleaning","camera-inspection"]),
 ("low-water-pressure-causes","What Causes Low Water Pressure in Well Homes?","Low pressure in a Highland well home can mean the pump, pressure tank, regulator, piping or fixtures. Here is how to narrow it down.",
  ["In a well home, water pressure is a system: pump, pressure tank, pressure switch and household plumbing must all agree. When showers weaken, the fault can sit in any of them, which is why measuring beats guessing.",
   "Start with scope. Low pressure at one fixture points to that fixture: a clogged aerator, cartridge or showerhead, often mineral buildup from hard water. Low pressure everywhere, especially when a second fixture opens, points to the system: a waterlogged pressure tank, switch settings, a struggling pump, a failing regulator or corroded piping narrowing flow.",
   "Watch the pump's behaviour. Rapid cycling with no water use suggests tank or switch trouble and can destroy a pump if ignored. Pressure that collapses under demand may mean the pump cannot keep up, the well level has dropped, or a leak is stealing flow underground.",
   "A contractor can measure static and running pressure, test tank charge and switch cut-in/cut-out, and isolate piping sections. Call (248) 607-7949 to connect with an independent contractor who diagnoses pressure as a system, not a parts-swapping exercise."],
  ["water-pressure-problems","well-pump-and-pressure-tank"]),
 ("when-to-replace-water-heater","When Should You Replace a Water Heater?","Age, tank leaks, rusty water and repair history: how Highland homeowners can judge repair versus replacement, with well water in mind.",
  ["Water heaters rarely fail politely. The decision to repair or replace usually comes down to age, tank condition and whether the fault is a replaceable component or the tank itself.",
   "Replace when the tank body leaks, corrosion is advanced, hot water is rusty from tank deterioration, or repairs keep stacking up on an ageing unit. Repair when a younger heater needs an element, thermostat, valve or flushing to clear sediment.",
   "Well water accelerates the story. Hardness and iron create scale that insulates burners and elements, causing rumbling, inefficiency and early failure. If you are replacing a heater in a Highland well home, ask about softening or filtration and about flushing intervals for the new unit.",
   "Sizing matters too: a growing household, a soaking tub or a remodel may have outgrown the old tank, while tankless only suits homes with adequate gas supply, venting and water treatment. Call (248) 607-7949 to connect with an independent contractor who will show repair and replacement scopes side by side."],
  ["water-heater-installation","water-heater-repair"]),
 ("hidden-water-leak-signs","How to Identify a Hidden Water Leak","Pump cycling, damp spots and musty smells: the early warnings of hidden leaks in Highland homes, and what to do next.",
  ["Hidden leaks announce themselves quietly: a well pump cycling when nobody is using water, a musty smell in a finished basement, warped flooring, or a water stain that grows after rain that never reached it.",
   "In well homes, the pump is your leak detector. If it cycles with all fixtures off, water is going somewhere, a running toilet, a leaking valve, a softener fault, or a pipe leaking inside a wall, crawl space or underground. Check toilets, the water heater, softener and under-sink connections first; they are the usual suspects.",
   "Drain-side leaks behave differently: dampness after showers or laundry, odours, and stains below bathrooms. Supply leaks are constant; drain leaks follow use. That distinction helps a contractor narrow the search before opening anything.",
   "Professional detection uses isolation testing, pressure gauges, listening and moisture tools to pinpoint the source so repairs stay targeted. Call (248) 607-7949 to connect with an independent contractor who offers leak detection in Highland."],
  ["leak-detection","pipe-repair-and-repiping"]),
 ("sump-pump-maintenance","Sump Pump Maintenance Guide for Michigan Basements","Test before snowmelt, check the discharge, plan for outages: keeping a Highland sump pump ready when the water table rises.",
  ["Highland sump pumps work hardest during spring snowmelt and heavy rain, exactly when power outages are likeliest. Maintenance is mostly about discovering problems on a dry Tuesday instead of a wet Saturday night.",
   "Test the pump by pouring water into the pit until it activates, confirming it empties the pit and shuts off cleanly. Check that the float moves freely, the check valve holds, and the discharge line carries water well away from the foundation without freezing shut or recirculating back to the pit.",
   "Keep the pit clear of debris, confirm the lid fits, and note the pump's age. A primary pump nearing end of life is cheaper to replace proactively than after a flood, especially with a finished basement.",
   "Battery backup deserves serious thought in lake-area homes with high water tables: storms that fill the pit also knock out power. Ask about backup runtime and alarms. Call (248) 607-7949 to connect with an independent contractor who services sump pumps and backup systems."],
  ["sump-pump","emergency-plumber"]),
 ("septic-safe-drain-care","Septic-Safe Drain Care for Highland Homes","Many Highland homes rely on septic systems. What goes down the drain affects the tank, here is how to protect it.",
  ["For the many Highland homes on septic systems, drain care and septic care are the same conversation. Everything flushed or poured down a drain ends up in the tank, where solids settle, fats float, and bacteria do the quiet work.",
   "Protect that biology: never flush wipes (even ones labelled flushable), hygiene products, grease, paint or harsh chemicals. Keep cooking grease out of the kitchen sink entirely, it solidifies in lines and adds to the tank's floating layer. Go easy on garbage-disposal use, or ask your septic provider whether to use one at all.",
   "Pump the tank on the schedule your provider recommends, Highland Township guidance commonly cited is every one to three years depending on household size and tank capacity, and keep records. Oakland County Health Division oversees septic permits and is the authority for system questions.",
   "Know the difference between jobs: clearing a drain inside the house, repairing the main line to the tank, pumping the tank, and repairing the drain field are different work with different providers. Call (248) 607-7949 to connect with an independent contractor for drain and main-line work, and ask who handles septic-specific steps."],
  ["drain-cleaning","main-drain-line-repair"]),
]
GUIDE_IMAGE={"prevent-frozen-pipes-michigan":"sump","signs-you-need-drain-cleaning":"drain",
 "low-water-pressure-causes":"well","when-to-replace-water-heater":"tankless",
 "hidden-water-leak-signs":"hero","sump-pump-maintenance":"sump","septic-safe-drain-care":"lake"}
def guide_page(g):
    slug,title,meta,paras,related=g; path=f"/resources/{slug}"; ikey=GUIDE_IMAGE.get(slug,"lake")
    rel="".join(f'<li><a href="/services/{r}">{BY_SLUG[r]["name"]}</a></li>' for r in related)
    body=f'''<section class="page-hero"><div class="wrap"><p class="eyebrow">Resources · Highland, MI</p><h1>{esc(title)}</h1><p>{esc(meta)}</p>
<p class="disclosure">{DISCLOSURE}</p>
<div class="page-hero-img">{img(ikey,"photo",eager=True)}</div></div></section>
<section class="section"><div class="wrap narrow">
<p><em>By the Pro Plumber Editorial Team. Last updated December 30, 2026. General information only, see our <a href="/editorial-policy">editorial policy</a> and <a href="/disclaimer">disclaimer</a>.</em></p>
{''.join(f"<p>{esc(p)}</p>" for p in paras)}
<h2>Related services</h2><ul>{rel}</ul>
<p>Questions about your home? Call <a href="{TEL}">{PHONE}</a> to check contractor availability, and read the <a href="/hiring-guide">hiring guide</a> before you hire.</p>
</div></section>{cta()}'''
    extra={"@type":"Article","@id":BASE+path+"#article","headline":title,"description":meta,
      "author":{"@type":"Organization","name":"Pro Plumber Editorial Team"},
      "publisher":{"@id":BASE+"/#organization"},"datePublished":"2026-12-30","dateModified":"2026-12-30",
      "mainEntityOfPage":{"@id":BASE+path+"#webpage"}}
    page(path,f"resources/{slug}.html",f"{title} | Pro Plumber",meta,title,body,extra=extra,ogtype="article",
         crumbs=[("Home","/"),("Resources","/resources"),(title,path)],og_image=ikey)
def resources_hub():
    cards="".join(f'<div class="card"><h3><a href="/resources/{g[0]}">{esc(g[1])}</a></h3><p>{esc(g[2])}</p></div>' for g in GUIDES)
    body=f'''<section class="page-hero"><div class="wrap"><p class="eyebrow">Resources</p><h1>Plumbing Resources for Highland, MI Homeowners</h1>
<p>Practical guides written for Highland's lake homes, private wells and septic systems, plus official sources worth bookmarking. Call <a href="{TEL}" style="color:#ffb27a"><strong>{PHONE}</strong></a> to check contractor availability.</p>
<p class="disclosure">{DISCLOSURE}</p></div></section>
<section class="section"><div class="wrap"><h2>Guides</h2><div class="grid">{cards}</div>
<div class="narrow" style="margin-top:40px"><h2>Official sources</h2><ul>
<li><a href="https://www.michigan.gov/lara" rel="noopener">Michigan LARA</a>: plumbing licence lookup and licensing information.</li>
<li><a href="https://www.highlandtwp.net" rel="noopener">Highland Township</a>: building permits and township services.</li>
<li><a href="https://www.oakgov.com" rel="noopener">Oakland County</a>: Health Division, septic permits and well guidance.</li>
<li><a href="https://www.michigan.gov/egle" rel="noopener">Michigan EGLE</a>: drinking water and environmental guidance.</li>
<li><a href="https://www.missdig811.org" rel="noopener">MISS DIG 811</a>: call 811 before any digging.</li></ul>
<p>See also our <a href="/hiring-guide">hiring guide</a>, <a href="/editorial-policy">editorial policy</a> and <a href="/faq">FAQs</a>.</p></div></div></section>{cta()}'''
    page("/resources","resources.html","Plumbing Resources for Highland, MI | Pro Plumber",
      f"Guides on frozen pipes, drains, wells, septic care and sump pumps for Highland, MI homes. Call {PHONE} to check availability.",
      "Plumbing resources hub, Highland, MI",body,crumbs=[("Home","/"),("Resources","/resources")])

def simple(path,file,title,meta,intent,heading,intro,sections,faqs=None,crumb_name=None):
    secs="".join(f"<h2>{esc(h)}</h2>"+(b if b.strip().startswith("<") else f"<p>{esc(b)}</p>") for h,b in sections)
    body=f'''<section class="page-hero"><div class="wrap"><p class="eyebrow">Pro Plumber · Highland, MI</p><h1>{esc(heading)}</h1><p>{esc(intro)}</p>
<div class="cta-row"><a class="btn" href="{TEL}">Call {PHONE}</a><a class="btn btn-ghost" href="/contact">Request a callback</a></div>
<p class="disclosure">{DISCLOSURE}</p></div></section>
<section class="section"><div class="wrap narrow">{secs}</div></section>
{faq_html(faqs) if faqs else ""}{cta()}'''
    page(path,file,title,meta,intent,body,faqs=faqs,crumbs=[("Home","/"),(crumb_name or heading,path)])
def static_pages():
    simple("/about","about.html","About Pro Plumber | Highland, MI","Pro Plumber is a Highland, Michigan connection service helping homeowners connect with independent plumbing contractors. Call (248) 607-7949.",
      "About Pro Plumber","About Pro Plumber",
      "A Highland-focused connection service, clear about what we do, and what we do not do.",
      [("What we are","Pro Plumber helps Highland, Michigan homeowners connect with independent plumbing contractors for repairs, installations and projects. Our focus is local: lake homes, private wells, septic systems, crawl spaces, sump pumps and freeze-prone plumbing."),
       ("What we are not","We are not a plumbing company and we do not perform plumbing work. Independent contractors perform and manage all work, set their own pricing and schedules, and are responsible for their licensing, insurance, permits and workmanship."),
       ("Why the disclosure matters","Homeowners deserve to know who will actually enter their home and stand behind the work. That is why our connection-service disclosure appears across this site, and why our hiring guide teaches licence, insurance and permit checks instead of asking for blind trust."),
       ("How to reach us",f"Call {PHONE} to check availability, or use the contact page to request a callback. Availability varies by contractor and area.")])
    # contact with form
    body=f'''<section class="page-hero"><div class="wrap"><p class="eyebrow">Contact</p><h1>Contact Pro Plumber in Highland, MI</h1>
<p>Call <a href="{TEL}" style="color:#ffb27a"><strong>{PHONE}</strong></a> to check availability, or request a callback below.</p>
<p class="disclosure">{DISCLOSURE}</p></div></section>
<section class="section"><div class="wrap narrow"><h2>Request a callback</h2>{form_html()}
<h2>Before you call</h2><ul><li>Note the problem, its location and your ZIP code.</li>
<li>Mention whether you are on a private well or septic system.</li>
<li>For a major leak, shut off the main water valve first.</li>
<li>If you smell gas, leave the home, then call your utility or 911.</li></ul>
<p>Read the <a href="/hiring-guide">hiring guide</a> so you know what to verify before hiring any contractor.</p></div></section>{cta()}'''
    page("/contact","contact.html","Contact Pro Plumber | Highland, MI",
      f"Call {PHONE} or request a callback for plumbing projects in Highland, MI. Pro Plumber is a connection service; independent contractors do the work.",
      "Contact, Highland, MI",body,crumbs=[("Home","/"),("Contact","/contact")])
    faqs=HOME_FAQS+[("Do you charge homeowners for the connection?","Ask when you call what, if anything, applies to your request, and confirm pricing for the work itself directly with the contractor in writing."),
      ("Can I choose which contractor to hire?","Yes. You stay in control: verify licence, insurance and written scope, and hire only if you are comfortable."),
      ("What information should I have ready?","The problem, its location, your ZIP code, and whether your home is on a well or septic system.")]
    simple("/faq","faq.html","Plumbing FAQs | Highland, MI","Answers about hiring a plumber in Highland, MI: licences, permits, wells, septic systems and how Pro Plumber's connection service works.",
      "Plumbing FAQs, Highland, MI","Frequently Asked Questions",
      "Straight answers about how this service works and how to hire well in Highland, Michigan.",
      [("Start with the hiring guide","Most expensive plumbing mistakes happen before work begins: unverified licences, missing permits and vague verbal scopes. Our <a href=\"/hiring-guide\">hiring guide</a> covers each check step by step."),
       ("Local guides","For frozen pipes, drain problems, low well pressure, water heaters, hidden leaks, sump pumps and septic-safe drain care, see <a href=\"/resources\">resources</a>.")],faqs=faqs,crumb_name="FAQs")
    simple("/hiring-guide","hiring-guide.html","Contractor Verification and Hiring Guide | Pro Plumber",
      "How to verify a Michigan plumbing licence, insurance and permits in Highland Township before hiring an independent contractor.",
      "Hiring guide, Highland, MI","Contractor Verification and Hiring Guide",
      "Use these steps before hiring any contractor, including one you found through this site.",
      [("1. Verify the licence","Michigan licenses plumbing contractors, master plumbers and journey plumbers. Ask for the name and licence number, then search the <a href=\"https://www.michigan.gov/lara\" rel=\"noopener\">Michigan LARA licence lookup</a>. You can also call the Bureau of Construction Codes licensing section at 517-241-9316. Gas, well and septic work may require additional credentials, verify the credential for your exact job."),
       ("2. Check insurance","Ask for a certificate of liability insurance and call the insurer to confirm it is active. Ask about workers' compensation coverage for anyone working on your property."),
       ("3. Confirm permits","Contact the <a href=\"https://www.highlandtwp.net\" rel=\"noopener\">Highland Township Building Department</a> at (248) 887-3791, extension 8. Septic permits run through the <a href=\"https://www.oakgov.com\" rel=\"noopener\">Oakland County Health Division</a> (248-858-1280). Ask the contractor who will obtain permits and schedule inspections; be cautious if asked to pull a permit for them."),
       ("4. Put the agreement in writing","Business name, address and licence number; scope of work and materials; start date and timeline; payment schedule; cleanup, change approvals and warranty terms. Do not pay the full amount before work begins."),
       ("5. Questions to ask","Who will be on site? Will you use subcontractors? Have you worked with well- or septic-connected homes? What happens if hidden damage is found? How is pricing set, and what could change it?"),
       ("Warning signs","No licence number or unwillingness to share it; pressure to decide immediately; cash-only demands or full payment upfront; a vague or missing written agreement."),
       ("Safety basics","Know where your main water valve is. Call MISS DIG at 811 before any digging. Leave the home if you smell gas, then call your utility or 911. Never mix drain-cleaning chemicals.")],crumb_name="Hiring Guide")
    simple("/editorial-policy","editorial-policy.html","Editorial Policy | Pro Plumber",
      "How Pro Plumber researches, writes and updates plumbing guides for Highland, MI homeowners, and how errors are corrected.",
      "Editorial policy","Editorial Policy",
      "How our guides are produced, sourced and corrected.",
      [("Purpose","Our resources help Highland homeowners understand plumbing problems, hiring checks and local systems such as wells and septic tanks. They are general information, not a substitute for a credentialed contractor's assessment of your home."),
       ("Sourcing","We prefer official sources, Michigan LARA, Highland Township, Oakland County, Michigan EGLE and MISS DIG 811, and link to them where relevant. Local claims are phrased conservatively where facts vary by property."),
       ("Authorship","Guides are published by the Pro Plumber Editorial Team. We do not invent author credentials, licences or field experience we do not have."),
       ("Corrections and updates","Guides carry a last-updated date. If you spot an error, contact us via the contact page and we will review and correct it."),
       ("Commercial relationships","Pro Plumber is a connection service. Editorial content is written to help homeowners hire well, including teaching verification steps that apply to any contractor, however found.")],crumb_name="Editorial Policy")
    simple("/review-testimonial-policy","review-testimonial-policy.html","Review & Testimonial Policy | Pro Plumber",
      "Pro Plumber does not publish invented reviews or ratings. How genuine feedback is handled and verified.",
      "Review and testimonial policy","Review & Testimonial Policy",
      "No invented reviews, no borrowed ratings, here is our policy.",
      [("No fabricated feedback","We do not publish fake reviews, star ratings or testimonials, and we do not copy ratings belonging to independent contractors as if they were ours."),
       ("Contractor reviews belong to contractors","Independent contractors are responsible for their own reviews and reputation. Check a contractor's reviews under their own business name before hiring, alongside licence and insurance verification."),
       ("If we publish feedback in future","Any testimonial we publish will come from a real, identifiable experience, used with permission, and labelled with its context. Incentivised or edited-to-mislead feedback will not be used."),
       ("Reporting concerns","If you believe any feedback associated with this site is inaccurate, contact us and we will investigate.")],crumb_name="Review & Testimonial Policy")
    simple("/privacy-policy","privacy-policy.html","Privacy Policy | Pro Plumber",
      "How Pro Plumber handles contact details shared through calls and callback requests, including sharing with independent contractors.",
      "Privacy policy","Privacy Policy",
      "How information you share with us is used. This page should receive legal review before launch.",
      [("Information we collect","When you call or submit a callback request, we may collect your name, phone number, ZIP code, service needed and project description, plus technical information from your browser."),
       ("How we use it","To connect you with independent plumbing contractors who may contact you about your project, including by phone or text where you have consented, and to operate and improve this website."),
       ("Sharing with contractors","By submitting a request, you agree we may share your details with independent contractors for the purpose of responding to your project. Those contractors are independent businesses responsible for their own handling of your information."),
       ("Calls","Calls may be recorded or monitored for quality and lead-verification purposes where permitted by law; you will be informed where required."),
       ("Your choices","You may ask us to stop contacting you, and you may contact us to request access to or deletion of information you provided, subject to legal obligations."),
       ("Contact",f"Questions about privacy: call {PHONE} or use the contact page.")],crumb_name="Privacy Policy")
    simple("/terms","terms.html","Terms of Use | Pro Plumber",
      "Terms for using Pro Plumber's Highland, MI connection service website. Independent contractors perform all plumbing work.",
      "Terms of use","Terms of Use",
      "The terms that govern use of this website and connection service. This page should receive legal review before launch.",
      [("Connection service only","Pro Plumber is a connection service. We do not perform plumbing work, employ the contractors you may be connected with, or guarantee their availability, pricing, licensing, insurance or workmanship."),
       ("Your responsibility","You are responsible for verifying any contractor's licence, insurance, permits and written scope before hiring, and for the agreement you make with them."),
       ("No guarantees","Availability varies by contractor and area. Nothing on this site guarantees a match, a response time, a price or an outcome."),
       ("Website content","Guides and resources are general information, not professional advice for your specific property. See our editorial policy and disclaimer."),
       ("Acceptable use","Do not misuse this site, submit false requests, or attempt to disrupt its operation."),
       ("Changes","These terms may be updated; the version published here applies to your use of the site.")],crumb_name="Terms")
    simple("/disclaimer","disclaimer.html","Disclaimer | Pro Plumber",
      "Disclaimer for Pro Plumber's Highland, MI plumbing guides and connection service. General information only; verify credentials before hiring.",
      "Disclaimer","Disclaimer",
      "Important limits on the information published on this site.",
      [("General information only","Content on this site is general information about plumbing topics and hiring checks. It is not a diagnosis of your property and does not replace assessment by a credentialed contractor."),
       ("Independent contractors","Independent contractors perform and manage all work. Pro Plumber does not warrant their licensing, insurance, pricing or workmanship; verify each before hiring."),
       ("Safety","If you smell gas, leave the home and call your utility or 911. For flooding near electrical equipment or any danger to people, call 911. Call MISS DIG 811 before digging."),
       ("External links","Links to official sources such as LARA, Highland Township and Oakland County are provided for convenience; those bodies control their own content and requirements."),
       ("Illustrative photos","Photos on this site are illustrative and do not depict specific contractors, employees, vehicles or completed jobs."),
       ("No invented credentials","We do not claim licences, reviews, ratings or business history we cannot substantiate. If anything on this site appears to do so, contact us so we can correct it.")],crumb_name="Disclaimer")
def not_found():
    body=f'''<section class="page-hero"><div class="wrap"><p class="eyebrow">404</p><h1>Page Not Found</h1>
<p>That page does not exist. Try the <a href="/" style="color:#ffb27a">homepage</a>, <a href="/services" style="color:#ffb27a">services</a> or <a href="/resources" style="color:#ffb27a">resources</a>: or call <a href="{TEL}" style="color:#ffb27a"><strong>{PHONE}</strong></a>.</p>
<p class="disclosure">{DISCLOSURE}</p></div></section>{cta()}'''
    page("/404","404.html","Page Not Found | Pro Plumber","The page you requested could not be found. Call (248) 607-7949 for plumbing help in Highland, MI.",
      "404",body,noindex=True)
def main():
    (ROOT/"assets").mkdir(exist_ok=True)
    (ROOT/"assets/style.css").write_text(CSS); (ROOT/"assets/site.js").write_text(JS)
    (ROOT/"favicon.svg").write_text(FAVICON)
    homepage(); services_hub()
    for s in SERVICES: service_page(s)
    areas_hub()
    for loc in LOCATIONS: location_page(loc)
    resources_hub()
    for g in GUIDES: guide_page(g)
    static_pages(); not_found()
    urls=sorted(set(p for p,_,_ in PAGES), key=lambda x:(x!="/",x))
    sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm+="".join(f"<url><loc>{BASE}{u}</loc><lastmod>2026-12-30</lastmod></url>\n" for u in urls)+"</urlset>\n"
    (ROOT/"sitemap.xml").write_text(sm)
    (ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    (ROOT/"_redirects").write_text("# Pretty-URL hosting: serve clean URLs from .html files; 301 .html -> clean.\n# Netlify-style examples (adapt to host):\n# /index.html / 301\n# /services/:slug.html /services/:slug 301\n# /service-areas/:slug.html /service-areas/:slug 301\n# /resources/:slug.html /resources/:slug 301\n# /:slug.html /:slug 301\n# /blog/* /resources/:splat 301\n# /plumber-highland-mi / 301\n")
    km="# Keyword-to-URL Map, plumbinghighland.com\n\nClean canonical URLs (no .html, no trailing slash). One primary intent per URL.\n\n| URL | Primary intent | Title |\n|---|---|---|\n"
    seen={}
    for p,t,i in PAGES: seen[p]=(t,i)
    for p in urls: km+=f"| {p} | {seen[p][1]} | {seen[p][0]} |\n"
    (ROOT/"docs/keyword-map.md").parent.mkdir(exist_ok=True)
    (ROOT/"docs/keyword-map.md").write_text(km)
    print(f"Built {len(urls)} indexable pages")
if __name__=="__main__": main()
