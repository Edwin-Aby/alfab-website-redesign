"""Builds index.html, creations.html and marketing.html.  Run:  python3 build/build.py"""
import html, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from projects import DONE, PLANT
import json
from products import BRANDS, EXTRAS, CUSTOMERS
e = html.escape
ML = "https://static.wixstatic.com/shapes/2c47c2_5a9cc8bd34f64fe1a676c1f6b4bba9ea.svg"; CL = "assets/img/alfab-logo.svg"; WORD = "assets/img/alfab-word-ink.svg"
ADDR = "Dream Chalet, 27/848, Mavelipuram Zone 2, near Good Earth Apartments, Kakkanad, Kochi 682030"
MAP = "https://www.google.com/maps/search/?api=1&amp;query=Dream+Chalet+Mavelipuram+Kakkanad+Kochi+682030"
DIRS = "https://www.google.com/maps/dir/?api=1&amp;destination=Dream+Chalet+Mavelipuram+Kakkanad+Kochi+682030"
MAPQ = "Dream Chalet Mavelipuram Kakkanad Kochi 682030"   # what the map shows on every page: one office for both companies
I = {
 "call": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" aria-hidden="true"><path d="M5 3h4l2 5-2.6 1.8a12 12 0 0 0 5.8 5.8L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/></svg>',
 "wa": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" aria-hidden="true"><path d="M3.5 20.5l1.3-4.4A8.5 8.5 0 1 1 8 19.3z"/><path d="M8.8 8.4c0 3.6 3.2 6.8 6.8 6.8l.6-1.7-2-1-1 .9a5.6 5.6 0 0 1-2.6-2.6l.9-1-1-2z" fill="currentColor" stroke="none"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" aria-hidden="true"><path d="M3 5h18v14H3z"/><path d="M3 6l9 7 9-7"/></svg>',
 "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.4"/></svg>',
 "clock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg>',
}
CONTACT = {
 "creations": dict(ph=[("+919447146469","+91 94471 46469"),("+919995892760","+91 99958 92760")], wa="919447146469", mail="kmeinfra@gmail.com"),
 "marketing": dict(ph=[("+919497212345","+91 94972 12345"),("+919446006469","+91 94460 06469")], wa="919497212345", mail="aby.alfab@gmail.com"),
}

# The site's address, for the picture shown when a link is shared. Change it to https://www.alfab.in/ once that domain is connected.
SITE = "https://headless-kajtrykicim-infoalfabcreations-1412.wix-site-host.com/"
SHARE = {"": ("home", "The Alfab name over an apartment tower at dusk"), "creations.css": ("creations", "Alfab Creations LLP, with an apartment tower"), "marketing.css": ("marketing", "Alfab Marketing and Sales, with one building clad in silver, red and white ACP")}

def style(*names):
    "The style files, written into the page itself, so a page can show after one request instead of two"
    t = "".join(open(f"{ROOT}/assets/{n}").read() for n in names if n)
    t = re.sub(r"/\*.*?\*/", "", t, flags=re.S); t = re.sub(r"\n\s*", "\n", t).strip()
    return t.replace("url(", "url(assets/")

def facts(css):
    "What Google reads about the company or companies on a page. Everything here is also written on the site itself."
    org = lambda k, name, kind, page, extra: {"@type": kind, "@id": SITE + page + "#company", "name": name, "url": SITE + page, "image": f"{SITE}assets/share/{k}.jpg", "telephone": [t for t, _ in CONTACT[k]["ph"]], "email": CONTACT[k]["mail"],
        "address": {"@type": "PostalAddress", "streetAddress": "Dream Chalet, 27/848, Mavelipuram Zone 2, near Good Earth Apartments, Kakkanad", "addressLocality": "Kochi", "addressRegion": "Kerala", "postalCode": "682030", "addressCountry": "IN"},
        "openingHoursSpecification": {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], "opens": "09:00", "closes": "18:00"}, "areaServed": "Kerala", **extra}
    c = org("creations", "Alfab Creations LLP", "GeneralContractor", "creations.html", {"alternateName": "K.M.E Infrastructure", "knowsAbout": ["Construction", "Fabrication", "Facade design", "Interior work"], "sameAs": ["https://www.facebook.com/kmeliasconstructions"]})
    m = org("marketing", "Alfab Marketing & Sales Pvt. Ltd.", "HomeAndConstructionBusiness", "marketing.html", {"knowsAbout": ["Aluminium composite panels (ACP)", "HPL cladding", "Zinc cladding", "Facade cladding", "Ceilings", "Flooring"]})
    site = {"@type": "WebSite", "name": "Alfab", "url": SITE}
    return json.dumps({"@context": "https://schema.org", "@graph": {"": [site, c, m], "creations.css": [c], "marketing.css": [m]}[css]}, separators=(",", ":"))

def head(title, desc, css=""):
    pic, alt = SHARE[css]; here = SITE + css.replace(".css", ".html")
    # The next page starts loading as a finger touches its link (site.js adds: as a mouse reaches it). Any earlier made phones hold 8 to 18 MB more.
    ahead = json.dumps({"prefetch": [{"urls": [u for u in ("index.html", "creations.html", "marketing.html") if u != (css.replace(".css", ".html") or "index.html")], "eagerness": "conservative"}]})
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:site_name" content="Alfab">
<meta property="og:image" content="{SITE}assets/share/{pic}.jpg"><meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{alt}"><meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{here}"><meta property="og:url" content="{here}">
<script type="application/ld+json">{facts(css)}</script>
<link rel="icon" href="assets/img/favicon.svg">
<link rel="preload" href="assets/fonts/urbanist-latin.woff2" as="font" type="font/woff2" crossorigin>
<style>{style("site.css", css)}</style>
<script type="speculationrules">{ahead}</script>
<script>document.documentElement.classList.add("js")</script>
</head>'''

def header(page):
    logo = {"home": f'<img src="{WORD}" alt="Alfab" width="112" height="22">',
            "creations": f'<img src="{CL}" alt="Alfab Creations LLP" width="169" height="36">',
            "marketing": f'<img src="{ML}" alt="Alfab Marketing &amp; Sales Pvt. Ltd." width="179" height="36">'}[page]
    cur = lambda p: ' aria-current="page"' if p == page else ""
    about = "#about" if page == "home" else "index.html#about"
    return f'''
<body class="{page}">
<a class="skip" href="#main">Skip to content</a>
<header class="bar">
  <div class="wrap">
    <a class="logo" href="index.html"{' aria-label="Alfab, home"' if page=="home" else ' aria-label="Alfab home page"'}>{logo}</a>
    <button class="menu-btn" aria-expanded="false" aria-controls="nav">Menu<i aria-hidden="true"></i></button>
    <nav class="nav" id="nav" aria-label="Main">
      <a class="n-cre" style="--i:0" href="creations.html"{cur("creations")}>Creations</a>
      <a class="n-mkt" style="--i:1" href="marketing.html"{cur("marketing")}>Marketing &amp; Sales</a>
      <a style="--i:2" href="index.html"{cur("home")}>Home</a>
      <a style="--i:3" href="{about}">Our story</a>
      <a class="n-cta" style="--i:4" href="#contact">Contact</a>
    </nav>
  </div>
</header>'''

def contact(page, title, topics, placeholder):
    c = CONTACT["creations" if page != "marketing" else "marketing"]
    pick = '''
        <fieldset class="pick" style="margin-inline:0;padding:0"><legend class="sr">Which branch do you need?</legend>
          <label class="sel"><input type="radio" name="branch" value="creations" checked>Creations</label>
          <label><input type="radio" name="branch" value="marketing">Marketing &amp; Sales</label>
        </fieldset>''' if page == "home" else ""
    ph = "".join(f'<li><a data-ph="{i}" href="tel:{t}">{I["call"]}<span>{s}</span></a></li>' for i,(t,s) in enumerate(c["ph"]))
    if page == "marketing": ph += f'<li><a href="tel:+914842421522">{I["call"]}0484 242 1522 (office)</a></li>'
    opts = "".join(f"<option>{t}</option>" for t in topics)
    return f'''
  <section class="band contact on-dark" id="contact">
    <div class="wrap grid">
      <div>
        <h2 class="wipe">{title}</h2>{pick}
        <ul class="ways">
          {ph}
          <li><a data-wa href="https://wa.me/{c["wa"]}">{I["wa"]}Message us on WhatsApp</a></li>
          <li><a data-mail href="mailto:{c["mail"]}">{I["mail"]}<span>{c["mail"]}</span></a></li>
          <li><div>{I["clock"]}Monday to Saturday, 9 am to 6 pm</div></li>
          <li><a href="{MAP}" target="_blank" rel="noopener">{I["pin"]}{ADDR}</a></li>
        </ul>
      </div>
      <form id="enquiry" novalidate>
        <label class="f">Your name<input name="name" autocomplete="name" required></label>
        <label class="f">Phone number<input name="phone" type="tel" inputmode="tel" autocomplete="tel" required></label>
        <label class="f">What do you need?<select name="topic">{opts}</select></label>
        <label class="f">Where is the site?<input name="location" autocomplete="address-level2" placeholder="e.g. Kakkanad"></label>
        <label class="f">Anything else we should know?<textarea name="message" placeholder="{placeholder}"></textarea></label>
        <div class="send">
          <button class="btn light" value="wa">{I["wa"]}Send on WhatsApp</button>
          <button class="btn outline-light" value="mail">{I["mail"]}Send by email</button>
        </div>
        <p class="note" role="status"></p>
      </form>
      <div class="where">
        <div class="map" data-q="{MAPQ}"><a href="{MAP}" target="_blank" rel="noopener"><svg class="mpin" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 22s7.5-6.7 7.5-12.4a7.5 7.5 0 0 0-15 0C4.5 15.3 12 22 12 22z"/><circle cx="12" cy="9.6" r="2.7"/></svg><b>See our office on the map</b></a></div>
        <a class="dir" href="{DIRS}" target="_blank" rel="noopener">Get directions</a>
      </div>
    </div>
  </section>
</main>'''

def footer(page, js=""):
    logo = {"home": f'<img class="own white-logo" src="{WORD}" alt="Alfab" width="133" height="26">',
            "creations": f'<img class="white-logo" src="{CL}" alt="Alfab Creations LLP" width="187" height="40">',
            "marketing": f'<img class="white-logo" src="{ML}" alt="Alfab Marketing &amp; Sales Pvt. Ltd." width="199" height="40">'}[page]
    tag = {"home":"Alfab Creations LLP and Alfab Marketing &amp; Sales Pvt. Ltd.","creations":"Alfab Creations LLP, formerly K.M.E Infrastructure.","marketing":"Alfab Marketing &amp; Sales Pvt. Ltd., an ISO 9001:2015 certified company."}[page]
    c = CONTACT["creations" if page != "marketing" else "marketing"]
    dock = (f'<a href="creations.html">Creations</a><a href="marketing.html">Marketing</a><a href="#contact">Contact us</a>' if page == "home" else
            f'<a href="tel:{c["ph"][0][0]}">{I["call"]}Call</a><a href="https://wa.me/{c["wa"]}">{I["wa"]}Chat</a><a href="#contact">Get a quote</a>')
    s = f'\n<script src="assets/{js}?v=17" defer></script>' if js else ""
    return f'''
<footer class="foot on-dark">
  <div class="wrap">
    <div class="cols">
      <div>{logo}<p style="margin-top:18px">{ADDR}, Kerala</p></div>
      <div><h3>Alfab</h3><ul><li><a href="creations.html">Creations</a></li><li><a href="marketing.html">Marketing &amp; Sales</a></li><li><a href="index.html#about">Our story</a></li></ul></div>
      <div><h3>Creations</h3><ul><li><a href="creations.html#projects">All projects</a></li><li><a href="creations.html#plant">Plant and machinery</a></li><li><a href="https://www.facebook.com/kmeliasconstructions">Facebook</a></li></ul></div>
    </div>
    <p class="legal">&copy; <span data-year>2026</span> {tag}</p>
    <p class="credit">Website designed by Edwin Aby</p>
  </div>
</footer>
<nav class="dock" aria-label="Quick actions">{dock}</nav>
<script src="assets/site.js?v=17" defer></script>{s}
</body>
</html>
'''

# ------------------------------------------------------------------ Home
MOM = [("1968","K.M. Elias registers as a contractor, working for the PWD, Kerala Water Authority and Forest Department.",1),
("1981","The firm moves into roads and bridges.",0),("1984","K.M. Elias becomes a promoter of Noble Tech Engineering Contractors, Kochi.",0),
("1991","Southern Railway work: stations, platforms and track.",0),("1995","Aby Elias takes on his first projects after his MBA.",1),
("1998","K.M. Elias Construction Pvt. Ltd. is registered.",0),("2007","First ISO 9001 certification for the construction firm, renewed in 2009.",0),
("2010","The construction company launches a new logo.",0),("2016","The construction firm is certified to ISO 9001:2015 for quality.",1),
("2017","Certified for site safety, updated to ISO 45001:2018 in 2020.",0),("2024","Schools, tech parks and apartment towers handed over in Kochi and Thrissur.",1),
("2026","K.M.E Infrastructure becomes Alfab Creations LLP, with nearly 100 projects completed.",1)]
MKT = [("2003","Aby Elias starts Alfab Marketing &amp; Sales after a long study of Kerala's building industry."),
("Soon after","The name spreads quickly, and ISO 9001 certification follows."),
("Over the years","Alfab becomes channel partner and main distributor in Kerala for many premium brands."),
("Along the way","Banks, hotels, hospitals, jewellers and builders join the customer list."),
("2026",f"A new catalogue with {len(BRANDS)+len(EXTRAS)} product ranges, led by ACP.")]
def tl(items): return "".join(f'<li{"" if len(i)<3 or i[2] else " class=minor"}><b>{i[0]}</b><p>{i[1]}</p></li>' for i in items)
def home():
    sky = "".join(f'<b style="--h:{h}%;--i:{i}"></b>' for i,h in enumerate((22,34,30,52,44,70,62,100)))
    lay = "0010011010110010111011011101111011111111"
    pan = "".join(f'<u class="{"o" if x=="0" else ""}" style="--n:{i%10+i//10}"></u>' for i,x in enumerate(lay))
    sh = "".join(f'<span style="--d:{(i%4)+(i//4)}"></span>' for i in range(24))
    return head("Alfab: construction and cladding in Kerala","Alfab Creations builds. Alfab Marketing &amp; Sales supplies cladding, ceiling and flooring materials. One Kochi company, building in Kerala since 1968.") + '''
<script>try{if(!sessionStorage.alfab){sessionStorage.alfab=1;document.documentElement.classList.add("intro")}}catch(e){}</script>''' + header("home") + f'''
<main id="main">
  <section class="gate" aria-label="Choose a branch">
    <a class="door d-cre" href="creations.html">
      <svg class="art" id="art-tower" viewBox="0 0 180 304" preserveAspectRatio="xMaxYMax meet" aria-hidden="true"></svg>
      <img class="mk white-logo" src="{CL}" alt="Alfab Creations LLP" width="197" height="42">
      <p>We build it: construction, fabrication, facades and interiors.</p>
      <span class="go">Enter Creations</span>
    </a>
    <a class="door d-mkt" href="marketing.html">
      <svg class="art" id="art-facade" viewBox="0 0 190 300" preserveAspectRatio="xMaxYMin meet" aria-hidden="true"></svg>
      <img class="mk white-logo" src="{ML}" alt="Alfab Marketing &amp; Sales Pvt. Ltd." width="209" height="42">
      <p>We supply it: cladding, ceiling and flooring materials.</p>
      <span class="go">Enter Marketing &amp; Sales</span>
    </a>
    <h1 class="word"><img src="assets/img/alfab-word-white.svg" alt="Alfab" width="1370" height="268"></h1>
    <div class="shutter" aria-hidden="true">{sh}</div>
  </section>

  <section class="halves on-dark" id="about" aria-label="Our story">
    <div class="half h-c">
      <h2 class="wipe">Creations, building since 1968</h2>
      <p class="fact"><b>Nearly 100</b>projects completed</p>
      <div class="art2 sky" aria-hidden="true">{sky}</div>
      <ol class="tl" id="tl-c">{tl(MOM)}</ol>
      <p class="acts2"><a class="btn light" href="creations.html">See what we have built</a><button class="btn outline-light all" type="button" aria-expanded="false" aria-controls="tl-c">Show every year</button></p>
    </div>
    <div class="half h-m">
      <h2 class="wipe">Marketing &amp; Sales, supplying since 2003</h2>
      <p class="fact"><b>{len(BRANDS)+len(EXTRAS)} ranges</b>for facades, walls, ceilings and floors</p>
      <div class="art2 wallp" aria-hidden="true">{pan}</div>
      <ol class="tl">{tl(MKT)}</ol>
      <p class="acts2"><a class="btn light" href="marketing.html">See what we supply</a></p>
    </div>
  </section>

  <section class="band" aria-labelledby="people">
    <div class="wrap">
      <h2 class="wipe" id="people">The people behind it</h2>
      <div class="people">
        <div class="both"><h3>Aby Elias</h3><p class="role"><span>Founder and Managing Director, Marketing&nbsp;&amp;&nbsp;Sales</span></p><p>A qualified management professional who is also part of other successful businesses.</p><ul class="roles"><li><b>Managing Partner</b>KME Infrastructure, Cochin, now Alfab Creations</li><li><b>Managing Partner</b>NOA Properties &amp; Villas, Cochin</li><li><b>Director</b>Dream World Amusement Park, Chalakkudy</li></ul></div>
        <div><h3>Smitha Aby</h3><p class="role"><span>Managing Director, Marketing&nbsp;&amp;&nbsp;Sales</span></p><p>With many years of experience across different fields, she runs the business alongside Aby Elias.</p></div>
        <div class="rust second"><h3>Elvin Aby</h3><p class="role"><span>Director, Creations</span><span>Founder and Principal Architect, Unvault&nbsp;Lab</span></p><p>A graduate of the Sushant School of Art and Architecture, with 5+ years of experience and projects across all sectors. He specialises in architecture, facade design and Vastu.</p></div>
      </div>
      <p class="thanks">With gratitude to K.M. Elias, who laid the first foundation in 1968.</p>
    </div>
  </section>
''' + contact("home","Talk to the right team",["A new building","Fabrication","A facade","Interior work","Something else"],"Type of building, size, timeline") + footer("home")

# ------------------------------------------------------------------ Creations
PH = "assets/photos/"
SHOTS = [("caspian","Caspian Techparks","Kakkanad, 2023",1200,732),("vishraam","Vishraam ICON","Thrissur, 2023",1200,630),("gazebo","Gazebo Apartments","Thripunithura, 2024",305,511),
("thevara","Commercial building","Thevara, 2023",638,632),("fortuna","Asset Fortuna","Thrissur, 2023",921,421),("lal-arcade","Lal Arcade","Commercial building",1159,753),
("platina","Asset Platina","Thrissur, 2023",921,421),("dusk","Residential tower","High-rise apartments",1200,821),("vivekananda","Swamy Vivekananda Sarva Dharma Maitri Pratishtan","Complex",1169,528),
("tower-white","Apartment tower","High-rise apartments",608,959),("office-night","Glass-fronted offices","Commercial building",640,640),("tower-road","Residential tower","High-rise apartments",641,827),("curve","Apartment block","Residential building",568,579),("playschool","Play school","Valappad, 2018",940,468)]
KIND = [("all","All"),("homes","Homes"),("commercial","Offices and shops"),("education","Schools and colleges"),("hotels","Hotels and leisure"),("public","Hospitals and public")]
def kind(k): return "public" if k in ("health","public") else k
def creations():
    shots = "".join(f'<li class="{"tall" if h>w*1.05 else ""}"><figure><div class="im"><picture><source media="(max-width: 699px)" srcset="{PH}s/{f}.webp"><img src="{PH}{f}.webp" alt="{e(n)}" width="{w}" height="{h}" loading="lazy" draggable="false"></picture></div><figcaption><b>{e(n)}</b>{e(s)}</figcaption></figure></li>' for f,n,s,w,h in SHOTS)
    count = {k:(len(DONE) if k=="all" else sum(kind(d[2])==k for d in DONE)) for k,_ in KIND}
    chips = "".join(f'<button type="button" data-k="{k}" aria-pressed="{"true" if k=="all" else "false"}">{l} <span>{count[k]}</span></button>' for k,l in KIND)
    rows = "".join(f'<details class="pj" data-k="{kind(t)}"><summary><span class="nm">{e(n)}<small>{e(p)}</small></span><span class="yr">{y}</span></summary><dl><div><dt>Client</dt><dd>{e(c)}</dd></div>{f"<div><dt>Architect</dt><dd>{e(a)}</dd></div>" if a else ""}</dl></details>' for n,p,t,c,a,v,y in sorted(DONE,key=lambda d:-d[6]))
    plant = "".join(f'<details class="ac"{" open" if i==0 else ""}><summary>{g}<span>{len(it)}</span></summary><ul class="kit">' + "".join(f"<li>{e(a)}<b>{b}</b></li>" for a,b in it) + "</ul></details>" for i,(g,it) in enumerate(PLANT))
    wall = lambda r: f'<div class="run r{r}"><div></div></div>'
    li = lambda xs: "".join(f"<li>{x}</li>" for x in xs)
    return head("Creations | Alfab: construction, fabrication, facades and interiors","Alfab Creations LLP, formerly K.M.E Infrastructure, builds apartments, offices, malls, schools and hospitals across Kerala. Nearly 100 projects completed.","creations.css") + header("creations") + f'''
<main id="main">
  <section class="hero on-dark">
    <picture><source media="(max-width: 440px)" srcset="{PH}s/dusk-hero.webp"><img class="bg" src="{PH}dusk.webp" alt="" width="1200" height="821" fetchpriority="high"></picture>
    <div class="wrap">
      <h1><span><i>From bare ground</i></span> <span><i>to lights on</i></span></h1>
      <p>Alfab Creations puts up the building, fabricates the steel, designs the facade and finishes the interiors. One team, from the first drawing to the keys.</p>
      <div class="acts"><a class="btn light" href="#projects">See our projects</a><a class="btn outline-light" href="#contact">Get a quote</a></div>
      <p class="was">Formerly K.M.E Infrastructure</p>
    </div>
  </section>

  <section class="rise" aria-label="What we do">
    <div class="stage" aria-hidden="true"><div class="air"></div><div id="building"><svg viewBox="0 0 320 340"></svg></div></div>
    <div class="steps">
      <article data-s="0"><div><h2>Construction</h2><p>Civil contracting, from foundations to the top slab.</p><ul>{li(["Apartments","Villa communities","Malls, hotels, offices and showrooms","Hospitals, schools and colleges"])}</ul></div></article>
      <article data-s="1"><div><h2>Fabrication</h2><p>Steel and aluminium, made to the drawings and fitted by our own crew.</p><ul>{li(["Structural steel and roofing","Sub-frames for cladding and glazing","Canopies, staircases and railings","Signage frames and commercial graphics"])}</ul></div></article>
      <article data-s="2"><div><h2>Facade design</h2><p>Designed with you or your architect, then clad in the panels our sister company supplies.</p><ul>{li(["ACP and HPL panel facades","Glazing and curtain wall","Zinc and metal cladding","New facades for existing buildings"])}</ul></div></article>
      <article data-s="3"><div><h2>Interior work</h2><p>Homes, offices and shops, finished and ready to use.</p><ul>{li(["Apartment and home interiors","Office and showroom fit-outs","False ceilings, partitions and wall panels","Joinery and finishes"])}</ul></div></article>
    </div>
  </section>

  <section class="band white" id="work">
    <div class="wrap side"><h2 class="wipe">Buildings we have worked on</h2><p class="lead">Look through a few, then search the full list below.</p></div>
    <ul class="swipe shots" tabindex="0" aria-label="Project photos, scroll sideways">{shots}</ul>
    <div class="track" aria-hidden="true"><div class="rail"><i></i></div></div>
  </section>

  <section class="band" id="projects">
    <div class="wrap">
      <div class="side"><h2 class="wipe"><span data-count="{len(DONE)}">{len(DONE)}</span> projects to explore</h2><p class="lead">From nearly 100 we have finished, here are {len(DONE)} you can look through. Tap one for the client and architect.</p></div>
      <div class="find">
        <label class="sr" for="q">Search projects</label><input id="q" type="search" placeholder="Search name, place or client" autocomplete="off">
        <div class="chips" role="group" aria-label="Type of building">{chips}</div>
      </div>
      <p class="found" role="status"></p>
      <div class="list">{rows}</div>
      <button class="btn ghost more" type="button" hidden>Show all projects</button>
    </div>
    <div class="wall" aria-hidden="true">{wall(1)}{wall(2)}</div>
  </section>

  <section class="band white" id="plant">
    <div class="wrap side top">
      <div><h2 class="wipe">Our own machines, on our own sites</h2><p class="lead">We own the plant we build with, so the schedule does not wait on a rental.</p></div>
      <div class="acs">{plant}</div>
    </div>
  </section>

  <section class="band" id="standards">
    <div class="wrap side top">
      <div><h2 class="wipe">How a site is run</h2><p class="lead">Our family firm, K.M. Elias Constructions, was certified to ISO 9001:2015 for quality in 2016 and ISO 45001:2018 for safety in 2020. Creations works to the same systems.</p></div>
      <div class="acs">
        <details class="ac" open><summary>Quality</summary><ul class="ticks">{li(["On-time completion, current technology and every employee involved: that is our quality policy","Raw materials checked on purchase, in storage and in use","Cement, steel and other materials tested, and construction water tested yearly by an accredited lab","Inspection during the work and again at the final stage","Internal audit and management review every month","Equipment kept adequate and safe to operate","Government and regulatory requirements met"])}</ul></details>
        <details class="ac"><summary>Safety</summary><ul class="ticks">{li(["A safe and healthy site for employees, clients and the public: that is our safety policy","A safety officer on site","Helmet, safety shoes and protective equipment for everyone who enters","Toolbox talk for all workers every day","Safety checklist for site activities, and housekeeping monitored","Safety rules and signs posted throughout","Machinery checked as safe to use","Emergency response team, fire protection and first aid on site"])}</ul></details>
      </div>
    </div>
  </section>

  <section class="band ink on-dark believe" aria-labelledby="bel">
    <div class="wrap">
      <h2 class="wipe" id="bel">What we hold to</h2>
      <p class="mission">Our mission is to meet our clients' changing needs with quality work by qualified people, and to run every project professionally, whatever its value.</p>
      <ol class="deck">
        <li><h3>Honesty</h3><p>The main element in every healthy relationship, and in ours with clients.</p></li>
        <li><h3>Excellence</h3><p>Steady growth since 1968 and clients who come back are how we measure it.</p></li>
        <li><h3>Mutual obligation</h3><p>Many clients have built with us more than once. We owe each other good work.</p></li>
        <li><h3>Social responsibility</h3><p>Shelter is a basic need. Everything else we value rests on that.</p></li>
      </ol>
      <h3 class="vh">Where we are heading</h3>
      <ul class="ticks">{li(["High quality work with the least waste of resources","More eco-friendly construction","Jobs for people, and training that brings out their best"])}</ul>
    </div>
  </section>

  <a class="cross to-m" href="marketing.html"><span class="wrap"><img class="white-logo" src="{ML}" alt="Alfab Marketing &amp; Sales" width="239" height="48"><b>Need the cladding, ceiling or flooring itself?</b><em>See the materials</em></span></a>
''' + contact("creations","Planning a building?",["A new building","Fabrication","A facade","Interior work","Something else"],"Type of building, size, timeline") + footer("creations","creations.js")

# ------------------------------------------------------------------ Marketing
PDF = "assets/alfab-marketing-brochure-2026.pdf"; PR = "assets/products/"
DL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12M6.5 10L12 15.5 17.5 10M4 20h16"/></svg>'
# (key, material, brand, line, where)
OUT = [("acp-silver","ACP","ACP","Aluminium composite panel, our bestseller. Flat, crisp and fully waterproof.","acp"),("hpl","HPL","Fundermax","High pressure laminate from Austria, in warm wood looks.","hpl"),
("zinc","Zinc","VMZINC","Standing seams that weather to a soft grey patina.","zinc"),("solid","Solid aluminium","Solid aluminium","Shaped metal panels that catch the light.","solid"),
("clay","Clay tile","Phomi MCM","Flexible clay, only 2.5 mm thin.","phomi"),("slate","Natural stone","Sqinotecch","Real stone facing, 4 to 6 mm thin.","stone"),
("cem","Cement fibre board","Shera","Non-asbestos board that shrugs off water.","shera"),("wpc","WPC panel","Everwood","Natural wood look, weather and termite proof.","everwood")]
INN = [("clay","Clay tile","Phomi MCM","Thin, flexible clay for feature walls.","walls","phomi"),("vox","PVC panel","VOX","One system for the whole room.","ceiling walls floor","vox"),
("pet","PET acoustic panel","Tranquil","Takes the echo out of a room.","ceiling walls","tranquil"),("carpet","Carpet tile","Welspun","Soft underfoot and quick to lay.","floor","welspun"),("wpc","WPC panel","Everwood","Warm wood-look boards.","floor","everwood")]
def join(xs): return ", ".join(x if i == 0 else x[0].lower() + x[1:] for i, x in enumerate(xs))
def tile(b):
    k,n,t,f,ph,short,full,good,uses,rng = b
    li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
    pics = "".join(f'<li><img data-src="{PR}{k}-{i+1}.webp" alt="{e(n)}, photo {i+1}"></li>' for i in range(ph))
    return (f'<li data-k="{f}" id="p-{k}"><button type="button" class="tile"><span class="im"><picture><source media="(max-width: 699px)" srcset="{PR}s/{k}-1.webp"><img src="{PR}{k}-1.webp" alt="" width="480" height="480" loading="lazy"></picture></span><b>{e(n)}</b><span class="ty">{e(t)}</span><span class="ds">{e(short)}</span></button>'
            f'<div class="full" hidden><ul class="pics">{pics}</ul><p>{e(full)}</p><h3>Why choose it</h3><ul class="ticks">{li(good)}</ul><h3>Where to use it</h3><p>{e(join(uses))}.</p>' + (f'<h3>In this range</h3><p>{e(", ".join(rng))}.</p>' if rng else "") + '</div></li>')
def marketing():
    tiles = "".join(tile(b) for b in BRANDS); extras = "".join(tile(b) for b in EXTRAS)
    chips = "".join(f'<button type="button" data-k="{k}" aria-pressed="{"true" if k=="all" else "false"}">{l}</button>' for k,l in [("all","All"),("outside","Outside"),("walls","Inside walls"),("ceilings","Ceilings"),("flooring","Floors"),("roofing","Roofs")])
    fo = "".join(f'<label><input type="radio" name="fin" value="{k}" data-b="{e(b)}" data-t="{e(t)}" data-p="{p}"{" checked" if i==0 else ""}><i class="fx-{k}"></i><span>{n}</span></label>' for i,(k,n,b,t,p) in enumerate(OUT))
    fi = "".join(f'<label><input type="radio" name="fin2" value="{k}" data-b="{e(b)}" data-t="{e(t)}" data-w="{w}" data-p="{p}"{" checked" if i==0 else ""}><i class="in-{k}"></i><span>{n}</span></label>' for i,(k,n,b,t,w,p) in enumerate(INN))
    cust = "".join(f'<details class="ac"{" open" if i==0 else ""}><summary>{e(k)}</summary><ul class="names">{"".join(f"<li>{e(x)}</li>" for x in v)}</ul></details>' for i,(k,v) in enumerate(CUSTOMERS))
    dl = lambda cls,txt: f'<a class="btn {cls}" href="{PDF}" download>{DL}{txt}</a>'
    return head("Marketing &amp; Sales | Alfab: ACP, cladding, ceiling and flooring in Kerala","Alfab Marketing &amp; Sales supplies ACP, Fundermax, VMZINC, Phomi, Sqinotecch, Shera, Everwood, VOX and more across Kerala. Download the 2026 brochure.","marketing.css") + header("marketing") + f'''
<main id="main">
  <section class="hero on-dark">
    <div class="wrap">
      <div>
        <h1><span><i>setting trends</i></span> <span><i>in cladding,</i></span> <span><i>ceiling</i></span> <span><i>&amp; flooring</i></span></h1>
        <p class="more">and lots more&hellip;</p>
        <div class="acts"><a class="btn light" href="#brands">See products</a>{dl("outline-light","Brochure")}</div>
      </div>
      <picture><source media="(max-width: 699px)" srcset="assets/photos/s/office.webp"><img class="office" src="assets/photos/office.webp" alt="Our head office in Kakkanad, clad in the materials we sell" width="1073" height="1244" fetchpriority="high"></picture>
    </div>
    <span class="slash" aria-hidden="true"><i></i><i></i></span>
  </section>

  <section class="band white star" id="acp">
    <div class="wrap">
      <div class="shots4" aria-hidden="true"><picture><source media="(max-width: 699px)" srcset="{PR}s/acp-w.webp"><img src="{PR}acp-1.webp" alt="" width="849" height="549"></picture><picture><source media="(max-width: 699px)" srcset="{PR}s/acp-3.webp"><img src="{PR}acp-3.webp" alt="" width="812" height="582" loading="lazy"></picture><picture><source media="(max-width: 699px)" srcset="{PR}s/acp-2.webp"><img src="{PR}acp-2.webp" alt="" width="812" height="728" loading="lazy"></picture></div>
      <div>
        <h2 class="wipe">our bestseller: ACP</h2>
        <p class="lead">Aluminium composite panel, for facades, ceilings, partitions and kitchen cabinets. We supply several brands, so we can match your design and budget.</p>
        <dl class="proof"><div><dt>Warranty, by brand</dt><dd>Up to <span data-count="12">12</span> yrs</dd></div><div><dt>Waterproof</dt><dd><span data-count="100">100</span>%</dd></div></dl>
        <ul class="ticks"><li>Borer, termite and fungus proof</li><li>Washable, and resists stains and abrasion</li><li>Easy to shape for unusual designs</li></ul>
        <div class="acts"><a class="btn" href="#contact" data-topic="ACP panels">Get an ACP quote</a><button class="btn ghost" type="button" data-open="acp">See photos</button></div>
      </div>
    </div>
  </section>

  <section class="band try" id="try">
    <div class="wrap">
      <div class="intro-t"><h2 class="wipe">try it on</h2><p class="lead">Pick a material and watch it go up, outside or inside.</p>
        <fieldset class="side-pick"><legend class="sr">Outside or inside</legend><label class="sel"><input type="radio" name="side" value="out" checked>Outside</label><label><input type="radio" name="side" value="in">Inside</label></fieldset></div>
      <div class="view">
        <div class="house" id="house" role="img" aria-label="Computer image of a building clad in the chosen material"><picture><source media="(max-width: 699px)" srcset="assets/facade/s/bare.webp"><img src="assets/facade/bare.webp" alt="" width="960" height="826" loading="lazy" decoding="async"></picture><canvas hidden></canvas></div>
        <div class="room" id="room" role="img" aria-label="Illustration of a room with the chosen material on its ceiling, walls or floor" hidden><div class="box">
          <div class="pl back" data-s="walls"></div><div class="pl left" data-s="walls"></div><div class="pl right" data-s="walls"></div><div class="pl ceil" data-s="ceiling"></div><div class="pl flr" data-s="floor"></div>
          <p class="sign2" aria-hidden="true"><b></b></p>
          <svg class="furn" viewBox="0 0 440 190" aria-hidden="true"><ellipse cx="205" cy="181" rx="170" ry="7" fill="#000" opacity=".28"/><g fill="#d9d5cd"><rect x="62" y="84" width="286" height="66" rx="13"/><rect x="42" y="102" width="34" height="68" rx="12"/><rect x="334" y="102" width="34" height="68" rx="12"/></g><g fill="#ebe8e1"><rect x="76" y="122" width="127" height="36" rx="9"/><rect x="207" y="122" width="127" height="36" rx="9"/></g><rect x="58" y="154" width="294" height="16" rx="4" fill="#c4bfb5"/><path d="M66 170v12M344 170v12" stroke="#3b2a1e" stroke-width="7"/><rect x="92" y="96" width="44" height="40" rx="7" fill="#b02510" transform="rotate(-8 114 116)"/><rect x="276" y="96" width="42" height="40" rx="7" fill="#5d6e70" transform="rotate(7 297 116)"/><path d="M404 182V44" stroke="#2b2e30" stroke-width="4"/><ellipse cx="404" cy="183" rx="17" ry="4" fill="#2b2e30"/><path d="M386 46L392 12H416L422 46Z" fill="#fff3d6"/></svg>
        </div></div>
      </div>
      <div class="ctl">
        <fieldset id="fin-out"><legend class="sr">Facade material</legend><div class="fins">{fo}</div>
          <div class="tones" role="group" aria-label="ACP colour"><button type="button" data-c="acp-silver" aria-pressed="true"><i class="fx-acp-silver"></i>Silver</button><button type="button" data-c="acp-red" aria-pressed="false"><i class="fx-acp-red"></i>Red</button><button type="button" data-c="acp-white" aria-pressed="false"><i class="fx-acp-white"></i>White</button></div></fieldset>
        <fieldset id="fin-in" hidden><legend class="sr">Interior material</legend><div class="fins">{fi}</div>
          <p class="mix">Your choices stay on, so you can mix a wall, a ceiling and a floor. <button type="button" id="bare">Start again</button></p></fieldset>
        <div class="told" aria-live="polite"><h3 id="fin-b">ACP</h3><p id="fin-t">{OUT[0][3]}</p><p id="fin-w"></p></div>
        <div class="acts"><a class="btn" id="fin-a" href="#contact" data-topic="ACP panels">Ask for a sample</a><button class="btn ghost" type="button" id="fin-p" data-open="acp">Real photos</button></div>
        <p class="fine">Computer images only. See real samples and colours at our Kakkanad office.</p>
      </div>
    </div>
  </section>

  <section class="band white" id="brands">
    <div class="wrap">
      <div class="side"><h2 class="wipe">where the new trend begins</h2><p class="lead">Tap a product for photos, benefits and where to use it.</p></div>
      <div class="chips" role="group" aria-label="Where it goes">{chips}</div>
      <ul class="tiles">{tiles}</ul>
      <h3 class="ex">And a few extras</h3>
      <ul class="tiles extra">{extras}</ul>
    </div>
  </section>

  <section class="band book on-dark" id="brochure">
    <div class="wrap">
      <a class="fan" href="{PDF}" download aria-label="Download the 2026 brochure"><picture><source media="(max-width: 699px)" srcset="{PR}s/page-4.webp"><img src="{PR}page-4.webp" alt="" width="440" height="622" loading="lazy"></picture><picture><source media="(max-width: 699px)" srcset="{PR}s/page-3.webp"><img src="{PR}page-3.webp" alt="" width="440" height="622" loading="lazy"></picture><picture><source media="(max-width: 699px)" srcset="{PR}s/page-2.webp"><img src="{PR}page-2.webp" alt="" width="440" height="622" loading="lazy"></picture><picture><source media="(max-width: 699px)" srcset="{PR}s/page-1.webp"><img src="{PR}page-1.webp" alt="Cover of the Alfab product catalogue" width="440" height="622" loading="lazy"></picture></a>
      <div><h2 class="wipe">take the 2026 brochure with you</h2><p>All our products, uses and customers in 16 pages.</p>
      <div class="acts">{dl("light","Download the brochure")}<a class="btn outline-light" href="{PDF}" target="_blank" rel="noopener">Read it here</a></div><p class="fine">PDF, 8.9 MB</p></div>
    </div>
  </section>

  <section class="band dealers on-dark">
    <div class="wrap">
      <div class="ld"><h2 class="wipe">leading dealers</h2><p>in the best cladding, ceiling and flooring brands out there in the world</p></div>
      <div class="txt">
        <p>Aby Elias started Alfab Marketing &amp; Sales in 2003 after a long study of Kerala's building industry. It earned a strong name quickly, along with ISO 9001:2015 certification, and is now channel partner and main distributor in Kerala for many premium products.</p>
        <p>Beyond the manufacturer's warranty, we help see each project through to completion. We call it the 'Extra Value': practical, economical answers to the hardest problems on site.</p>
        <p>Strong logistics and on-time delivery have made us a reliable partner for architects, engineers and contractors. We are part of the Builders' Association of India, BNI and the Institute of Indian Interior Designers.</p>
      </div>
      <p class="sign">bringing innovation to you<span class="slash" aria-hidden="true"><i></i><i></i></span></p>
    </div>
  </section>

  <section class="band" id="customers">
    <div class="wrap side top">
      <div><h2 class="wipe">who we have supplied</h2><p class="lead">From bakeries to the Kochi Metro.</p>
        <figure class="cus"><picture><source media="(max-width: 699px)" srcset="{PR}s/welcare-w.webp"><img src="{PR}welcare-1.webp" alt="Welcare Hospital, clad in dark metal panels" width="900" height="719" loading="lazy"></picture><figcaption>Welcare Hospital</figcaption></figure></div>
      <div class="acs">{cust}</div>
    </div>
  </section>

  <section class="band white">
    <div class="wrap">
      <h2 class="wipe">from concept to completion</h2>
      <ol class="path">
        <li><b>1</b><div><h3>Consultation and vision</h3><p>Expert advice on design, colour and layout, for interiors and exteriors.</p></div></li>
        <li><b>2</b><div><h3>Design and planning</h3><p>Materials, finishes and quantities worked out from your drawings.</p></div></li>
        <li><b>3</b><div><h3>Project coordination and execution</h3><p>Deliveries timed to the site, for new buildings and renovations.</p></div></li>
        <li><b>4</b><div><h3>The final reveal and beyond</h3><p>We stay on hand after handover.</p></div></li>
      </ol>
    </div>
  </section>

  <a class="cross to-c" href="creations.html"><span class="wrap"><img class="white-logo" src="{CL}" alt="Alfab Creations" width="225" height="48"><b>Need it designed and installed too?</b><em>Meet the builders</em></span></a>
''' + contact("marketing","get a quote",["ACP panels","Other facade cladding","Interior walls","Ceilings","Flooring or decking","Roofing or insulation","Something else"],"Product, area in sq ft, timeline") + '''
<dialog class="sheet" id="sheet" aria-labelledby="sh-n">
  <button class="shut" id="sh-x" type="button" aria-label="Close"></button>
  <div id="sh-pics"></div>
  <div class="in"><h2 id="sh-n"></h2><p class="ty" id="sh-t"></p><div id="sh-b"></div>
  <a class="btn" id="sh-a" href="#contact">Get a quote</a></div>
</dialog>''' + footer("marketing","marketing.js")

if __name__ == "__main__":
  for name, fn in (("index",home),("creations",creations),("marketing",marketing)):
    open(os.path.join(ROOT,name+".html"),"w").write(fn()); print(name)
