#!/usr/bin/env python3
"""Builds the scyachtmanagement.com static site.
python3 build.py preview  -> dist-preview/ (links end in index.html, works anywhere)
python3 build.py prod     -> dist/ (clean URLs for a real host)
"""
import json, os, shutil, sys, html
from datetime import date

MODE = sys.argv[1] if len(sys.argv) > 1 else "prod"
OUT = "dist-preview" if MODE == "preview" else "dist"
SITE = "https://scyachtmanagement.com"
TODAY = date.today().isoformat()

BIZ = {
    "name": "Spencer Christopher Yacht Management",
    "legal": "Spencer Christopher Maritime Holdings Inc.",
    "phone": "772-631-0000", "tel": "+17726310000",
    "email": "info@scyachtmanagement.com",
    "detail_phone": "772-256-4227", "detail_email": "info@scyachtmanagement.com",
    "street": "537 SE Central Parkway", "city": "Stuart", "region": "FL", "zip": "34994",
    "hours": "Mon–Fri 9:00 am – 5:00 pm",
}
SOCIAL = {
    "Facebook": "https://www.facebook.com/scyachtmanagement",
    "Instagram": "https://www.instagram.com/spencerchristopheryachtmngment",
    "TikTok": "https://www.tiktok.com/@spencerchristopheryacht",
}
# Impact.com site verification, homepage only (Christopher, Dec 27 2026). Do not remove.
IMPACT_VERIFY = "\n<meta name='impact-site-verification' value='d52359b6-6e6d-403b-8aa2-6c395d58d5ae'>"
SISTERS = [
    ("SC Yacht and Ship", "Yacht brokerage", "https://scyachtandship.com", "img/scys-burgee.png"),
    ("Six Bells Chandler House", "Chandlery, Stuart", "https://sixbellshouse.com", "img/six-bells-burgee.png"),
]

AREAS = ["Stuart", "Sewall's Point", "Palm City", "Jensen Beach", "Hutchinson Island", "Port Salerno", "Manatee Pocket",
         "Hobe Sound", "Jupiter Island", "Tequesta", "Jupiter", "North Palm Beach", "Palm Beach Gardens", "Palm Beach",
         "Port St. Lucie", "Fort Pierce", "Vero Beach"]
COMMUNITIES = ["Sailfish Point", "Harbour Ridge", "Piper's Landing", "Yacht & Country Club", "Seagate Harbor", "Rocky Point",
               "Snug Harbor", "North River Shores", "Indian River Plantation", "Admirals Cove", "Jupiter Inlet Colony",
               "Lost Tree Village", "John's Island", "Orchid Island"]

# ---------------------------------------------------------------- pages
PAGES = []
def page(slug, nav, title, desc, h1, eyebrow, body, *, hero=None, faqs=None, service=None, crumbs=None, extra_schema=None, post=None):
    PAGES.append(dict(slug=slug, nav=nav, title=title, desc=desc, h1=h1, eyebrow=eyebrow, body=body, hero=hero,
                      faqs=faqs or [], service=service, crumbs=crumbs, extra_schema=extra_schema or [], post=post))

def ul(items): return "<ul class='ticks'>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"
from PIL import Image as _PILImage
_DIM = {}
def dims(name):
    """Intrinsic width/height of img/<name>.webp so the browser reserves space before the file loads."""
    if name not in _DIM:
        with _PILImage.open(f"img/{name}.webp") as im: _DIM[name] = im.size
    return _DIM[name]
def img(name, alt, cls="", eager=False):
    w, h = dims(name)
    return (f"<img class='{cls}' src='{{R}}img/{name}.webp' srcset='{{R}}img/{name}-sm.webp 900w, {{R}}img/{name}.webp 1800w' "
            f"sizes='(max-width: 900px) 100vw, 50vw' alt='{html.escape(alt, quote=True)}' width='{w}' height='{h}' "
            f"{'fetchpriority=high' if eager else 'loading=lazy'} decoding='async'>")
def cta(text="Request a vessel walk-through"):
    return f"""<section class='band cta'><div class='wrap'><p class='eyebrow light'>Next step</p>
<h2>Start with a <em>walk-through</em></h2>
<p>We come aboard, note the condition of the vessel and its systems, and send you a written scope with pricing.</p>
<p class='btns'><a class='btn red' href='{{L:contact}}'>{text}</a> <a class='btn ghost' href='tel:{BIZ['tel']}'>Call {BIZ['phone']}</a></p></div></section>"""

FAQ_ALL = [
 ("Can I use dish soap or household cleaners on my boat?",
  "No. Dish soap leaves a haze and strips wax from gelcoat over time. Abrasive cleansers scratch gelcoat and leave a gritty residue, and all-purpose cleaners can yellow it. Use a biodegradable boat soap for washing and a cleaner wax for stains that soap will not lift. On a ceramic-coated boat, use a pH-balanced, no-wax soap."),
 ("Does wash-and-wax boat soap protect gelcoat?",
  "Not in any meaningful way. A wax-infused soap does not leave a real coat of wax and will not remove oxidation; only compounding and a proper wax or coating do that. On a ceramic-coated boat, wash-and-wax soap is worse than useless: it clogs the coating and dulls its water beading."),
 ("What causes the black streaks on my boat, and how are they removed?",
  "Rain carries dirt and minerals down the flybridge and below the rub rail, and the streaks soak into the gelcoat. A streak remover and a soft brush take off most of them. Ones that have set in need to be waxed out. Gray streaks that do not wash off at all are often from acid rain and fade in the sun on their own."),
 ("Why are there water spots on my glass and gelcoat?",
  "When rinse water, rain or salt spray dries on the boat, it leaves mineral or salt deposits behind, and the sun can bake them in. Drying the boat with a squeegee, chamois or microfiber after every wash prevents most of them. Spots that have set may need waxing or polishing."),
 ("Is a magic eraser safe to use on a boat?",
  "Only on nonskid and vinyl. On smooth gelcoat it acts like very fine wet sanding: the stain comes off, but so do the wax and a thin layer of the finish, leaving a dull patch. If it is ever used on smooth gelcoat, that area has to be waxed again."),
 ("How do I clean isinglass and plastic windows without scratching them?",
  "Rinse well, wash with soft microfiber only (never a brush, even a soft one), and dry with clean microfiber. Ammonia-based glass cleaners haze plastic windows; use a cleaner made for clear vinyl and plastic. Never use terry towels on isinglass, and never wash microfiber with fabric softener."),
 ("How often should a gelcoat boat be waxed?",
  "In South Florida sun, an unprotected gelcoat boat should be waxed about every three to four months to hold off oxidation. A ceramic coating is the longer-lasting alternative: it bonds to the surface and needs inspection about once a year instead of waxing every season."),
 ("How do I care for a ceramic-coated boat?",
  "Rinse and chamois weekly to keep salt and dirt off the coating, wash with a pH-balanced, no-wax soap (an SiO2-infused soap helps), and apply a silica spray topper every one to three months. Avoid wash-and-wax soaps, bleach, degreasers, harsh brushes and abrasives; they cloud or break down the coating. We recommend a coating inspection about every 12 months."),
 ("How long does a ceramic coating last on a boat?",
  "With the right care, several years. Different areas wear at different rates: the bow near the waterline wears first, while protected areas such as the underside of a hardtop last far longer. That is why we inspect the coating about every 12 months and recoat high-wear areas as needed."),
 ("What does a yacht management company do?",
  "A yacht management company keeps a vessel maintained, clean, documented and ready to use while the owner is away. At Spencer Christopher Yacht Management that means scheduled washes and inspections, mechanical and electrical service, detailing, parts ordering, vendor and yard coordination, hurricane preparation and a written record of every visit, handled under one point of contact in Stuart, Florida."),
 ("How much does yacht management cost in Stuart, Florida?",
  "Our Standing Watch Program is priced by length overall (LOA) and quoted for each vessel after a walk-through, because every yacht's systems and schedule differ. Labor, parts and specialty work outside the program are billed separately and shown on the same monthly statement. Owners who prefer not to enroll can book any service on its own."),
 ("Do I have to enroll in a program, or can I book services one at a time?",
  "Either. Many owners start with a single wash, detail or repair and move to the Standing Watch Program later. Program members get a scheduled visit plan, a vessel check sheet kept aboard and a master logbook kept at our Stuart office."),
 ("How often should a yacht be washed in South Florida?",
  "Every two weeks is our standard for a vessel kept in salt water on the Treasure Coast. Salt, sun and bird traffic break down gelcoat, canvas, vinyl and stainless quickly. Boats used offshore should get a turnover wash after each trip to neutralize salt."),
 ("What is the difference between a maintenance, turnover and heavy detail wash?",
  "A maintenance wash is for a boat with light or no use: canvas off, pH-neutral wash, chamois dry, marks removed, vinyl treated, photos taken. A turnover wash adds a full salt neutralizing rinse and cleanup of engine exhaust after offshore use. A heavy detail wash follows a yard period: lockers emptied, inspected and organized, and fine detail work on all exterior items."),
 ("How is a yacht wash priced?",
  "Wash pricing is set by length overall (LOA), the type of wash and how often the boat is washed; towers, tenders and larger yachts are factored in. We quote each vessel after a walk-through and confirm the rate in writing before the first wash."),
 ("Are your electricians ABYC certified?",
  "Yes. Electrical work is done by ABYC-certified marine electricians, including electronics installation and DC and 110/220-volt AC systems."),
 ("What mechanical work do you handle?",
  "Diesel and gas inboards, generators, outboards, running gear, steering, hydraulics, marine air-conditioning and refrigeration, plus oil sampling and engine surveys. Larger repairs are coordinated with the yard of your choice."),
 ("How do you prepare a yacht for hurricane season?",
  "Hurricane season runs June 1 to November 30. We help owners set a written plan before the season starts. Our High Wind Response service doubles lines, sets extra ball fenders and monitors the vessel through storms that do not call for a haul-out. For named storms, our Hurricane Captain Service provides a licensed captain and two crew to run the vessel to a pre-arranged haul-out yard, including drop-off and pick-up."),
 ("Will you tell me before doing extra work?",
  "Yes. If we find anything problematic or costly during a job, we contact the owner with photos and a price before going further."),
 ("How does billing work?",
  "Payment is due when the work is complete and is charged to the card on file. Larger projects and detailing jobs are quoted in writing and start with a deposit and your approval. Electronics and special-order parts are paid before they are ordered."),
 ("Can I supply my own parts?",
  "Owner-supplied parts can be installed with prior approval, with a per-item handling charge and no warranty on the part or the labor. We do not install owner-supplied electronics."),
 ("Which areas do you serve?",
  "Stuart and the Treasure Coast, including Sewall's Point, Palm City, Jensen Beach, Hutchinson Island, Port Salerno, Hobe Sound, Jupiter Island, Tequesta, Jupiter and the Palm Beaches north to Port St. Lucie, Fort Pierce and Vero Beach. Bahamas work, including the Exumas, is arranged case by case."),
 ("Do you provide captains and crew?",
  "Yes. USCG-licensed captains and mates are available for deliveries, sea trials, yard runs and owner trips, quoted by the day or half day based on vessel tonnage."),
 ("How often should the bottom be cleaned?",
  "Every three to five weeks on the Treasure Coast, depending on water temperature and where the boat is kept. Our divers clean the running gear and hull, check zincs and report what they find."),
 ("What do I receive after a visit?",
  "Before-and-after photos and a short written report for every wash, and a written service record for every repair. Standing Watch vessels also carry a check sheet aboard that our team initials at each visit."),
]
FAQ = dict(FAQ_ALL)

def faq_block(qs, title="Questions owners ask"):
    items = "".join(f"<details class='qa'><summary>{q}</summary><p>{FAQ[q]}</p></details>" for q in qs)
    return f"<section class='band'><div class='wrap narrow'><p class='eyebrow'>Before you call</p><h2>{title}</h2>{items}<p class='more'><a href='{{L:faq}}'>All questions and answers →</a></p></div></section>"

# ---- JOURNAL (posts live in posts_a/b/c.py)
import re as _re2
from posts_a import A as _PA
from posts_b import B as _PB
from posts_c import C as _PC
from posts_d import D as _PD
for _g in _PD:
    _g["html"] = open(f"guides/{_g['slug']}.html").read(); _g["md"] = open(f"guides/{_g['slug']}.md").read(); _g["answer"] = _g["desc"]
POSTS = _PA + _PB + _PC + _PD
POST_DATE = "2026-12-09"
for _p in POSTS:
    for _f in _p["faqs"]:
        if isinstance(_f, tuple): FAQ[_f[0]] = _f[1]
    _p["faqs"] = [f[0] if isinstance(f, tuple) else f for f in _p["faqs"]]
    assert all(f in FAQ for f in _p["faqs"]), _p["slug"]
POST = {p["slug"]: p for p in POSTS}
CATS = ["Local waters", "Management and owners", "Ownership", "Finish and detailing", "Systems and yard", "Storm season"]

def _inline(t):
    t = html.escape(t, quote=False)
    t = _re2.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = _re2.sub(r"\[([^\]]+)\]\(L:([a-z0-9\-/]*)\)", r"<a href='{L:\2}'>\1</a>", t)
    t = _re2.sub(r"\[([^\]]+)\]\(R:([^)]+)\)", r"<a href='{R}\2'>\1</a>", t)
    return t
def md2html(md):
    out, lines, i = [], md.strip().split("\n"), 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip(): i += 1; continue
        if ln.startswith("## "): out.append(f"<h2>{_inline(ln[3:])}</h2>"); i += 1; continue
        if ln.startswith("{{FAQ:"): out.append(f"<p class='pull'>{FAQ[ln[6:-2]]}</p>"); i += 1; continue
        if ln.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "): items.append(_inline(lines[i][2:])); i += 1
            out.append(ul(items)); continue
        if _re2.match(r"\d+\. ", ln):
            items = []
            while i < len(lines) and _re2.match(r"\d+\. ", lines[i]): items.append(_inline(lines[i].split(". ", 1)[1])); i += 1
            out.append("<ol class='steps'>" + "".join(f"<li>{x}</li>" for x in items) + "</ol>"); continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(set(c) <= set("-: ") for c in cells): rows.append(cells)
                i += 1
            head = "".join(f"<th>{_inline(c)}</th>" for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            out.append(f"<div class='scroll'><table class='rates'><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"); continue
        out.append(f"<p>{_inline(ln)}</p>"); i += 1
    return "\n".join(out)
def md_twin(p):
    """Plain Markdown copy of a post for AI crawlers and readers that prefer it."""
    t = p["md"].strip()
    t = _re2.sub(r"\{\{FAQ:(.+?)\}\}", lambda m: FAQ[m.group(1)], t)
    t = _re2.sub(r"\(L:([a-z0-9\-/]*)\)", lambda m: f"({SITE}/{m.group(1) + '/' if m.group(1) else ''})", t)
    t = _re2.sub(r"\(R:([^)]+)\)", lambda m: f"({SITE}/{m.group(1)})", t)
    faqs = "\n\n".join(f"### {q}\n\n{FAQ[q]}" for q in p["faqs"])
    return (f"# {html.unescape(strip_tags(p['h1']))}\n\n{BIZ['name']} · {p['cat']} · {p['area']} · Updated {POST_DATE}\n\n"
            f"Source: {SITE}/blog/{p['slug']}/\n\n" + ("" if p.get("guide") else f"**The short answer:** {p['answer']}\n\n") + f"{t}\n\n## Questions owners ask\n\n{faqs}\n\n"
            f"---\n{BIZ['name']}, {BIZ['street']}, {BIZ['city']}, {BIZ['region']} {BIZ['zip']} · {BIZ['phone']} · {BIZ['email']}\n")
def post_cards(slugs):
    return "<div class='cards'>" + "".join(
        f"<a class='card' href='{{L:blog/{s}}}'>{img(POST[s]['img'], POST[s]['alt'])}<span class='tagline2'>{POST[s]['cat']} · {POST[s]['area']}</span><h3>{strip_tags(POST[s]['h1'])}</h3><p>{POST[s]['desc']}</p><span class='go'>Read →</span></a>"
        for s in slugs) + "</div>"
def strip_tags(s):
    return _re2.sub(r"<[^>]+>", "", s)

SERVICES = [
 ("standing-watch-program", "Standing Watch Program", "Monthly yacht management with scheduled visits, a check sheet aboard and a logbook ashore.", "helm-station-teak-wheel"),
 ("yacht-washing", "Yacht washing", "Maintenance, turnover and heavy detail washes on a two-week schedule, with photos every visit.", "sportfish-at-dock-night"),
 ("yacht-detailing", "Yacht detailing", "Compound, wax and ceramic coating, teak and brightwork, interiors, canvas and isinglass.", "salon-teak-interior"),
 ("yacht-maintenance-and-repair", "Maintenance and repair", "Diesel mechanics, ABYC electrical, A/C and refrigeration, shipwright and fiberglass work.", "man-engine-room"),
 ("hurricane-preparation", "Hurricane preparation", "Written storm plans, high-wind response and captain-and-crew haul-out runs.", "st-lucie-inlet-stuart"),
 ("captain-and-concierge", "Captains, concierge and dive", "Licensed captains and mates, provisioning, owner accounts, dockage and scheduled bottom cleaning.", "sportfish-overhead"),
]

def svc_cards(skip=None):
    out = []
    n = 0
    for slug, name, blurb, im in SERVICES:
        if slug == skip: continue
        n += 1
        out.append(f"<a class='card' href='{{L:{slug}}}'><span class='num'>{n:02d}</span>{img(im, name)}<h3>{name}</h3><p>{blurb}</p><span class='go'>Read more →</span></a>")
    return "<div class='cards'>" + "".join(out) + "</div>"

# ---- HOME
page("", "Home",
 "Yacht Management in Stuart, FL | Spencer Christopher Yacht Management",
 "Yacht management in Stuart, FL for custom sportfish and absentee owners: washing, detailing, diesel and ABYC electrical service. Established 2009.",
 "One call, we <em>handle it all.</em>", "Yacht management · Stuart, Florida · Established in 2009",
 f"""

<section class='band navy spec'><div class='wrap'><p class='eyebrow light'>What we specialize in</p><h2>Custom sportfish. <em>Absentee owners.</em></h2>
<div class='spec-grid'>
<div><h3>Custom, high-end sportfish</h3><p>Rybovich, Merritt, Spencer, Bayliss, Jarrett Bay and boats like them: cold-molded hulls, varnished teak, towers, outriggers, big diesels and fighting cockpits. We know how these boats are built and what they need to stay ready to fish.</p></div>
<div><h3>Owners who are away</h3><p>Many of our owners live elsewhere for months at a time. We keep the boat checked, washed, serviced and documented while you are gone, call you only when a decision is needed, and have her ready the day you fly in.</p></div>
</div>
<div class='spec-pics three'>{img("runaway-running", "Custom sportfish Runaway running offshore")}{img("sportfish-trio-costa-rica", "Three custom sportfish at anchor off Costa Rica")}{img("garlingtons-pair", "Two Garlington custom sportfish, Miss Behavin, on the St. Lucie River")}</div></div></section>
<section class='band'><div class='wrap split'>
<div><p class='eyebrow'>The standard</p><h2>Your yacht, <em>kept</em> the way you left her</h2>
<p class='lead'>We look after privately owned yachts on the Treasure Coast for owners who want the work done right without having to manage it themselves.</p>
{ul(["One office, one phone number, one invoice for washing, detailing, mechanical, electrical and yard coordination.",
     "In-house mechanics, ABYC-certified electricians, shipwrights and certified detailers.",
     "Before-and-after photos and a written report after every visit.",
     "We call before any work beyond the approved scope. No surprises on the invoice.",
     "Established in Stuart in 2009, owned by Christopher Cooke, CPYB, USCG 100-ton master."])}
</div>{img("man-diesel-service", "Twin MAN diesel engines in a yacht engine room after service", "framed")}</div></section>

<section class='band alt'><div class='wrap'><p class='eyebrow'>What we do</p><h2>Six services, <em>one</em> point of contact</h2>{svc_cards()}</div></section>


<section class='band navy why'><div class='wrap split'>
<div><p class='eyebrow light'>Why management matters</p><h2>A yacht loses value <em>quietly</em></h2>
<p class='lead light'>Salt, sun and humidity work on a boat every day she sits. Small things left alone become large invoices, and a thin service history costs money at resale.</p></div>
<div>{ul(["A bilge pump or charger failing at the dock is caught on the next visit, not after the boat is down by the stern.", "Gelcoat, teak, canvas and vinyl last years longer on a two-week schedule.", "A complete service record is what a buyer's surveyor asks for first.", "Insurers want hurricane plans and condition records before a claim, not after.", "The boat is ready the day you want to use her."])}</div></div></section>

<section class='band'><div class='wrap split rev'>
{img("garlington-engine-room", "Engine room of a Garlington custom sportfish with Cat diesels")}
<div><p class='eyebrow'>Our people</p><h2>Seasoned <em>hands</em>, written standards</h2>
<p class='lead'>The people who work on your boat do this for a living, every day, on boats like yours.</p>
{ul(["Certified diesel mechanics and ABYC-certified marine electricians.", "Level 1 shipwrights, the most skilled tier of our trades, on carpentry, systems and repair.", "Starke-certified detailers, school-trained in correction and ceramic coating, for paint, gelcoat, teak and interiors.", "Every procedure written down and trained in Trainual, so the work is done the same way on every visit.", "Every visit initialed on the check sheet aboard and logged at the office."])}</div></div></section>

<section class='band'><div class='wrap split'>
<div><p class='eyebrow'>Detailing department</p><h2>Finish work that <em>holds up</em></h2>
<p class='lead'>Our detailing department, led by Vincent Bajis, handles the work owners notice first: gelcoat and paint, teak and brightwork, stainless, canvas and interiors.</p>
{ul(["Compound, polish, wax and ceramic coating.", "Teak cleaning, sealing and brightwork.", "Interior deep cleaning, mold and mildew treatment, ozone.", "Isinglass correction, canvas care, stainless polishing.", "Quoted in writing; you inspect before final payment."])}
<div class='cert'><img src='{{R}}img/starke-certified-installer.svg' alt='Starke Yacht Surface Technologies Certified Installer badge' width='96' height='128' loading='lazy'><p><b>Starke Certified Installers.</b> Every detailer on our crew is school-trained and certified by Starke Yacht Surface Technologies in ceramic coating.</p></div>
<p class='btns'><a class='btn' href='{{L:yacht-detailing}}'>Detailing services</a> <a class='btn ghost dark' href='https://www.facebook.com/scyachtmanagement' rel='noopener'>See recent work</a></p></div>
<div class='duo'>{img("vip-stateroom-turquoise", "Detailed VIP stateroom with varnished cabinetry")}{img("teak-cockpit-varnish", "Teak cockpit deck and varnished rocket launcher after detailing")}</div></div></section>

<section class='band alt owner'><div class='wrap split'>
<div><p class='eyebrow'>The family behind it</p><h2>Christopher Cooke, <em>CPYB</em></h2>
<p class='lead'>Christopher has worked on and around yachts since 1995. He founded Spencer Christopher Yacht Management in Stuart in 2009 and still sets the standard every boat is held to.</p>
{ul(["Certified Professional Yacht Broker (CPYB); active in the marine industry since 1995.", "USCG 100-ton master with towing endorsement.", "U.S. Army veteran, 10th Mountain Division combat medic.", "Former Director at Large, Maritime &amp; Classic Boat Museum of Florida.", "Hands-on with marine mechanics, woodworking and teak restoration."])}
<div class='linzey'><h3>Linzey Cooke</h3><p class='role'>Accounting oversight · Director, Six Bells Chandler House</p>
<p>Linzey ran the day-to-day operation of Spencer Christopher Yacht Management for years: client accounts, scheduling and the crews. Today she oversees SCYM's accounting and bookkeeping and runs Six Bells Chandler House, the chandlery on South Colorado Avenue in downtown Stuart. <a href='https://sixbellshouse.com' rel='noopener'>sixbellshouse.com →</a></p></div>
<p><a href='{{L:about}}'>More about the company →</a></p></div>
{img("drydock-running-gear", "In the yard under a yacht's running gear", "framed tall")}</div></section>

<section class='band alt'><div class='wrap'><p class='eyebrow'>In our care</p><h2>The boats we <em>look after</em></h2>
<div class='gallery'>{img("sportfish-overhead", "Custom sportfish from overhead, teak cockpit")}{img("tower-helm-view", "View from the tower helm down to the bow at the dock")}{img("three-consoles-running", "Three center consoles running along the Treasure Coast")}{img("classic-sportfish-ace", "Classic custom sportfish with a varnished transom at the dock")}{img("cockpit-rigged-sunset", "Rigged cockpit at sunset")}{img("center-console-stuart-bridge", "Center console running under the Stuart bridge")}{img("sportfish-palms", "Custom sportfish idling past a palm-lined shore")}{img("classic-rybovich", "Classic sportfish underway")}{img("helm-sunset-inlet", "Flybridge helm at sunset near the St. Lucie Inlet")}</div></div></section>

<section class='band navy why'><div class='wrap'><p class='eyebrow light'>Our specialty</p><h2>Custom sportfish, <em>kept right</em></h2>
<p class='lead'>Custom, high-end sportfish yachts are the boats we know best, from classic builds like this 1986 Jim Smith 60' to new custom hulls.</p>
<div class='vidwide'><video autoplay muted loop playsinline loading='lazy' preload='none' width='1280' height='720' poster='{{R}}img/jim-smith-river-poster.webp' aria-label='1986 Jim Smith 60 foot custom sportfish running on a calm river at sunset'><source src='{{R}}video/jim-smith-river.mp4' type='video/mp4'></video></div></div></section>
<section class='band'><div class='wrap'><p class='eyebrow'>Builders we know</p><h2>Custom sportfish to <em>superyachts</em></h2>
<p class='lead'>Our crews work aboard custom and production yachts from these builders, and many more.</p>
<div class='buildbanner'>{img("superyacht-underway", "Superyacht underway off a green headland")}</div>
<div class='builders'><div><h3>Custom sportfish</h3><p class='blist'>Rybovich · Merritt · Jim Smith · Spencer · Bayliss · Jarrett Bay · Paul Mann · Garlington · Weaver · Scarborough · Bonadeo · Winter · Ritchie Howell · Briggs · Whiticar · Sculley · F&amp;S · Release · Davis · American Custom Yachts · Hines-Farley · Michael Rybovich &amp; Sons · Buddy Cannady · Blackwell · Torres</p></div><div><h3>Production sportfish and convertibles</h3><p class='blist'>Viking · Hatteras · Bertram · Cabo · Ocean Yachts · Riviera · Post · Luhrs · Egg Harbor · Topaz · Henriques · Maverick · Silverton · Tiara</p></div><div><h3>Motor yachts and cruisers</h3><p class='blist'>Princess · Sunseeker · Azimut · Ferretti · Pershing · Riva · Sea Ray · Marquis · Carver · Fleming · Hinckley · Sabre · Back Cove · Grand Banks · Nordhavn · Kadey-Krogen · Huckins · Dixon · Alaskan · Sealine · Chris-Craft · Westport · Christensen · Burger · Benetti · Feadship</p></div><div><h3>Center consoles and tenders</h3><p class='blist'>Contender · Yellowfin · Regulator · SeaVee · Invincible · Freeman · HCB · Boston Whaler · Intrepid · Grady-White · Everglades · Scout · Midnight Express · Valhalla · Pursuit · Mag Bay · Front Runner</p></div></div></div></section>
<section class='band'><div class='wrap split rev'>
{img("flybridge-helm-night", "Flybridge helm with electronics lit before a pre-dawn departure", "framed")}
<div><p class='eyebrow'>Standing Watch Program</p><h2>Monthly management, <em>built</em> around your vessel</h2>
<p>Quoted by length overall after a walk-through of your yacht.</p>
{ul(["Scheduled visits with a check sheet built from your vessel's own maintenance intervals.",
     "Check sheet stays aboard and is initialed by our team at every visit.",
     "Master logbook for your vessel kept at our Stuart office.",
     "Program launches January 1, 2027."])}
<p><a class='btn' href='{{L:standing-watch-program}}'>How the program works</a></p></div></div></section>


<section class='band life'><div class='wrap'><p class='eyebrow'>Time on the water</p><h2>Your days are for the <em>water</em></h2>
<p class='lead'>Whether it's a sunrise run offshore, a week in the Exumas or an evening on the river, the boat should be ready when you are. That part is our job.</p>
<div class='vidwide'><video autoplay muted loop playsinline loading='lazy' preload='none' width='1280' height='720' poster='{{R}}img/offshore-sunrise-poster.webp' aria-label='Sunrise offshore, lines in the water'><source src='{{R}}video/offshore-sunrise.mp4' type='video/mp4'></video></div>
<div class='mosaic'>{img("bahamas-sandbar", "Sandbar and clear water in the Exumas, Bahamas", "m1")}{img("center-console-running", "Center console running across the water near the Florida coast", "m2")}{img("sportfish-bow-dusk", "Sportfish bow and tower at the dock at dusk", "m3")}{img("exumas-anchorage", "Anchorage off a small cay in the Bahamas", "m4")}</div></div></section>

<section class='band'><div class='wrap'><p class='eyebrow'>Two ways to work with us</p><h2>Program or <em>à la carte</em></h2>
<div class='scroll'><table class='rates compare'><thead><tr><th></th><th>Standing Watch Program</th><th>Book as needed</th></tr></thead><tbody>
<tr><td>Scheduled visits and systems checks</td><td>Included</td><td>On request</td></tr>
<tr><td>Check sheet aboard, logbook ashore</td><td>Included</td><td>—</td></tr>
<tr><td>Washes, detailing, dive, mechanical, electrical</td><td>Scheduled for you, billed per job</td><td>Booked and billed per job</td></tr>
<tr><td>Yard periods, parts and vendors coordinated</td><td>Included</td><td>Per job</td></tr>
<tr><td>Hurricane plan on file</td><td>Included</td><td>On request</td></tr>
<tr><td>Pricing</td><td>Monthly, quoted by LOA</td><td>Labor and materials only</td></tr></tbody></table></div></div></section>

<section class='band navy'><div class='wrap stats'>
<div><b>2009</b><span>Established in Stuart</span></div>
<div><b>ABYC</b><span>Certified electricians</span></div>
<div><a class='statlink' href='https://www.facebook.com/scyachtmanagement/reviews' rel='noopener'><b>100%</b><span>Recommend us on Facebook →</span></a></div>
<div><b>2 wk</b><span>Standard wash schedule</span></div></div></section>

<section class='band'><div class='wrap'><p class='eyebrow'>Where we work</p><h2>Stuart and the <em>Treasure Coast</em></h2>
<p class='lead'>Our crews work from Vero Beach south to the Palm Beaches, with Stuart as home port.</p>
<p class='chips'>{''.join(f'<span>{a}</span>' for a in AREAS)}</p>
<p><a href='{{L:service-areas}}'>Service areas and communities →</a></p></div></section>

{faq_block(["How much does yacht management cost in Stuart, Florida?", "Do I have to enroll in a program, or can I book services one at a time?", "How often should a yacht be washed in South Florida?", "Are your electricians ABYC certified?", "How do you prepare a yacht for hurricane season?"])}


<section class='band navy social'><div class='wrap'><p class='eyebrow light'>Follow the work</p><h2>See us on the <em>water</em></h2>
<p class='lead light'>Washes, detailing, yard work and storm prep, posted as we go.</p>
<div class='socials'>
<a href='https://www.facebook.com/scyachtmanagement' rel='noopener'><b>Facebook</b><span>/scyachtmanagement</span></a>
<a href='https://www.instagram.com/spencerchristopheryachtmngment' rel='noopener'><b>Instagram</b><span>@spencerchristopheryachtmngment</span></a>
<a href='https://www.tiktok.com/@spencerchristopheryacht' rel='noopener'><b>TikTok</b><span>@spencerchristopheryacht</span></a>
</div></div></section>
<section class='band alt'><div class='wrap'><p class='eyebrow'>The Spencer Christopher houses</p><h2>Three burgees, <em>one</em> house</h2>
<div class='sisters'>
<div><img width='508' height='356' src='{{R}}img/scym-burgee.png' alt='Spencer Christopher Yacht Management burgee' loading='lazy'><h3>Yacht management</h3><p>You are here. Care, maintenance and oversight for yachts kept on the Treasure Coast.</p></div>
<a href='https://scyachtandship.com' rel='noopener'><img width='675' height='470' src='{{R}}img/scys-burgee.png' alt='SC Yacht and Ship burgee' loading='lazy'><h3>SC Yacht and Ship</h3><p>Yacht brokerage, buying and selling, headquartered in Stuart.</p><span class='go'>scyachtandship.com →</span></a>
<a href='https://sixbellshouse.com' rel='noopener'><img width='608' height='499' src='{{R}}img/six-bells-burgee.png' alt='Six Bells Chandler House burgee' loading='lazy'><h3>Six Bells Chandler House</h3><p>Chandlery and outfitting on South Colorado Avenue in downtown Stuart.</p><span class='go'>sixbellshouse.com →</span></a>
</div></div></section>
{cta()}
""", hero=("sportfish-at-dock-night", "Sportfish yacht at the dock at dusk with underwater lights on"))

# ---- STANDING WATCH
page("standing-watch-program", "Standing Watch Program",
 "Standing Watch Yacht Management Program, Stuart FL | SCYM",
 "Standing Watch: monthly yacht management in Stuart, FL for yachts 30 to 150 feet, quoted by LOA. Scheduled visits, check sheet, logbook.",
 "The Standing Watch <em>Program</em>", "Monthly yacht management",
 f"""
<section class='band'><div class='wrap split'><div>
<p class='lead'>Standing Watch is our monthly management program. A set visit schedule, a check sheet built for your vessel and a written record of everything we do. You hear from us when something needs your decision, and you can read the log any time.</p>
<h2>What is <em>included</em></h2>
{ul(["A custom logbook assembled for your vessel at enrollment.",
     "A check sheet built from your vessel's data and maintenance intervals, kept aboard.",
     "Every visit initialed on the check sheet by a member of our team.",
     "Master logbook and vessel file kept at our Stuart office.",
     "Systems walk-through: bilges, battery and charging, shore power, A/C, lines, fenders, canvas.",
     "Scheduling and oversight of washes, detailing, divers, mechanics and yard periods.",
     "Parts ordering and vendor coordination under one invoice.",
     "Photos and a written note to the owner after each visit."])}
</div>{img("man-engine-room", "Freshly serviced MAN diesel engine room", "framed")}</div></section>
<section class='band'><div class='wrap split rev'>
<div class='report' aria-label='Sample visit report'>
<p class='rp-h'><span>Visit report</span><span>Sample format</span></p>
<dl><dt>Vessel</dt><dd>52' sportfish (sample)</dd><dt>Location</dt><dd>Private dock, Sewall's Point</dd><dt>Visit</dt><dd>Scheduled Standing Watch check</dd></dl>
<ul class='rp'><li class='ok'>Bilges dry, float switches tested</li><li class='ok'>Batteries charging, shore power steady</li><li class='ok'>A/C and dehumidifier running, interior dry</li><li class='ok'>Lines, chafe gear and fenders checked</li><li class='flag'>Port zinc at 40%: diver booked for next visit</li><li class='ok'>Photos: 14 attached</li></ul>
<p class='rp-f'>Initialed aboard · logged ashore</p></div>
<div><h2>What you <em>receive</em></h2><p class='lead'>After every visit you get a short written report with photos. Anything that needs a decision is marked and priced before work begins.</p>
{ul(["Plain language: what we checked, what we found, what it needs.", "Photos of what was checked and anything flagged.", "One monthly statement covering program, labor, parts and vendors.", "Records kept with the vessel file for resale, insurance and warranty claims."])}</div></div></section>
<section class='band navy why'><div class='wrap'><p class='eyebrow light'>While you are away</p><h2>Wherever you are, <em>she is looked after</em></h2>
<p class='lead light'>Many Standing Watch owners spend months elsewhere. The boat keeps her schedule, the log keeps the record, and you hear from us when a decision is yours to make.</p>
<div class='vidwide'><video autoplay muted loop playsinline loading='lazy' preload='none' width='1280' height='720' poster='{{R}}img/exumas-clear-water-poster.webp' aria-label='Clear water and cays in the Bahamas'><source src='{{R}}video/exumas-clear-water.mp4' type='video/mp4'></video></div></div></section>
<section class='band alt'><div class='wrap'><h2>How the program is <em>priced</em></h2>
<p class='lead'>Standing Watch is priced by length overall (LOA) and quoted for each vessel after a walk-through. Labor, parts, washes and specialty work are billed separately and shown on the same monthly statement. Program launches January 1, 2027.</p></div></section>
<section class='band'><div class='wrap'><h2>How enrollment <em>works</em></h2>
<ol class='steps'><li><b>Walk-through.</b> We come aboard and record the vessel's condition, systems and service history.</li>
<li><b>Vessel file.</b> We build the check sheet and logbook from your vessel's data and maintenance intervals.</li>
<li><b>Schedule.</b> Visits, washes and dive service are set on a calendar you can see.</li>
<li><b>Reporting.</b> Photos and a short note after each visit. A call before any work outside the approved scope.</li></ol></div></section>
{faq_block(["How much does yacht management cost in Stuart, Florida?", "Do I have to enroll in a program, or can I book services one at a time?", "What do I receive after a visit?", "Will you tell me before doing extra work?"])}
{cta("Enroll in Standing Watch")}
""", hero=("flybridge-helm-night", "Flybridge helm with electronics lit before dawn"),
 service=("Yacht management program", "Monthly yacht management with scheduled visits and logbook, quoted by LOA.", []),
 faqs=["How much does yacht management cost in Stuart, Florida?", "Do I have to enroll in a program, or can I book services one at a time?", "What do I receive after a visit?", "Will you tell me before doing extra work?"])

# ---- WASHING
page("yacht-washing", "Yacht washing",
 "Yacht Washing Stuart, FL | Two-Week Wash Programs | SCYM",
 "Yacht washing in Stuart, Jupiter and the Palm Beaches. Maintenance, turnover and heavy detail washes. Photos every visit.",
 "Yacht <em>washing</em>", "Wash department",
 f"""
<section class='band'><div class='wrap split'><div>
<p class='lead'>Our wash crews run two-week routes from Vero Beach to the Palm Beaches. Every wash includes an eyes-on check of the interior, engine room and accessible bilges, and before-and-after photos.</p>
<h2>Every maintenance <em>wash</em></h2>
<ol class='steps'><li><b>Photos and walkthrough first.</b> The whole boat photographed on arrival; cabin checked for damage, standing water and dehumidifiers, shades closed.</li>
<li><b>Top down, one level at a time.</b> Hardtop, isinglass, stainless, gelcoat, nonskid and seats rinsed, washed and chamois-dried before moving down.</li>
<li><b>Under the covers.</b> Console and seat covers off, everything underneath dried, covers back on and seats squared.</li>
<li><b>Hatches, tracks and fish boxes.</b> Opened, cleaned out and left with no standing water.</li>
<li><b>Photos last.</b> The finished boat photographed and filed the same day with a written wash sheet. Anything beyond a standard wash is listed with the time it took.</li></ol>
</div>{img("wash-crew-bow", "Wash crew on the bow of a yacht on the St. Lucie River", "framed")}</div></section>
<section class='band alt'><div class='wrap'><h2>Wash <em>programs</em></h2>
<table class='rates text'><thead><tr><th>Program</th><th>When</th><th>What it adds</th></tr></thead><tbody>
<tr><td>Maintenance wash</td><td>Light or no use</td><td>Full exterior wash, vinyl treatment, rust and mildew treatment, photos</td></tr>
<tr><td>Turnover wash</td><td>After offshore use</td><td>Salt neutralizing rinse, exhaust staining removed, livewells and fridges steam-cleaned</td></tr>
<tr><td>Heavy detail wash</td><td>After a yard period</td><td>Lockers emptied, inspected and organized; fine detail on all exterior items</td></tr>
<tr><td>Tender wash</td><td>With the yacht</td><td>Tender washed on the same visit</td></tr></tbody></table>
<p class='note'>Pricing depends on LOA, wash type, schedule, towers and tenders. Each vessel is quoted after a walk-through.</p></div></section>
<section class='band alt'><div class='wrap'><p class='eyebrow'>Written procedure</p><h2>How we wash a <em>coated</em> boat</h2>
<p class='lead'>Every wash follows our written exterior maintenance guide, so the coating you paid for lasts.</p>
<ol class='steps'><li><b>Maintenance wash.</b> Coating-safe soap and spot-free water, nothing harsher.</li>
<li><b>Salt pre-wash.</b> When a boat comes in heavily salted, a foam pre-soak goes on in sections and is rinsed before the regular wash.</li>
<li><b>Decontamination bath.</b> For neglected or heavily soiled boats. Worked in small sections by a crew of two or three, kept wet and rinsed quickly, never left to dry in the sun.</li>
<li><b>Monthly topper.</b> Once a month, after the wash, a coating topper goes on every surface, isinglass included, wiped off with fresh microfiber so nothing streaks.</li></ol></div></section>
<section class='band'><div class='wrap split'><div><p class='eyebrow'>Top to bottom</p><h2>From the tower to the <em>lockers</em></h2>
<p class='lead'>Our crews wash every level of the boat, from the tower down to the inside of the lockers.</p>
{ul(["Tower, hardtop and outriggers rinsed and dried.", "Fish boxes and lockers opened, washed out and left to dry."])}</div>
<div class='duo'>{img("wash-crew-tower", "Wash crew on the tower and flybridge of a sportfish")}{img("cockpit-lockers-clean", "Cockpit storage lockers washed out and open to dry")}</div></div></section>
{faq_block(["How often should a yacht be washed in South Florida?", "What is the difference between a maintenance, turnover and heavy detail wash?", "How is a yacht wash priced?"])}
{cta("Book a wash")}
""", hero=("sportfish-at-dock-night", "Sportfish yacht at the dock at dusk"),
 service=("Yacht washing", "Maintenance, turnover and heavy detail yacht washes on a two-week schedule.", []),
 faqs=["How often should a yacht be washed in South Florida?", "What is the difference between a maintenance, turnover and heavy detail wash?", "How is a yacht wash priced?"])

# ---- DETAILING
page("yacht-detailing", "Yacht detailing",
 "Yacht Detailing Stuart FL | Ceramic Coating, Teak, Compound & Wax",
 "Yacht detailing in Stuart and Jupiter, FL: compound and wax, ceramic coating, teak and brightwork, interior deep cleaning, canvas, isinglass and mold remediation.",
 "Yacht <em>detailing</em>", "Detailing department",
 f"""
<section class='band'><div class='wrap split'><div>
<p class='lead'>Detailing is quoted in writing before work begins, started with a deposit, and closed out after you inspect the finished boat.</p>
<h2>Exterior and <em>finish</em> work</h2>
{ul(["Compound, polish and wax on gelcoat and paint.", "Ceramic coating applied to hull and superstructure.", "Teak cleaning and brightwork.", "Stainless and metal polishing.", "Outriggers sealed.", "Isinglass scratch correction and preventive care.", "Hard-water spot removal and glass treatment."])}
</div>{img("teak-cockpit-brightwork", "Sportfish cockpit with oiled teak deck and varnished rocket launcher", "framed")}</div></section>
<section class='band navy why'><div class='wrap split'><div><p class='eyebrow light'>Starke Yacht Surface Technologies</p><h2>Certified, not <em>self-taught</em></h2>
<p class='lead'>Every member of our detailing crew is a Starke Certified Installer. Certification comes from Starke's hands-on training class, not from buying the product.</p>
{ul(["Wet sanding, compounding and polishing to correct the surface before anything is applied.", "Pad and machine systems matched to gelcoat, paint and brightwork.", "Ceramic coating application to Starke's own procedure.", "The same trained crew that coats the boat maintains her on the wash and detail schedule."])}
<p class='btns'><a class='btn ghost' href='https://starkeyachtcare.com' rel='noopener'>About Starke</a> <a class='btn' href='{{L:contact}}'>Ask about ceramic coating</a></p></div>
<div class='certbig'><img src='{{R}}img/starke-certified-installer.svg' alt='Starke Yacht Surface Technologies Certified Installer badge' width='216' height='288' loading='lazy'></div></div></section>
<section class='band'><div class='wrap'><p class='eyebrow'>The Starke system</p><h2>Correct, coat, <em>maintain</em></h2>
<p class='lead'>A coating is only as good as the surface under it. Every ceramic job runs in the same order, with Starke products at each step.</p>
<div class='scroll'><table class='rates'><thead><tr><th>Step</th><th>What we do</th><th>Starke products</th></tr></thead><tbody>
<tr><td>1. Correct</td><td>Heavy oxidation, flatness and swirls cut out, then refined in stages to a swirl-free finish on gelcoat or paint</td><td>Level R or Restructure (heavy cut), Elevate (medium cut), Ignition or Triple P (finish)</td></tr>
<tr><td>2. Prep</td><td>Polishing oils and residue wiped off so the coating bonds to bare surface</td><td>Surface Prep</td></tr>
<tr><td>3. Coat</td><td>A hard ceramic base coat, two coats on flat surfaces, then a silica top coat. Glass and dark hulls can take a graphene coating; aluminum towers get a nano-ceramic metal coating</td><td>Repel Pro (base), Liquid Thor (top), Liquid Kraken (graphene), metal coating</td></tr>
<tr><td>4. Maintain</td><td>Coating-safe washes on schedule and a silica topper every one to three months to thicken the coating</td><td>Pure Clean, Replenish; Reboot for graphene coatings</td></tr></tbody></table></div>
<p class='note'>Not every boat needs a full coating. For a quarterly one-step clean and seal, we use a polymer sealant such as Starke Revolution or Hyper Hold Pro.</p></div></section>
<section class='band'><div class='wrap'><p class='eyebrow'>After the coating</p><h2>Caring for a <em>ceramic-coated</em> yacht</h2>
<p class='lead'>Wax sits on top of the gelcoat and has to be redone every few months. A ceramic coating bonds to the surface and lasts for years, if it is cared for the right way. The wrong soap undoes it fastest.</p>
<div class='dodont'><div><h3>Do</h3>{ul(["Rinse and chamois weekly, even when the boat isn't used.", "Wash with a pH-balanced, no-wax soap; SiO2-infused soaps reinforce the coating.", "Use wool or synthetic-wool mitts and pads.", "Apply a silica spray topper every one to three months.", "Have the coating inspected about every 12 months."])}</div>
<div><h3>Don't</h3>{ul(["Use wash-and-wax soap; it clouds and clogs the coating.", "Use bleach, degreasers or all-purpose cleaners.", "Use more soap than the label calls for.", "Scrub with stiff brushes or abrasives.", "Leave salt and dirt to bake on in the sun."])}</div></div>
<table class='rates'><thead><tr><th>How often</th><th>What</th></tr></thead><tbody>
<tr><td>Weekly</td><td>Fresh-water rinse and chamois; wash with coating-safe soap on schedule</td></tr>
<tr><td>Every 1–3 months</td><td>Silica spray topper over every surface, isinglass included</td></tr>
<tr><td>About every 12 months</td><td>Coating inspection; recoat high-wear areas such as the bow; graphene coatings get a ceramic spray sealant</td></tr></tbody></table>
<p class='btns'><a class='btn ghost dark' href='{{R}}docs/SCYM-Ceramic-Coating-Care.pdf'>Download our ceramic care guide (PDF)</a></p></div></section>
<section class='band alt'><div class='wrap split rev'>{img("flybridge-electronics", "Clean flybridge helm with electronics and teak console", "framed")}<div>
<h2>Interior <em>care</em></h2>
{ul(["Interior wipe-down: surfaces dusted, beds made, heads and galley refreshed.", "Full interior cleaning: cabins, galley, helm, heads, floors.", "Deep cleaning: inside every cabinet, closet and locker, A/C vents, walls and headliners.", "Carpet and upholstery cleaning.", "Mold and mildew remediation, ozone treatment and air-quality work.", "Laundry: bedding and towels collected, cleaned and returned aboard.", "Engine room detail, fenders, dock lines and shore power cords cleaned and conditioned."])}
<p class='note'>Detailing department: <a href='tel:+17722564227'>{BIZ['detail_phone']}</a> · <a href='mailto:{BIZ['detail_email']}'>{BIZ['detail_email']}</a></p></div></div></section>
{faq_block(["How do I care for a ceramic-coated boat?", "How long does a ceramic coating last on a boat?", "How does billing work?", "What do I receive after a visit?"])}
{cta("Request a detailing quote")}
""", hero=("fighting-chair-wake", "Varnished fighting chair and teak cockpit underway"),
 service=("Yacht detailing", "Exterior and interior yacht detailing including ceramic coating, compound and wax, teak and brightwork.", []),
 faqs=["How do I care for a ceramic-coated boat?", "How long does a ceramic coating last on a boat?", "How does billing work?", "What do I receive after a visit?"])

# ---- MAINTENANCE
page("yacht-maintenance-and-repair", "Maintenance and repair",
 "Yacht Maintenance & Repair Stuart FL | Diesel Mechanic, ABYC Electrician",
 "Marine diesel mechanics, ABYC-certified electricians, A/C and refrigeration, shipwright, fiberglass and paint for yachts in Stuart, Jupiter and the Treasure Coast.",
 "Yacht maintenance and <em>repair</em>", "Mechanical · Electrical · Shipwright",
 f"""
<section class='band'><div class='wrap split'><div>
<p class='lead'>Our technicians work aboard at your slip or at the yard. Every job is written up, photographed and filed with the vessel record.</p>
<h2>Trades <em>aboard</em></h2>
{ul(["<b>Mechanical.</b> Diesel and gas engines, generators, outboards, running gear, steering and hydraulics.",
     "<b>Electrical.</b> ABYC-certified electricians. Electronics installation, DC systems and 110/220-volt AC wiring.",
     "<b>A/C and refrigeration.</b> Certified marine air-conditioning and refrigeration service.",
     "<b>Shipwright.</b> Level 1 and Level 2 shipwrights for carpentry, hardware, plumbing and general repair.",
     "<b>Fiberglass and paint.</b> Gelcoat repair, fairing, paint, brightwork and caulking.",
     "<b>Diagnostics.</b> Oil sampling and engine surveys."])}
</div>{img("garlington-engine-room-aft", "Engine room looking aft on a Garlington custom sportfish")}</div></section>
<section class='band alt'><div class='wrap split rev'>{img("hull-paint-fairing", "Yacht hull in a paint shed during fairing and paint work", "framed")}<div>
<h2>How we <em>run</em> a job</h2>
<ol class='steps'><li>A rough estimate is free on request. A detailed estimate on complex systems is billed as labor.</li>
<li>Larger jobs start with written approval and a deposit.</li>
<li>If we find something costly mid-job, we call you with photos and a price before going further.</li>
<li>Electronics and special-order parts are paid before ordering and are non-returnable.</li>
<li>Owner-supplied electronics are not installed.</li></ol></div></div></section>
<section class='band'><div class='wrap'><p class='eyebrow'>From the work</p><h2>At the slip and in the <em>yard</em></h2>
<p class='lead'>Outboard rigging, engine rooms, bottom work, and the small parts that fail first. Corroded hose clamps like these get caught and replaced on scheduled visits, before they let go.</p>
<div class='gallery four'>{img("outboard-rigging-techs", "Technicians rigging outboard engines on a boat in a service shed")}{img("engine-room-centerline", "Clean twin-diesel engine room looking aft along the centerline")}{img("bottom-paint-on-stands", "Hull on jack stands with new bottom paint and running gear taped off")}{img("failed-hose-clamps", "Corroded and broken hose clamps removed from a boat")}</div></div></section>
{faq_block(["Are your electricians ABYC certified?", "What mechanical work do you handle?", "Will you tell me before doing extra work?", "Can I supply my own parts?"])}
{cta("Schedule service")}
""", hero=("sportfish-running-bow", "Custom sportfish running at speed"),
 service=("Yacht maintenance and repair", "Marine diesel, ABYC electrical, A/C and refrigeration, shipwright, fiberglass and paint service.", []),
 faqs=["Are your electricians ABYC certified?", "What mechanical work do you handle?", "Will you tell me before doing extra work?", "Can I supply my own parts?"])

# ---- HURRICANE
page("hurricane-preparation", "Hurricane preparation",
 "Yacht Hurricane Preparation Stuart FL | Haul-Out Captain & Storm Plans",
 "Hurricane plans for yachts in Stuart and the Treasure Coast: written storm plans, high-wind response, and a licensed captain with two crew for hurricane haul-outs.",
 "Hurricane <em>preparation</em>", "June 1 – November 30",
 f"""
<section class='band'><div class='wrap split'><div>
<p class='lead'>Once a hurricane warning is issued, yards fill and there is little time left to arrange anything. The plan has to be in place before the season. We help owners set one up and then carry it out.</p>
<h2>Storm <em>services</em></h2>
{ul(["<b>Written storm plan.</b> Where the vessel goes, who moves her, and what your insurer requires. Set before June 1.",
     "<b>High Wind Response.</b> For tropical storms and high-wind events that do not call for a haul-out. Lines doubled, extra ball fenders set, vessel monitored through the event. Day, night or weekend.",
     "<b>Hurricane Captain Service.</b> A licensed captain and two crew run your vessel to a pre-arranged haul-out yard, including overnight and early-morning calls, with drop-off and pick-up.",
     "<b>Prep and recovery.</b> Canvas and loose gear stowed before the storm; inspection, wash and report after it.", "<b>Paperwork for your insurer.</b> Dated photos and a written condition report before and after the event."])}
<p class='note'>Many insurers reimburse part of a hurricane haul-out. Check your policy before the season and send us the requirements.</p>
</div>{img("travel-lift-haul-out", "Motor yacht in a travel lift during a haul-out, hull being inspected", "framed")}</div></section>
{faq_block(["How do you prepare a yacht for hurricane season?"])}
{cta("Set up a storm plan")}
""", hero=("sportfish-storm-light", "Custom sportfish running ahead of a storm"),
 service=("Yacht hurricane preparation", "Storm plans, high-wind response and captain-and-crew hurricane haul-out service.", []),
 faqs=["How do you prepare a yacht for hurricane season?"])

# ---- CAPTAIN
page("captain-and-concierge", "Captains, concierge and dive",
 "Yacht Captain, Concierge & Bottom Cleaning | Stuart FL",
 "USCG-licensed yacht captains and mates, yacht concierge and provisioning, ship's paperwork and scheduled dive bottom cleaning in Stuart and the Treasure Coast.",
 "Captains, concierge and <em>dive</em>", "Crew and owner services",
 f"""
<section class='band'><div class='wrap split'><div>
<h2>Captain and <em>mate</em></h2>
{ul(["USCG-licensed captains, matched to the tonnage of your vessel.", "Deliveries, sea trials, yard runs and owner trips.", "Mates available for docking and deck work.", "Quoted by the day, half day or extended day."])}
<h2>Concierge and <em>administration</em></h2>
{ul(["Provisioning and grocery runs before you arrive.", "Crew pickup, rides and dry-cleaning drop-off.", "Ship's paperwork, inventory logs and MMSI registration.", "Pump-out scheduling and dockage coordination."])}
<h2>Owner accounts and <em>paperwork</em></h2>
{ul(["One monthly statement for all work, parts and vendor charges.", "Receipts and invoices filed with the vessel record.", "Documentation renewals and insurance paperwork tracked.", "Condition reports and photos for your insurer when needed."])}
<h2>Dockage</h2>
{ul(["Monthly slips at our Stuart docks when space is available.", "Water and electric included up to a set monthly allowance.", "30 days' notice to vacate.", "Named storms: vessels move to their hurricane plan location."])}
<h2>Dive <em>service</em></h2>
{ul(["Hull and running-gear cleaning every three to five weeks.", "Zinc inspection and replacement.", "Diver report after every dive."])}
</div>{img("yacht-underway-aerial", "Yacht underway seen from above", "framed")}</div></section>
{faq_block(["Do you provide captains and crew?", "How often should the bottom be cleaned?"])}
{cta()}
""", hero=("sportfish-running-offshore", "Sportfish yacht running offshore"),
 service=("Yacht captain, concierge and dive service", "Licensed captains and mates, yacht concierge and administration, and dive bottom cleaning.", []),
 faqs=["Do you provide captains and crew?", "How often should the bottom be cleaned?"])

# ---- AREAS
page("service-areas", "Service areas",
 "Yacht Management Service Areas | Stuart, Jupiter, Palm Beach, Vero Beach",
 "Spencer Christopher Yacht Management serves Stuart, Sewall's Point, Palm City, Jupiter, Tequesta, the Palm Beaches, Port St. Lucie, Fort Pierce and Vero Beach, Florida.",
 "Service <em>areas</em>", "Treasure Coast and the Palm Beaches",
 f"""
<section class='band'><div class='wrap split'><div>
<p class='lead'>Home port is Stuart. Our wash, detailing and technical crews cover the waterfront from Vero Beach south to Palm Beach, at private docks, marinas and yards.</p>
<h2>Towns and <em>waterfronts</em></h2><p class='chips'>{''.join(f'<span>{a}</span>' for a in AREAS)}</p>
<h2>Private <em>communities</em></h2><p class='chips'>{''.join(f'<span>{a}</span>' for a in COMMUNITIES)}</p>
<p>Area pages: <a href='{{L:yacht-management-stuart-fl}}'>Stuart</a> · <a href='{{L:yacht-management-jupiter-fl}}'>Jupiter and Tequesta</a> · <a href='{{L:yacht-management-jupiter-island-fl}}'>Jupiter Island and Hobe Sound</a> · <a href='{{L:yacht-management-palm-beach-fl}}'>the Palm Beaches</a></p><p class='note'>The Bahamas, including the Exumas, by arrangement.</p>
</div>{img("center-console-running", "Center console running on the water near Stuart, Florida", "framed")}</div></section>
{faq_block(["Which areas do you serve?"])}
{cta()}
""", hero=("st-lucie-inlet-stuart", "St. Lucie Inlet near Stuart, Florida"), faqs=["Which areas do you serve?"])


vband = """<section class='band navy why'><div class='wrap'><p class='eyebrow light'>Off Palm Beach</p><h2>Ready when you <em>are</em></h2>
<div class='vidwide'><video autoplay muted loop playsinline loading='lazy' preload='none' width='1280' height='720' poster='{R}img/palm-beach-sportfish-poster.webp' aria-label='Sportfish running toward the camera off Palm Beach'><source src='{R}video/palm-beach-sportfish.mp4' type='video/mp4'></video></div></div></section>"""

vband2 = """<section class='band navy why'><div class='wrap'><p class='eyebrow light'>Offshore</p><h2>Kept ready to <em>run</em></h2>
<div class='vidwide'><video autoplay muted loop playsinline loading='lazy' preload='none' width='1280' height='720' poster='{R}img/offshore-overhead-poster.webp' aria-label='Overhead view of a sportfish running offshore in deep blue water'><source src='{R}video/offshore-overhead.mp4' type='video/mp4'></video></div></div></section>"""
VBANDS = {"yacht-management-palm-beach-fl": vband, "yacht-management-jupiter-fl": vband2}

# ---- LOCATIONS
LOCS = [('yacht-management-stuart-fl', 'Stuart', 'Yacht Management Stuart, FL | Spencer Christopher Yacht Management', "Yacht management, washing, detailing and repair in Stuart, FL: Sewall's Point, Sailfish Point, Manatee Pocket, the St. Lucie and Indian rivers.", 'Stuart is home port. Our office is on SE Central Parkway, and the St. Lucie and Indian rivers are where most of our boats are kept.', ["Private docks on the St. Lucie and Indian rivers, Sewall's Point and Palm City.", 'Marinas in downtown Stuart, Manatee Pocket and Port Salerno.', "Sailfish Point, Harbour Ridge, Piper's Landing and Yacht & Country Club.", 'Yard coordination with Stuart and Indiantown haul-out yards.'], 'center-console-stuart-bridge'), ('yacht-management-jupiter-fl', 'Jupiter and Tequesta', 'Yacht Management Jupiter & Tequesta, FL | SCYM', 'Yacht management, washing, detailing and diesel and ABYC electrical service in Jupiter, Tequesta, Jupiter Island and Hobe Sound, FL.', 'Jupiter, Tequesta, Jupiter Island and Hobe Sound are on our regular routes, a short run down US-1 from our Stuart office.', ['Private docks along the Loxahatchee River and the Intracoastal.', 'Admirals Cove and Jupiter Inlet Colony.', 'Jupiter Island and Hobe Sound residences.', 'Two-week wash routes and scheduled dive service.'], 'center-console-running'), ('yacht-management-jupiter-island-fl', 'Jupiter Island and Hobe Sound', 'Yacht Management Jupiter Island & Hobe Sound, FL | SCYM', 'Yacht management for owners on Jupiter Island and in Hobe Sound, FL: scheduled visits, washing, detailing, dive service and storm plans at private docks.', 'Jupiter Island and Hobe Sound lie between our Stuart office and Jupiter, and both are on our regular routes. Most yachts here are kept at private docks behind the house, where nobody walks past when the owner is away.', ['Private docks on Hobe Sound and the Intracoastal side of Jupiter Island.', 'Owners in residence for the season and away for the summer.', 'Reports sent to the owner, house manager or family office.', 'Storm plans set before June 1, with a licensed captain for haul-out runs.'], 'sportfish-palms'), ('yacht-management-palm-beach-fl', 'the Palm Beaches', 'Yacht Management Palm Beach, FL | SCYM', 'Yacht management, detailing and repair for owners in Palm Beach, North Palm Beach, Palm Beach Gardens and Lost Tree Village, FL.', 'We look after vessels in Palm Beach, North Palm Beach and Palm Beach Gardens for owners who want one company handling care, records and vendors.', ['Private docks in Palm Beach, North Palm Beach and Lost Tree Village.', 'Palm Beach Gardens marinas and the Intracoastal.', 'Standing Watch visits, detailing and technical service.', 'Hurricane plans coordinated with Palm Beach County yards.'], 'sportfish-bow-dusk')]
AREA_POSTS = {
 "yacht-management-stuart-fl": ["stuart-fl-home-port-for-sportfish", "custom-sportfish-care", "planning-a-yard-period-bottom-paint"],
 "yacht-management-jupiter-fl": ["keeping-a-yacht-in-jupiter-fl", "bottom-cleaning-and-zincs-florida", "sportfish-bahamas-trip-prep"],
 "yacht-management-jupiter-island-fl": ["jupiter-island-yacht-management-guide", "absentee-yacht-owner-checklist", "mold-and-humidity-closed-up-yacht"],
 "yacht-management-palm-beach-fl": ["palm-beach-yacht-management-what-to-expect", "arrival-ready-yacht-before-you-fly-in", "yacht-manager-vs-full-time-captain"],
}
VESSELS = """<section class='band alt'><div class='wrap'><p class='eyebrow'>The vessels</p><h2>Custom sportfish to <em>large motor yachts</em></h2>
<p class='lead'>Our crews work aboard custom sportfish, motor yachts, center consoles and tenders. Standing Watch covers yachts from 30' to 150' LOA, quoted after a walk-through. Larger vessels by arrangement.</p>
""" + ul(["Cold-molded custom sportfish with painted hulls, varnished teak and towers.", "Motor yachts and superyachts kept at private docks and marinas.", "Starke Certified Installers for correction and ceramic coating on paint and gelcoat.", "Diesel mechanics and ABYC-certified electricians aboard at your dock."]) + "</div></section>"
for slug, place, title, desc, intro, bullets, im in LOCS:
    page(slug, f"Yacht management in {place}", title, desc, f"Yacht management in <em>{place}</em>", "Service area",
     f"""<section class='band'><div class='wrap split'><div><p class='lead'>{intro}</p>{ul(bullets)}
<p>Services here: <a href='{{L:standing-watch-program}}'>Standing Watch</a>, <a href='{{L:yacht-washing}}'>washing</a>, <a href='{{L:yacht-detailing}}'>detailing</a>, <a href='{{L:yacht-maintenance-and-repair}}'>maintenance and repair</a> and <a href='{{L:hurricane-preparation}}'>hurricane preparation</a>.</p></div>
{img(im, f"Yacht on the water near {place}, Florida", "framed")}</div></section>""" + VESSELS + VBANDS.get(slug, "") + f"<section class='band'><div class='wrap'><p class='eyebrow'>From the journal</p><h2>Reading for owners in <em>{place}</em></h2>{post_cards(AREA_POSTS[slug])}<p class='more'><a href='{{L:blog}}'>All journal posts →</a></p></div></section>" + faq_block(["How much does yacht management cost in Stuart, Florida?", "Which areas do you serve?"]) + cta(),
     hero=(im, f"{place}, Florida waterfront"), faqs=["How much does yacht management cost in Stuart, Florida?", "Which areas do you serve?"])

# ---- ABOUT
page("about", "About us",
 "About Spencer Christopher Yacht Management | Stuart, FL Since 2009",
 "Spencer Christopher Yacht Management has cared for yachts in Stuart, Florida since 2009. Owned by Christopher Cooke, CPYB and USCG 100-ton master.",
 "About <em>us</em>", "Established in 2009",
 f"""
<section class='band'><div class='wrap split'><div>
<p class='lead'>Spencer Christopher Yacht Management was founded in Stuart in 2009 and is a division of Spencer Christopher Maritime Holdings Inc. We serve owners who want professional care without having to manage it themselves.</p>
<p>The company is named for Christopher Cooke's son, Spencer Christopher.</p>
<h2>Leadership</h2>
<div class='team'>
<div><h3>Christopher Cooke, CPYB</h3><p class='role'>Owner</p><p>Active in the marine industry since 1995. USCG 100-ton master with towing endorsement. U.S. Army veteran, 10th Mountain Division. SCYM is a veteran-owned business.</p></div>
<div><h3>Linzey Cooke</h3><p class='role'>Accounting oversight · Director, Six Bells Chandler House</p><p>Ran SCYM's day-to-day operation for years; now oversees accounting and bookkeeping and runs Six Bells Chandler House in downtown Stuart.</p></div>
<div><h3>Amanda Ortiz</h3><p class='role'>Director of Operations</p><p>Runs scheduling, client onboarding, outfitting, parts and the wash department.</p></div>
<div><h3>Vincent Bajis</h3><p class='role'>Director of Detailing</p><p>Leads detailing, finish work and specialty projects.</p></div>
<div><h3>Sasha Fonseca</h3><p class='role'>Wash Manager</p><p>Runs the wash crews and two-week routes.</p></div>
</div></div>{img("bahamas-sandbar", "Sandbar and clear water in the Exumas, Bahamas", "framed")}</div></section>
<section class='band alt'><div class='wrap'><h2>How we <em>work</em></h2>
{ul(["Every visit is documented with photos and a written note.", "Every vessel has its own file and service history.", "We call before any work beyond the approved scope.", "We meet the standard you expect and then do a little more."])}</div></section>
<section class='band'><div class='wrap'><p class='eyebrow'>Aboard your boat</p><h2>Crew <em>standards</em></h2>
<p class='lead'>Every member of our crew is trained to a written code. "Always do what is right, even when nobody is looking."</p>
<div class='dodont'><div>{ul(["Lines, fenders and shore power cords checked before stepping aboard.", "Shoes and bags left on the dock.", "No one enters the interior without a reason to.", "Nothing switched on or off without knowing exactly what it does.", "Hoses shut off at the source and drained, every time."])}</div>
<div>{ul(["Anything broken, missing or failing photographed and reported.", "Leaving the interior: lights off, shades closed, A/C or dehumidifiers set and running.", "Zero drugs aboard any vessel, ever.", "In uniform, and treating your boat as if it were their own.", "The boat left as clean as we found it, or cleaner."])}</div></div></div></section>
{cta()}
""", hero=("sportfish-running-offshore", "Sportfish yacht running offshore"))

# ---- CARE GUIDE
page("yacht-care-guide", "Yacht care guide",
 "Yacht Care Guide | Washing, Stains, Isinglass & Gelcoat Tips | SCYM Stuart FL",
 "What every yacht owner should know about washing, gelcoat, isinglass, water spots, black streaks, mildew and ceramic coatings, from our Stuart, FL detailing crew.",
 "Yacht care <em>guide</em>", "Things owners should know",
 f"""
<section class='band'><div class='wrap split'><div>
<p class='lead'>Most of the damage we see on boats doesn't come from the weather. It comes from the wrong soap, the wrong brush or a wash that waited too long. Here is what our crews are trained to know.</p>
<h2>Why a boat needs a <em>schedule</em></h2>
{ul(["Gelcoat is not waterproof. Dirt, salt and moisture left on it break the finish down, and a glossy new boat can look faded within a year without regular washing.", "Airborne grit settles on the boat and gets ground into the nonskid and gelcoat every time someone walks on it.", "Bird and spider droppings stain the gelcoat if they sit.", "Salt spray left on gelcoat and glass etches in, fastest in direct sun.", "Standing water that doesn't bead off turns into mildew.", "A crew aboard every couple of weeks also catches loose lines, chafe and problems before they turn into repairs."])}
<p><a class='btn' href='{{L:yacht-washing}}'>Wash programs</a></p></div>
{img("wash-crew-bow", "Wash crew on the bow of a yacht", "framed")}</div></section>

<section class='band alt'><div class='wrap'><h2>What not to put on your <em>boat</em></h2>
<div class='scroll'><table class='rates'><thead><tr><th>Job</th><th>Common mistake</th><th>Why it hurts</th><th>Use instead</th></tr></thead><tbody>
<tr><td>Washing</td><td>Dish soap</td><td>Hazes the finish and strips wax over time</td><td>Biodegradable boat soap; no-wax pH-balanced soap on coated boats</td></tr>
<tr><td>Spots on smooth gelcoat</td><td>Abrasive cleanser</td><td>Scratches gelcoat, removes wax, leaves grit behind</td><td>Cleaner wax</td></tr>
<tr><td>Stains on gelcoat</td><td>All-purpose or degreasing sprays</td><td>Harsh chemistry yellows gelcoat and removes wax</td><td>Cleaner wax, then wax</td></tr>
<tr><td>Isinglass and plastic windows</td><td>Ammonia glass cleaner, any brush</td><td>Hazes and scratches clear plastic</td><td>Plastic-safe cleaner and microfiber only</td></tr>
<tr><td>Nonskid and vinyl</td><td>Powdered cleansers</td><td>Leaves residue and scratches vinyl</td><td>Melamine (magic eraser) pad and streak remover, nonskid and vinyl only</td></tr>
<tr><td>Ceramic-coated surfaces</td><td>Wash-and-wax soap, bleach, degreasers</td><td>Clogs and breaks down the coating</td><td>SiO2-infused or no-wax soap; silica topper every 1–3 months</td></tr></tbody></table></div></div></section>

<section class='band'><div class='wrap'><h2>Tools that <em>matter</em></h2>
<div class='dodont'><div>{ul(["Microfiber, not terry. Terry towels are less absorbent, wear out fast and can scratch fine finishes. Never use them on plastic windows.", "Wash microfiber without fabric softener, or it stops absorbing and streaks.", "A squeegee or chamois after every rinse prevents water spots."])}</div>
<div>{ul(["A soft brush on smooth gelcoat (soft enough to run across your face) and a coarser brush on nonskid only.", "No brush of any kind on isinglass or plastic windows.", "Wash top down and bow to stern, so dirty water runs away from what is already clean."])}</div></div></div></section>

<section class='band alt'><div class='wrap'><h2>Stains, spots and <em>streaks</em></h2>
<div class='cards'>
<div><h3>Water spots</h3><p>Minerals and salt left behind when water dries, then baked in by the sun. Drying the boat prevents most of them; set spots need polishing.</p></div>
<div><h3>Black streaks</h3><p>Dirty rainwater running down the flybridge and below the rub rail and soaking into the gelcoat. A streak remover takes most off; set streaks get waxed out.</p></div>
<div><h3>Gray streaks</h3><p>Often acid rain. They don't wash off, and scrubbing or compounding only removes wax. The sun bleaches them out.</p></div>
<div><h3>Droppings and leaf stains</h3><p>Red, yellow or purple marks that soap won't lift. They come out with a little compound by hand, followed by wax on that spot.</p></div>
<div><h3>Mildew</h3><p>Green in rub rails and canvas, black specks in nonskid. Treated with a mildew remover, scrubbed and rinsed thoroughly.</p></div>
<div><h3>The far side of the hull</h3><p>At a single-sided slip, one side of the hull is hard to reach. Turning the boat around in the slip now and then lets it get a full wash.</p></div>
</div></div></section>

<section class='band'><div class='wrap split'><div><p class='eyebrow'>Ceramic coatings</p><h2>Coated boats play by <em>different rules</em></h2>
<p class='lead'>A ceramic coating bonds to the gelcoat or paint and lasts for years, where wax has to be redone every few months. Wrong soap and harsh cleaners are what wear it out early.</p>
<p><a class='btn' href='{{L:yacht-detailing}}'>Ceramic care and detailing</a> <a class='btn ghost dark' href='{{R}}docs/SCYM-Ceramic-Coating-Care.pdf'>Ceramic care guide (PDF)</a></p></div>
{img("teak-cockpit-brightwork", "Sportfish cockpit with oiled teak deck", "framed")}</div></section>
<section class='band alt'><div class='wrap'><p class='eyebrow'>Speak the language</p><h2>Yacht <em>terms</em> we use</h2>
<p class='lead'>The words in our reports and estimates, in plain English.</p>
<dl class='glossary'><div><dt>LOA</dt><dd>Length overall: the boat's full length, bow to stern. Our per-foot pricing uses LOA.</dd></div><div><dt>LWL</dt><dd>Length at the waterline.</dd></div><div><dt>Beam</dt><dd>Width of the boat at its widest point, port to starboard.</dd></div><div><dt>Draft</dt><dd>Depth from the waterline to the lowest point of the hull or running gear.</dd></div><div><dt>Port / starboard</dt><dd>Left / right side, facing forward.</dd></div><div><dt>Forward / aft / midship</dt><dd>Toward the bow / toward the stern / the middle of the boat.</dd></div><div><dt>Bow / stern</dt><dd>Front / back of the boat.</dd></div><div><dt>Transom</dt><dd>The flat aft-most section of the hull, joining port and starboard.</dd></div><div><dt>Hull</dt><dd>The body of the boat; the sides below the rub rail.</dd></div><div><dt>Rub rail</dt><dd>Protective strip along the hull sides.</dd></div><div><dt>Gunwale</dt><dd>Top edge of the hull sides.</dd></div><div><dt>Coaming</dt><dd>Raised edges around a cockpit that keep water out.</dd></div><div><dt>House</dt><dd>Sides of the enclosed cabin structure.</dd></div><div><dt>Hardtop</dt><dd>Rigid fiberglass or composite roof over part of the boat.</dd></div><div><dt>Flybridge</dt><dd>The upper deck and helm station.</dd></div><div><dt>Helm</dt><dd>The driving station. A wheelhouse is a helm enclosed in its own room.</dd></div><div><dt>Cockpit</dt><dd>The open, recessed deck area, usually at the stern of a sportfish.</dd></div><div><dt>Swim platform</dt><dd>Platform on the stern for getting in and out of the water.</dd></div><div><dt>Salon</dt><dd>The main living and seating area.</dd></div><div><dt>Galley</dt><dd>The kitchen.</dd></div><div><dt>Head</dt><dd>The toilet compartment.</dd></div><div><dt>Master / VIP stateroom</dt><dd>Main cabin / the second-largest cabin, usually forward.</dd></div><div><dt>Engine room</dt><dd>Compartment below deck housing the engines.</dd></div><div><dt>Lazarette</dt><dd>Storage compartment aft, usually behind the engine room.</dd></div><div><dt>Bilge</dt><dd>Lowest part of the hull, where water collects.</dd></div><div><dt>Locker / hatch</dt><dd>Storage space / the cover over a deck or cabin opening.</dd></div><div><dt>Cleat</dt><dd>Fitting that a line is made fast to.</dd></div><div><dt>Windlass</dt><dd>Powered winch that raises and lowers the anchor.</dd></div><div><dt>Tender</dt><dd>The small boat carried aboard or towed to reach shore.</dd></div></dl></div></section>
{faq_block(["Can I use dish soap or household cleaners on my boat?", "Does wash-and-wax boat soap protect gelcoat?", "What causes the black streaks on my boat, and how are they removed?", "Why are there water spots on my glass and gelcoat?", "Is a magic eraser safe to use on a boat?", "How do I clean isinglass and plastic windows without scratching them?", "How often should a gelcoat boat be waxed?"])}
{cta("Talk to our detailing crew")}
""", hero=("vip-head-teak", "Varnished teak and marble head after detailing"),
 faqs=["Can I use dish soap or household cleaners on my boat?", "Does wash-and-wax boat soap protect gelcoat?", "What causes the black streaks on my boat, and how are they removed?", "Why are there water spots on my glass and gelcoat?", "Is a magic eraser safe to use on a boat?", "How do I clean isinglass and plastic windows without scratching them?", "How often should a gelcoat boat be waxed?"])

# ---- FAQ
page("faq", "FAQ",
 "Yacht Management FAQ | Costs, Washing, Hurricanes | Stuart, FL",
 "Answers on yacht management costs, wash pricing per foot, detailing, ABYC electrical, hurricane plans, billing and service areas in Stuart and the Treasure Coast.",
 "Questions and <em>answers</em>", "Yacht management FAQ",
 "<section class='band'><div class='wrap narrow'>" + "".join(f"<details class='qa' open><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ_ALL) + "</div></section>" + cta(),
 faqs=[q for q, _ in FAQ_ALL])

# ---- CONTACT
page("contact", "Contact",
 "Contact Spencer Christopher Yacht Management | Stuart, FL | 772-631-0000",
 "Contact Spencer Christopher Yacht Management in Stuart, FL. Call 772-631-0000 or request a vessel walk-through online.",
 "Contact <em>us</em>", "537 SE Central Parkway, Stuart",
 f"""
<section class='band'><div class='wrap split'>
<div><h2>Office</h2>
<p><b>{BIZ['name']}</b><br>Established in 2009<br>Licensed and insured<br>{BIZ['street']}<br>{BIZ['city']}, {BIZ['region']} {BIZ['zip']}</p>
<p>Main line: <a href='tel:{BIZ['tel']}'>{BIZ['phone']}</a><br>Email: <a href='mailto:{BIZ['email']}'>{BIZ['email']}</a><br>Detailing and wash: <a href='tel:+17722564227'>{BIZ['detail_phone']}</a></p>
<p>Hours: {BIZ['hours']}</p>
<p><a class='btn ghost dark' href='https://www.google.com/maps/search/?api=1&query=537+SE+Central+Parkway+Stuart+FL+34994' rel='noopener'>Get directions</a></p>
<div class='map'><iframe title='Map to Spencer Christopher Yacht Management' loading='lazy' src='https://www.google.com/maps?q=537+SE+Central+Parkway,+Stuart,+FL+34994&output=embed'></iframe></div></div>
<form class='form' id='inquiry' novalidate>
<h2>Request a <em>walk-through</em></h2>
<label>Name<input name='name' autocomplete='name' required></label>
<label>Email<input name='email' type='email' autocomplete='email' required></label>
<label>Phone<input name='phone' type='tel' autocomplete='tel'></label>
<div class='two'><label>Vessel make and model<input name='vessel'></label><label>LOA (ft)<input name='loa' inputmode='numeric'></label></div>
<label>Where is she kept?<input name='location' placeholder='Marina, slip or community'></label>
<label>Service<select name='service'><option>Standing Watch Program</option><option>Yacht washing</option><option>Yacht detailing</option><option>Maintenance and repair</option><option>Hurricane preparation</option><option>Captain, concierge or dive</option><option>Something else</option></select></label>
<label>Notes<textarea name='notes' rows='4'></textarea></label>
<button class='btn red' type='submit'>Send request</button>
<p class='note'>Opens your email app with the details filled in. Prefer the phone? Call {BIZ['phone']}.</p></form>
</div></section>
""", hero=None)

page("privacy-policy", "Privacy policy",
 "Privacy Policy | Spencer Christopher Yacht Management",
 "How Spencer Christopher Yacht Management handles information submitted through scyachtmanagement.com.",
 "Privacy <em>policy</em>", f"Updated {TODAY}",
 f"""<section class='band'><div class='wrap narrow prose'>
<p>{BIZ['name']}, a division of {BIZ['legal']}, collects the information you send us through this site or by email or phone (name, contact details, vessel details and service requests) so that we can respond and provide service.</p>
{ul(["We do not sell personal information.", "We share information only with vendors and yards needed to carry out work you request, or when required by law.", "This site uses no advertising trackers. Our hosting provider may keep standard server logs.", f"To review or delete your information, email <a href='mailto:{BIZ['email']}'>{BIZ['email']}</a>."])}
</div></section>""")

page('terms-of-use', 'Terms of use', 'Terms of Use | Spencer Christopher Yacht Management',
 'The terms for using scyachtmanagement.com: general information, quotes and service agreements, photographs, reviews, links and Florida law.',
 'Terms of Use, Spencer Christopher <em>Yacht Management</em>', 'Updated December 31, 2026',
 "\n<section class='band'><div class='wrap narrow prose'>\n<p>These terms cover your use of scyachtmanagement.com, the website of Spencer Christopher Yacht Management, a division of Spencer Christopher Maritime Holdings Inc. (“we”, “us”). If you do not agree with them, please do not use the site.</p>\n<h2>General information only</h2>\n<p>The pages, journal articles, checklists and guides on this site are general information. They are not professional, legal, insurance or safety advice, and they are not a survey or an inspection of your vessel. Boats, equipment, conditions and local rules differ. Follow the manufacturer's instructions and ask a qualified marine professional before you act on anything you read here. The person in command remains responsible for the vessel and everyone aboard.</p>\n<h2>Services and quotes</h2>\n<p>Nothing on this site is a quote or an offer that binds either of us. Sending a request, calling or emailing does not enroll you in a program or create a service agreement. Work we do aboard your vessel is covered by the written scope or agreement for that work. If that document and these terms differ, that document applies.</p>\n<h2>Urgent matters</h2>\n<p>Do not use this website or email for an emergency. If people are in danger on the water, call the U.S. Coast Guard on VHF channel 16 or dial 911.</p>\n<h2>Our content</h2>\n<p>The text, photographs, video, logos and burgees on this site belong to us, our sister companies or the people who let us use them. You may read, print and share links to these pages for your own use. Please ask before you copy or publish them for a business purpose.</p>\n<h2>Owner reviews</h2>\n<p>Reviews are quoted from public listings and give each owner's own experience. They do not promise the same result on another vessel.</p>\n<h2>Other websites</h2>\n<p>We link to our sister companies, suppliers and other sites. Each has its own terms and privacy policy, and we are not responsible for what outside sites publish. Purchases at Six Bells Chandler House are made under that store's terms.</p>\n<h2>Accuracy and responsibility</h2>\n<p>We work to keep this site correct and available, but we provide it as it is and do not promise that it is free of errors or interruptions. To the extent the law allows, we are not responsible for losses that come from relying on the general information here or from being unable to use the site. Nothing in these terms limits a right or responsibility that cannot be limited by law.</p>\n<h2>Privacy and accessibility</h2>\n<p>Our <a href='/privacy-policy/'>privacy policy</a> explains what we collect. Our <a href='/accessibility/'>accessibility statement</a> explains how to get help if any part of this site is hard to use.</p>\n<h2>Florida law and changes</h2>\n<p>Florida law applies to these terms. We may update them, and the date at the top of this page shows the latest version.</p>\n<h2>Questions</h2>\n<p>Call <a href='tel:+17726310000'>772-631-0000</a>, email <a href='mailto:info@scyachtmanagement.com'>info@scyachtmanagement.com</a> or write to 537 SE Central Parkway, Stuart, FL 34994.</p>\n</div></section>")

page('accessibility', 'Accessibility statement', 'Accessibility Statement | Spencer Christopher Yacht Management',
 'How Spencer Christopher Yacht Management works to keep this website usable for everyone, and how to get help by phone or email.',
 'Accessibility Statement, Spencer Christopher <em>Yacht Management</em>', 'Updated December 31, 2026',
 "\n<section class='band'><div class='wrap narrow prose'>\n<p class='lead'>We want every owner, captain and guest to be able to use this website, including people who use a screen reader, a keyboard or other assistive technology.</p>\n<h2>What we aim for</h2>\n<p>We use the Web Content Accessibility Guidelines (WCAG) 2.1, Level AA, as our goal. We ran automated checks on the site's pages on December 31, 2026, on desktop and phone layouts, and corrected the problems they found. Automated checks do not catch everything, and we keep working on the site.</p>\n<h2>What is in place</h2>\n<ul class='ticks'><li>Text and button colors chosen for readable contrast.</li><li>Menus, forms and wide tables that work from a keyboard, with a visible outline on the item in use.</li><li>A link at the top of each page that skips to the main content.</li><li>Written descriptions on photographs.</li><li>A pause button on pages that open with video, and no moving video for visitors whose device is set to reduce motion.</li></ul>\n<h2>Known limits</h2>\n<p>The map on our contact page comes from Google, and we do not control how it works. Our address is written out beside it. Pages on other websites that we link to are outside our control.</p>\n<h2>Tell us if something does not work</h2>\n<p>If any part of this site is hard to use, call <a href='tel:+17726310000'>772-631-0000</a> or email <a href='mailto:info@scyachtmanagement.com'>info@scyachtmanagement.com</a>. Tell us the page and what happened. We will help you directly by phone or email with the information or service you need, and use what you tell us to correct the page.</p>\n<p>Our office is at 537 SE Central Parkway, Stuart, FL 34994, and is open Monday to Friday, 9:00 am to 5:00 pm.</p>\n</div></section>")

# ---- SHOP (checkout stays on sixbellshouse.com)
page("shop", "Shop",
 "Shop | Six Bells Chandler House, Stuart FL | SCYM",
 "The ship's store for Spencer Christopher owners is Six Bells Chandler House: yacht outfitting, galley, apparel and gifts in downtown Stuart and online.",
 "The Ship's Store:<br><em>Six Bells Chandler House<br>Headquartered in Stuart, Florida</em>", "Six Bells Chandler House · Downtown Stuart",
 f"""<section class='band'><div class='wrap split'><div>
<p class='lead'>Our shop is Six Bells Chandler House, the Cooke family's chandlery in downtown Stuart. Outfitting for the boat, goods for the house and gifts, in the store on South Colorado Avenue and online.</p>
{ul(["Yacht outfitting and supplies.", "Galley and bar.", "Apparel and accessories.", "Home, bath and body.", "Gifts, including yacht christening gifts.", "Books and games, and goods for the dog aboard."])}
<p class='btns'><a class='btn red' href='https://sixbellshouse.com' rel='noopener'>Shop sixbellshouse.com</a></p>
<p class='note'>Six Bells Chandler House · 408 S. Colorado Avenue, Stuart, FL 34994 · <a href='tel:+17723148772'>772-314-8772</a><br>Orders, payment and returns are handled by Six Bells Chandler House at sixbellshouse.com. Online orders can be collected in the store.</p></div>
<a class='shopmark' href='https://sixbellshouse.com' rel='noopener'><img width='608' height='499' src='{{R}}img/six-bells-burgee.png' alt='Six Bells Chandler House burgee' loading='lazy'><span>sixbellshouse.com →</span></a></div></section>
<section class='band alt'><div class='wrap narrow'><h2>Outfitting a boat in <em>our care</em></h2>
<p class='lead'>If your yacht is in our care and you would like something from the chandlery put aboard before you arrive, mention it when you send your arrival date.</p>
<p><a class='btn' href='{{L:contact}}'>Contact our office</a></p></div></section>""")

# ---- JOURNAL
page("blog", "Journal",
 "Yacht Care Journal | Stuart, Jupiter, Palm Beach | SCYM",
 "Articles for yacht owners in Stuart, Jupiter, Jupiter Island and Palm Beach: management, absentee ownership, detailing, ceramic coatings, storms and yard work.",
 "The <em>journal</em>", "For owners in Stuart, Jupiter, Jupiter Island and Palm Beach",
 "<section class='band'><div class='wrap'><p class='lead'>Plain answers to the questions owners ask us, written from the work our crews do every day. Each article starts with the short answer.</p>"
 + "".join(f"<h2 class='cathead'>{c.split()[0]} <em>{' '.join(c.split()[1:])}</em></h2>{post_cards([p['slug'] for p in POSTS if p['cat'] == c])}" for c in CATS)
 + "</div></section>" + cta(),
 hero=("helm-sunset-inlet", "Flybridge helm at sunset near the St. Lucie Inlet"))

for _p in POSTS:
    _body = _p["html"] if _p.get("guide") else md2html(_p["md"])
    _words = len(strip_tags(_body).split())
    _by = "By Christopher J. Cooke, CPYB · " if _p.get("guide") else ""
    _ans = "" if _p.get("guide") else f"<div class='answer'><p class='eyebrow'>The short answer</p><p>{_p['answer']}</p></div>"
    _more = [q["slug"] for q in POSTS if q["slug"] != _p["slug"] and (q["cat"] == _p["cat"] or q["area"] == _p["area"])][:3]
    _rel = "".join(f"<a class='card' href='{{L:{s[0]}}}'><h3>{s[1]}</h3><p>{s[2]}</p><span class='go'>Read more →</span></a>" for s in SERVICES if s[0] in _p["rel"])
    page("blog/" + _p["slug"], strip_tags(_p["h1"]), _p["title"], _p["desc"], _p["h1"], f"{_p['cat']} · {_p['area']}",
     f"""<section class='band'><div class='wrap narrow prose post'>
<p class='meta'>Updated {date.fromisoformat(POST_DATE).strftime('%B %-d, %Y')} · {max(2, round(_words / 200))} minute read · {_by}{BIZ['name']}</p>
{_ans}
{_body}
<p class='note pull'><b>General information only.</b> This article is not professional, legal or safety advice for your vessel. Boats, equipment, conditions and local rules differ, so follow the manufacturer's instructions and ask a qualified marine professional before you act on it. <a href='/terms-of-use/'>Terms of use</a></p>
</div></section>
<section class='band alt'><div class='wrap'><p class='eyebrow'>Related services</p><h2>Where this fits in <em>our work</em></h2><div class='cards'>{_rel}</div></div></section>"""
     + faq_block(_p["faqs"])
     + f"<section class='band alt'><div class='wrap'><p class='eyebrow'>Keep reading</p><h2>More from the <em>journal</em></h2>{post_cards(_more)}<p class='more'><a href='{{L:blog}}'>All journal posts →</a></p></div></section>"
     + cta(),
     hero=(_p["img"], _p["alt"]), faqs=_p["faqs"], crumbs=[("blog", "Journal")], post=_p)

# journal band on the home page
_home = PAGES[0]
assert "<section class='band navy social'>" in _home["body"]
_home["body"] = _home["body"].replace("<section class='band navy social'>",
    f"<section class='band'><div class='wrap'><p class='eyebrow'>From the journal</p><h2>Answers for <em>owners</em></h2><p class='lead'>Written for yacht owners in Stuart, Jupiter, Jupiter Island and Palm Beach.</p>{post_cards(['jupiter-island-yacht-management-guide', 'palm-beach-yacht-management-what-to-expect', 'absentee-yacht-owner-checklist'])}<p class='more'><a href='{{L:blog}}'>All journal posts →</a></p></div></section>\n<section class='band navy social'>", 1)

TD = {
 "": ("Yacht Management Stuart, FL | Custom Sportfish Care | SCYM", "Yacht management in Stuart, FL for custom sportfish and absentee owners: washing, detailing, diesel and ABYC electrical service. Established 2009."),
 "about": ("About SCYM | Yacht Management in Stuart, FL Since 2009", None),
 "contact": ("Contact SCYM | Yacht Management Stuart, FL | 772-631-0000", None),
 "faq": ("Yacht Management FAQ: Costs, Washing, Storms | SCYM", "Answers on yacht management cost, wash pricing, detailing, ABYC electrical, hurricane plans, billing and service areas around Stuart, FL."),
 "hurricane-preparation": ("Yacht Hurricane Preparation & Haul-Outs, Stuart FL | SCYM", "Hurricane plans for yachts in Stuart and the Treasure Coast: written storm plans, high-wind response and a licensed captain with crew for haul-outs."),
 "service-areas": ("Yacht Management Service Areas: Stuart to Palm Beach | SCYM", "Spencer Christopher Yacht Management serves Stuart, Sewall's Point, Jupiter, Jupiter Island, the Palm Beaches, Port St. Lucie, Fort Pierce and Vero Beach."),
 "standing-watch-program": ("Standing Watch Yacht Management Program, Stuart FL | SCYM", None),
 "yacht-care-guide": ("Yacht Care Guide: Washing, Gelcoat and Isinglass | SCYM", "What yacht owners should know about washing, gelcoat, isinglass, water spots, black streaks, mildew and ceramic coatings, from our Stuart, FL crew."),
 "yacht-detailing": ("Yacht Detailing Stuart, FL | Ceramic Coating & Teak | SCYM", "Yacht detailing in Stuart and Jupiter, FL: compound and wax, ceramic coating, teak and brightwork, interior deep cleaning, canvas and isinglass."),
 "yacht-maintenance-and-repair": ("Yacht Maintenance & Repair Stuart, FL | Diesel, ABYC | SCYM", "Diesel mechanics, ABYC-certified electricians, A/C and refrigeration, shipwright, fiberglass and paint for yachts in Stuart, Jupiter and Palm Beach."),
 "yacht-management-stuart-fl": ("Yacht Management Stuart, FL | Docks, Marinas, Yards | SCYM", None),
 "captain-and-concierge": (None, "USCG-licensed yacht captains and mates, concierge and provisioning, ship's paperwork and scheduled dive bottom cleaning in Stuart and Palm Beach."),
 "blog": (None, "Articles for yacht owners in Stuart, Jupiter, Jupiter Island and Palm Beach: management, absentee ownership, detailing, coatings, storms and yards."),
 "blog/sportfish-bahamas-trip-prep": (None, "What to service, check and stock before a sportfish leaves Stuart, Jupiter or Palm Beach for the Bahamas or a tournament, and the turnover on return."),
}
for _pg in PAGES:
    _t, _d = TD.get(_pg["slug"], (None, None))
    if _t: _pg["title"] = _t
    if _d: _pg["desc"] = _d
    if len(_pg["title"]) > 60 or len(_pg["desc"]) > 155: print("LENGTH", _pg["slug"], len(_pg["title"]), len(_pg["desc"]))

# ---------------------------------------------------------------- template
NAV = [
 ("Management", [("standing-watch-program", "Standing Watch Program"), ("service-areas", "Service areas"), ("yacht-management-stuart-fl", "Stuart"), ("yacht-management-jupiter-fl", "Jupiter and Tequesta"), ("yacht-management-jupiter-island-fl", "Jupiter Island and Hobe Sound"), ("yacht-management-palm-beach-fl", "The Palm Beaches")]),
 ("Services", [(s[0], s[1]) for s in SERVICES[1:]]),
 ("About", [("about", "About us"), ("yacht-care-guide", "Yacht care guide"), ("faq", "FAQ")]),
]

def href(target, depth):
    pre = "../" * depth
    if MODE == "preview":
        return pre + (f"{target}/index.html" if target else "index.html")
    return "/" + (f"{target}/" if target else "")

def schema_for(p):
    url = SITE + "/" + (p["slug"] + "/" if p["slug"] else "")
    org_id = SITE + "/#business"
    g = []
    if not p["slug"]:
        g.append({"@type": ["LocalBusiness", "ProfessionalService"], "@id": org_id, "name": BIZ["name"],
          "alternateName": "SCYM", "slogan": "One call, we handle it all.", "url": SITE + "/", "logo": SITE + "/img/scym-logo.png", "image": SITE + "/img/sportfish-at-dock-night.webp",
          "telephone": BIZ["tel"], "email": BIZ["email"], "foundingDate": "2009",
          "description": "Yacht management, washing, detailing, marine mechanical and ABYC electrical service in Stuart, Florida.",
          "address": {"@type": "PostalAddress", "streetAddress": BIZ["street"], "addressLocality": BIZ["city"], "addressRegion": BIZ["region"], "postalCode": BIZ["zip"], "addressCountry": "US"},
          "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "17:00"}],
          "areaServed": [{"@type": "City", "name": f"{a}, FL"} for a in AREAS],
          "parentOrganization": {"@type": "Organization", "name": BIZ["legal"]},
          "founder": {"@type": "Person", "name": "Christopher Cooke", "jobTitle": "Owner", "hasCredential": ["Certified Professional Yacht Broker (CPYB)", "USCG 100 GT Master"]},
          "sameAs": list(SOCIAL.values()),
          "knowsAbout": ["custom sportfish yacht management", "absentee yacht owner management", "yacht management", "yacht detailing", "marine diesel repair", "ABYC marine electrical", "hurricane preparation for boats"],
          "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Yacht management services",
             "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s[1], "url": SITE + f"/{s[0]}/"}} for s in SERVICES]}})
        g.append({"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": BIZ["name"], "publisher": {"@id": org_id}})
    g.append({"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": p["title"], "description": p["desc"],
              "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": org_id}, "dateModified": TODAY, "inLanguage": "en-US"})
    if p["slug"]:
        trail = [("Home", SITE + "/")] + [(n, f"{SITE}/{s}/") for s, n in (p.get("crumbs") or [])] + [(p["nav"], url)]
        g.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(trail)]})
    if p.get("post"):
        po = p["post"]
        g.append({"@type": "BlogPosting", "@id": url + "#article", "headline": strip_tags(po["h1"]), "name": po["title"], "description": po["desc"],
          "abstract": po["answer"], "articleSection": po["cat"], "datePublished": POST_DATE, "dateModified": POST_DATE, "inLanguage": "en-US",
          "image": f"{SITE}/img/og/{po['img']}.jpg", "mainEntityOfPage": {"@id": url + "#webpage"}, "url": url,
          "author": ({"@type": "Person", "name": "Christopher J. Cooke", "jobTitle": "President"} if po.get("guide") else {"@id": org_id}), "publisher": {"@id": org_id},
          "about": [{"@type": "Thing", "name": "yacht management"}, {"@type": "Thing", "name": po["cat"].lower()}],
          "spatialCoverage": [{"@type": "Place", "name": f"{a}, Florida"} for a in (["Stuart", "Jupiter", "Jupiter Island", "Palm Beach"] if po["area"] in ("All areas", "Owner guide") else [po["area"]])]})
    if p["service"]:
        name, desc, offers = p["service"]
        s = {"@type": "Service", "name": name, "serviceType": name, "description": desc, "provider": {"@id": org_id},
             "areaServed": {"@type": "State", "name": "Florida"}, "url": url}
        if offers:
            s["offers"] = [{"@type": "Offer", "name": n, "priceSpecification": {"@type": "UnitPriceSpecification", "price": pr, "priceCurrency": "USD", "unitText": "per foot"}} for n, pr in offers]
        g.append(s)
    if p["faqs"]:
        g.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": FAQ[q]}} for q in p["faqs"]]})
    return json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False, indent=1)


_OG = set()
def og_image(name):
    """1200x630 JPG link-preview image; WebP previews do not render in every app."""
    if name not in _OG:
        os.makedirs("img/og", exist_ok=True)
        out = f"img/og/{name}.jpg"
        if not os.path.exists(out):
            with _PILImage.open(f"img/{name}.webp") as im:
                im = im.convert("RGB"); w, h = im.size; r = 1200 / 630
                if w / h > r: nw = int(h * r); im = im.crop(((w - nw) // 2, 0, (w + nw) // 2, h))
                else: nh = int(w / r); im = im.crop((0, (h - nh) // 2, w, (h + nh) // 2))
                im.resize((1200, 630), _PILImage.LANCZOS).save(out, "JPEG", quality=82, optimize=True, progressive=True)
        _OG.add(name)
    return name
def render(p):
    depth = p["slug"].count("/") + 1 if p["slug"] else 0
    post = p.get("post")
    R = "../" * depth
    def L(t): return href(t, depth)
    body = p["body"]
    import re
    body = re.sub(r"\{L:([a-z0-9\-/]*)\}", lambda m: L(m.group(1)), body).replace("{R}", R)
    canon = SITE + "/" + (p["slug"] + "/" if p["slug"] else "")
    navhtml = "".join(
        f"<li class='dd'><button aria-expanded='false'>{g}</button><ul>" + "".join(f"<li><a href='{L(s)}'>{n}</a></li>" for s, n in items) + "</ul></li>"
        for g, items in NAV) + f"<li><a href='{L('blog')}'>Journal</a></li><li><a href='{L('shop')}'>Shop</a></li><li><a href='{L('contact')}'>Contact</a></li>"
    sisters = "".join(f"<a class='sister' href='{u}' rel='noopener' title='{n} — {t}'><img src='{R}{i}' alt='{n} burgee' width='56' height='44'><span>{n}</span></a>" for n, t, u, i in SISTERS)
    if p["hero"]:
        hi, halt = p["hero"]
        media = (f"<video autoplay muted loop playsinline preload='metadata' width='1280' height='720' poster='{R}img/yachts-underway-poster.webp' aria-hidden='true'><source src='{R}video/yachts-underway.mp4' type='video/mp4'></video>"
                 if not p['slug'] else f"<img src='{R}img/{hi}.webp' srcset='{R}img/{hi}-sm.webp 900w, {R}img/{hi}.webp 1800w' sizes='100vw' alt='{html.escape(halt, quote=True)}' width='{dims(hi)[0]}' height='{dims(hi)[1]}' fetchpriority='high'>")
        hero = f"""<header class='hero'>{media}
<div class='wrap'><p class='eyebrow light'>{p['eyebrow']}</p><h1>{p['h1']}</h1>
{"<p class='sub'><b>Yacht management in Stuart, Florida.</b> Specialists in custom sportfish yachts and absentee owners. Washing, detailing, mechanical, electrical and storm preparation for yachts on the Treasure Coast, handled by one company and documented after every visit.</p><p class='btns'><a class='btn red' href='"+L('contact')+"'>Request a vessel walk-through</a> <a class='btn ghost' href='"+L('standing-watch-program')+"'>Standing Watch Program</a></p>" if not p['slug'] else ""}
</div></header>"""
    else:
        hero = f"<header class='hero plain'><div class='wrap'><p class='eyebrow light'>{p['eyebrow']}</p><h1>{p['h1']}</h1></div></header>"
    mid = "".join(f"<a href='{L(s)}'>{n}</a> / " for s, n in (p.get("crumbs") or []))
    crumbs = "" if not p["slug"] else f"<nav class='crumbs wrap' aria-label='Breadcrumb'><a href='{L('')}'>Home</a> / {mid}<span>{p['nav']}</span></nav>"
    footer_svc = "".join(f"<li><a href='{L(s[0])}'>{s[1]}</a></li>" for s in SERVICES)
    social = " · ".join(f"<a href='{u}' rel='noopener'>{n}</a>" for n, u in SOCIAL.items())
    return f"""<!doctype html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">{IMPACT_VERIFY if not p['slug'] else ''}
<title>{p['title']}</title>
{"<meta name='claude:search' content='Preview of the rebuilt Spencer Christopher Yacht Management website: a navy, red and white yacht management site for Stuart, Florida with service pages, pricing tables, FAQ and contact form.'>" if MODE=="preview" else ""}
<meta name="description" content="{html.escape(p['desc'], quote=True)}">
<link rel="canonical" href="{canon}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#0a2147">
<meta property="og:type" content="{'article' if post else 'website'}">{f'<meta property="article:published_time" content="{POST_DATE}"><meta property="article:section" content="{post["cat"]}">' if post else ''}{f'<link rel="alternate" type="text/markdown" href="{SITE}/{p["slug"]}.md">' if post and MODE == "prod" else ''}
<meta property="og:site_name" content="{BIZ['name']}">
<meta property="og:title" content="{html.escape(p['title'], quote=True)}">
<meta property="og:description" content="{html.escape(p['desc'], quote=True)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE}/img/og/{og_image((p['hero'] or ('sportfish-at-dock-night',''))[0])}.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="geo.region" content="US-FL"><meta name="geo.placename" content="Stuart">
<link rel="icon" href="{R}img/favicon.png">
<link rel="apple-touch-icon" href="{R}img/favicon.png">
<link rel="preload" href="{R}fonts/bebas-kai.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{R}css/site.css">
<script type="application/ld+json">{schema_for(p)}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap"><span class="tag">One call, we handle it all.</span><span>{BIZ['hours']}</span><span>Stuart, Florida</span><a href="tel:{BIZ['tel']}">{BIZ['phone']}</a></div></div>
<div class="brandbar"><div class="wrap">
<a class="logo" href="{L('')}"><img src="{R}img/scym-logo.svg" alt="Spencer Christopher Yacht Management" width="172" height="121"><span class="est">Established in 2009</span></a>
<div class="sisters-top" aria-label="Sister companies">{sisters}</div>
<button class="menu-btn" aria-label="Open menu" aria-expanded="false">Menu</button>
</div></div>
<nav class="mainnav" aria-label="Main"><div class="wrap"><ul>{navhtml}</ul><a class="btn red small" href="{L('contact')}">Request a vessel walk-through</a></div></nav>
{hero}
{crumbs}
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap cols">
<div><img src="{R}img/scym-burgee.png" alt="" width="91" height="64"><p><b>{BIZ['name']}</b><br>Established in 2009<br>Licensed and insured<br>{BIZ['street']}<br>{BIZ['city']}, {BIZ['region']} {BIZ['zip']}<br><a href="tel:{BIZ['tel']}">{BIZ['phone']}</a><br><a href="mailto:{BIZ['email']}">{BIZ['email']}</a><br>{BIZ['hours']}</p></div>
<div><p class="fh">Services</p><ul>{footer_svc}</ul></div>
<div><p class="fh">Company</p><ul><li><a href="{L('about')}">About us</a></li><li><a href="{L('service-areas')}">Service areas</a></li><li><a href="{L('yacht-care-guide')}">Yacht care guide</a></li><li><a href="{L('blog')}">Journal</a></li><li><a href="{L('faq')}">FAQ</a></li><li><a href="{L('shop')}">Shop</a></li><li><a href="{L('contact')}">Contact</a></li><li><a href="{L('privacy-policy')}">Privacy policy</a></li><li><a href="{L('terms-of-use')}">Terms of use</a></li><li><a href="{L('accessibility')}">Accessibility</a></li></ul></div>
<div><img class="vob" src="{R}img/veteran-owned-business.png" alt="Veteran Owned Business" width="90" height="119" loading="lazy"><p class="fh">Shop</p><ul><li><a href="{L('shop')}">Six Bells Chandler House</a></li></ul><p class="fh">Sister companies</p><ul><li><a href="https://scyachtandship.com" rel="noopener">SC Yacht and Ship — brokerage</a></li><li><a href="https://sixbellshouse.com" rel="noopener">Six Bells Chandler House — chandlery</a></li></ul><p class="fh">Follow</p><p>{social}</p></div>
</div><div class="wrap tagline">One call, we handle it all.</div><div class="wrap legal">© {date.today().year} {BIZ['name']}, a division of {BIZ['legal']}. Stuart, Florida.</div></footer>
<script src="{R}js/site.js" defer></script>
</body></html>"""

# ---------------------------------------------------------------- write
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)
for d in ("img", "fonts", "css", "js", "video", "docs"): shutil.copytree(d, f"{OUT}/{d}")
for p in PAGES:
    d = f"{OUT}/{p['slug']}" if p["slug"] else OUT
    os.makedirs(d, exist_ok=True)
    open(f"{d}/index.html", "w").write(render(p))

if MODE == "prod":
    for _p in POSTS: open(f"{OUT}/blog/{_p['slug']}.md", "w").write(md_twin(_p))

# 404
p404 = dict(slug="404", nav="Page not found", title="Page not found | Spencer Christopher Yacht Management", desc="Page not found.", h1="Page not <em>found</em>",
            eyebrow="404", body="<section class='band'><div class='wrap narrow'><p>That page has moved. Try the <a href='{L:}'>home page</a>, our <a href='{L:faq}'>FAQ</a> or <a href='{L:contact}'>contact us</a>.</p></div></section>", hero=None, faqs=[], service=None, extra_schema=[])
os.makedirs(f"{OUT}/404", exist_ok=True)
h404 = render(p404).replace('content="index, follow, max-image-preview:large"', 'content="noindex"')
import re as _re
h404 = _re.sub(r'<link rel="canonical"[^>]*>|<meta property="og:url"[^>]*>|<script type="application/ld\+json">.*?</script>', "", h404, flags=_re.S)
open(f"{OUT}/404.html", "w").write(h404.replace("../", "/") if MODE == "prod" else h404)
shutil.rmtree(f"{OUT}/404")

urls = "".join(f"<url><loc>{SITE}/{(p['slug'] + '/') if p['slug'] else ''}</loc><lastmod>{TODAY}</lastmod></url>\n" for p in PAGES)
open(f"{OUT}/sitemap.xml", "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
open(f"{OUT}/robots.txt", "w").write("User-agent: *\nAllow: /\n\n# Search engines\n" + "".join(f"User-agent: {b}\nAllow: /\n" for b in ["Googlebot", "Bingbot"]) + "\n# AI search and assistant crawlers (answer engines)\n" + "".join(f"User-agent: {b}\nAllow: /\n" for b in ["OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "Claude-SearchBot", "Claude-User"]) + "\n# AI training crawlers (allowed by owner decision, Dec 2026)\n" + "".join(f"User-agent: {b}\nAllow: /\n" for b in ["GPTBot", "ClaudeBot", "Google-Extended", "CCBot"]) + f"\nSitemap: {SITE}/sitemap.xml\n")
llms = [f"# {BIZ['name']}", "", f"> Yacht management company in Stuart, Florida, founded 2009. Division of {BIZ['legal'].rstrip('.')}. Owner: Christopher Cooke, CPYB, USCG 100-ton master.", "",
        f"- Phone: {BIZ['phone']}", f"- Email: {BIZ['email']}", f"- Address: {BIZ['street']}, {BIZ['city']}, {BIZ['region']} {BIZ['zip']}", f"- Hours: {BIZ['hours']}",
        "- Service area: " + ", ".join(AREAS), "- Shop: Six Bells Chandler House, chandlery in downtown Stuart (sixbellshouse.com)", "- Sister companies: SC Yacht and Ship (brokerage, scyachtandship.com); Six Bells Chandler House (chandlery, sixbellshouse.com)", "", "## Pages", ""]
llms += [f"- [{p['nav']}]({SITE}/{(p['slug'] + '/') if p['slug'] else ''}): {p['desc']}" for p in PAGES if not p.get("post")]
llms += ["", "## Journal articles (Markdown copies)", ""] + [f"- [{html.unescape(strip_tags(p['h1']))}]({SITE}/blog/{p['slug']}.md): {p['answer']}" for p in POSTS]
_i = llms.index("## Pages")
llms[_i:_i] = ["Key facts:", ""] + [f"- {q} {a}" for q, a in FAQ_ALL] + [""]
open(f"{OUT}/llms.txt", "w").write("\n".join(llms) + "\n")
OLD_URLS = {
    "about-us": "about/", "contact-us": "contact/", "terms-and-conditions": "terms-of-use/",
    "photo-gallery": "", "christopher-cooke-bio": "about/", "yacht-maintenance": "yacht-maintenance-and-repair/",
    "yacht-and-ship-brokerage": "", "yacht-sales": "", "testimonials": "about/", "services": "", "blog": "blog/",
    "f": "blog/", "f/bumpers-are-on-cars-fenders-are-on-yachts": "blog/fenders-dock-lines-chafe/",
    "f/yacht-maintenance-is-essential": "standing-watch-program/", "m": "", "m/login": "", "m/reset": "",
    "m/create": "", "m/create-account": "", "m/account": "", "m/orders": "", "shop": "shop/", "home": "",
    "yacht-management": "standing-watch-program/", "yacht-washing-services": "yacht-washing/", "detailing": "yacht-detailing/",
    "maintenance": "yacht-maintenance-and-repair/", "hurricane": "hurricane-preparation/", "about": "about/", "contact": "contact/",
}
def stub(target):
    url = "/" + target
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved | {BIZ["name"]}</title>'
            f'<meta name="robots" content="noindex, follow"><link rel="canonical" href="{SITE}{url}">'
            f'<meta http-equiv="refresh" content="0; url={url}"><script>location.replace("{url}"+location.hash)</script></head>'
            f'<body><p>This page has moved to <a href="{url}">{SITE}{url}</a>.</p></body></html>')
if MODE == "prod":
    made = []
    for old, new in OLD_URLS.items():
        d = f"{OUT}/{old}"
        if os.path.exists(f"{d}/index.html"): continue   # a real page already lives here
        os.makedirs(d, exist_ok=True); open(f"{d}/index.html", "w").write(stub(new)); made.append(old)
    open(f"{OUT}/CNAME", "w").write("scyachtmanagement.com\n")
    open(f"{OUT}/.nojekyll", "w").write("")
    # 404 fallback: known old paths go to their match, anything else goes home after a short notice
    js = "<script>(function(){var m=" + __import__("json").dumps({"/"+k: "/"+v for k, v in OLD_URLS.items()}) + ";var p=location.pathname.replace(/\\/+$/,'').toLowerCase();var t=m[p];if(t===undefined){var k=Object.keys(m).filter(function(x){return p.indexOf(x+'/')===0}).sort(function(a,b){return b.length-a.length})[0];t=k?m[k]:'/'}setTimeout(function(){location.replace(t)},k||m[p]!==undefined?0:2500)})()</script>"
    h = open(f"{OUT}/404.html").read().replace("</body>", js + "</body>")
    open(f"{OUT}/404.html", "w").write(h)
    print("redirect stubs:", len(made))
    open(f"{OUT}/_redirects", "w").write("\n".join([
        "/yacht-maintenance /yacht-maintenance-and-repair/ 301", "/yacht-detailing /yacht-detailing/ 301",
        "/yacht-and-ship-brokerage / 301", "/photo-gallery / 301", "/testimonials /about/ 301",
        "/contact-us /contact/ 301", "/about-us /about/ 301", "/terms-and-conditions /terms-of-use/ 301", "/m/* / 301"]) + "\n")
print("built", OUT, len(PAGES), "pages")
