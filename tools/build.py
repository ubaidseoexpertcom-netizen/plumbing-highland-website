#!/usr/bin/env python3
"""Generate plumbinghighland.com static site. Clean canonical URLs (no .html, no trailing slash).
File layout uses .html files; hosting must serve pretty URLs and 301 .html -> clean (see README)."""
import json, html, os, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://plumbinghighland.com"
# Cache-busting version for CSS/JS URLs. BUMP THIS on every style.css/site.js
# change, otherwise returning visitors keep the old cached assets with new HTML
# (unstyled sections, double-numbered timelines). See README.
ASSET_VERSION = "20270101a"
BRAND = "Pro Plumbers Highland"
PHONE = "(248) 607-7949"; TEL = "tel:+12486077949"
DISCLOSURE = "Pro Plumbers Highland is a free referral service and connection service, with no cost to call. Independent contractors perform and manage all plumbing work. Verify licence, insurance and permit plans before hiring."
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
 "toilet":("/assets/images/toilet-installation-highland-mi.svg",1400,1050,"Plumber installing a new toilet in a Michigan bathroom"),
 "copper":("/assets/images/copper-pipe-repair-highland-mi.svg",1400,1050,"Plumber soldering a copper pipe repair joint"),
 "outdoor":("/assets/images/outdoor-hose-bib-winter-highland-mi.svg",1400,1050,"Frost-free outdoor hose bib on a Michigan home in winter"),
 "leakimg":("/assets/images/leak-detection-equipment-highland-mi.svg",1400,1050,"Leak detection equipment used to locate a hidden plumbing leak"),
}
def img(key,cls="photo",eager=False,alt=None):
    src,w,h,defalt=IMAGES[key]
    load='fetchpriority="high"' if eager else 'loading="lazy"'
    return '<img class="%s" src="%s" alt="%s" width="%s" height="%s" %s decoding="async">' % (cls,src,esc(alt or defalt),w,h,load)
SERVICE_IMAGE={
 "emergency-plumber":"leakimg","leak-detection":"leakimg","pipe-repair-and-repiping":"copper",
 "burst-pipe-repair":"copper","sump-pump":"sump","outdoor-and-seasonal-plumbing":"outdoor",
 "drain-cleaning":"drain","camera-inspection":"drain","main-drain-line-repair":"drain",
 "water-heater-repair":"tankless","water-heater-installation":"tankless","tankless-water-heater":"tankless","gas-line-services":"tankless",
 "toilet-repair-and-installation":"toilet","faucets-sinks-and-showers":"bathroom","garbage-disposal":"bathroom",
 "well-pump-and-pressure-tank":"well","water-softener-and-filtration":"well","water-line-repair":"copper",
 "water-pressure-problems":"well","backflow-prevention":"well",
}
# Card rotation: all 12 photos across the 21 cards, none more than 3 times, neighbours differ.
CARD_IMAGE={
 "emergency-plumber":"leakimg","burst-pipe-repair":"copper","drain-cleaning":"drain","camera-inspection":"why",
 "main-drain-line-repair":"lake","water-heater-repair":"tankless","water-heater-installation":"hero",
 "tankless-water-heater":"tankless","leak-detection":"leakimg","pipe-repair-and-repiping":"copper",
 "toilet-repair-and-installation":"toilet","faucets-sinks-and-showers":"bathroom","garbage-disposal":"hero",
 "sump-pump":"sump","well-pump-and-pressure-tank":"well","water-softener-and-filtration":"lake",
 "water-line-repair":"copper","water-pressure-problems":"why","backflow-prevention":"well",
 "gas-line-services":"tankless","outdoor-and-seasonal-plumbing":"outdoor",
}
def card_image(slug): return CARD_IMAGE.get(slug,"hero")
def service_image(slug): return SERVICE_IMAGE.get(slug,"hero")

# ===== Design v3 helpers =====
ICONS={
 "check":'<path d="M4 12.5l5 5L20 6.5"/>',
 "alert":'<path d="M12 3L2.5 20h19z"/><path d="M12 10v4M12 17.5v.5"/>',
 "tool":'<path d="M14.5 6.5a4 4 0 0 1 5.6-3.6l-3 3 1.4 2.8 3.5-.7a4 4 0 0 1-5.2 4.5L7 22l-3-3 9.5-9.5z"/>',
 "pin":'<path d="M12 21s-7-5.5-7-11a7 7 0 1 1 14 0c0 5.5-7 11-7 11z"/><circle cx="12" cy="10" r="2.6"/>',
 "phone":'<path d="M5 4h4l2 5-2.5 1.5a12 12 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
 "doc":'<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 12l2 2 4-4M9 7h6"/>',
 "shield":'<path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
 "drop":'<path d="M12 3c3.5 4.2 6 7.6 6 10.5a6 6 0 1 1-12 0C6 10.6 8.5 7.2 12 3z"/>',
 "clock":'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
 "tag":'<path d="M3 12V4h8l9 9-8 8z"/><circle cx="8" cy="9" r="1.8"/>',
}
def icon(name,cls="sec-icon"):
    return ('<span class="%s" aria-hidden="true"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">%s</svg></span>' % (cls,ICONS[name]))
def trust_chips(place="Highland, MI and nearby towns"):
    return ('<ul class="trust-chips"><li>Free referral service</li><li>No cost to call</li>'
            '<li>Free quote conversation</li><li>%s</li></ul>' % esc(place))
def page_hero(eyebrow,h1,intro_html,ikey,place="Highland, MI and nearby towns"):
    return f'''<section class="page-hero"><div class="wrap hero-split"><div class="hero-copy">
<p class="eyebrow">{esc(eyebrow)}</p><h1>{esc(h1)}</h1><div class="hero-intro">{intro_html}</div>
<div class="cta-row"><a class="btn btn-lg" href="{TEL}">Call {PHONE} for a free quote</a><a class="btn btn-ghost btn-lg" href="/contact">Request a callback</a></div>
{trust_chips(place)}
<p class="disclosure">{DISCLOSURE}</p></div>
<figure class="hero-figure">{img(ikey,"photo hero-photo",eager=True)}
<figcaption class="hero-phone-chip"><a href="{TEL}">{icon("phone","chip-icon")} Call {PHONE}</a><span>Free referral service, no cost to call</span></figcaption>
</figure></div></section>'''
def sidebar(quick_title,quick_links_html):
    areas="".join('<li><a href="/service-areas/%s">Plumber in %s, MI</a></li>' % (l["slug"],esc(l["name"])) for l in LOCATIONS)
    return f'''<aside class="sidebar" aria-label="Quick actions and links">
<div class="side-cta"><p class="eyebrow eyebrow-red">Free quote</p><h2>Talk through the project</h2>
<p>Call for a free quote conversation and a free estimate discussion with an independent contractor. Availability varies by contractor and area.</p>
<a class="btn btn-lg side-call" href="{TEL}">Call {PHONE}</a>
<a class="btn btn-ghost side-callback" href="/contact">Request a callback</a>
<p class="side-note">Free referral service. No cost to call. Independent contractors perform all work.</p></div>
<nav class="side-card" aria-label="{esc(quick_title)}"><h2>{esc(quick_title)}</h2><ul class="side-links">{quick_links_html}</ul></nav>
<nav class="side-card" aria-label="Service areas"><h2>Service areas</h2><ul class="side-links"><li><a href="/">Plumber in Highland, MI</a></li>{areas}<li><a href="/service-areas">All service areas</a></li></ul></nav>
<div class="side-card side-verify">{icon("shield")}<h2>Verify before hiring</h2>
<p>Licence, insurance, permits and written scope come first. The hiring guide explains Michigan LARA lookup and permit checks step by step.</p>
<p><a class="side-guide-link" href="/hiring-guide">Read the hiring guide</a></p></div>
</aside>'''
def layout_open(): return '<section class="section content-band"><div class="wrap layout"><div class="main-col">'
def layout_close(side_html): return '</div>' + side_html + '</div></section>'
def checklist(items):
    return '<ul class="check-grid">' + "".join('<li>%s<span>%s</span></li>' % (icon("check","check-icon"),esc(i)) for i in items) + '</ul>'
def cause_cards(items):
    return '<div class="cause-grid">' + "".join('<div class="cause-card">%s<p>%s</p></div>' % (icon("alert","cause-icon"),esc(i)) for i in items) + '</div>'
def timeline(items):
    return '<ol class="timeline">' + "".join('<li><span class="tl-num">%d</span><div><p>%s</p></div></li>' % (i+1,esc(t)) for i,t in enumerate(items)) + '</ol>'
def figure_block(ikey,caption):
    return f'<figure class="content-figure">{img(ikey,"photo")}<figcaption>{esc(caption)} Photo illustrative.</figcaption></figure>'
SECOND_IMAGE={"emergency-plumber":"hero","burst-pipe-repair":"outdoor","drain-cleaning":"sump",
 "camera-inspection":"drain","main-drain-line-repair":"copper","water-heater-repair":"bathroom",
 "water-heater-installation":"tankless","tankless-water-heater":"well","leak-detection":"copper",
 "pipe-repair-and-repiping":"leakimg","toilet-repair-and-installation":"bathroom",
 "faucets-sinks-and-showers":"toilet","garbage-disposal":"bathroom","sump-pump":"drain",
 "well-pump-and-pressure-tank":"lake","water-softener-and-filtration":"well",
 "water-line-repair":"lake","water-pressure-problems":"well","backflow-prevention":"outdoor",
 "gas-line-services":"tankless","outdoor-and-seasonal-plumbing":"lake"}
def second_image(slug,hero_key):
    k=SECOND_IMAGE.get(slug,"lake")
    return k if k!=hero_key else "hero"
def map_section(town,zips="48356 and 48357"):
    q=town.replace(" ","+")+"%2C+MI"
    return f'''<section class="section map-band"><div class="wrap">
<div class="sec-head"><p class="eyebrow">Service area map</p><h2>Plumber referrals in {esc(town)}, MI</h2>
<p class="sec-sub">{esc(town)}, Michigan ({esc(zips)}). Availability varies by independent contractor and exact address, so calling {PHONE} to check the ZIP code is the practical next step.</p></div>
<div class="map-frame"><iframe src="https://www.google.com/maps?q={q}&output=embed" title="Map of {esc(town)}, Michigan" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>
<div class="map-caption"><p>{icon("pin","chip-icon")} <strong>{esc(town)}, MI</strong> <span>ZIP codes {esc(zips)}</span></p>
<a class="btn" href="{TEL}">Call {PHONE} for a free quote</a></div>
<p class="disclosure">{DISCLOSURE}</p>
</div></section>'''
WHY_POINTS=[
 ("Highland-focused local knowledge","Wells, septic systems, lake homes, crawl spaces and frozen pipes are everyday Highland plumbing realities. The guides and hiring checks on this site are written for those conditions."),
 ("Transparent connection-service model","The model is stated plainly: independent contractors perform all work. This free referral service does not pretend to be a plumbing company, and no invented reviews or ratings appear on this site."),
 ("Licence, insurance & permit guidance","Homeowners learn how to verify a Michigan licence through LARA, check insurance, and confirm Highland Township permits before anyone starts."),
 ("One call to talk it through","Call (248) 607-7949 for a free quote conversation, describe the problem and ZIP code, and check contractor availability for the project. There is no cost to call."),
 ("Clear written-scope advice","Scope, materials, timeline, payment schedule and warranty terms in writing, before work begins, not after."),
 ("Highland + nearby towns","Highland is the primary focus, with White Lake, Milford, Commerce Township, Hartland, Holly, Waterford, Davisburg, Fenton and Wixom pages linked on this site. Availability varies by contractor."),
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
                '<div class="sec-head"><p class="eyebrow">Why homeowners start here</p><h2>Why Homeowners Start With This Free Referral Service</h2></div>'
                '<div class="why-mini-grid">%s</div>'
                '<p class="why-strip-cta"><a class="btn btn-outline" href="/#why-start-here">More reasons homeowners start here</a> '
                '<a class="btn" href="%s">Call %s</a></p></div></section>' % (cards,TEL,PHONE))
    cards="".join('<div class="card why-card">%s<h3>%s</h3><p>%s</p></div>' % (why_icon(i),esc(t),esc(d))
                  for i,(t,d) in enumerate(WHY_POINTS))
    return ('<section class="section alt why-band" id="why-start-here"><div class="wrap">'
            '<div class="sec-head"><p class="eyebrow">Why homeowners start here</p><h2>Why Homeowners Start With This Free Referral Service</h2>'
            '<p class="sec-sub">A Highland-first connection service built around wells, septic systems, lake homes and frozen-pipe country, honest about the referral role and about the work independent contractors perform.</p></div>'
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
    return {"@type":"Organization","@id":BASE+"/#organization","name":BRAND,"url":BASE+"/",
      "logo":{"@type":"ImageObject","url":BASE+"/favicon.ppm","width":192,"height":192},
      "telephone":"+1-248-607-7949",
      "description":"Free referral service helping Highland, Michigan homeowners connect with independent plumbing contractors. No cost to call. Independent contractors perform and manage all work.",
      "areaServed":[{"@type":"City","name":a} for a in AREAS]}
def schema_graph(path,title,desc,extra=None,faqs=None,crumbs=None):
    g=[org()]
    if path=="/":
        g.append({"@type":"WebSite","@id":BASE+"/#website","url":BASE+"/","name":BRAND,
                  "alternateName":["Pro Plumbers","plumbinghighland.com"],
                  "publisher":{"@id":BASE+"/#organization"}})
    g.append({"@type":"WebPage","@id":BASE+path+"#webpage","url":BASE+path,"name":title,"description":desc,"isPartOf":{"@id":BASE+"/#website"},"about":{"@id":BASE+"/#organization"}})
    if crumbs:
        g.append({"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":BASE+u} for i,(n,u) in enumerate(crumbs)]})
    if extra: g += extra if isinstance(extra,list) else [extra]
    if faqs:
        g.append({"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs]})
    return json.dumps({"@context":"https://schema.org","@graph":g},indent=1)

def header():
    # Hover/focus dropdowns: Services (all 21), Service Areas (Highland + 9
    # towns), Resources (7 guides + hiring guide + FAQs), About (policies).
    svc="".join('<li><a href="/services/%s">%s</a></li>' % (x["slug"],esc(x["name"])) for x in SERVICES)
    areas='<li><a href="/">Plumber in Highland, MI</a></li>'+"".join(
        '<li><a href="/service-areas/%s">Plumber in %s, MI</a></li>' % (l["slug"],esc(l["name"])) for l in LOCATIONS)
    guides="".join('<li><a href="/resources/%s">%s</a></li>' % (g[0],esc(g[1])) for g in GUIDES)
    def drop(label,url,items,cls=""):
        return ('<div class="nav-item has-drop"><a class="nav-link" href="%s" aria-haspopup="true">%s'
                '<span class="caret" aria-hidden="true"></span></a>'
                '<div class="dropdown %s"><ul>%s</ul></div></div>' % (url,label,cls,items))
    links=(drop("Services","/services",svc,"dropdown-wide")
      +drop("Service Areas","/service-areas",areas)
      +drop("Resources","/resources",guides+'<li><a href="/hiring-guide">Hiring guide</a></li><li><a href="/faq">FAQs</a></li>')
      +'<div class="nav-item"><a class="nav-link" href="/hiring-guide">Hiring Guide</a></div>'
      +drop("About","/about",'<li><a href="/about">About this service</a></li><li><a href="/faq">FAQs</a></li>'
            '<li><a href="/editorial-policy">Editorial policy</a></li>'
            '<li><a href="/review-testimonial-policy">Review &amp; testimonial policy</a></li>'
            '<li><a href="/privacy-policy">Privacy policy</a></li><li><a href="/terms">Terms</a></li>'
            '<li><a href="/disclaimer">Disclaimer</a></li>')
      +'<div class="nav-item"><a class="nav-link" href="/contact">Contact</a></div>')
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap header-in">
<a class="brand" href="/" aria-label="Pro Plumbers Highland home"><svg width="38" height="38" viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="11" fill="#f97316"/><path fill-rule="evenodd" fill="#fff" d="M14 38V10h12a9 9 0 0 1 0 18h-6v10zM20 15.5h5a3.5 3.5 0 0 1 0 7h-5z"/><circle cx="34" cy="34" r="3.2" fill="#0a2540"/></svg><span>Pro Plumbers <strong>Highland</strong><small>Free referral service</small></span></a>
<button class="nav-toggle" id="nav-toggle" aria-expanded="false" aria-controls="main-nav" aria-label="Open menu"><span></span><span></span><span></span></button>
<nav aria-label="Main navigation" id="main-nav">{links}</nav>
<a class="btn btn-call" href="{TEL}">Call {PHONE}</a>
</div></header>'''
def footer():
    svc_items=['<li><a href="/services/%s">%s</a></li>' % (x["slug"],esc(x["name"])) for x in SERVICES]
    svc1="".join(svc_items[:11]); svc2="".join(svc_items[11:])
    locs="".join('<li><a href="/service-areas/%s">Plumber in %s, MI</a></li>' % (l["slug"],esc(l["name"])) for l in LOCATIONS)
    parts=[]
    parts.append('<footer class="site-footer"><div class="wrap foot-grid">')
    parts.append('<div><p class="foot-brand">Pro Plumbers Highland</p><p>%s</p>' % DISCLOSURE)
    parts.append('<p><a class="foot-phone" href="%s">%s</a><br>Call to check availability in Highland, MI (48356, 48357) and nearby communities.</p>' % (TEL,PHONE))
    parts.append('<p class="microcopy">Photos on this site are illustrative and do not depict specific contractors or jobs.</p></div>')
    parts.append('<div><h2>All plumbing services</h2><ul>%s</ul></div>' % svc1)
    parts.append('<div><h2>More services</h2><ul>%s</ul></div>' % svc2)
    parts.append('<div><h2>Service areas</h2><ul><li><a href="/">Plumber in Highland, MI</a></li>%s<li><a href="/service-areas">All service areas</a></li></ul></div>' % locs)
    parts.append('<div><h2>Trust and policies</h2><ul>'
      '<li><a href="/about">About this service</a></li><li><a href="/contact">Contact</a></li>'
      '<li><a href="/faq">FAQs</a></li><li><a href="/resources">Resources</a></li>'
      '<li><a href="/hiring-guide">Hiring guide</a></li>'
      '<li><a href="/editorial-policy">Editorial policy</a></li>'
      '<li><a href="/review-testimonial-policy">Review &amp; testimonial policy</a></li>'
      '<li><a href="/privacy-policy">Privacy policy</a></li>'
      '<li><a href="/terms">Terms</a></li><li><a href="/disclaimer">Disclaimer</a></li></ul></div>')
    parts.append('</div><div class="wrap foot-base"><p>\u00a9 2026 Pro Plumbers Highland. A connection service, independent contractors perform all work. Availability varies by contractor and area.</p></div></footer>')
    parts.append('<div class="sticky-call"><a href="%s">Call %s</a><a href="/contact">Request a callback</a></div>' % (TEL,PHONE))
    parts.append('<div class="popup" id="call-popup" role="dialog" aria-modal="false" aria-labelledby="popup-title" hidden>')
    parts.append('<button class="popup-close" id="popup-close" aria-label="Close popup">\u00d7</button>')
    parts.append('<p class="eyebrow">Plumbing problem in Highland?</p><h2 id="popup-title">Talk through your project</h2>')
    parts.append('<p>Call <a href="%s"><strong>%s</strong></a> for a free quote and to check availability. %s</p>' % (TEL,PHONE,DISCLOSURE))
    parts.append('<a class="btn" href="%s">Call %s</a></div>' % (TEL,PHONE))
    parts.append('<script src="/assets/site.js?v=%s" defer></script>' % ASSET_VERSION)
    return "\n".join(parts)
FOOTER_SERVICES=[("emergency-plumber","Emergency plumber"),("drain-cleaning","Drain cleaning"),("water-heater-repair","Water heater repair"),("burst-pipe-repair","Burst pipe repair"),("sump-pump","Sump pumps"),("well-pump-and-pressure-tank","Well pump & pressure tank"),("leak-detection","Leak detection"),("gas-line-services","Gas line services")]
def cta(heading="Have a plumbing project in Highland?"):
    return f'''<section class="cta-band"><div class="wrap"><h2>{heading}</h2>
<p class="cta-sub">Call for a free estimate conversation and to check availability, or request a callback and describe the project. This is a free referral service with no cost to call.</p><div class="cta-row cta-center"><a class="btn btn-lg" href="{TEL}">Call {PHONE} for a free quote</a><a class="btn btn-ghost btn-lg" href="/contact">Request a callback</a></div>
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
<p class="full microcopy">By submitting, you agree that your details may be shared with independent plumbing contractors who may contact you about your project, including by phone or text. Message and data rates may apply. See the <a href="/privacy-policy">privacy policy</a>. {DISCLOSURE}</p>
<button class="btn full" type="submit">Request a callback for a free quote</button>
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
<link rel="canonical" href="{canonical}"><link rel="icon" href="/favicon.ppm" type="image/x-portable-pixmap" sizes="192x192"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/favicon.ppm"><link rel="manifest" href="/site.webmanifest">
<meta property="og:type" content="{ogtype}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(meta)}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="Pro Plumbers Highland"><meta name="application-name" content="Pro Plumbers Highland"><meta property="og:image" content="{BASE}{IMAGES[og_image][0]}"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/assets/style.css?v={ASSET_VERSION}">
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
.brand{display:flex;gap:10px;align-items:center;color:#fff;text-decoration:none;font-size:clamp(1.02rem,2.3vw,1.3rem);line-height:1.1;white-space:nowrap}.brand svg{flex:none}.brand strong{color:var(--orange)}.brand small{display:block;font-size:.72rem;letter-spacing:.12em;text-transform:uppercase;color:#c7d6e6}
nav[aria-label='Main navigation']{display:flex;gap:20px;margin-left:auto}nav[aria-label='Main navigation'] a{color:#e8f0f8;text-decoration:none;font-weight:600}nav[aria-label='Main navigation'] a:hover{color:#ffb27a}
.btn{display:inline-block;background:var(--orange);color:#fff!important;text-decoration:none;font-weight:800;padding:13px 22px;border-radius:999px;border:0;cursor:pointer;font-size:1rem}.btn:hover{background:var(--copper)}
.btn-ghost{background:transparent;border:2px solid #fff}
.btn-call{white-space:nowrap;padding:11px 20px;box-shadow:0 8px 20px rgba(249,115,22,.35)}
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
/* Why homeowners start here */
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

/* ===== Design v3: service-page UI/UX ===== */
.wrap{max-width:1240px}
body{font-size:17px}
h2{letter-spacing:-.01em}
.main-col h2{font-size:clamp(1.45rem,2.6vw,1.9rem);margin:0 0 14px;padding-top:8px}
.main-col h3{color:var(--navy);font-size:1.15rem;margin:26px 0 8px}
.main-col p{color:#2c3a46}
.breadcrumbs{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.breadcrumbs a{background:#eef3f8;border:1px solid var(--line);border-radius:999px;padding:4px 13px;text-decoration:none;font-weight:700;font-size:.88rem}
.breadcrumbs span[aria-current]{font-weight:700;color:var(--navy)}
/* split hero */
.page-hero{background:radial-gradient(900px 420px at 88% -80px,rgba(249,115,22,.34),transparent 60%),linear-gradient(135deg,#071a2e,var(--navy) 55%,var(--navy2));padding:58px 0 64px;overflow:hidden}
.hero-split{display:grid;grid-template-columns:1.02fr .98fr;gap:44px;align-items:center}
.hero-copy h1{margin:.15em 0 .35em}
.hero-intro p{font-size:1.12rem;color:#dbe8f5;margin:0}
.hero-intro a{color:#ffb27a}
.trust-chips{list-style:none;display:flex;flex-wrap:wrap;gap:9px;padding:0;margin:0 0 20px}
.trust-chips li{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.35);color:#fff;font-weight:800;font-size:.86rem;padding:7px 14px;border-radius:999px}
.hero-figure{position:relative;margin:0}
.hero-figure .hero-photo{aspect-ratio:4/3;object-fit:cover;object-position:center 32%;border-radius:22px;box-shadow:0 30px 70px rgba(0,0,0,.42);border:1px solid rgba(255,255,255,.22)}
.hero-phone-chip{position:absolute;left:18px;bottom:18px;display:flex;flex-direction:column;gap:2px;background:rgba(7,26,46,.92);border:1px solid rgba(255,255,255,.25);border-radius:16px;padding:13px 18px;box-shadow:0 16px 40px rgba(0,0,0,.35)}
.hero-phone-chip a{color:#fff;text-decoration:none;font-weight:900;font-size:1.12rem;display:flex;align-items:center;gap:9px}
.hero-phone-chip span{color:#c7d6e6;font-size:.82rem;font-weight:700}
.chip-icon{display:inline-flex;color:var(--orange)}
.hero .hero-figure .hero-photo{aspect-ratio:16/10}
/* layout + sidebar */
.content-band{background:linear-gradient(180deg,#fff,#f7fafc)}
.layout{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:44px;align-items:start}
.main-col{min-width:0}
.sidebar{position:sticky;top:96px;display:flex;flex-direction:column;gap:20px}
.side-cta{background:linear-gradient(150deg,var(--navy) 20%,var(--navy2) 70%,#7a2d0c 145%);color:#fff;border-radius:20px;padding:28px 24px;box-shadow:0 20px 46px rgba(10,37,64,.28)}
.side-cta h2{color:#fff;font-size:1.45rem;margin:4px 0 10px}
.side-cta p{color:#dbe8f5;margin:0 0 16px}
.side-call{display:block;text-align:center;margin-bottom:12px}
.side-callback{display:block;text-align:center}
.side-note{font-size:.88rem;color:#b9cbdd!important;margin:16px 0 0!important}
.side-card{background:#fff;border:1px solid var(--line);border-radius:18px;padding:24px;box-shadow:0 8px 26px rgba(10,37,64,.07)}
.side-card h2{font-size:1.08rem;margin:0 0 14px;padding-bottom:10px;border-bottom:3px solid var(--orange);display:inline-block}
.side-links{list-style:none;padding:0;margin:0}
.side-links li{border-bottom:1px solid #edf2f6}
.side-links li:last-child{border-bottom:0}
.side-links a{display:block;padding:9px 4px;text-decoration:none;font-weight:700;color:var(--navy2)}
.side-links a:hover{color:var(--copper);padding-left:9px}
.side-links a{transition:padding .15s ease,color .15s ease}
.side-verify .sec-icon{margin-bottom:12px}
.side-verify p{color:var(--muted);margin:0 0 12px}
.side-guide-link{font-weight:900;text-decoration:none}
.sec-icon{display:inline-flex;flex:none;align-items:center;justify-content:center;width:46px;height:46px;border-radius:14px;color:#fff;background:linear-gradient(135deg,var(--orange),var(--copper));box-shadow:0 8px 20px rgba(249,115,22,.32);line-height:0;vertical-align:middle}
.sec-icon svg,.check-icon svg,.cause-icon svg{display:block;flex:none}
/* content blocks */
.block-card{background:#fff;border:1px solid var(--line);border-radius:20px;padding:28px 30px;margin:0 0 22px;box-shadow:0 8px 28px rgba(10,37,64,.06)}
.block-card>h2{display:flex;align-items:center;gap:14px;margin:0 0 16px;padding-top:0;line-height:1.2}
.block-card>h2 .sec-icon{flex:none}
.block-card h3{margin:22px 0 8px}
.block-card>p{margin:0 0 14px}
.block-card>*:last-child{margin-bottom:0}
.callout{background:linear-gradient(135deg,#fff7ed,#ffedd5);border:1px solid #fed7aa;border-left:6px solid var(--orange);border-radius:16px;padding:24px 26px;margin:0 0 22px}
.callout h2,.callout h3{margin-top:0}
.check-grid{list-style:none;padding:0;margin:16px 0 4px;display:grid;grid-template-columns:1fr 1fr;gap:12px}
.check-grid li::marker,.trust-chips li::marker,.link-cloud li::marker,.side-links li::marker{content:none}
.check-grid li{display:flex;gap:11px;align-items:flex-start;background:#f6f9fc;border:1px solid #e2ecf4;border-radius:14px;padding:14px 15px;font-weight:600;color:#24333f;line-height:1.5;margin:0}
.check-icon{display:inline-flex;flex:none;width:27px;height:27px;align-items:center;justify-content:center;border-radius:50%;background:#e8f6ec;color:#15803d;margin-top:1px}
.cause-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:16px 0 4px}
.cause-card{display:flex;gap:12px;align-items:flex-start;background:#fff;border:1px solid var(--line);border-top:4px solid var(--navy2);border-radius:14px;padding:16px;box-shadow:0 5px 18px rgba(10,37,64,.05);line-height:1.5}
.cause-card p{margin:0;font-weight:600;color:#24333f}
.cause-icon{display:inline-flex;flex:none;width:34px;height:34px;align-items:center;justify-content:center;border-radius:10px;background:#fff1e6;color:var(--copper)}
.timeline{list-style:none;list-style-type:none;padding:0;margin:18px 0 2px;position:relative}
.timeline::before{content:"";position:absolute;left:21px;top:22px;bottom:22px;border-left:3px dashed #c3d3e2}
.timeline li{position:relative;display:flex;align-items:flex-start;gap:16px;padding:0 0 18px;margin:0;list-style:none}
.timeline li::marker{content:none}
.timeline li:last-child{padding-bottom:2px}
.timeline li>div{flex:1;min-width:0;padding-top:10px}
.tl-num{position:relative;z-index:1;flex:0 0 44px;width:44px;height:44px;border-radius:50%;background:linear-gradient(135deg,var(--orange),var(--copper));color:#fff;font-weight:900;font-size:1.1rem;line-height:1;display:inline-flex;align-items:center;justify-content:center;box-shadow:0 8px 20px rgba(249,115,22,.35)}
.timeline p{margin:0;font-weight:600;color:#24333f;line-height:1.55}
.cost-grid{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:16px}
.cost-card{background:#f6f9fc;border:1px solid #e2ecf4;border-radius:16px;padding:20px}
.cost-card h3{margin:12px 0 8px}
.cost-card p{margin:0;color:var(--muted)}
.q-grid{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:16px}
.q-card{background:#fff;border:1px solid var(--line);border-left:6px solid var(--navy2);border-radius:16px;padding:20px;box-shadow:0 5px 18px rgba(10,37,64,.05)}
.q-card h3{margin:0 0 8px}
.q-card p{margin:0;color:var(--muted)}
.content-figure{margin:6px 0 22px;border-radius:20px;overflow:hidden;box-shadow:0 18px 44px rgba(10,37,64,.16);background:#fff;border:1px solid var(--line)}
.content-figure img{aspect-ratio:16/8;object-fit:cover;object-position:center 32%;border-radius:0}
.content-figure figcaption{padding:13px 18px;color:var(--muted);font-size:.92rem;font-weight:600}
/* pill links */
.link-cloud{columns:auto;display:flex;flex-wrap:wrap;gap:10px;list-style:none;padding:0;margin:16px 0 8px}
.link-cloud li{margin:0}
.link-cloud a{display:inline-block;background:#fff;border:1.5px solid #c9d9e8;color:var(--navy2);font-weight:800;text-decoration:none;border-radius:999px;padding:9px 16px;font-size:.94rem;transition:background .15s ease,color .15s ease,border-color .15s ease,transform .15s ease}
.link-cloud a:hover{background:var(--navy);border-color:var(--navy);color:#fff;transform:translateY(-2px)}
/* map */
.map-band{background:linear-gradient(180deg,#eef3f8,#f8fafc)}
.map-frame{border-radius:22px;overflow:hidden;border:1px solid var(--line);box-shadow:0 22px 52px rgba(10,37,64,.16);background:#dbe4ec}
.map-frame iframe{display:block;width:100%;height:420px;border:0}
.map-caption{display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between;margin-top:20px}
.map-caption p{display:flex;align-items:center;gap:9px;margin:0;font-size:1.05rem;color:var(--navy)}
.map-caption span{color:var(--muted);font-weight:700}
.map-band .disclosure{margin-top:20px;background:rgba(249,115,22,.12);color:#5b3a1e}
/* disclosure overlap fix */
.disclosure{position:static;line-height:1.6;overflow:visible;overflow-wrap:break-word}
.cta-band .disclosure{margin-top:26px}
.cta-band{padding-bottom:84px}
.faq-band .wrap{max-width:920px}
@media(max-width:1020px){
 .layout{grid-template-columns:1fr}
 .sidebar{position:static;order:2}
 .hero-split{grid-template-columns:1fr;gap:30px}
 .hero-figure .hero-photo{aspect-ratio:16/10}
}
@media(max-width:640px){
 body{font-size:16px}
 .header-in{gap:12px}.brand{font-size:.98rem}.brand svg{width:30px;height:30px}.btn-call{padding:9px 13px;font-size:.88rem}
 .check-grid,.cause-grid,.cost-grid,.q-grid{grid-template-columns:1fr}
 .block-card{padding:22px 18px}
 .map-frame iframe{height:320px}
 .hero-phone-chip{left:12px;bottom:12px;right:12px}
 .page-hero{padding:42px 0 48px}
}
@media(prefers-reduced-motion:reduce){.link-cloud a,.side-links a{transition:none}}
/* main navigation dropdowns (hover + keyboard focus) */
nav[aria-label='Main navigation']{align-items:center}
.nav-item{position:relative}
.nav-link{display:inline-flex;align-items:center;gap:5px;padding:10px 2px}
.caret{width:0;height:0;border-left:5px solid transparent;border-right:5px solid transparent;border-top:6px solid #ffb27a;transition:transform .15s ease}
.has-drop:hover .caret,.has-drop:focus-within .caret{transform:rotate(180deg)}
.dropdown{position:absolute;top:100%;left:50%;transform:translate(-50%,8px);min-width:280px;background:#fff;border-radius:14px;box-shadow:0 24px 54px rgba(4,20,38,.32);padding:10px;opacity:0;visibility:hidden;transition:opacity .16s ease,transform .16s ease,visibility .16s;z-index:70}
.dropdown::before{content:"";position:absolute;top:-14px;left:0;right:0;height:14px}
.has-drop:hover .dropdown,.has-drop:focus-within .dropdown{opacity:1;visibility:visible;transform:translate(-50%,0)}
.dropdown ul{list-style:none;margin:0;padding:0}
.dropdown a{display:block;color:var(--navy)!important;font-weight:700;font-size:.95rem;padding:8px 12px;border-radius:9px;line-height:1.35}
.dropdown a:hover,.dropdown a:focus-visible{background:#eef3f8;color:var(--copper)!important}
.dropdown-wide{min-width:640px}
.dropdown-wide ul{display:grid;grid-template-columns:repeat(3,1fr);gap:2px 8px}
.nav-toggle{display:none;background:transparent;border:2px solid rgba(255,255,255,.45);border-radius:10px;padding:9px 10px;cursor:pointer;margin-left:auto}
.nav-toggle span{display:block;width:22px;height:3px;background:#fff;border-radius:2px;margin:4px 0}
@media(max-width:1100px){.dropdown-wide{min-width:520px}.dropdown-wide ul{grid-template-columns:repeat(2,1fr)}}
@media(max-width:900px){
 .nav-toggle{display:block}
 .btn-call{margin-left:0}
 nav[aria-label='Main navigation']{display:none;position:absolute;top:100%;left:0;right:0;background:var(--navy);flex-direction:column;align-items:stretch;gap:0;padding:8px 20px 18px;max-height:calc(100vh - 70px);overflow-y:auto;box-shadow:0 24px 40px rgba(4,20,38,.35)}
 .site-header.nav-open nav[aria-label='Main navigation']{display:flex}
 .nav-link{display:flex;width:100%;padding:12px 2px;font-size:1.05rem}
 .dropdown{position:static;transform:none;opacity:1;visibility:visible;min-width:0;background:rgba(255,255,255,.06);box-shadow:none;padding:4px 0 10px 14px;border-radius:10px;margin-bottom:6px}
 .dropdown::before{display:none}
 .dropdown a{color:#dbe8f5!important;padding:6px 10px;font-size:.94rem}
 .dropdown-wide{min-width:0}
 .dropdown-wide ul{grid-template-columns:1fr 1fr}
 .caret{display:none}
}
@media(max-width:640px){.dropdown-wide ul{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){.dropdown,.caret{transition:none}}

"""
JS=r"""
// CONFIG: set this to the confirmed lead destination endpoint before launch.
// While empty, the form must NOT fake success; it directs people to call instead.
const LEAD_FORM_ENDPOINT = "";
document.addEventListener('DOMContentLoaded',()=>{
  const toggle=document.getElementById('nav-toggle');
  if(toggle){toggle.addEventListener('click',()=>{
    const header=toggle.closest('.site-header');
    const open=header.classList.toggle('nav-open');
    toggle.setAttribute('aria-expanded',open?'true':'false');
    toggle.setAttribute('aria-label',open?'Close menu':'Open menu');
  });}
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
FAVICON=('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect width="48" height="48" rx="11" fill="#0a2540"/>'
 '<circle cx="24" cy="24" r="20" fill="#103a63"/>'
 '<path fill-rule="evenodd" fill="#f97316" d="M14 38V10h12a9 9 0 0 1 0 18h-6v10zM20 15.5h5a3.5 3.5 0 0 1 0 7h-5z"/>'
 '<circle cx="34" cy="34" r="3.2" fill="#ffffff"/></svg>')

# Google Search favicon: SVG is not a supported favicon format there, so also
# ship an ASCII P3 PPM (supported, and UTF-8 text so GitHub snapshot pushes
# carry it). Design: navy square, lighter navy disc, bold orange letter P,
# white dot. Drawn programmatically with 4x4 supersampling for smooth edges;
# bold shapes stay recognisable at 48px and 16px.
def _favicon_pixel(x,y):
    # x,y in 0..192 space; returns (r,g,b)
    navy=(10,37,64); disc=(16,58,99); orange=(249,115,22); white=(255,255,255)
    col=navy
    if (x-96)**2+(y-96)**2 <= 82**2: col=disc
    # Letter P: vertical stem + elliptical bowl ring
    in_stem = 54 <= x <= 86 and 38 <= y <= 154
    bowl_outer = ((x-98)/44)**2 + ((y-72)/36)**2 <= 1 and x >= 54
    bowl_hole = ((x-100)/21)**2 + ((y-72)/16)**2 <= 1
    if in_stem or (bowl_outer and not bowl_hole): col=orange
    if (x-136)**2+(y-136)**2 <= 13**2: col=white
    return col
def favicon_pixels(size=192):
    rows=[]
    for py in range(size):
        row=[]
        for px in range(size):
            acc=[0,0,0]
            for sy in range(4):
                for sx in range(4):
                    c=_favicon_pixel((px+(sx+0.5)/4)*192/size,(py+(sy+0.5)/4)*192/size)
                    for i in range(3): acc[i]+=c[i]
            row.append(tuple(round(v/16) for v in acc))
        rows.append(row)
    return rows
def write_favicon_ppm(path,size=192):
    lines=["P3",f"{size} {size}","255"]
    for row in favicon_pixels(size):
        lines.append(" ".join(f"{r} {g} {b}" for r,g,b in row))
    path.write_text("\n".join(lines)+"\n")
WEBMANIFEST=json.dumps({
  "name":"Pro Plumbers Highland","short_name":"Pro Plumbers",
  "start_url":"/","display":"standalone",
  "background_color":"#0a2540","theme_color":"#0a2540",
  "icons":[
    {"src":"/favicon.ppm","sizes":"192x192","type":"image/x-portable-pixmap","purpose":"any"},
    {"src":"/favicon.svg","sizes":"any","type":"image/svg+xml","purpose":"any"}]},indent=2)+"\n"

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
[("What is the first step during a major leak?","Shut off the main water valve, keep clear of wet electrical areas, and call 911 if anyone is in danger. Then call (248) 607-7949 to check contractor availability."),
("How fast can an independent contractor arrive?","Availability varies by independent contractor, time of day and area. Call to check availability and ask the contractor directly what arrival window can be committed to in writing."),
("Is Pro Plumbers Highland the company that will do the repair?","No. Pro Plumbers Highland is a connection service. Independent contractors perform and manage all work, and you should verify their licence and insurance before hiring.")],
["burst-pipe-repair","leak-detection","drain-cleaning"]),
S("burst-pipe-repair","Burst Pipe & Frozen Pipe Repair","Emergency plumbing",
"A burst pipe can release a damaging amount of water in minutes, and in Highland the usual culprit is freezing: pipes in crawl spaces, exterior walls, unheated garages and seasonal lake homes are exposed when temperatures drop and wind finds gaps in insulation. Call (248) 607-7949 to connect with an independent contractor who repairs burst and frozen pipes, and ask what they can do to prevent a repeat.",
["No water, or only a trickle, at one fixture on a cold morning","Frost or bulging on a visible pipe, or a pipe that feels unusually cold","Water stains, bubbling paint or a musty smell after a thaw","A sudden drop in well pressure or a pump that runs constantly","Hissing behind a wall or under a floor"],
["Water expanding as it freezes inside an uninsulated or poorly insulated pipe","Hose bibs left connected to garden hoses over winter","Seasonal homes left unheated, or heat turned too low between visits","Old galvanised or thin-wall pipe weakened by corrosion"],
["Shut off the main valve and open faucets to drain the line; never use an open flame to thaw a pipe.","A contractor locates the split, cuts out the damaged section and replaces it with suitable material.","Ask about insulating, relocating or heat-tracing the vulnerable run, and about frost-free hose bibs.","Check nearby pipes for freeze damage before walls are closed up."],
"A short repair suits a single split in otherwise sound pipe. Repeated bursts, widespread corrosion or a vulnerable routing may justify replacing a longer run or repiping. Cost factors include access (finished wall vs open basement), pipe material and length, and any drying or restoration handled by others.",
"Many Highland homes sit on larger, wooded lots where wind exposure and long service runs matter, and lake cottages converted to year-round use often have plumbing routed through spaces never meant to stay warm. Tell the contractor if the home is seasonal, on a well, or has a crawl space.",
[("Can a frozen pipe be thawed without a contractor?","You can try gentle warmth from a hair dryer on an accessible pipe with the faucet open, but never an open flame. If you cannot find the freeze, or a pipe has already split, shut off the water and call (248) 607-7949."),
("Will my well pump be damaged by a burst pipe?","A pump running continuously against a major leak can overheat or lose prime. Shutting off the main valve and, if needed, power to the pump protects it, ask the contractor to check the pressure tank and switch after repair."),
("How can frozen pipes be prevented from happening again?","Insulation, sealing air leaks, frost-free hose bibs, disconnecting hoses, and keeping heat on in seasonal homes all help. See the frozen-pipe prevention guide in Resources.")],
["emergency-plumber","pipe-repair-and-repiping","outdoor-and-seasonal-plumbing"]),
S("drain-cleaning","Drain Cleaning","Drains & main lines",
"Slow drains, gurgling fixtures and backups usually mean a partial blockage that will only get worse. Connect with an independent contractor who offers drain cleaning in Highland by calling (248) 607-7949, and be clear about whether the problem is one fixture, a branch line, or the main drain running to your septic tank, because each needs a different approach.",
["Water draining slowly from a sink, tub or shower","Gurgling sounds from drains or toilets when other fixtures run","Sewage odour near floor drains or the septic cleanout","Multiple fixtures backing up at once, suggesting a main-line problem","Recurring clogs in the same line despite plunging"],
["Grease, soap scum and hair building up in branch lines","Tree roots entering joints in the main drain line","Flushed items that should never enter a septic system","A sagging, cracked or collapsed section of pipe trapping debris"],
["A contractor confirms which line is blocked and whether the septic tank itself needs attention.","Mechanical augering clears most clogs; hydro-jetting may be offered for grease and root buildup where pipe condition allows.","Camera inspection can verify the line is clear and reveal damage worth repairing.","Ask what was found and what maintenance would prevent recurrence."],
"Cleaning suits a blockage in sound pipe. If cameras show roots, cracks or a collapsed section, repair or replacement of that section is the lasting fix. Cost depends on access points, line length, method used and whether excavation is needed, ask for the scope in writing.",
"Many Highland homes rely on septic systems rather than a municipal sewer, so drain care is also septic care: what goes down the drain affects the tank and drain field. Distinguish drain clearing inside the house from septic tank pumping and septic system repair, different providers and permits may apply, with Oakland County Health Division overseeing septic matters.",
[("Will drain chemicals fix a clog?","Chemical cleaners rarely clear serious blockages, can damage pipes and septic biology, and should never be mixed. Mechanical clearing by a contractor is safer and more reliable."),
("How can a homeowner tell whether the septic tank is the problem, not the drain?","Backups at the lowest fixtures, odours outdoors and a tank overdue for pumping point toward the septic system. A contractor can check the cleanout to see where the blockage sits."),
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
("Is cleaning needed before a camera inspection?","Often yes, if the line is fully blocked. A contractor can advise after checking the cleanout."),
("Is a copy of the camera video available?","Ask before booking. A recording or written report helps you compare repair quotes.")],
["drain-cleaning","main-drain-line-repair","leak-detection"]),
S("main-drain-line-repair","Main Drain Line Repair & Replacement","Drains & main lines",
"The main drain line carries everything from your Highland home to the septic tank. When it cracks, sags or fills with roots, cleaning alone stops working. Call (248) 607-7949 to connect with an independent contractor who repairs or replaces main drain lines, and ask how they distinguish a drain-line problem from a septic tank or drain-field problem.",
["Backups at the lowest fixtures in the home","Camera footage showing cracks, roots or a collapsed section","Wet or unusually green areas over the line route","Sewage odour outdoors that persists after cleaning","An older home with original drain materials reaching end of life"],
["Root intrusion and joint separation","Ground movement, frost heave or poor bedding causing sags","Corrosion or deterioration of older pipe materials","Damage from excavation or heavy loads over the line"],
["Camera inspection and locating confirm where and what the defect is.","Options range from spot repair to replacing a section or the full run.","Permits, inspections and MISS DIG 811 locating are arranged as required.","Ask how the septic tank connection and cleanouts will be handled."],
"Spot repair fits a localised defect in otherwise sound pipe; full replacement suits widespread deterioration. Trenchless-type methods may be offered by some contractors where conditions allow, but excavation is sometimes the honest answer. Cost depends on depth, length, surface restoration and access.",
"Because many Highland properties use septic systems, 'sewer replacement' language from city marketing often does not match reality here. What matters is the line from house to tank, the tank itself, and the drain field, each with different providers and Oakland County permit considerations. Tight lake lots also mean setbacks from wells and water need care.",
[("Is this the same as septic system replacement?","No. The main drain line is the pipe from the house to the tank. Tank and drain-field work is separate and overseen through Oakland County Health Division processes."),
("Is a permit needed for drain line work?","Drain line replacement typically involves permits and inspections. Ask the contractor who obtains them and confirm with Highland Township before work starts."),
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
("When does repair make sense, and when is replacement better?","Age, tank condition and repair cost decide. Ask the contractor to explain the remaining-life case for each option in writing.")],
["water-heater-installation","tankless-water-heater","water-softener-and-filtration"]),
S("water-heater-installation","Water Heater Installation & Replacement","Water heaters",
"Replacing a water heater is a chance to size the unit correctly, address well-water scale, and bring venting, pressure control and safety devices up to current requirements. Call (248) 607-7949 to connect with an independent contractor who installs tank water heaters in Highland, and ask what is included beyond simply swapping the tank.",
["A tank leaking from the body or heavily corroded","Hot water that cannot keep up with household demand","A unit well beyond its expected service life","Repeated repairs in a short period","A remodel or added bathroom increasing demand"],
["Normal end-of-life tank corrosion, accelerated by hard water","Undersizing for a growing household or large soaking tub","Venting, gas supply or electrical capacity limiting options"],
["Sizing based on household demand, fuel type and recovery rate.","Removal of the old unit, new connections, expansion and pressure checks.","Permits and inspection arranged as required; gas work by appropriately credentialed contractors.","Ask about anode-rod and flushing maintenance for well water."],
"Tanks remain the straightforward choice for many homes; tankless suits some households with the right gas supply and water treatment. Cost depends on size, fuel, venting changes, location and code updates, compare written scopes, not just unit prices.",
"In Highland, seasonal and lake homes may need freeze protection, drain-down planning or different sizing than year-round houses. Well-water hardness should be part of the conversation, because scale is a leading reason heaters underperform here.",
[("How long does replacement usually take?","A like-for-like swap is often completed in one visit, but venting, gas or location changes extend it. Ask the contractor for a realistic schedule."),
("Is a permit needed for a water heater?","Typically yes, with inspection. Confirm who pulls the permit, be cautious if asked to pull it yourself for a contractor."),
("What size water heater does a home need?","It depends on occupants, fixtures and simultaneous use. A contractor should size from demand, not just match the old tank.")],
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
[("What are the signs of a hidden water leak?","In a well home, watch for pump cycling with no water use. Check under sinks, around the water heater and softener, and look for damp or musty areas."),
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
[("Which pipe material is the better choice?","Copper and PEX each have strengths depending on water chemistry, freeze exposure and access. Ask the contractor to explain the trade-offs for your home."),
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
("Should homeowners buy fixtures directly?","Ask first. Contractor-supplied fixtures usually carry clearer warranty responsibility.")],
["toilet-repair-and-installation","water-softener-and-filtration","garbage-disposal"]),
S("garbage-disposal","Garbage Disposal Repair & Installation","Fixtures",
"A jammed, leaking or humming garbage disposal quickly makes a kitchen unusable, and in septic homes, disposal use deserves extra thought. Call (248) 607-7949 to connect with an independent contractor who repairs and installs garbage disposals in Highland.",
["A disposal that hums but does not grind, or will not start","Leaks under the sink from the disposal body or connections","Frequent jams, loud grinding or vibration","Slow kitchen drainage when the disposal runs","A remodel or a unit at end of life"],
["Foreign objects or fibrous food jamming the impellers","Worn seals, cracked housings or corroded grinding components","Electrical or switch problems","Grease buildup in the connected drain line"],
["Safety check, jam clearing and leak inspection before condemning the unit.","Repair where sensible, or replacement sized to household use.","Drain connections and dishwasher hookup checked at the same visit.","Ask about septic considerations for your home."],
"Minor jams and connection leaks are repairable; a leaking body or worn motor means replacement. Cost depends on horsepower, noise insulation and electrical or drain changes needed.",
"Many Highland homes are on septic systems, and heavy disposal use adds solids and grease to the tank. Some septic providers advise limiting or avoiding disposals, ask, and never pour grease down the drain regardless.",
[("Can a garbage disposal be used with a septic system?","Opinions vary; heavy use increases tank solids. Ask your septic provider, pump on schedule, and keep grease out of the drain."),
("Why does my disposal hum?","It is usually jammed. Turn it off, never reach inside, and call a contractor if the reset and wrench method do not clear it."),
("What size garbage disposal does a kitchen need?","It depends on household size and use. A contractor can match power and noise level to your kitchen.")],
["drain-cleaning","faucets-sinks-and-showers","camera-inspection"]),
S("sump-pump","Sump Pump Repair, Installation & Battery Backup","Sump pumps & basement water",
"In Highland, sump pumps earn their keep during spring snowmelt, heavy rain and high water tables around the lakes. A failed pump can flood a finished basement in hours. Call (248) 607-7949 to connect with an independent contractor who repairs, installs and backs up sump pumps, and ask about battery backup before the next storm, not after it.",
["A pump that runs constantly, cycles rapidly or never runs","Water rising in the pit during rain","Unusual noise, vibration or a pump that hums without moving water","A wet basement or musty smell after storms","An ageing pump with no backup during power outages"],
["Worn motors, switches or check valves","Undersized pumps for the water volume and lift height","Blocked or frozen discharge lines","Power loss during the very storms that fill the pit"],
["Testing of pump, switch, check valve and discharge route.","Correct sizing by inflow and vertical lift, not guesswork.","Battery backup or secondary pump options explained.","Ask where discharge water goes and whether it can freeze or recirculate."],
"Repair suits a sound pump with a failed switch or valve; replacement suits age, undersizing or repeated failures. Battery backup is insurance for outages. Cost depends on pump capacity, pit condition, discharge work and backup choice.",
"Lake-area water tables, snowmelt and spring rain make Highland basements and crawl spaces vulnerable. Discharge lines must carry water away without freezing shut in winter or dumping it where it flows straight back to the foundation.",
[("How often should a sump pump be replaced?","Lifespan varies with use and water conditions. Testing before spring melt and replacing an ageing primary pump proactively is cheaper than a flood."),
("Is battery backup worth adding to a sump pump?","If your basement is finished or outages coincide with storms, backup is strongly worth discussing. Ask about runtime and alarms."),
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
("Should well water be tested after repairs?","Testing after well work is prudent. Ask the contractor and your county health division about recommended tests.")],
["water-pressure-problems","water-softener-and-filtration","water-line-repair"]),
S("water-softener-and-filtration","Water Softener & Filtration Systems","Well water & treatment",
"Hard water, iron staining and sediment are facts of life for many Highland well homes, and they quietly damage water heaters, fixtures and appliances. Call (248) 607-7949 to connect with an independent contractor who installs and services water softeners and filtration, starting with an actual water test rather than a sales pitch.",
["White scale on fixtures, showerheads and kettles","Orange or rusty staining in tubs, toilets and laundry","Dry skin, dull laundry and soap that will not lather","Sediment in aerators or a gritty feel to the water","Water heaters and tankless units failing early from scale"],
["Naturally hard groundwater in the Highland area","Iron, manganese or sediment in well water","An old softener that no longer regenerates correctly","Incorrect sizing or settings for household demand"],
["Water testing for hardness, iron and other relevant parameters first.","System sizing based on occupants, flow and test results.","Drain and brine arrangements that respect septic considerations.","Ask about maintenance, salt use and regeneration settings."],
"Softening addresses hardness; iron filtration, sediment filters and other treatment address different problems. Buying the wrong box wastes money. Cost depends on system type, size, plumbing changes and ongoing consumables, ask for the whole picture.",
"On septic systems, softener regeneration discharge is part of the conversation, as is where backwash water goes. Highland lake homes with seasonal use also need systems that tolerate sitting idle and restarting.",
[("Is a water test needed before choosing treatment?","Yes. Treatment without testing is guessing. Ask what was tested and how the recommended system matches the results."),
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
[("What are the signs of a leak in a buried water line?","Pump cycling, pressure loss and wet ground are clues. A contractor can isolate sections by testing rather than digging blindly."),
("What is MISS DIG 811?","Michigan's utility-locating service, reached at no cost to call. Call 811 before digging so buried utilities are marked."),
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
[("What is the right response to a gas smell?","Leave the home immediately, avoid switches and flames, then call your gas utility or 911 from outside."),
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
[("When should a seasonal home be winterised?","Before the first hard freeze. Disconnect hoses, drain vulnerable lines and follow a checklist for your well, heater and traps."),
("What is a frost-free hose bib?","A valve whose shutoff sits inside the heated wall, so the exposed section drains and is far less likely to freeze and split."),
("What should be checked at spring start-up?","Pressurise slowly and inspect crawl spaces, walls and fixtures for freeze splits before leaving the system unattended.")],
["burst-pipe-repair","backflow-prevention","sump-pump"]),
]

BY_SLUG={s["slug"]:s for s in SERVICES}
def bullets(items): return "<ul>"+"".join(f"<li>{esc(i)}</li>" for i in items)+"</ul>"
TOWN_PROFILE={
 "white-lake-mi":dict(character="lakefront homes, former seasonal cottages and wooded lots around White Lake",water="private wells and septic systems on many lake-area properties",risk="freeze damage in crawl spaces and converted seasonal spaces",housing="older lake cottages beside updated year-round homes"),
 "milford-mi":dict(character="a historic village core, established neighbourhoods and rural edges",water="a mix of municipal services in denser areas and private wells and septic systems toward the edges",risk="ageing pipe materials in older village homes",housing="older village housing beside newer subdivisions"),
 "commerce-township-mi":dict(character="lake neighbourhoods around Commerce Lake and Long Lake",water="private wells and septic systems on many lake properties, with municipal services elsewhere",risk="high water tables, sump pump load and frozen crawl-space pipes",housing="updated lakefront homes beside older cottages"),
 "hartland-mi":dict(character="a historic village, newer subdivisions and larger rural parcels",water="private wells and septic systems on rural lots, with municipal services in denser areas",risk="well pressure problems and frozen outbuilding plumbing",housing="village homes, subdivision houses and rural properties"),
 "holly-mi":dict(character="a historic downtown, older housing, lakes and rural roads",water="private wells and septic systems on many outlying properties",risk="ageing galvanised pipe, crawl-space freezes and main drain roots",housing="older village homes beside rural and lake properties"),
 "waterford-mi":dict(character="dense lake neighbourhoods and post-war subdivisions",water="municipal services in many areas, with wells or septic systems still present on some older lake properties",risk="basement water, sump pump failure and older lake-home plumbing",housing="lakefront cottages beside established subdivision homes"),
 "davisburg-mi":dict(character="rural lots, lakes and older homes along the Dixie Highway corridor",water="private wells and septic systems as the common rural setup",risk="long buried runs, tree roots over lines and frozen outbuilding pipes",housing="rural homes on larger wooded lots"),
 "fenton-mi":dict(character="a downtown core, Lake Fenton and Long Lake neighbourhoods, and rural edges",water="municipal services in the city core, with private wells and septic systems on lake and rural properties",risk="seasonal-home freeze damage and hard well water",housing="city homes, lake houses and rural properties"),
 "wixom-mi":dict(character="established subdivisions, some lake properties and light-commercial buildings",water="municipal water and sewer for many homes, with wells or septic systems on some edge properties",risk="ageing water heaters, basement sump pumps and irrigation backflow duties",housing="subdivision homes beside older and lake properties"),
}
CATEGORY_ANGLE={
 "Emergency plumbing":"Urgent plumbing problems reward calm first steps: limit water damage, protect people from electrical and gas hazards, then talk with an independent contractor about scope and arrival windows in writing.",
 "Drains & main lines":"Drain work in this area has to separate three different jobs: clearing a drain inside the home, repairing the main drain line, and septic tank or drain field work. Each job can involve different providers, permits and pricing.",
 "Water heaters":"Water heater decisions should weigh fuel type, household demand, venting, pressure control and water quality together. Hard well water and scale change the repair-versus-replacement calculation in many Michigan homes.",
 "Pipes & leaks":"Pipe problems are diagnosed best as a system: material, age, pressure, freeze exposure and water chemistry all matter before walls or floors are opened.",
 "Fixtures":"Fixture work looks simple until shutoff valves, supply lines, flanges and hard-water damage enter the picture. Checking the supporting parts during the same visit prevents repeat leaks.",
 "Sump pumps & basement water":"Basement water protection depends on pump capacity, lift height, discharge routing, check valves and backup power during storms, not on pump brand alone.",
 "Well water & treatment":"Well and treatment work starts with measurement: pressure, tank charge, switch settings and water testing. Guessing leads to replaced parts that never addressed the cause.",
 "Water lines & pressure":"Buried lines and pressure problems need testing and locating before digging or parts replacement, with MISS DIG 811 marking and setbacks from wells and septic components respected.",
 "Specialist services":"Specialist work carries credential, permit and testing requirements that should be verified for the exact job before any agreement is signed.",
 "Outdoor & seasonal":"Outdoor and seasonal plumbing is mostly prevention: frost protection, correct draining, and careful spring start-up checks before full pressure returns.",
}
def town_profile(loc): return TOWN_PROFILE[loc["slug"]]
def questions_block(service_name,place):
    return f'''<div class="block-card"><h2>{icon("doc")}Questions to ask an independent contractor in {esc(place)}</h2>
<p>A free quote conversation is the right moment to test clarity. Homeowners can ask for a free estimate in writing and compare answers across contractors before hiring anyone for {esc(service_name.lower())} in {esc(place)}.</p>
<div class="q-grid"><div class="q-card"><h3>Licence, insurance and permits</h3>
<p>Ask for the licence number, insurance certificate and permit plan, then verify details through Michigan LARA and the relevant township or county office. Gas, well and septic work can require specialist credentials beyond a general plumbing licence.</p></div>
<div class="q-card"><h3>Scope, pricing basis and warranty terms</h3>
<p>Ask what the written scope includes, what could change the price after opening walls, floors or ground, and what warranty terms apply to labour and parts. Payment schedule, cleanup and change approvals belong in writing as well.</p></div>
<div class="q-card"><h3>Local system experience</h3>
<p>Ask about experience with private wells, septic systems, crawl spaces, lake homes or seasonal properties where those features apply. Local system knowledge often decides whether a repair lasts.</p></div>
<div class="q-card"><h3>Free quote and free estimate</h3>
<p>Ask for a free quote conversation first, then a free estimate in writing with scope, materials, permits, timeline and warranty terms listed line by line.</p></div></div></div>'''
def cost_block(service_name,place,options):
    return f'''<div class="block-card"><h2>{icon("tag")}{esc(service_name)} cost factors in {esc(place)}</h2>
<p>{esc(options)}</p>
<div class="cost-grid"><div class="cost-card">{icon("tool")}<h3>Access and hidden conditions</h3>
<p>Finished walls, tight crawl spaces, deep burial, long rural runs and surface restoration all affect labour time. Camera inspection, pressure testing or water testing can reduce guesswork before a final scope is priced.</p></div>
<div class="cost-card">{icon("doc")}<h3>Comparing a free quote and free estimate</h3>
<p>Homeowners can call {PHONE} for a free quote conversation, then compare free estimate documents from independent contractors on scope, materials, permits, warranty terms and schedule. There is no cost to call this free referral service, and pricing for work is set by the contractor.</p></div></div></div>'''
def expanded_service_faqs(s):
    faqs=list(s["faqs"])
    faqs.append((f"How can homeowners get a free quote for {s['name'].lower()} in Highland, MI?",
      f"Call {PHONE} for a free quote conversation and ask an independent contractor for a free estimate in writing. There is no cost to call this free referral service. Availability varies by contractor, and pricing for work is set by the contractor."))
    faqs.append((f"Who performs {s['name'].lower()} work in Highland, MI?",
      "Independent contractors perform and manage all plumbing work. Pro Plumbers Highland is a free referral service and connection service, so licence, insurance, permits and warranty terms should be verified with the contractor before hiring."))
    faqs.append((f"What should homeowners check before hiring for {s['name'].lower()}?",
      "Verify the Michigan licence through LARA, confirm insurance, ask who obtains permits, and get scope, materials, timeline, payment schedule and warranty terms in writing. The hiring guide on this site explains each check."))
    return faqs[:6]
def expanded_location_faqs(loc):
    faqs=list(loc["faqs"])
    faqs.append((f"How can homeowners get a free quote from a plumber in {loc['name']}, MI?",
      f"Call {PHONE} for a free quote conversation and ask an independent contractor for a free estimate in writing. There is no cost to call this free referral service, and availability in {loc['name']} varies by contractor."))
    faqs.append((f"Which plumbing services have dedicated {loc['name']}, MI pages?",
      f"All 21 services have a dedicated {loc['name']} page, covering emergency plumbing, drains, water heaters, sump pumps, well systems, fixtures, leak detection, repiping, gas line work and seasonal plumbing. Each town service page links from the {loc['name']} hub page."))
    faqs.append((f"What local details help when calling about {loc['name']} plumbing?",
      f"Mention the ZIP code ({loc['zips']}), whether the home uses a private well or municipal water, septic or sewer service, foundation type, and whether the property is seasonal or lakefront."))
    return faqs[:6]
def combo_faqs(s,loc):
    n=loc["name"]; svc=s["name"]; prof=town_profile(loc)
    return [
     (f"How can homeowners get a free quote for {svc.lower()} in {n}, MI?",
      f"Call {PHONE} for a free quote conversation and ask an independent contractor serving {n} for a free estimate in writing. There is no cost to call this free referral service. Availability in {n} ({loc['zips']}) varies by contractor."),
     (f"Who performs {svc.lower()} work in {n}, MI?",
      f"Independent contractors perform and manage all plumbing work in {n}. Pro Plumbers Highland is a free referral service and connection service, so licence, insurance, permits and warranty terms should be verified before hiring."),
     (f"What are common signs that {svc.lower()} help is needed in {n}?",
      f"Common signs include: {s['signs'][0].lower()}; {s['signs'][1].lower()}; and {s['signs'][2].lower()}. A contractor diagnosis confirms the cause before a scope is priced."),
     (f"How do {n} homes affect {svc.lower()} work?",
      f"{n} housing includes {prof['housing']}, with {prof['water']}. Local risk factors include {prof['risk']}, so system type, foundation and seasonal use should be mentioned when calling."),
     (f"What affects the cost of {svc.lower()} in {n}, MI?",
      "Access, hidden conditions, materials, permits, specialist credentials and restoration work all affect pricing. Written free estimate documents from independent contractors allow fair comparison. No price is promised on this page because scope decides cost."),
     (f"Is a permit needed for {svc.lower()} in {n}?",
      "Permit and inspection duties depend on the exact job and local authority. Ask the contractor who obtains permits, and confirm requirements with the relevant township, city or county office before work begins."),
    ]
def combo_page(s,loc):
    n=loc["name"]; svc=s["name"]; prof=town_profile(loc)
    path=f"/service-areas/{loc['slug']}/{s['slug']}"
    title=f"{svc} in {n}, MI | Free Quote Referrals"
    meta=f"{svc} in {n}, MI ({loc['zips']}): connect with an independent contractor. Call {PHONE} for a free quote. Free referral service, no cost to call."
    ikey=service_image(s["slug"])
    variant=(len(s["slug"])+len(loc["slug"]))%3
    intros=[
      f"Homeowners searching for {svc.lower()} in {n}, MI can call {PHONE} for a free quote conversation with an independent contractor. {n} housing includes {prof['housing']}, and {prof['water']}, so local system details shape the right scope from the first call.",
      f"{svc} in {n}, MI starts with an honest diagnosis and a written scope. Call {PHONE} to connect with an independent contractor serving {n} ({loc['zips']}) and to ask for a free estimate. There is no cost to call this free referral service.",
      f"For {svc.lower()} in {n}, Michigan, the useful first step is a free quote conversation that covers symptoms, system type and access. Independent contractors serving {n} set pricing and schedules, and availability varies by contractor.",
    ]
    related_town="".join(f'<div class="card"><div class="card-img">{img(card_image(r))}</div><h3><a href="/service-areas/{loc["slug"]}/{r}">{BY_SLUG[r]["name"]} in {esc(n)}, MI</a></h3><p>Related service in {esc(n)}.</p></div>' for r in s["related"])
    other_towns="".join(f'<li><a href="/service-areas/{o["slug"]}/{s["slug"]}">{esc(svc)} in {esc(o["name"])}, MI</a></li>' for o in LOCATIONS if o["slug"]!=loc["slug"])
    town_services="".join(f'<li><a href="/service-areas/{loc["slug"]}/{x["slug"]}">{esc(x["name"])} in {esc(n)}, MI</a></li>' for x in SERVICES)
    quick="".join(f'<li><a href="/service-areas/{loc["slug"]}/{r}">{BY_SLUG[r]["name"]} in {esc(n)}, MI</a></li>' for r in s["related"])
    quick+=f'<li><a href="/services/{s["slug"]}">{esc(svc)} in Highland, MI</a></li><li><a href="/service-areas/{loc["slug"]}">Plumber in {esc(n)}, MI</a></li>'
    faqs=combo_faqs(s,loc)
    probs=loc.get("problems",["Frozen and burst pipes in crawl spaces and seasonal spaces","Well pressure and pressure-tank problems","Sump pump failure during snowmelt and heavy rain","Drain and main-line backups, including root intrusion","Water-heater problems from hard well water"])
    body=page_hero(f"{s['cat']} · {n}, MI · {loc['zips']}",f"{svc} in {n}, MI",f"<p>{esc(intros[variant])}</p>",ikey,place=f"{n}, MI · {loc['zips']}")
    body+=layout_open()+f'''
<div class="block-card"><h2>{icon("pin")}{esc(svc)} for {esc(n)} homes</h2>
<p>{esc(CATEGORY_ANGLE[s["cat"]])}</p>
<p>{esc(loc["local"])}</p>
<h3>Why local context matters in {esc(n)}</h3>
<p>{esc(n)} is characterised by {esc(prof["character"])}. Plumbing scopes that ignore {esc(prof["risk"])} tend to miss the cause behind the symptom. Mention ZIP code {esc(loc["zips"])}, water supply, septic or sewer setup, foundation type and seasonal use during the free quote conversation so an independent contractor can scope {esc(svc.lower())} accurately.</p></div>
<div class="block-card"><h2>{icon("check")}Signs {esc(svc.lower())} help is needed in {esc(n)}</h2>{checklist(s["signs"])}
<h3>When to call promptly</h3>
<p>Active leaks, sewage backup, gas smell, loss of water and rapidly worsening pressure problems deserve prompt attention. Shut off the main water valve for major leaks, keep clear of wet electrical areas, and leave the home before calling the utility or 911 if a gas smell is present.</p></div>
<div class="block-card"><h2>{icon("alert")}Common causes behind {esc(svc.lower())} problems</h2>{cause_cards(s["causes"])}
<h3>{esc(n)} plumbing problems that overlap with {esc(svc.lower())}</h3>
<p>Local jobs in {esc(n)} frequently involve the following conditions, and each one can change how {esc(svc.lower())} is scoped, permitted and priced:</p>
{checklist(probs)}</div>
{figure_block(second_image(s["slug"],ikey),f"{svc} work in the {n}, MI area.")}
<div class="block-card"><h2>{icon("tool")}What an independent contractor may do in {esc(n)}</h2>{timeline(s["process"])}
<h3>Diagnosis before demolition or digging</h3>
<p>Testing, inspection and locating steps protect finished surfaces, landscaping, wells and septic components. Ask how findings will be documented and how the final scope changes if hidden damage appears.</p></div>
{cost_block(svc,n+", MI",s["options"])}
<div class="callout"><h2>{esc(n)}, MI considerations for {esc(svc.lower())}</h2>
<p>Regional experience from Highland, MI lake homes, private wells and septic systems is relevant background, while the {esc(n)} scope still depends on the individual property: {esc(prof["housing"])}, {esc(prof["water"])}, and exposure to {esc(prof["risk"])}. Permits, credentials and setbacks should be confirmed for the exact {esc(n)} address before work begins.</p>
<p>Highland, MI remains the primary area for this free referral service. The matching Highland page is <a href="/services/{s["slug"]}">{esc(svc)} in Highland, MI</a>, and the town hub is <a href="/service-areas/{loc["slug"]}">Plumber in {esc(n)}, MI</a>. Availability in {esc(n)} varies by contractor, so calling {PHONE} to check the ZIP code is the practical next step.</p></div>
{questions_block(svc,n+", MI")}
<div class="block-card"><h2>{icon("pin")}{esc(svc)} in nearby towns</h2>
<p>Homeowners near town boundaries can compare dedicated pages for the same service in neighbouring communities. Availability still depends on the independent contractor and exact address.</p>
<ul class="link-cloud">{other_towns}</ul>
<h3>All plumbing services in {esc(n)}, MI</h3>
<ul class="link-cloud">{town_services}</ul></div>
'''
    body+=layout_close(sidebar(f"Related services in {n}, MI",quick))
    body+=why_section(compact=True)
    body+=f'<section class="section alt"><div class="wrap"><div class="sec-head"><p class="eyebrow">Related services</p><h2>Related services in {esc(n)}, MI</h2></div><div class="grid">{related_town}</div></div></section>'
    body+=faq_html(faqs)+map_section(n,loc["zips"])+cta(f"Need {svc.lower()} in {n}, MI?")
    extra={"@type":"Service","@id":BASE+path+"#service","name":f"{svc} in {n}, MI","serviceType":svc,
      "provider":{"@id":BASE+"/#organization"},
      "areaServed":{"@type":"City","name":f"{n}, MI"},
      "description":f"Free referral service connecting {n}, MI homeowners with independent contractors who offer {svc.lower()}. No cost to call. Independent contractors perform all work."}
    page(path,f"service-areas/{loc['slug']}/{s['slug']}.html",title,meta,f"{svc} in {n}, MI",body,extra=extra,faqs=faqs,
      crumbs=[("Home","/"),("Service Areas","/service-areas"),(n+", MI",f"/service-areas/{loc['slug']}"),(svc,path)],og_image=ikey)

def service_page(s):
    path=f"/services/{s['slug']}"
    title=f"{s['name']} in Highland, MI | Free Quote Referrals"
    meta=f"{s['name']} in Highland, MI: connect with an independent contractor. Call {PHONE} for a free quote. Free referral service, no cost to call."
    faqs=expanded_service_faqs(s)
    town_variants="".join(f'<li><a href="/service-areas/{l["slug"]}/{s["slug"]}">{esc(s["name"])} in {esc(l["name"])}, MI</a></li>' for l in LOCATIONS)
    related="".join(f'<div class="card"><div class="card-img">{img(card_image(r))}</div><h3><a href="/services/{r}">{BY_SLUG[r]["name"]}</a></h3><p>Related service for Highland homes.</p></div>' for r in s["related"])
    quick="".join(f'<li><a href="/services/{r}">{BY_SLUG[r]["name"]} in Highland, MI</a></li>' for r in s["related"])
    quick+='<li><a href="/services">All plumbing services</a></li><li><a href="/hiring-guide">Hiring guide</a></li>'
    ikey=service_image(s["slug"])
    body=page_hero(f"{s['cat']} · Highland, MI",f"{s['name']} in Highland, MI",f"<p>{esc(s['intro'])}</p>",ikey)
    body+=layout_open()+f'''
<div class="block-card"><h2>{icon("pin")}{esc(s["name"])} in Highland, MI: local overview</h2>
<p>{esc(CATEGORY_ANGLE[s["cat"]])} Homeowners looking for a plumber near Highland, MI for {esc(s["name"].lower())} can call {PHONE} for a free quote conversation and ask an independent contractor for a free estimate in writing.</p>
<h3>Highland homes and plumbing systems</h3>
<p>Highland Township housing includes lakefront cottages, seasonal properties, rural lots and year-round homes, many using private wells and septic systems. Foundation type, water supply and septic or sewer setup should be mentioned during the first call.</p></div>
<div class="block-card"><h2>{icon("check")}Signs {esc(s["name"].lower())} help is needed</h2>{checklist(s["signs"])}
<h3>When to call promptly</h3>
<p>Active leaks, sewage backup, gas smell, loss of water and rapidly worsening symptoms deserve prompt attention. Safety steps come first, then a free quote conversation about scope and availability.</p></div>
<div class="block-card"><h2>{icon("alert")}Common causes of {esc(s["name"].lower())} problems</h2>{cause_cards(s["causes"])}</div>
{figure_block(second_image(s["slug"],ikey),f"{s['name']} for Highland, MI homes.")}
<div class="block-card"><h2>{icon("tool")}What an independent contractor may do</h2>{timeline(s["process"])}
<h3>Diagnosis and written scope</h3>
<p>Testing and inspection findings should be documented before a final scope is priced. Ask what happens if hidden damage appears and how change approvals are handled.</p></div>
{cost_block(s["name"],"Highland, MI",s["options"])}
<div class="callout"><h2>Highland, MI considerations</h2><p>{esc(s["local"])}</p>
<p>Highland ZIP codes 48356 and 48357 are the primary area. Read the <a href="/hiring-guide">hiring guide</a> before hiring, and check the <a href="/resources">resources</a> for related local guides.</p></div>
{questions_block(s["name"],"Highland, MI")}
<div class="block-card"><h2>{icon("pin")}{esc(s["name"])} in nearby towns</h2>
<p>Every nearby town has a dedicated {esc(s["name"].lower())} page with local housing, water and septic considerations. Availability varies by contractor and exact address.</p>
<ul class="link-cloud">{town_variants}</ul>
<h3>Plumber pages for nearby towns</h3>{all_locations_links()}</div>
'''
    body+=layout_close(sidebar("Related services",quick))
    body+=why_section(compact=True)
    body+=f'''<section class="section alt"><div class="wrap"><div class="sec-head"><p class="eyebrow">Related services</p><h2>Related services</h2></div><div class="grid">{related}</div>
<h2 style="margin-top:44px">All plumbing services</h2>{all_services_links()}</div></section>'''
    body+=faq_html(faqs)+map_section("Highland")+cta()
    extra={"@type":"Service","@id":BASE+path+"#service","name":s["name"],"serviceType":s["name"],
      "provider":{"@id":BASE+"/#organization"},
      "areaServed":[{"@type":"City","name":a} for a in AREAS],
      "description":f"Connection service helping Highland, MI homeowners connect with independent contractors who offer {s['name'].lower()}. Independent contractors perform all work."}
    page(path,f"services/{s['slug']}.html",title,meta,f"{s['name']}, Highland, MI",body,extra=extra,faqs=faqs,
         crumbs=[("Home","/"),("Services","/services"),(s["name"],path)],og_image=ikey)
def services_hub():
    cards="".join(f'<div class="card"><div class="card-img">{img(card_image(s["slug"]))}</div><p class="eyebrow">{esc(s["cat"])}</p><h3><a href="/services/{s["slug"]}">{esc(s["name"])}</a></h3><p>{esc(s["intro"][:150])}\u2026</p></div>' for s in SERVICES)
    body=page_hero("Services · Highland, MI","Plumbing Services in Highland, MI",f"<p>Connect with independent contractors for the plumbing work Highland homes actually need, from burst pipes and sump pumps to well systems, septic-aware drain care and water heaters. Call {PHONE} to check availability.</p>","hero")
    body+=f'''
<section class="section"><div class="wrap"><div class="sec-head"><p class="eyebrow">Plumber services · Highland, MI</p><h2>All 21 plumbing services in Highland, MI</h2></div>
<p class="sec-intro">Each service page covers signs, causes, contractor process, cost factors, Highland considerations and frequently asked questions. Homeowners can call {PHONE} for a free quote conversation, with no cost to call this free referral service.</p>
<div class="grid">{cards}</div>
<div class="narrow" style="margin-top:44px">
<h2>Choosing the right plumbing service</h2>
<h3>Emergency plumbing and leak problems</h3>
<p>Burst pipes, active leaks, sewage backup and sump pump failure need safety steps first, then a contractor scope. Emergency plumber, burst pipe repair, leak detection and sump pump pages explain first steps for Highland lake homes and crawl spaces.</p>
<h3>Drains, wells, septic systems and water quality</h3>
<p>Drain cleaning, camera inspection and main drain line repair have to respect septic systems. Well pump, pressure tank, water softener and filtration pages cover private-well realities such as hard water, iron staining and pressure loss.</p>
<h3>Water heaters, fixtures and planned projects</h3>
<p>Water heater repair, installation and tankless services, plus toilet, faucet, shower and garbage disposal work, benefit from written free estimate comparisons covering materials, permits and warranty terms.</p>
<h2>Plumbing services in nearby towns</h2>
<p>White Lake, Milford, Commerce Township, Hartland, Holly, Waterford, Davisburg, Fenton and Wixom each have a town hub plus a dedicated page for every service. Start with a town page, then open the exact service needed.</p>
{all_locations_links()}
<h2>Free quote requests for Highland plumbing</h2>
<p>Calling {PHONE} costs nothing. Homeowners can describe the problem, ZIP code and system type, then ask an independent contractor for a free estimate in writing before deciding.</p>
</div></div></section>
{why_section(compact=True)}{faq_html(GENERIC_FAQS)}{map_section('Highland')}{cta()}'''
    page("/services","services.html","Plumbing Services in Highland, MI | Free Quote Referrals",
      f"Browse 21 plumbing services for Highland, MI homes and connect with an independent contractor. Call {PHONE} for a free quote. Free referral service, no cost to call.",
      "Plumbing services hub, Highland, MI",body,faqs=GENERIC_FAQS,crumbs=[("Home","/"),("Services","/services")])
HOME_FAQS=[("Is Pro Plumbers Highland a plumbing company?","No. Pro Plumbers Highland is a connection service. Independent contractors perform and manage all work, and you should verify their licence, insurance and permit plan before hiring."),
("How can a Michigan plumbing licence be checked?","Ask the contractor for a name and licence number, then search the Michigan LARA licence lookup. The hiring guide on this site walks through the steps."),
("Which areas are covered by this free referral service?","Highland Township, including ZIP codes 48356 and 48357, plus nearby communities such as White Lake and Milford. Availability varies by contractor, call (248) 607-7949 to check."),
("Can homeowners ask about a well or septic issue?","Yes, homeowners can ask. Well and septic work involve separate credentials and permits, so confirm the contractor is properly credentialed for that specific work."),
("What is the first step during a major leak?","Shut off the main water valve, keep clear of wet electrical areas, and call 911 if anyone is in danger. Then call (248) 607-7949 to check contractor availability."),
("How can homeowners get a free quote from a plumber in Highland, MI?","Call (248) 607-7949 for a free quote conversation and ask an independent contractor for a free estimate in writing. There is no cost to call this free referral service, and pricing for work is set by the contractor.")]
def homepage():
    cards="".join(f'<div class="card"><div class="card-img">{img(card_image(s["slug"]))}</div><h3><a href="/services/{s["slug"]}">{esc(s["name"])}</a></h3><p>{esc(s["cat"])}</p></div>' for s in SERVICES)
    towns='<div class="town-card"><a href="/">Plumber in Highland, MI</a><p>Primary area \u00b7 48356, 48357</p></div>' + "".join(
        f'<div class="town-card"><a href="/service-areas/{l["slug"]}">Plumber in {esc(l["name"])}, MI</a><p>{esc(l["zips"])}</p></div>' for l in LOCATIONS)
    body=f'''<section class="hero"><div class="wrap hero-grid"><div>
<p class="eyebrow">Pro Plumbers Highland \u00b7 48356 \u00b7 48357</p>
<h1>Find an Independent Local Plumber in Highland, MI</h1>
<p>From burst pipes in lake cottages to well pumps, septic-aware drain care, sump pumps and water heaters, connect with an independent plumbing contractor serving Highland homes. Call to check availability and talk through your project.</p>
<div class="cta-row"><a class="btn btn-lg" href="{TEL}">Call {PHONE} for a free quote</a><a class="btn btn-ghost btn-lg" href="/contact">Request a callback</a></div>
{trust_chips()}
<p class="disclosure">{DISCLOSURE}</p></div>
<figure class="hero-figure">{img("hero","photo hero-photo",eager=True)}
<figcaption class="hero-phone-chip"><a href="{TEL}">{icon("phone","chip-icon")} Call {PHONE}</a><span>Free referral service, no cost to call. Photos illustrative.</span></figcaption></figure>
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
<p>The <a href="/resources">resources</a> and <a href="/hiring-guide">hiring guide</a> on this site are written for that reality, including how to verify a Michigan licence through LARA, check insurance, and confirm permits with Highland Township before work starts.</p>
<p><a href="/services/well-pump-and-pressure-tank">Well pump &amp; pressure tank</a> \u00b7 <a href="/services/sump-pump">Sump pumps</a> \u00b7 <a href="/services/water-softener-and-filtration">Water softener &amp; filtration</a> \u00b7 <a href="/resources/septic-safe-drain-care">Septic-safe drain care</a></p>
</div></div></div></section>
<section class="section"><div class="wrap"><div class="sec-head"><p class="eyebrow">Simple process</p><h2>How it works</h2></div><div class="steps">
<div class="step"><span class="step-num">1</span><h3>Describe the project</h3><p>Call <a href="{TEL}">{PHONE}</a> or request a callback. Note the problem, its location and your ZIP code, and mention if you are on a well or septic system.</p></div>
<div class="step"><span class="step-num">2</span><h3>Speak with a contractor</h3><p>Discuss the work with an available independent contractor, including scope, pricing basis and schedule.</p></div>
<div class="step"><span class="step-num">3</span><h3>Verify, then decide</h3><p>Check licence, insurance and written scope before agreeing. You stay in control of who you hire.</p></div></div>
<p class="disclosure">{DISCLOSURE}</p></div></section>
<section class="section alt"><div class="wrap"><div class="sec-head"><p class="eyebrow">Service areas</p><h2>Service areas near Highland, MI</h2></div>
<p class="sec-intro">Highland is the primary focus. Each nearby town below has its own page with local plumbing considerations, availability varies by contractor, so call <a href="{TEL}">{PHONE}</a> to check your ZIP code.</p>
<div class="town-grid">{towns}</div>
<p><a href="/service-areas">See all service areas</a></p></div></section>
<section class="section"><div class="wrap narrow">
<div class="sec-head"><p class="eyebrow">Plumber near Highland, MI</p><h2>Finding a plumber near Highland, MI without the guesswork</h2></div>
<p>Searches for a plumber near Highland, MI often return a mix of plumbing companies, franchises and referral sites with very different models. This free referral service states the model plainly: independent contractors perform all work, set pricing and carry licence, insurance and permit responsibility. Homeowners can call {PHONE} for a free quote conversation, with no cost to call, then verify credentials before hiring.</p>
<h3>Highland plumbing problems that need local knowledge</h3>
<p>Lake cottages with crawl-space plumbing, private wells with pressure tanks and hard water, septic systems that punish grease and wipes, sump pumps fighting snowmelt, and seasonal homes at freeze risk all need different questions from a standard subdivision call. Service pages on this site cover signs, causes, contractor process and cost factors for each problem.</p>
<h3>Free quote and free estimate comparisons</h3>
<p>A free estimate in writing lets homeowners compare scope, materials, permits, timeline and warranty terms across independent contractors. Verbal figures without a written scope are hard to compare and harder to enforce.</p>
<h2>Plumbing cost factors in Highland, MI</h2>
<p>Access, hidden damage, pipe material, well depth, septic configuration, permits and restoration work drive plumbing cost more than headline hourly figures. Diagnosis through camera inspection, pressure testing or water testing often prevents paying for the wrong repair.</p>
<h3>Emergency plumbing in Highland</h3>
<p>Burst pipes and sewage backups need damage limitation first: main valve shutoff, electrical safety, and leaving the home for gas smell. Emergency and burst pipe pages explain first steps for well and septic homes.</p>
<h3>Planned plumbing projects</h3>
<p>Water heater replacement, repiping, fixture remodels, softener installation and seasonal winterising reward planning, permit checks and written scopes agreed before work begins.</p>
</div></section>
<section class="section alt"><div class="wrap narrow"><div class="sec-head"><p class="eyebrow">Get started</p><h2>Request a callback for a free quote</h2></div>{form_html()}</div></section>
{faq_html(HOME_FAQS)}{map_section('Highland')}{cta()}'''
    page("/","index.html","Plumber in Highland, MI | Pro Plumbers Highland",
      f"Pro Plumbers Highland connects Highland, MI homeowners with independent contractors for drains, water heaters, wells and sump pumps. Call {PHONE} for a free quote.",
      "Plumber in Highland, MI (primary)",body,faqs=HOME_FAQS,og_image="hero")


LOCATIONS=[
 dict(slug="white-lake-mi",name="White Lake",zips="48383 and 48386",image="lake",
  intro="White Lake Township, just east of Highland, shares much of Highland's plumbing character: lakefront homes, seasonal cottages turned year-round, private wells and septic systems on many properties, and crawl spaces that freeze in hard winters. Call (248) 607-7949 to check whether an independent contractor is available for your White Lake project.",
  local="Homes around White Lake and the township's other lakes often have plumbing routed through additions and former seasonal spaces, where freeze protection is weakest. Well-water hardness and iron affect water heaters and fixtures, sump pumps work hard during snowmelt, and drain care has to respect the septic system. Tell the contractor your ZIP code (48383 or 48386), whether you are on a well and septic, and whether the home is seasonal.",
  faqs=[("Which White Lake ZIP codes are covered?","White Lake addresses in 48383 and 48386 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Are White Lake homes on septic systems?","Many are, particularly lakefront and older properties. Confirm your system type before drain or main-line work, because septic work involves different providers and permits."),
        ("Who performs the work in White Lake?","Independent contractors. Pro Plumbers Highland is a connection service and does not perform plumbing work.")]),
 dict(slug="milford-mi",name="Milford",zips="48380 and 48381",image="bathroom",
  intro="Milford, south of Highland, mixes a historic village core with newer subdivisions and rural properties toward the township edges. That mix means plumbing needs range from older-home repiping and drain problems to water-heater, sump-pump and fixture work in newer builds. Call (248) 607-7949 to check whether an independent contractor is available for your Milford project.",
  local="Village homes may have older drain and supply materials, while outlying Milford properties can be on private wells and septic systems like their Highland neighbours. Either way, permits, licence verification and a written scope matter. Mention your ZIP code (48380 or 48381), home age, and whether you are on well/septic or municipal services when you call.",
  faqs=[("Which Milford ZIP codes are covered?","Milford addresses in 48380 and 48381 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Can homeowners ask about an older Milford home's plumbing?","Homeowners can ask about repiping, drain camera inspection, water-heater replacement and fixture work. A contractor can assess pipe materials and condition before scoping."),
        ("Who performs the work in Milford?","Independent contractors. Pro Plumbers Highland is a connection service and does not perform plumbing work.")]),
 dict(slug="commerce-township-mi",name="Commerce Township",zips="48382",image="lake",
  intro="Commerce Township, east of Highland, is lake country too, Commerce Lake, Long Lake and a string of smaller lakes ringed by homes that range from updated lakefront houses to older cottages. Call (248) 607-7949 to check whether an independent contractor is available for your Commerce Township project; availability varies by contractor.",
  local="Many Commerce Township properties near the lakes sit on private wells and septic systems, while other neighbourhoods connect to municipal services, so the first question on any job is which system your home actually uses. Lake-level groundwater keeps sump pumps busy in spring, crawl spaces and additions freeze first in winter, and hard well water wears on water heaters and fixtures. Mention ZIP 48382, your water and sewer/septic setup, and whether the home is seasonal when you call.",
  problems=["Sump pumps struggling with spring snowmelt and high lake-area water tables","Frozen pipes in crawl spaces and converted cottage additions","Well pressure and pressure-tank problems on private-well properties","Water-heater scale from hard well water","Drain and main-line root intrusion on wooded lake lots"],
  faqs=[("Which Commerce Township ZIP codes are covered?","Commerce Township addresses in 48382 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Are Commerce Township homes on well and septic?","Many lake-area properties are, while others use municipal services. Confirm your setup before drain, well or water-heater work so the right contractor and permits are involved."),
        ("Who performs the work in Commerce Township?","Independent contractors. Pro Plumbers Highland is a connection service and does not perform plumbing work.")]),
 dict(slug="hartland-mi",name="Hartland",zips="48353",image="well",
  intro="Hartland, northwest of Highland in Livingston County, blends a historic village, newer subdivisions and larger rural parcels. Plumbing needs follow that mix: older-home drains and repiping in the village, water heaters and sump pumps in subdivisions, and well and septic systems on rural lots. Call (248) 607-7949 to check contractor availability in Hartland; availability varies by contractor.",
  local="Rural Hartland properties commonly rely on private wells and septic systems, so pressure tanks, softeners, septic-aware drain care and freeze protection matter. Newer subdivision homes more often need fixture, water-heater and sump-pump work. Permits run through Hartland Township and Livingston County processes rather than Highland's, so ask the contractor who obtains them. Mention ZIP 48353 and your well/septic or municipal setup when you call.",
  problems=["Well pump cycling and pressure-tank failure on rural properties","Septic-safe drain care and main drain line root problems","Frozen pipes in outbuildings, garages and crawl spaces","Sump pump failure during snowmelt in subdivision basements","Ageing water heaters struggling with hard well water"],
  faqs=[("Which Hartland ZIP codes are covered?","Hartland addresses in 48353 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Who issues plumbing permits in Hartland?","Hartland Township and Livingston County processes apply, not Highland Township's. Ask the contractor who pulls permits and schedules inspections."),
        ("Who performs the work in Hartland?","Independent contractors. Pro Plumbers Highland is a connection service and does not perform plumbing work.")]),
 dict(slug="holly-mi",name="Holly",zips="48442",image="hero",
  intro="Holly, north of Highland, pairs a historic downtown and older housing stock with lakes, rural roads and larger lots toward Holly Township's edges. Older pipes, well and septic systems, and freeze-prone additions shape most plumbing calls here. Call (248) 607-7949 to check whether an independent contractor is available for your Holly project; availability varies by contractor.",
  local="Village homes may have ageing galvanised or mixed-material piping and older drain lines, while outlying Holly properties often run on private wells and septic systems. Winter freezes hit crawl spaces and exterior-wall plumbing, and sump pumps matter in low-lying basements near the lakes and Shiawassee River headwaters. Mention ZIP 48442, home age, and your water/septic setup when you call.",
  problems=["Repiping and leak repair in older village homes","Frozen and burst pipes in crawl spaces and additions","Well pressure, softener and iron-staining problems","Main drain line roots and recurring backups","Sump pump and battery-backup needs in low basements"],
  faqs=[("Which Holly ZIP codes are covered?","Holly addresses in 48442 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Can homeowners ask about an older Holly home's pipes?","Homeowners can ask about leak detection, pipe repair and repiping. A contractor can assess pipe materials before scoping the work."),
        ("Who performs the work in Holly?","Independent contractors. Pro Plumbers Highland is a connection service and does not perform plumbing work.")]),
 dict(slug="waterford-mi",name="Waterford",zips="48327, 48328 and 48329",image="bathroom",
  intro="Waterford Township, southeast of Highland, is one of Oakland County's lake-rich communities, with dense neighbourhoods around its many lakes alongside more suburban streets. That density means plenty of water-heater, drain, fixture and sump-pump work, and plenty of older lake-home plumbing. Call (248) 607-7949 to check contractor availability in Waterford; availability varies by contractor.",
  local="Waterford homes range from lakefront cottages to post-war subdivisions. Some properties use municipal water and sewer while others, particularly older lake homes, may still rely on wells or septic systems, so confirm your setup before work is scoped. High water tables keep sump pumps and battery backups relevant, and hard water affects heaters and fixtures where wells are in use. Mention your ZIP code (48327, 48328 or 48329) when you call.",
  problems=["Sump pump failure and basement water during heavy rain","Water-heater replacement in older lake and subdivision homes","Drain cleaning and camera inspection for recurring backups","Fixture, toilet and faucet repairs worn by hard water","Frozen pipes in seasonal and lakefront properties"],
  faqs=[("Which Waterford ZIP codes are covered?","Waterford addresses in 48327, 48328 and 48329 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Is Waterford on municipal water and sewer?","It varies by property. Confirm whether your home uses municipal services or a well/septic system before drain or water-line work is scoped."),
        ("Who performs the work in Waterford?","Independent contractors. Pro Plumbers Highland is a connection service and does not perform plumbing work.")]),
 dict(slug="davisburg-mi",name="Davisburg",zips="48350",image="well",
  intro="Davisburg, in Springfield Township northeast of Highland, is a small community of rural lots, lakes and older homes along the Dixie Highway corridor. Private wells, septic systems and freeze-prone plumbing are the local norm. Call (248) 607-7949 to check whether an independent contractor is available for your Davisburg project; availability varies by contractor.",
  local="Davisburg properties commonly depend on well pumps, pressure tanks and septic systems, so pressure problems, softener needs and septic-aware drain care come up often. Larger lots mean longer water and drain runs, more trees over lines, and outbuildings with plumbing that freezes first. Mention ZIP 48350, your well/septic setup and whether the property is seasonal when you call.",
  problems=["Well pump and pressure-tank diagnosis on rural lots","Frozen pipes in outbuildings, garages and crawl spaces","Main drain line roots on wooded properties","Water softener and iron-filtration needs","Sump pump backup for spring snowmelt"],
  faqs=[("Which Davisburg ZIP codes are covered?","Davisburg addresses in 48350 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Are Davisburg homes usually on well and septic?","Many rural Davisburg properties are. Confirm your system type so well, septic and permit requirements are handled by properly credentialed contractors."),
        ("Who performs the work in Davisburg?","Independent contractors. Pro Plumbers Highland is a connection service and does not perform plumbing work.")]),
 dict(slug="fenton-mi",name="Fenton",zips="48430",image="lake",
  intro="Fenton, northwest of Highland across the county line, combines a lively downtown, lake neighbourhoods around Lake Fenton and Long Lake, and rural properties toward its edges. Plumbing work spans older-home repairs, lake-home winterising, and well and septic systems outside the city core. Call (248) 607-7949 to check contractor availability in Fenton; availability varies by contractor.",
  local="City properties may connect to municipal water and sewer, while lake and rural Fenton homes often use private wells and septic systems, confirm which applies before scoping drain, water-line or treatment work. Seasonal lake homes need freeze protection and careful spring start-ups, and hard well water shortens water-heater and fixture life. Mention ZIP 48430 and your system setup when you call.",
  problems=["Winterising and spring start-up of lake homes","Water-heater and tankless problems from hard well water","Drain and main-line backups in older neighbourhoods","Sump pump and battery-backup installation","Outdoor plumbing and frost-free hose bibs"],
  faqs=[("Which Fenton ZIP codes are covered?","Fenton addresses in 48430 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Is Fenton on municipal services or well/septic?","Both exist depending on the property. Confirm your setup so permits, credentials and drain/septic distinctions are handled correctly."),
        ("Who performs the work in Fenton?","Independent contractors. Pro Plumbers Highland is a connection service and does not perform plumbing work.")]),
 dict(slug="wixom-mi",name="Wixom",zips="48393",image="hero",
  intro="Wixom, south of Highland, is a more suburban community with established subdivisions, some lake properties and a mix of residential and light-commercial buildings. Most plumbing calls here involve water heaters, drains, fixtures, sump pumps and pressure problems in subdivision homes. Call (248) 607-7949 to check contractor availability in Wixom; availability varies by contractor.",
  local="Many Wixom homes connect to municipal water and sewer, while some properties toward the edges may still use wells or septic systems, so confirm your setup before work is scoped. Basement sump pumps, ageing water heaters, garbage disposals and fixture repairs are common, and backflow testing applies where irrigation systems are installed. Mention ZIP 48393 and whether the job is residential or a small commercial property when you call.",
  problems=["Water-heater repair and replacement in subdivision homes","Sump pump failure and battery-backup upgrades","Drain cleaning for kitchen and main-line clogs","Backflow testing for irrigation systems","Faucet, toilet and shower repairs and remodel fixtures"],
  faqs=[("Which Wixom ZIP codes are covered?","Wixom addresses in 48393 can ask about availability. Coverage depends on the independent contractor, call (248) 607-7949 to check."),
        ("Can homeowners ask about a small commercial property in Wixom?","Homeowners can ask. Commercial coverage depends on the contractor, so describe the property and job when you call."),
        ("Who performs the work in Wixom?","Independent contractors. Pro Plumbers Highland is a connection service and does not perform plumbing work.")]),
]

def location_page(loc):
    path=f"/service-areas/{loc['slug']}"
    ikey=loc.get("image","lake")
    problems=loc.get("problems",["Frozen and burst pipes in crawl spaces and seasonal spaces","Well pressure and pressure-tank problems","Sump pump failure during snowmelt and heavy rain","Drain and main-line backups, including root intrusion","Water-heater problems from hard well water"])
    svc_cards="".join(f'<div class="card"><div class="card-img">{img(card_image(x["slug"]))}</div><h3><a href="/service-areas/{loc["slug"]}/{x["slug"]}">{esc(x["name"])} in {esc(loc["name"])}, MI</a></h3><p>{esc(x["cat"])}</p></div>' for x in SERVICES)
    faqs=expanded_location_faqs(loc); prof=town_profile(loc)
    quick="".join(f'<li><a href="/service-areas/{loc["slug"]}/{x["slug"]}">{esc(x["name"])} in {esc(loc["name"])}, MI</a></li>' for x in SERVICES[:8])
    quick+=f'<li><a href="/service-areas">All service areas</a></li><li><a href="/">Plumber in Highland, MI</a></li>'
    second="well" if ikey!="well" else "lake"
    body=page_hero(f"Service area · {loc['zips']}",f"Plumber in {loc['name']}, MI",f"<p>{esc(loc['intro'])}</p>",ikey,place=f"{loc['name']}, MI · {loc['zips']}")
    body+=layout_open()+f'''
<div class="block-card"><h2>{icon("pin")}Plumber in {esc(loc["name"])}, MI: local considerations</h2><p>{esc(loc["local"])}</p>
<h3>Housing and water systems in {esc(loc["name"])}</h3>
<p>{esc(loc["name"])} housing includes {esc(prof["housing"])}, with {esc(prof["water"])}. Homeowners searching for a plumber near {esc(loc["name"])}, MI can call {PHONE} for a free quote conversation, with no cost to call this free referral service.</p></div>
<div class="block-card"><h2>{icon("alert")}Common plumbing problems in {esc(loc["name"])}, MI</h2>{checklist(problems)}
<h3>Local risk factors</h3>
<p>Recurring local risk factors include {esc(prof["risk"])}. Mentioning foundation type, water supply, septic or sewer setup and seasonal use during the first call helps an independent contractor scope work accurately.</p></div>
{figure_block(second,f"Plumbing for {loc['name']}, MI homes.")}
<div class="block-card"><h2>{icon("tag")}Free quote requests in {esc(loc["name"])}, MI</h2>
<p>Homeowners can request a free estimate in writing and compare scope, materials, permits, timeline and warranty terms across independent contractors. Pricing for work is set by the contractor, and availability in {esc(loc["name"])} ({esc(loc["zips"])}) varies by contractor.</p></div>
{questions_block("plumbing work",loc["name"]+", MI")}
<div class="callout"><h2>Before hiring in {esc(loc["name"])}, MI</h2>
<p>Before hiring anyone, read the <a href="/hiring-guide">hiring guide</a> on verifying Michigan licences, insurance and permits. Highland remains the primary focus, see the <a href="/">Highland homepage</a> and all <a href="/service-areas">service areas</a>.</p></div>
'''
    body+=layout_close(sidebar(f"Popular services in {loc['name']}, MI",quick))
    body+=why_section(compact=True)
    body+=f'''<section class="section alt"><div class="wrap"><div class="sec-head"><p class="eyebrow">All services · {esc(loc["name"])}, MI</p><h2>All plumbing services in {esc(loc["name"])}, MI</h2></div>
<p class="sec-intro">Every service below has a dedicated {esc(loc["name"])} page with local considerations, cost factors and frequently asked questions.</p>
<div class="grid">{svc_cards}</div>
<h2 style="margin-top:44px">Other service areas</h2>{all_locations_links(current=loc["slug"])}</div></section>'''
    body+=faq_html(faqs)+map_section(loc["name"],loc["zips"])+cta(f"Have a plumbing project in {loc['name']}?")
    page(path,f"service-areas/{loc['slug']}.html",f"Plumber in {loc['name']}, MI | Free Quote Referrals",
      f"Plumber in {loc['name']}, MI ({loc['zips']}): connect with an independent contractor for 21 plumbing services. Call {PHONE} for a free quote. Free referral service, no cost to call.",
      f"Plumber in {loc['name']}, MI",body,faqs=faqs,
      crumbs=[("Home","/"),("Service Areas","/service-areas"),(loc["name"]+", MI",path)],og_image=ikey)
def areas_hub():
    faqs=[("What is your primary service area?","Highland Township, Michigan, including ZIP codes 48356 and 48357."),
          ("Is a contractor always available in nearby towns?","Not always. Coverage depends on each independent contractor. Call (248) 607-7949 to check availability for your ZIP code."),
          ("What local details help when calling?","Whether the home uses a private well or municipal water, septic or sewer service, foundation type, and whether the property is seasonal or lakefront."),
          ("How can homeowners get a free quote in these service areas?","Call (248) 607-7949 for a free quote conversation and ask an independent contractor for a free estimate in writing. There is no cost to call this free referral service."),
          ("Does every town have a page for every service?","Yes. White Lake, Milford, Commerce Township, Hartland, Holly, Waterford, Davisburg, Fenton and Wixom each have a town hub plus a dedicated page for all 21 plumbing services, with local housing, water and septic considerations."),
          ("Who performs plumbing work in these towns?","Independent contractors perform and manage all work. Pro Plumbers Highland is a free referral service and connection service, so licence, insurance and permits should be verified before hiring.")]
    towns='<div class="town-card"><a href="/">Plumber in Highland, MI</a><p>Primary area \u00b7 48356, 48357</p></div>' + "".join(
        f'<div class="town-card"><a href="/service-areas/{l["slug"]}">Plumber in {esc(l["name"])}, MI</a><p>{esc(l["zips"])}</p></div>' for l in LOCATIONS)
    body=page_hero("Service areas","Plumber Service Areas Near Highland, MI",f"<p>The focus is Highland, MI. Independent contractors may also serve the nearby communities below, call {PHONE} to check availability for your ZIP code.</p>","lake")
    body+=f'''
<section class="section"><div class="wrap">
<h2>Highland Township, primary area</h2>
<p class="narrow">Highland is a charter township in western Oakland County, including ZIP codes <strong>48356</strong> and <strong>48357</strong>, and communities such as Highland, East Highland, West Highland, Clyde and Hickory Ridge. Many homes rely on private wells and septic systems, and lakefront and seasonal properties are common. Start on the <a href="/">Highland homepage</a>.</p>
<h2>Nearby communities</h2>
<p>Each town has its own page with local plumbing considerations. Availability varies by contractor.</p>
<div class="town-grid">{towns}</div>
<div class="narrow" style="margin-top:36px">
<h2>Local details worth mentioning</h2>
<ul><li>Private well or municipal water</li><li>Septic system or sewer connection</li><li>Basement, crawl space or slab foundation</li><li>Seasonal or lakefront property</li></ul>
<h3>Well, septic and lake-home plumbing</h3>
<p>Private wells bring pressure tanks, softeners, iron staining and pump cycling into everyday plumbing. Septic systems change drain care, garbage disposal use and main drain line decisions. Lake and seasonal homes add freeze risk in crawl spaces and converted additions. Mentioning those details during a free quote conversation helps an independent contractor scope work correctly.</p>
<h3>Town pages for every plumbing service</h3>
<p>Each nearby town hub links to 21 dedicated service pages, such as drain cleaning in White Lake, water heater repair in Milford, or sump pump services in Waterford. Town service pages cover signs, causes, contractor process, cost factors, local considerations and frequently asked questions.</p>
<h2>Free quote requests across Highland area towns</h2>
<p>Calling {PHONE} costs nothing. Homeowners can describe the problem and ZIP code, then ask an independent contractor for a free estimate in writing. Availability varies by contractor, town and job type.</p>
<h2>All plumbing services</h2>{all_services_links()}
<h2>Local contacts</h2>
<ul><li>Building permits: <a href="https://www.highlandtwp.net" rel="noopener">Highland Township</a>, 205 N. John Street, (248) 887-3791, extension 8.</li>
<li>Septic permits: <a href="https://www.oakgov.com" rel="noopener">Oakland County Health Division</a>, 248-858-1280.</li></ul>
</div></div></section>
{why_section(compact=True)}{faq_html(faqs)}{map_section('Highland')}{cta()}'''
    page("/service-areas","service-areas.html","Plumber Service Areas Near Highland, MI | Free Quote Referrals",
      f"Plumber service areas near Highland, MI (48356, 48357), plus White Lake, Milford, Commerce Township, Hartland, Holly, Waterford, Davisburg, Fenton and Wixom. Call {PHONE} for a free quote.",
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
def guide_faqs(g):
    slug,title,meta,paras,related=g
    names=" and ".join(BY_SLUG[r]["name"].lower() for r in related)
    return [
     (f"What is the main takeaway from this Highland, MI guide?","Local systems decide the right fix. Private wells, septic systems, crawl spaces, lake homes and freeze exposure change diagnosis, permits and cost factors across Highland Township."),
     (f"When should homeowners call about {names}?","Prompt calling matters for active leaks, sewage backup, gas smell, loss of water, rapid pressure loss or repeated failures. Safety steps come first, then a free quote conversation about scope and availability."),
     ("How can homeowners get a free quote after reading this guide?",f"Call {PHONE} for a free quote conversation and ask an independent contractor for a free estimate in writing. There is no cost to call this free referral service."),
     ("Who performs the work described in this guide?","Independent contractors perform and manage all plumbing work. Licence, insurance, permits and warranty terms should be verified before hiring, following the hiring guide on this site."),
     ("Does this guide replace a contractor diagnosis?","No. Guide content is general information for Highland, MI homeowners. A credentialed contractor assessment of the specific home decides scope and pricing."),
    ]
def guide_page(g):
    slug,title,meta,paras,related=g; path=f"/resources/{slug}"; ikey=GUIDE_IMAGE.get(slug,"lake"); faqs=guide_faqs(g)
    rel="".join(f'<li><a href="/services/{r}">{BY_SLUG[r]["name"]}</a></li>' for r in related)
    quick="".join(f'<li><a href="/services/{r}">{BY_SLUG[r]["name"]} in Highland, MI</a></li>' for r in related)
    quick+='<li><a href="/resources">All plumbing guides</a></li><li><a href="/hiring-guide">Hiring guide</a></li>'
    second="lake" if ikey!="lake" else "hero"
    body=page_hero("Resources · Highland, MI",title,f"<p>{esc(meta)}</p>",ikey)
    body+=layout_open()+f'''
<p><em>By the Pro Plumbers Highland Editorial Team. Last updated December 30, 2026. General information only, see the <a href="/editorial-policy">editorial policy</a> and <a href="/disclaimer">disclaimer</a>.</em></p>
<div class="block-card"><h2>{icon("doc")}Highland, MI guide: key points for homeowners</h2>
{''.join(f"<p>{esc(p)}</p>" for p in paras)}</div>
{figure_block(second,"Highland, MI homes and plumbing systems.")}
<div class="block-card"><h2>{icon("check")}What Highland homeowners should check first</h2>
<h3>System type and property details</h3>
<p>Private well or municipal water, septic or sewer service, foundation type, home age and seasonal use all change the correct plumbing scope in Highland Township. Noting those details before calling helps an independent contractor give a useful free estimate.</p>
<h3>Safety and permit considerations</h3>
<p>Gas smell means leaving the home and calling the utility or 911. Flooding near electrical equipment calls for caution and main valve shutoff. Digging requires a MISS DIG 811 call, and permits should be confirmed with Highland Township or Oakland County where septic work is involved.</p>
</div><div class="block-card"><h2>{icon("tag")}Cost factors and free quote conversations</h2>
<p>Access, hidden damage, materials, specialist credentials, permits and restoration work drive cost. Homeowners can call {PHONE} for a free quote conversation, with no cost to call this free referral service, then compare free estimate documents on scope and warranty terms.</p>
<h3>Questions to ask an independent contractor</h3>
<p>Ask for licence number, insurance certificate, permit plan, written scope, payment schedule and warranty terms. The <a href="/hiring-guide">hiring guide</a> explains verification through Michigan LARA step by step.</p></div>
<div class="block-card"><h2>{icon("tool")}Related plumbing services in Highland, MI</h2><ul class="link-cloud">{rel}</ul>
<p>Questions about a specific home? Call <a href="{TEL}">{PHONE}</a> for a free quote and to check contractor availability.</p></div>
'''
    body+=layout_close(sidebar("Related services",quick))
    body+=faq_html(faqs)+map_section("Highland")+cta()
    extra={"@type":"Article","@id":BASE+path+"#article","headline":title,"description":meta,
      "author":{"@type":"Organization","name":"Pro Plumbers Highland Editorial Team"},
      "publisher":{"@id":BASE+"/#organization"},"datePublished":"2026-12-30","dateModified":"2026-12-30",
      "mainEntityOfPage":{"@id":BASE+path+"#webpage"}}
    page(path,f"resources/{slug}.html",f"{title} | Pro Plumbers Highland",meta,title,body,extra=extra,faqs=faqs,ogtype="article",
         crumbs=[("Home","/"),("Resources","/resources"),(title,path)],og_image=ikey)
def resources_hub():
    cards="".join(f'<div class="card"><div class="card-img">{img(GUIDE_IMAGE.get(g[0],"lake"))}</div><h3><a href="/resources/{g[0]}">{esc(g[1])}</a></h3><p>{esc(g[2])}</p></div>' for g in GUIDES)
    body=page_hero("Resources · Highland, MI","Plumbing Resources for Highland, MI Homeowners",f"<p>Practical guides written for Highland lake homes, private wells and septic systems, plus official sources worth bookmarking. Call {PHONE} to check contractor availability.</p>","lake")
    body+=f'''
<section class="section"><div class="wrap"><h2>Guides</h2><div class="grid">{cards}</div>
<div class="narrow" style="margin-top:40px"><h2>Official sources</h2><ul>
<li><a href="https://www.michigan.gov/lara" rel="noopener">Michigan LARA</a>: plumbing licence lookup and licensing information.</li>
<li><a href="https://www.highlandtwp.net" rel="noopener">Highland Township</a>: building permits and township services.</li>
<li><a href="https://www.oakgov.com" rel="noopener">Oakland County</a>: Health Division, septic permits and well guidance.</li>
<li><a href="https://www.michigan.gov/egle" rel="noopener">Michigan EGLE</a>: drinking water and environmental guidance.</li>
<li><a href="https://www.missdig811.org" rel="noopener">MISS DIG 811</a>: call 811 before any digging.</li></ul>
<p>See also the <a href="/hiring-guide">hiring guide</a>, <a href="/editorial-policy">editorial policy</a> and <a href="/faq">FAQs</a>.</p>
<h2>Plumbing topics for Highland, MI homes</h2>
<h3>Wells, septic systems and water quality</h3>
<p>Private wells, pressure tanks, softeners, iron staining and septic-safe drain care are central topics for Highland Township homeowners. Guides explain symptoms, testing and hiring checks without invented credentials or reviews.</p>
<h3>Freeze risk, sump pumps and lake homes</h3>
<p>Seasonal properties, crawl spaces and lake cottages face frozen pipes, sump pump load during snowmelt, and spring start-up damage. Prevention checklists cost far less than burst pipe repair.</p>
<h3>Free quote requests after reading a guide</h3>
<p>Homeowners can call {PHONE} for a free quote conversation and ask an independent contractor for a free estimate in writing. There is no cost to call this free referral service.</p>
</div></div></section>{faq_html(GENERIC_FAQS)}{map_section('Highland')}{cta()}'''
    page("/resources","resources.html","Plumbing Resources for Highland, MI | Free Quote Referrals",
      f"Plumbing guides on frozen pipes, drains, wells, septic care and sump pumps for Highland, MI homes. Call {PHONE} for a free quote. Free referral service, no cost to call.",
      "Plumbing resources hub, Highland, MI",body,faqs=GENERIC_FAQS,crumbs=[("Home","/"),("Resources","/resources")])

def simple(path,file,title,meta,intent,heading,intro,sections,faqs=None,crumb_name=None,map_town=None,hero_image="lake"):
    secs="".join(f'<div class="block-card"><h2>{icon("doc")}{esc(h)}</h2>'+(b if b.strip().startswith("<") else f"<p>{esc(b)}</p>")+"</div>" for h,b in sections)
    quick='<li><a href="/services">All plumbing services</a></li><li><a href="/service-areas">Service areas</a></li><li><a href="/resources">Plumbing guides</a></li><li><a href="/hiring-guide">Hiring guide</a></li><li><a href="/faq">FAQs</a></li><li><a href="/contact">Contact</a></li>'
    body=page_hero("Pro Plumbers Highland · Michigan",heading,f"<p>{esc(intro)}</p>",hero_image)
    body+=layout_open()+f'''{secs}
<div class="block-card"><h2>{icon("tag")}Free quote requests in Highland, MI</h2>
<p>Homeowners can call {PHONE} for a free quote conversation and ask an independent contractor for a free estimate in writing. There is no cost to call this free referral service, and availability varies by contractor and area.</p>
<h3>Details that help during the first call</h3>
<p>Problem description, ZIP code, water supply, septic or sewer setup, foundation type and seasonal use all help an independent contractor scope plumbing work accurately.</p>
<h3>Verification before hiring</h3>
<p>Licence, insurance, permits, written scope, payment schedule and warranty terms should be verified before hiring. The <a href="/hiring-guide">hiring guide</a> covers Michigan LARA lookup and Highland Township permit checks.</p></div>
'''
    body+=layout_close(sidebar("Helpful links",quick))
    body+=(faq_html(faqs) if faqs else "")+(map_section(map_town) if map_town else "")+cta()
    page(path,file,title,meta,intent,body,faqs=faqs,crumbs=[("Home","/"),(crumb_name or heading,path)])
GENERIC_FAQS=[
 ("Is Pro Plumbers Highland a plumbing company?","No. Pro Plumbers Highland is a free referral service and connection service. Independent contractors perform and manage all plumbing work, and licence, insurance and permit plans should be verified before hiring."),
 ("What does a free quote mean here?","Homeowners can call (248) 607-7949 for a free quote conversation and a free estimate discussion with an independent contractor. There is no cost to call the referral service, and the contractor sets pricing for any work in writing."),
 ("How can a Michigan plumbing licence be checked?","Ask the contractor for a name and licence number, then search the Michigan LARA licence lookup. The hiring guide on this site walks through licence, insurance and permit checks step by step."),
 ("Which areas are covered?","Highland Township, Michigan, including ZIP codes 48356 and 48357, is the primary area. Nearby towns such as White Lake, Milford, Commerce Township, Hartland, Holly, Waterford, Davisburg, Fenton and Wixom have dedicated pages, and availability varies by contractor."),
]
def static_pages():
    simple("/about","about.html","About This Free Referral Service | Highland, MI Plumber Referrals",
      "Pro Plumbers Highland is a free referral service in Highland, Michigan, connecting homeowners with independent plumbing contractors. Call (248) 607-7949 for a free quote.",
      "About this free referral service, Highland, MI","About This Free Referral Service",
      "A Highland, Michigan referral service for homeowners who need an independent plumber, with the model stated plainly on every page.",
      [("What this service is","Pro Plumbers Highland helps Highland, Michigan homeowners connect with independent plumbing contractors for repairs, installations and projects. The focus is local: lake homes, private wells, septic systems, crawl spaces, sump pumps and freeze-prone plumbing. Homeowners searching for a plumber near Highland, MI can call (248) 607-7949 for a free quote conversation, with no cost to call."),
       ("What this service is not","This site is not a plumbing company, and no plumbing work is performed by the referral service. Independent contractors perform and manage all work, set pricing and schedules, and carry responsibility for licensing, insurance, permits and workmanship."),
       ("Why the disclosure matters","Homeowners deserve to know exactly who will enter the home and stand behind the work. That is why the connection-service disclosure appears across this site, and why the hiring guide teaches licence, insurance and permit checks instead of asking for blind trust."),
       ("Local knowledge, stated honestly","Highland Township is a rural, lake-heavy community in western Oakland County. Many homes rely on private wells and septic systems rather than municipal water and sewer, and seasonal lake properties add freeze risk that suburban housing rarely faces. Content on this site reflects those realities, and local claims are phrased conservatively where facts vary by property."),
       ("How the referral process works","<h3>Step 1: Describe the project</h3><p>Call (248) 607-7949 or request a callback, noting the problem, ZIP code, and whether the home uses a private well or septic system.</p><h3>Step 2: Talk with an independent contractor</h3><p>Discuss scope, pricing basis and schedule directly with an available contractor, and ask for a free estimate in writing.</p><h3>Step 3: Verify, then decide</h3><p>Check licence, insurance and written scope before agreeing to anything. The hiring decision stays with the homeowner.</p>"),
       ("Areas covered","Highland, MI (48356 and 48357) is the primary area. Dedicated pages also cover White Lake, Milford, Commerce Township, Hartland, Holly, Waterford, Davisburg, Fenton and Wixom, with a separate page for every service in every town. Availability varies by contractor and area."),
       ("How to make contact",f"Call {PHONE} for a free quote, or use the contact page to request a callback. Availability varies by contractor and area, so calling to check the ZIP code is the fastest route.")],
      faqs=GENERIC_FAQS,crumb_name="About This Service",map_town="Highland",hero_image="why")
    body=page_hero("Contact · Highland, MI","Contact a Plumber Referral Service in Highland, MI",f"<p>Call {PHONE} for a free quote and to check availability, or request a callback below. This is a free referral service with no cost to call.</p>","why")
    body+=f'''
<section class="section"><div class="wrap narrow"><h2>Request a callback for a free estimate</h2>
<p>Share the project details below and an independent contractor may follow up about scope and pricing. A free estimate conversation helps homeowners compare written scopes before hiring anyone.</p>{form_html()}
<h2>Before calling about a plumbing problem</h2>
<h3>Details that help a contractor respond</h3>
<ul><li>The problem, its location in the home, and the ZIP code.</li>
<li>Whether the home uses a private well or municipal water.</li>
<li>Whether the home uses a septic system or a sewer connection.</li>
<li>Foundation type, such as basement, crawl space or slab, and whether the property is seasonal or lakefront.</li></ul>
<h3>Emergencies and safety</h3>
<ul><li>For a major leak, shut off the main water valve first and keep clear of wet electrical areas.</li>
<li>If a gas smell is present, leave the home, then call the gas utility or 911 from outside.</li>
<li>Never mix drain-cleaning chemicals, and call MISS DIG 811 before any digging.</li></ul>
<h2>Plumbing services available to ask about</h2>
<p>Emergency plumbing, drain cleaning, water heater repair and installation, burst pipe repair, sump pumps, well pump and pressure tank work, leak detection, repiping, fixtures, water treatment, gas line work and outdoor seasonal plumbing each have a dedicated Highland, MI page, plus matching pages for nine nearby towns.</p>
{all_services_links()}
<p>Read the <a href="/hiring-guide">hiring guide</a> for licence, insurance and permit checks before hiring any contractor.</p></div></section>
{faq_html(GENERIC_FAQS)}{map_section('Highland')}{cta()}'''
    page("/contact","contact.html","Contact | Plumber Referral Service in Highland, MI",
      f"Call {PHONE} for a free quote or request a callback for plumbing projects in Highland, MI. Free referral service, no cost to call. Independent contractors do the work.",
      "Contact plumber referral service, Highland, MI",body,faqs=GENERIC_FAQS,crumbs=[("Home","/"),("Contact","/contact")])
    faqs=HOME_FAQS+[("Does the referral service charge homeowners?","There is no cost to call this free referral service, and homeowners can ask for a free quote and free estimate discussion. Pricing for any plumbing work is set by the independent contractor and should be confirmed in writing."),
      ("Can homeowners choose which contractor to hire?","Yes. The hiring decision stays with the homeowner. Licence, insurance and written scope should be verified, and hiring should only proceed when the homeowner is comfortable."),
      ("What information helps when calling?","The problem, its location, the ZIP code, and whether the home uses a private well or septic system."),
      ("Are reviews or ratings published on this site?","No invented reviews, star ratings or testimonials are published. Contractor reviews belong to each contractor under that business name, and the review and testimonial policy explains the approach.")]
    simple("/faq","faq.html","Plumbing FAQs | Plumber in Highland, MI",
      "Answers about hiring a plumber in Highland, MI: licences, permits, wells, septic systems, free quote requests and how this free referral service works.",
      "Plumbing FAQs, Highland, MI","Frequently Asked Questions About Hiring a Plumber in Highland, MI",
      "Straight answers about the referral model, free quote requests, and hiring checks for Highland, Michigan homeowners.",
      [("Start with the hiring guide","Most expensive plumbing mistakes happen before work begins: unverified licences, missing permits and vague verbal scopes. The <a href=\"/hiring-guide\">hiring guide</a> covers each check step by step, including Michigan LARA licence lookup, insurance certificates and Highland Township permits."),
       ("Local guides for Highland homes","Frozen pipes, drain problems, low well pressure, water heaters, hidden leaks, sump pumps and septic-safe drain care each have a dedicated guide in <a href=\"/resources\">resources</a>, written for lake homes, private wells and septic systems."),
       ("Free quote and free estimate requests","Calling (248) 607-7949 costs nothing, and homeowners can ask an independent contractor for a free quote and a free estimate in writing. Pricing for work itself is set by the contractor, so written scopes matter more than verbal figures."),
       ("Service areas","Highland, MI is the primary area, with dedicated pages for White Lake, Milford, Commerce Township, Hartland, Holly, Waterford, Davisburg, Fenton and Wixom, plus a page for every service in every town. Availability varies by contractor.")],faqs=faqs,crumb_name="FAQs",map_town="Highland")
    simple("/hiring-guide","hiring-guide.html","Contractor Verification and Hiring Guide | Highland, MI",
      "How to verify a Michigan plumbing licence, insurance and permits in Highland Township before hiring an independent contractor. Call (248) 607-7949 for a free quote.",
      "Hiring guide, Highland, MI","Contractor Verification and Hiring Guide",
      "Steps for Highland, Michigan homeowners to follow before hiring any independent plumbing contractor, however that contractor was found.",
      [("1. Verify the licence","<p>Michigan licenses plumbing contractors, master plumbers and journey plumbers. Ask for the name and licence number, then search the <a href=\"https://www.michigan.gov/lara\" rel=\"noopener\">Michigan LARA licence lookup</a>. The Bureau of Construction Codes licensing section can also be reached at 517-241-9316.</p><h3>Specialist credentials</h3><p>Gas, well and septic work may require additional credentials beyond a plumbing licence. Verify the credential that applies to the exact job, and ask who will actually be on site.</p>"),
       ("2. Check insurance","<p>Ask for a certificate of liability insurance and call the insurer to confirm the policy is active. Ask about workers compensation coverage for anyone working on the property, and confirm the business name on the certificate matches the name on the written scope.</p>"),
       ("3. Confirm permits","<p>Contact the <a href=\"https://www.highlandtwp.net\" rel=\"noopener\">Highland Township Building Department</a> at (248) 887-3791, extension 8. Septic permits run through the <a href=\"https://www.oakgov.com\" rel=\"noopener\">Oakland County Health Division</a> at 248-858-1280.</p><h3>Who pulls the permit</h3><p>Ask the contractor who obtains permits and schedules inspections. Caution is warranted if a homeowner is asked to pull a permit on a contractor behalf, because permit responsibility usually follows the party doing the work.</p>"),
       ("4. Put the agreement in writing","<p>A written scope should cover business name, address and licence number, scope of work and materials, start date and timeline, payment schedule, cleanup, change approvals and warranty terms. Full payment before work begins is a warning sign.</p><h3>Free quote and free estimate comparisons</h3><p>Homeowners can request a free quote and a free estimate from more than one contractor and compare written scopes line by line. The lowest figure with the vaguest scope is rarely the safest choice.</p>"),
       ("5. Questions to ask before hiring","<ul><li>Who will be on site, and will subcontractors be involved?</li><li>Has the contractor worked on well-connected or septic-connected homes?</li><li>What happens if hidden damage is found after opening a wall or floor?</li><li>How is pricing set, and what could change the final figure?</li><li>What warranty terms apply to labour and parts, in writing?</li></ul>"),
       ("Warning signs","<p>No licence number or reluctance to share one, pressure to decide immediately, cash-only demands, full payment upfront, and vague or missing written agreements all justify walking away and calling another contractor.</p>"),
       ("Safety basics for Highland homes","<p>Know the location of the main water valve. Call MISS DIG 811 before any digging. Leave the home if a gas smell is present, then call the utility or 911. Never mix drain-cleaning chemicals. Seasonal and lake homes deserve a written winterising checklist.</p>")],
      faqs=GENERIC_FAQS,crumb_name="Hiring Guide",map_town="Highland",hero_image="hero")
    simple("/editorial-policy","editorial-policy.html","Editorial Policy | Pro Plumbers Highland",
      "How plumbing guides for Highland, MI homeowners are researched, sourced and corrected, without invented credentials or reviews.",
      "Editorial policy","Editorial Policy",
      "How guides on this site are produced, sourced and corrected.",
      [("Purpose","<p>Resources on this site help Highland homeowners understand plumbing problems, hiring checks and local systems such as wells and septic tanks. Content is general information, not a substitute for assessment of a specific home by a credentialed contractor.</p>"),
       ("Sourcing","<p>Official sources are preferred, including Michigan LARA, Highland Township, Oakland County, Michigan EGLE and MISS DIG 811, with links provided where relevant. Local claims are phrased conservatively where facts vary by property, such as well depth, water hardness and septic configuration.</p><h3>Local facts and limits</h3><p>Highland Township housing ranges from lakefront cottages to rural lots, so statements about wells, septic systems and freeze risk describe common patterns rather than every property.</p>"),
       ("Authorship","<p>Guides are published by the Pro Plumbers Highland Editorial Team. No author credentials, licences or field experience are claimed beyond what can be substantiated.</p>"),
       ("Corrections and updates","<p>Guides carry a last-updated date. Errors can be reported through the contact page, and confirmed errors are corrected in the guide text.</p>"),
       ("Reviews and ratings","<p>No invented reviews, star ratings or testimonials are published. The <a href=\"/review-testimonial-policy\">review and testimonial policy</a> explains how genuine feedback would be handled.</p>"),
       ("Commercial relationships","<p>Pro Plumbers Highland is a free referral service. Editorial content is written to help homeowners hire carefully, including verification steps that apply to any contractor, however that contractor was found.</p>")],
      faqs=GENERIC_FAQS,crumb_name="Editorial Policy")
    simple("/review-testimonial-policy","review-testimonial-policy.html","Review and Testimonial Policy | Pro Plumbers Highland",
      "No invented reviews or ratings are published. How genuine feedback about Highland, MI plumbing referrals is handled and verified.",
      "Review and testimonial policy","Review and Testimonial Policy",
      "No invented reviews and no borrowed ratings. The policy is stated plainly here.",
      [("No fabricated feedback","<p>Fake reviews, star ratings and testimonials are not published on this site, and ratings belonging to independent contractors are never presented as ratings of the referral service.</p>"),
       ("Contractor reviews belong to contractors","<p>Independent contractors are responsible for reviews and reputation under each business name. Homeowners should check a contractor reviews under that name before hiring, alongside licence and insurance verification.</p><h3>Reading reviews carefully</h3><p>Look for patterns over time, specific job details, and how a business responds to criticism. A small number of detailed reviews usually says more than a perfect score with no detail.</p>"),
       ("If feedback is published in future","<p>Any testimonial published in future will come from a real, identifiable experience, used with permission, and labelled with context. Incentivised feedback and feedback edited to mislead will not be used.</p>"),
       ("Reporting concerns","<p>Concerns about feedback associated with this site can be raised through the contact page for investigation.</p>")],
      faqs=GENERIC_FAQS,crumb_name="Review and Testimonial Policy")
    simple("/privacy-policy","privacy-policy.html","Privacy Policy | Pro Plumbers Highland",
      "How contact details shared through calls and callback requests are handled, including sharing with independent plumbing contractors.",
      "Privacy policy","Privacy Policy",
      "How information shared through calls and callback requests is used. Legal review of this page is recommended before launch on a custom domain.",
      [("Information collected","<p>Calls and callback requests may include name, phone number, ZIP code, service needed and project description, plus technical information from the browser used to access the site.</p>"),
       ("How information is used","<p>Information is used to connect homeowners with independent plumbing contractors who may make contact about a project, including by phone or text where consent has been given, and to operate and improve the website.</p><h3>Free quote requests</h3><p>Details supplied with a free quote or free estimate request are shared for the purpose of responding to that request.</p>"),
       ("Sharing with independent contractors","<p>Submitting a request means details may be shared with independent contractors for the purpose of responding to the project. Those contractors are independent businesses responsible for handling of personal information under respective privacy practices.</p>"),
       ("Calls","<p>Calls may be recorded or monitored for quality and lead-verification purposes where permitted by law, with notice provided where required.</p>"),
       ("Choices and requests","<p>Homeowners may ask for contact to stop, and may request access to or deletion of information supplied, subject to legal obligations. Requests can be made by phone at (248) 607-7949 or through the contact page.</p>"),
       ("Contact","<p>Privacy questions can be raised by calling (248) 607-7949 or through the contact page.</p>")],
      faqs=GENERIC_FAQS,crumb_name="Privacy Policy")
    simple("/terms","terms.html","Terms of Use | Pro Plumbers Highland",
      "Terms for using this Highland, MI free referral service website. Independent contractors perform all plumbing work.",
      "Terms of use","Terms of Use",
      "Terms governing use of this website and free referral service. Legal review of this page is recommended before launch on a custom domain.",
      [("Free referral service only","<p>Pro Plumbers Highland is a free referral service and connection service, with no cost to call. No plumbing work is performed by the referral service, contractors are not employees of the referral service, and availability, pricing, licensing, insurance and workmanship remain the responsibility of each independent contractor.</p>"),
       ("Homeowner responsibility","<p>Homeowners are responsible for verifying licence, insurance, permits and written scope before hiring, and for any agreement made directly with a contractor.</p><h3>Free quote and free estimate terms</h3><p>A free quote or free estimate is a pricing conversation with an independent contractor. Final pricing, scope and warranty terms belong in the written agreement between homeowner and contractor.</p>"),
       ("Availability limits","<p>Availability varies by contractor, area, time of day and job type. Nothing on this site promises a match, a response time, a price or an outcome.</p>"),
       ("Website content","<p>Guides and resources are general information, not professional advice for a specific property. The editorial policy and disclaimer explain the limits of published content.</p>"),
       ("Acceptable use","<p>Misuse of the site, false requests and attempts to disrupt operation are prohibited.</p>"),
       ("Changes to terms","<p>Terms may be updated, and the version published on this page applies to use of the site.</p>")],
      faqs=GENERIC_FAQS,crumb_name="Terms")
    simple("/disclaimer","disclaimer.html","Disclaimer | Pro Plumbers Highland",
      "Disclaimer for Highland, MI plumbing guides and this free referral service. General information only, verify credentials before hiring.",
      "Disclaimer","Disclaimer",
      "Important limits on information published on this site.",
      [("General information only","<p>Content on this site is general information about plumbing topics and hiring checks. Content is not a diagnosis of a specific property and does not replace assessment by a credentialed contractor.</p>"),
       ("Independent contractors","<p>Independent contractors perform and manage all work. Licensing, insurance, pricing and workmanship are not warranted by the referral service, and each item should be verified before hiring.</p><h3>Warranty questions</h3><p>Warranty terms for labour and parts should be obtained from the contractor in writing before work begins.</p>"),
       ("Safety","<p>If a gas smell is present, leave the home and call the utility or 911. Flooding near electrical equipment, or any danger to people, calls for 911. Call MISS DIG 811 before digging.</p>"),
       ("External links","<p>Links to official sources such as Michigan LARA, Highland Township and Oakland County are provided for convenience. Those bodies control respective content and requirements.</p>"),
       ("Illustrative photos","<p>Photos on this site are illustrative and do not depict specific contractors, employees, vehicles or completed jobs.</p>"),
       ("No invented credentials","<p>No licences, reviews, ratings or business history are claimed without substantiation. Anything appearing to do so can be reported through the contact page for correction.</p>")],
      faqs=GENERIC_FAQS,crumb_name="Disclaimer")
def not_found():
    faqs=GENERIC_FAQS[:4]
    body=f'''<section class="page-hero"><div class="wrap"><p class="eyebrow">404</p><h1>Page Not Found</h1>
<p>That page does not exist. Try the <a href="/" style="color:#ffb27a">homepage</a>, <a href="/services" style="color:#ffb27a">services</a>, <a href="/service-areas" style="color:#ffb27a">service areas</a> or <a href="/resources" style="color:#ffb27a">resources</a>, or call <a href="{TEL}" style="color:#ffb27a"><strong>{PHONE}</strong></a> for a free quote.</p>
<p class="disclosure">{DISCLOSURE}</p></div></section>
<section class="section"><div class="wrap narrow"><h2>Popular plumbing services in Highland, MI</h2>{all_services_links()}
<h3>Free quote requests</h3><p>Call (248) 607-7949 for a free quote conversation. There is no cost to call this free referral service.</p><h3>Popular towns</h3><h2>Service areas near Highland, MI</h2>{all_locations_links()}</div></section>
{faq_html(faqs)}{cta()}'''
    page("/404","404.html","Page Not Found | Pro Plumbers Highland","The requested page could not be found. Call (248) 607-7949 for a free quote from an independent plumber in Highland, MI.",
      "404",body,faqs=faqs,noindex=True)

def main():
    (ROOT/"assets").mkdir(exist_ok=True)
    (ROOT/"assets/style.css").write_text(CSS); (ROOT/"assets/site.js").write_text(JS)
    (ROOT/"favicon.svg").write_text(FAVICON)
    write_favicon_ppm(ROOT/"favicon.ppm")
    (ROOT/"site.webmanifest").write_text(WEBMANIFEST)
    homepage(); services_hub()
    for s in SERVICES: service_page(s)
    areas_hub()
    for loc in LOCATIONS: location_page(loc)
    for loc in LOCATIONS:
        for s in SERVICES: combo_page(s,loc)
    resources_hub()
    for g in GUIDES: guide_page(g)
    static_pages(); not_found()
    urls=sorted(set(p for p,_,_ in PAGES), key=lambda x:(x!="/",x))
    sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm+="".join(f"<url><loc>{BASE}{u}</loc><lastmod>2026-12-30</lastmod></url>\n" for u in urls)+"</urlset>\n"
    (ROOT/"sitemap.xml").write_text(sm)
    (ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    (ROOT/"_redirects").write_text("# Pretty-URL hosting: serve clean URLs from .html files; 301 .html -> clean.\n# Netlify-style examples (adapt to host):\n# /index.html / 301\n# /services/:slug.html /services/:slug 301\n# /service-areas/:town/:service.html /service-areas/:town/:service 301\n# /service-areas/:slug.html /service-areas/:slug 301\n# /resources/:slug.html /resources/:slug 301\n# /:slug.html /:slug 301\n# /blog/* /resources/:splat 301\n# /plumber-highland-mi / 301\n")
    km="# Keyword-to-URL Map, plumbinghighland.com\n\nClean canonical URLs (no .html, no trailing slash). One primary intent per URL.\n\n| URL | Primary intent | Title |\n|---|---|---|\n"
    seen={}
    for p,t,i in PAGES: seen[p]=(t,i)
    for p in urls: km+=f"| {p} | {seen[p][1]} | {seen[p][0]} |\n"
    (ROOT/"docs/keyword-map.md").parent.mkdir(exist_ok=True)
    (ROOT/"docs/keyword-map.md").write_text(km)
    print(f"Built {len(urls)} indexable pages")
if __name__=="__main__": main()
