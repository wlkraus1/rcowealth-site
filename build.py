#!/usr/bin/env python3
"""
Generates every rebuilt page from ONE shell, so the header, footer, branding,
disclosure and nav cannot drift page to page. Run: python3 rebuild/build.py

Tyler, 2026-08-07: "keep the live version idea and implement these new designs
and less of a word salad and cleaner pages not all crammed on a home screen"
plus "this new revamp takes away a bit from wealth management which aum is
still needed". So: multi-page, and wealth management gets its own page with
equal billing to protection rather than being a footnote under life insurance.
"""
import pathlib, re

OUT = pathlib.Path(__file__).parent
NAV = [("index.html","Home"),("wealth.html","Investing"),("protection.html","Insurance"),
       ("planning.html","Planning"),("advisor.html","About Tyler"),("contact.html","Contact")]

# ------------------------------------------------------------ CARRIER WALL
# Layout approved by Tyler 2026-08-10 from a mockup: gold numeral, serif claim,
# rule-flanked proof strip, 5x2 logo grid, expandable full roster.
#
# LOGOS: drop a file at assets/carriers/<slug>.svg (or .png) and rerun this
# script - the cell switches to the image automatically, no code change, and it
# is sized by optical area from the file's own dimensions. Art must already be
# cream (#f6ecd0); there is no invert filter, because inverting flattens the
# warm tone the rest of the band uses. A slug with no file falls back to a
# styled wordmark, so a missing logo degrades instead of leaving a hole.
TOWN_LINKS = [("Greenville","life-insurance-greenville-sc.html"),("Mauldin","life-insurance-mauldin-sc.html"),
              ("Simpsonville","life-insurance-simpsonville-sc.html"),("Greer","life-insurance-greer-sc.html"),
              ("Taylors","life-insurance-taylors-sc.html"),("Easley","life-insurance-easley-sc.html"),
              ("Spartanburg","life-insurance-spartanburg-sc.html")]
TOWN_FOOTER = " ".join(f'<a href="{s}">{t}</a>' for t, s in TOWN_LINKS[1:]) + ' <a href="financial-advisor-mauldin-sc.html">Mauldin planning</a>'

FEATURED = [
 ("Prudential","prudential",""),   ("Lincoln Financial","lincoln-financial",""),
 ("Pacific Life","pacific-life",""), ("John Hancock","john-hancock",""),
 ("Mutual of Omaha","mutual-of-omaha",""),
 ("Nationwide","nationwide","s"),  ("Principal","principal","s"),
 ("Protective","protective","s"),  ("Banner Life","banner-life","s"),
 ("Transamerica","transamerica",""),
]
# Verified 2026-08-10 against BackNine's published Life carrier list at
# back9ins.com/carriers (the Life tab, not the Annuity tab). 53 raw entries,
# minus 5 NY-domiciled twins of carriers already listed and 2 second legal
# entities of the same brand, leaves 46 distinct life brands. All 10 featured
# logos are on that list.
#
# The previous roster was hand-written from memory and had four wrong entries:
# Thrivent (not a BackNine life carrier at all), MassMutual Ascend (that is the
# annuity entity - the life one is MassMutual), American General (legacy name,
# now Corebridge, already listed) and Legal & General (BackNine lists it as
# Banner, already a logo). Never hand-write this list again - re-pull it.
ROSTER = ["Allianz", "American Heritage Life", "Ameritas", "Assurity", "Brighthouse Financial",
          "Cincinnati Life", "Corebridge", "EquiTrust", "F&amp;G", "Fidelity Life", "Foresters",
          "Gerber Life", "Great Western", "Guardian", "LaFayette Life", "Liberty Mutual Life",
          "Life of the Southwest", "MassMutual", "National Life Group", "National Western",
          "New York Life", "North American", "OneAmerica", "Oxford Life", "Penn Mutual",
          "Petersen International", "SBLI", "Sagicor", "Securian", "State Life",
          "Sun Life Financial", "Symetra", "U.S. Life", "United Home Life", "United of Omaha",
          "William Penn"]

def art_size(p):
    """Intrinsic width/height, stdlib only: PNG straight out of the IHDR header,
    SVG out of the viewBox."""
    if p.suffix == ".svg":
        m = re.search(r'viewBox="[\d.\-]+\s+[\d.\-]+\s+([\d.]+)\s+([\d.]+)"', p.read_text())
        return (float(m.group(1)), float(m.group(2))) if m else (1.0, 1.0)
    b = p.read_bytes()[16:24]
    return int.from_bytes(b[:4], "big"), int.from_bytes(b[4:], "big")

def carrier_cells():
    """Logos are sized by optical area, not by a flat max-height. A flat height
    makes a 3.7:1 wordmark like Prudential render twice as wide as a stacked
    2:1 lockup like Pacific Life, and the wall reads lopsided. Scaling by
    1/sqrt(aspect) holds the perceived mass even across the grid."""
    out = []
    for name, slug, cls in FEATURED:
        art = next((p for e in (".svg", ".png")
                    if (p := OUT/"assets"/"carriers"/(slug+e)).exists()), None)
        if art:
            w, h = art_size(art)
            px = min(48, round(62 / (w/h) ** .5))
            inner = (f'<img src="/assets/carriers/{art.name}" alt="{name}" '
                     f'width="{round(w)}" height="{round(h)}" style="height:{px}px" decoding="async">')
        else:
            inner = f'<span class="wm {cls}">{name}</span>'
        out.append(f'      <div class="cell">{inner}</div>')
    return "\n".join(out)

# ------------------------------------------------------------- LEAD FORM
# THE thing the rebuild was missing. Live runs 9 of these; the rebuild had 1,
# so every self-service path ended offsite at BackNine or Square and nobody who
# looked-but-did-not-buy was ever captured. Tyler: "that is how we collect their
# data and reach out later."
#
# Wiring is byte-identical to the live forms and must stay that way: oid
# 00Dfn00000AW6kiEAD, POST to the Pi Funnel intake (queue-first -> FSC ->
# Telegram), retURL to the live thank-you page, honeypot named website_url.
# NEVER submit one of these while testing - it creates a real lead in FSC
# and pings Tyler's Telegram. The lead path is Pi funnel -> FSC -> Telegram;
# Salesforce is NOT in it (out since 2026-08-06, the field names are legacy schema).
FORM_HIDDEN = """      <input type="hidden" name="oid" value="00Dfn00000AW6kiEAD">
      <input type="hidden" name="retURL" value="https://rcowealth.com/thank-you.html">
      <input type="hidden" name="lead_source" value="Web">
      <input type="hidden" name="company" value="Individual / Household">
      <input type="hidden" name="00Nfn0000089jHR" value="Website">
      <label class="hp2" aria-hidden="true">Website<input name="website_url" autocomplete="off" tabindex="-1" data-honeypot="true"></label>"""

FORM_CHECKS = """        <div class="checks2">
          <label class="ckline"><input type="checkbox" name="00NbV000003Urbb" value="1">Yes, I would like to receive Rae &amp; Co Capital market notes and educational updates.</label>
          <label class="ckline needs-phone"><input type="checkbox" name="call_consent" value="1">I agree that Rae &amp; Co Capital may call me at the phone number provided about my request, including a quick scheduling call from an automated or AI-assisted voice assistant. Consent is not required to work with Rae &amp; Co Capital, and I can say stop at any time.</label>
        </div>"""

FORM_FINE = ("Submitting this form does not create an advisory relationship. Do not include sensitive "
             "personal financial information. Rae &amp; Co Capital does not provide individualized "
             "advice until an advisory agreement is in place.")

def lead_form(campaign, asset, purpose, heading, blurb, interest, next_step,
              cta="Send it", placeholder="Example: I am five years from retirement and want to know if the plan holds up.",
              uid="", insurance=False):
    """One form, many pages. `uid` suffixes every id so two forms can share a
    page without colliding label[for] targets. `insurance` sets the same
    00NbV000002pcrh="Yes" flag the four live life-insurance forms carry, which
    is what routes the lead correctly in FSC - it is easy to miss because
    only the insurance pages set it."""
    i = lambda n: n + uid
    # 2026-12 review: label the quote page's review form so FSC sourceDetail can tell it apart.
    fname = ('\n      <input type="hidden" name="formName" value="life-review-request">'
             if asset == "life-insurance-quote.html" and purpose == "life-insurance-planning" else
             # rco.js fills this in (needs-calculator) when there is a result to send; that name triggers the estimate email.
             '\n      <input type="hidden" name="formName" value="">' if purpose == "needs-calculator" else "")
    flag = ('\n      <input type="hidden" name="00NbV000002pcrh" value="Yes">'
            if insurance else "")
    return f"""<form class="lform campaign-form contact-lead-form" data-rv id="leadForm{uid}"
          action="https://mac-mini.tail34488a.ts.net/" method="POST"
          data-campaign="{campaign}" data-asset="{asset}" data-form-purpose="{purpose}">{fname}
{FORM_HIDDEN}
      <input type="hidden" name="00Nfn0000089jXZ" value="{interest}">{flag}
      <input type="hidden" name="preferred_next_step_display" value="{next_step}">
      <h2 class="sub">{heading}</h2>
      <p class="lsub">{blurb}</p>
      <div class="fgrid">
        <div class="fld2"><label for="{i('first_name')}">First name</label><input id="{i('first_name')}" name="first_name" autocomplete="given-name" required></div>
        <div class="fld2"><label for="{i('last_name')}">Last name</label><input id="{i('last_name')}" name="last_name" autocomplete="family-name" required></div>
        <div class="fld2"><label for="{i('email')}">Email</label><input id="{i('email')}" type="email" name="email" autocomplete="email" required></div>
        <div class="fld2"><label for="{i('phone')}">Phone</label><input id="{i('phone')}" type="tel" name="phone" autocomplete="tel"></div>
        <div class="fld2 full"><label for="{i('description')}">What would you like help with?</label>
          <textarea id="{i('description')}" name="description" placeholder="{placeholder}"></textarea></div>
{FORM_CHECKS}
      </div>
      <button class="btn btn-ink" type="submit" style="width:100%;margin-top:18px">{cta} <span class="arr">&rarr;</span></button>
      <p class="lfine">{FORM_FINE}</p>
    </form>"""

def form_section(kicker, h2, lede, form, cream=False):
    """Standard closing lead-capture band, so every ported page ends on a
    capture rather than a dead end."""
    return f"""
<section class="section{' cream' if cream else ''}">
  <div class="wrap split c">
    <div>
      {f'<p class="kicker" data-rv>{kicker}</p>' if kicker else ""}
      <h2 data-rv>{h2}</h2>
      <p class="lede" data-rv>{lede}</p>
      <div class="reachrow" data-rv style="max-width:420px">
        <a class="reach" href="tel:+18643653335"><span><b>Call</b>864-365-3335</span></a>
        <a class="reach" href="mailto:info@rcowealth.com"><span><b>Email</b>info@rcowealth.com</span></a>
      </div>
    </div>
    {form}
  </div>
</section>
"""

def legal_page(h1, kicker, blocks):
    """Legal/utility pages must live INSIDE the shell. Before this they linked out
    to the old site, which had the old header and no route back - a one-way door
    Tyler hit while reviewing."""
    body = "\n".join(f'<h2 class="sub" style="margin-top:26px">{t}</h2><p style="font:400 15px/1.7 var(--sans);color:var(--muted);max-width:74ch">{b}</p>' for t,b in blocks)
    return f"""
<section class="section" style="padding-bottom:0">
  <div class="wrap">
    <h1 style="font-size:clamp(40px,5vw,68px)">{h1}</h1>
  </div>
</section>
<section class="section">
  <div class="wrap" data-rv>{body}
    <div class="acts" style="margin-top:34px"><a class="btn btn-ink" href="index.html">Back to Rae &amp; Co <span class="arr">&rarr;</span></a></div>
  </div>
</section>
"""

LEGAL = ("Rae &amp; Co Capital, LLC (d/b/a RcoWealth) is a South Carolina registered investment adviser. "
 "Registration does not imply a certain level of skill or training. Investing involves risk, including "
 "possible loss of principal. Insurance products are subject to underwriting and carrier approval; "
 "commissions may create a conflict of interest and are disclosed. This website is for informational "
 "purposes only and should not be treated as individualized investment, tax, legal, or insurance advice.")

# Social. Footer only, on purpose. Verified 2026-08-10 before linking anything:
# Instagram 115 posts / 55 followers, Facebook 77 followers with posts and reels,
# YouTube channel live with videos. TikTok (@rcowealth) has 5 followers and ZERO
# posts, so it is deliberately left off - an empty profile costs more credibility
# than the icon buys. Add it back the moment the reel batch starts posting there.
SOCIAL = """<div class="social">
          <a href="https://www.instagram.com/rcowealth/" target="_blank" rel="noopener" aria-label="Rae &amp; Co Capital on Instagram"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.2c3.2 0 3.6 0 4.9.07 1.2.05 1.8.25 2.2.42.6.22 1 .48 1.4.9.4.4.7.8.9 1.4.2.4.4 1 .4 2.2.1 1.3.1 1.7.1 4.9s0 3.6-.1 4.9c0 1.2-.2 1.8-.4 2.2-.2.6-.5 1-.9 1.4-.4.4-.8.7-1.4.9-.4.2-1 .4-2.2.4-1.3.1-1.7.1-4.9.1s-3.6 0-4.9-.1c-1.2 0-1.8-.2-2.2-.4-.6-.2-1-.5-1.4-.9-.4-.4-.7-.8-.9-1.4-.2-.4-.4-1-.4-2.2C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.9c0-1.2.2-1.8.4-2.2.2-.6.5-1 .9-1.4.4-.4.8-.7 1.4-.9.4-.2 1-.4 2.2-.4C8.4 2.2 8.8 2.2 12 2.2zm0 1.8c-3.1 0-3.5 0-4.7.07-1.1.05-1.7.24-2.1.4-.5.2-.9.44-1.2.78-.35.34-.57.7-.77 1.2-.16.4-.35 1-.4 2.1C2.76 9.75 2.76 10.1 2.76 12s0 2.25.06 3.45c.05 1.1.24 1.7.4 2.1.2.5.42.86.77 1.2.33.34.7.57 1.2.77.4.16 1 .35 2.1.4 1.2.06 1.6.06 4.7.06s3.5 0 4.7-.06c1.1-.05 1.7-.24 2.1-.4.5-.2.87-.43 1.2-.77.35-.34.57-.7.77-1.2.16-.4.35-1 .4-2.1.06-1.2.06-1.55.06-3.45s0-2.25-.06-3.45c-.05-1.1-.24-1.7-.4-2.1-.2-.5-.42-.86-.77-1.2-.33-.34-.7-.58-1.2-.78-.4-.16-1-.35-2.1-.4C15.5 4 15.1 4 12 4zm0 3.1a4.9 4.9 0 1 1 0 9.8 4.9 4.9 0 0 1 0-9.8zm0 8.08a3.18 3.18 0 1 0 0-6.36 3.18 3.18 0 0 0 0 6.36zm6.24-8.28a1.14 1.14 0 1 1-2.29 0 1.14 1.14 0 0 1 2.29 0z"/></svg></a>
          <a href="https://www.facebook.com/RcoWealth" target="_blank" rel="noopener" aria-label="Rae &amp; Co Capital on Facebook"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M22 12a10 10 0 1 0-11.56 9.88v-6.99H7.9V12h2.54V9.8c0-2.5 1.5-3.89 3.78-3.89 1.1 0 2.24.2 2.24.2v2.46h-1.26c-1.24 0-1.63.77-1.63 1.56V12h2.78l-.45 2.89h-2.33v6.99A10 10 0 0 0 22 12z"/></svg></a>
          <a href="https://www.tiktok.com/@rcowealth" target="_blank" rel="noopener" aria-label="Rae &amp; Co Capital on TikTok"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19.6 7.3a5 5 0 0 1-3.4-1.3 5 5 0 0 1-1.6-3.1h-3.1v12.4a2.9 2.9 0 1 1-2.1-2.8V9.3a6 6 0 1 0 5.2 6V9.6a8 8 0 0 0 4.9 1.6z"/></svg></a>
          <a href="https://www.youtube.com/@rcowealth" target="_blank" rel="noopener" aria-label="Rae &amp; Co Capital on YouTube"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.58 7.19a2.5 2.5 0 0 0-1.77-1.77C18.25 5 12 5 12 5s-6.25 0-7.81.42a2.5 2.5 0 0 0-1.77 1.77A26 26 0 0 0 2 12a26 26 0 0 0 .42 4.81 2.5 2.5 0 0 0 1.77 1.77C5.75 19 12 19 12 19s6.25 0 7.81-.42a2.5 2.5 0 0 0 1.77-1.77A26 26 0 0 0 22 12a26 26 0 0 0-.42-4.81zM10 15.02V8.98L15.2 12 10 15.02z"/></svg></a>
        </div>"""

ORIGIN = "https://rcowealth.com"

# Google Business Profile rating, shown as a third-party rating with the
# disclosures the SEC Marketing Rule asks for (date, who rates, compensation).
# Update the two numbers by hand when the count moves; they are not fetched.
GBP = dict(score="5.0", count=3, asof="November 2026",
           url="https://maps.google.com/?cid=3935233726918519856")

def reviews_strip():
    n = GBP["count"]
    return (f'<div class="gstars"><a href="{GBP["url"]}" target="_blank" rel="noopener">'
            f'<span class="stars" aria-hidden="true">&#9733;&#9733;&#9733;&#9733;&#9733;</span> '
            f'<b>{GBP["score"]} on Google</b>, {n} review{"s" if n != 1 else ""}</a>'
            f'<span class="gfine">Google rating as of {GBP["asof"]}. Reviews are written by clients on Google. '
            f'Clients are asked for a review after the work is done, nobody is paid or given anything for one, '
            f'and not every client writes one. A rating says nothing about future results.</span></div>')

def asset_v(name):
    """Content hash appended to rco.css / rco.js. Without it a returning
    visitor keeps the cached copy after a deploy and sees the new HTML driven
    by the old stylesheet and old script - which is exactly how the retirement
    tool appeared dead during testing while its code was sitting right there.
    The favicon already did this by hand; now the two files that change every
    build do it automatically."""
    import hashlib
    return hashlib.sha1((OUT/name).read_bytes()).hexdigest()[:10]
# BackNine quote-and-apply, the only place on the site where someone can buy
# without talking to anyone. Append &utm_content=<where> at each call site.
# Every "quote" CTA lands on the capture-first page (2f4843f, 2026-10-28).
# B9 stays only for the "quoter will not load" fallback links.
B9 = ("https://app.back9ins.com/apply/rcowealth?utm_source=website&amp;utm_medium=internal"
      "&amp;utm_campaign=rebuild")

# STAGING keeps the whole rebuild out of the index while it lives at /rebuild/.
# Flip it to False in the same commit that moves these files to the site root,
# and every page swaps noindex for a real canonical in one build. Shipping the
# rebuild with the blanket noindex still on would take the site off Google.
STAGING = False

# Ported from the live site's head, which the rebuild had dropped entirely.
LD = """{
  "@context":"https://schema.org",
  "@type":"FinancialService",
  "name":"Rae & Co Capital, LLC",
  "alternateName":"RcoWealth",
  "description":"Veteran-owned, 100% virtual wealth management: investment management, retirement income, financial planning, and protection planning.",
  "url":"https://rcowealth.com",
  "telephone":"+1-864-365-3335",
  "email":"info@rcowealth.com",
  "areaServed":[
    {"@type":"City","name":"Greenville","containedInPlace":{"@type":"State","name":"South Carolina"}},
    {"@type":"City","name":"Spartanburg","containedInPlace":{"@type":"State","name":"South Carolina"}},
    {"@type":"City","name":"Anderson","containedInPlace":{"@type":"State","name":"South Carolina"}},
    {"@type":"City","name":"Simpsonville","containedInPlace":{"@type":"State","name":"South Carolina"}},
    {"@type":"City","name":"Mauldin","containedInPlace":{"@type":"State","name":"South Carolina"}},
    {"@type":"City","name":"Greer","containedInPlace":{"@type":"State","name":"South Carolina"}},
    {"@type":"City","name":"Taylors","containedInPlace":{"@type":"State","name":"South Carolina"}},
    {"@type":"City","name":"Easley","containedInPlace":{"@type":"State","name":"South Carolina"}},
    {"@type":"City","name":"Travelers Rest","containedInPlace":{"@type":"State","name":"South Carolina"}},
    {"@type":"City","name":"Fountain Inn","containedInPlace":{"@type":"State","name":"South Carolina"}},
    {"@type":"State","name":"South Carolina"},
    "US"],
  "address":{"@type":"PostalAddress","addressLocality":"Greenville","addressRegion":"SC","addressCountry":"US"},
  "sameAs":["https://www.instagram.com/rcowealth/","https://www.facebook.com/RcoWealth","https://www.youtube.com/@rcowealth","https://www.tiktok.com/@rcowealth"],
  "founder":{"@type":"Person","name":"Tyler Krause","jobTitle":"Founder & Private Wealth Advisor","alumniOf":"Arizona State University","knowsAbout":["Behavioral finance","Psychology of money","Financial planning","Life insurance"]}
}"""

# Pages that must never be indexed: the checkout bridge and the three
# thank-you pages (gated PDFs and post-submit confirmations).
NOINDEX = {"start-plan.html", "thank-you.html", "thank-you-worksheet.html", "thank-you-checklist.html"}

# Page-specific inline scripts, appended after the tracking scripts. Keyed by
# slug so a hand edit to a generated page can never be the only copy again.
PAGE_SCRIPTS = {
 "book.html": """<script>
(function () {
  var API = 'https://mac-mini.tail34488a.ts.net/api/book';
  var types = document.querySelectorAll('.bk-type'), daysEl = document.getElementById('bkDays'),
      timesWrap = document.getElementById('bkTimesWrap'), timesEl = document.getElementById('bkTimes'),
      form = document.getElementById('bkForm'), err = document.getElementById('bkErr'),
      done = document.getElementById('bkDone'), summary = document.getElementById('bkSummary'),
      submit = document.getElementById('bkSubmit');
  var state = { type: null, start: null, label: '', title: '' };
  var fallback = 'Online booking is not answering right now. Call <a href="tel:+18643653335">864-365-3335</a> and I will set it up.';
  function press(list, el) { Array.prototype.forEach.call(list, function (b) { b.setAttribute('aria-pressed', b === el ? 'true' : 'false'); }); }
  function btn(text, onClick) { var b = document.createElement('button'); b.type = 'button'; b.textContent = text; b.addEventListener('click', function () { onClick(b); }); return b; }
  function load(type) {
    state.type = type; state.start = null; form.hidden = true; timesWrap.hidden = true; done.hidden = true;
    press(types, document.querySelector('.bk-type[data-type="' + type + '"]'));
    daysEl.innerHTML = '<p class="bk-note">Loading open times&hellip;</p>';
    fetch(API + '/slots?all=1&type=' + encodeURIComponent(type)).then(function (r) { return r.json(); }).then(function (d) {
      if (state.type !== type) return; // a slower answer for the meeting type picked before this one
      state.title = d.title || '';
      daysEl.innerHTML = '';
      if (!d.days || !d.days.some(function (x) { return x.slots && x.slots.length; })) { daysEl.innerHTML = '<p class="bk-note">' + (d.unavailable ? fallback : 'No open times in the next three weeks. Call <a href="tel:+18643653335">864-365-3335</a> and we will find one.') + '</p>'; return; }
      d.days.forEach(function (day) {
        if (!day.slots || !day.slots.length) {
          var full = document.createElement('button'); full.type = 'button'; full.disabled = true; full.className = 'bk-full';
          full.innerHTML = day.label + ' <small>Booked</small>'; full.setAttribute('aria-label', day.label + ', no times available');
          daysEl.appendChild(full); return;
        }
        daysEl.appendChild(btn(day.label, function (b) {
          press(daysEl.querySelectorAll('button:not(.bk-full)'), b); timesEl.innerHTML = ''; timesWrap.hidden = false; form.hidden = true;
          day.slots.forEach(function (s) {
            timesEl.appendChild(btn(s.label, function (tb) {
              press(timesEl.querySelectorAll('button'), tb); state.start = s.start; state.label = day.label + ' at ' + s.label;
              summary.textContent = state.title + ', ' + state.label + ' Eastern'; form.hidden = false; err.hidden = true;
              form.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }));
          });
        }));
      });
    }).catch(function () { if (state.type === type) daysEl.innerHTML = '<p class="bk-note">' + fallback + '</p>'; });
  }
  Array.prototype.forEach.call(types, function (b) { b.addEventListener('click', function () { err.hidden = true; load(b.getAttribute('data-type')); }); });
  form.addEventListener('submit', function (e) {
    e.preventDefault(); if (!state.start) return;
    var body = new URLSearchParams(new FormData(form)); body.set('type', state.type); body.set('start', state.start);
    // 2026-12-21: carry the visit's campaign tags so a booking is attributed like a form lead.
    try { var at = JSON.parse(sessionStorage.getItem('raeCoCampaignAttribution') || '{}');
      ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'referrer', 'first_landing_page'].forEach(function (k) { if (at[k]) body.set(k, String(at[k]).slice(0, 200)); }); } catch (e2) {}
    submit.disabled = true; err.hidden = true;
    fetch(API, { method: 'POST', body: body }).then(function (r) { return r.json().then(function (d) { return { ok: r.ok, d: d }; }); }).then(function (x) {
      submit.disabled = false;
      if (!x.ok || !x.d.ok) { err.textContent = (x.d && x.d.error) || 'That did not go through. Please try again.'; err.hidden = false; if (x.d && /taken/.test(x.d.error || '')) load(state.type); err.scrollIntoView({ behavior: 'smooth', block: 'center' }); return; }
      form.hidden = true; timesWrap.hidden = true; daysEl.innerHTML = '';
      done.innerHTML = '<b>You are booked.</b> ' + x.d.title + ', ' + x.d.when + '. The Zoom link and a calendar invite are on their way to your email.' + (x.d.join_url ? ' <a href="' + x.d.join_url + '" target="_blank" rel="noopener">Zoom link</a>' : '');
      done.hidden = false; done.scrollIntoView({ behavior: 'smooth', block: 'center' });
      if (window.raeTrack) window.raeTrack('generate_lead', { form_name: 'booking', meeting_type: state.type || '' });
    }).catch(function () { submit.disabled = false; err.innerHTML = fallback; err.hidden = false; err.scrollIntoView({ behavior: 'smooth', block: 'center' }); });
  });
  var q = new URLSearchParams(location.search).get('type');
  load(['intro', 'life', 'protection', 'quarterly'].indexOf(q) >= 0 ? q : 'intro');
})();
</script>
""",
 "life-insurance-quote.html": """<script>
// Stash the rates-form details so your-rates.html can prefill the embedded quoter.
(function () {
  var form = document.getElementById('ratesForm');
  if (!form) return;
  form.addEventListener('submit', function () {
    try {
      var attribution = {};
      try { attribution = JSON.parse(sessionStorage.getItem('raeCoCampaignAttribution') || '{}') || {}; } catch (e) {}
      sessionStorage.setItem('rcoQuotePrefill', JSON.stringify({
        first_name: (document.getElementById('qr_first_name').value || '').trim(),
        last_name: (document.getElementById('qr_last_name').value || '').trim(),
        email: (document.getElementById('qr_email').value || '').trim(),
        phone: (document.getElementById('qr_phone').value || '').trim(),
        campaign: attribution.utm_campaign || 'life-insurance-quote'
      }));
    } catch (e) {}
  });
})();
</script>
""",
}

NO_FTCTA = {"book.html","contact.html","thank-you.html","thank-you-worksheet.html","thank-you-checklist.html","start-plan.html"}
FTCTA = """    <div class="ftcta">
      <h2>Prefer to talk it through first?</h2>
      <div class="acts">
        <a class="btn btn-gold" href="/book.html?type=intro">Book a free 30-minute call <span class="arr">&rarr;</span></a>
        <a class="btn btn-ghostd" href="tel:+18643653335">Call 864-365-3335</a>
      </div>
    </div>
"""

WEALTHY = {"wealth.html","investment-management-greenville-sc.html","retirement-planning-greenville-sc.html","financial-advisor-greenville-sc.html","financial-advisor-mauldin-sc.html"}
def stick_links(slug):
    """Phone action bar: the gold button matches what the page is about."""
    if slug in WEALTHY:
        return '<a href="/planning.html">Plans</a>\n  <a class="go" href="/book.html?type=intro">Book a review</a>'
    if slug in ("planning.html","start-plan.html"):
        return '<a href="/book.html?type=intro">Book</a>\n  <a class="go" href="/planning.html#tiers">Compare plans</a>'
    go = '#see-rates' if slug == 'life-insurance-quote.html' else '/life-insurance-quote.html'
    return f'<a href="/book.html?type=intro">Book</a>\n  <a class="go" href="{go}">See my rates</a>'

def shell(slug, title, desc, body, canvas=False, extra_ld=""):
    nav = "\n".join(
        f'      <a href="{h}"{" aria-current=\"page\"" if h==slug else ""}>{t}</a>'
        for h,t in NAV)
    url = ORIGIN + "/" + ("" if slug == "index.html" else slug)
    plain = re.sub(r"&amp;", "&", title)
    if STAGING:
        index_meta = '<meta name="robots" content="noindex, nofollow">'
    else:
        index_meta = (f'<link rel="canonical" href="{url}">\n'
                      f'<meta property="og:type" content="website">\n'
                      f'<meta property="og:site_name" content="Rae &amp; Co Capital">\n'
                      f'<meta property="og:title" content="{title}">\n'
                      f'<meta property="og:description" content="{desc}">\n'
                      f'<meta property="og:url" content="{url}">\n'
                      f'<meta property="og:image" content="{ORIGIN}/assets/og-card.png">\n'
                      f'<meta property="og:image:width" content="1200">\n'
                      f'<meta property="og:image:height" content="630">\n'
                      f'<meta name="twitter:image" content="{ORIGIN}/assets/og-card.png">\n'
                      f'<meta name="twitter:card" content="summary_large_image">\n'
                      f'<meta name="twitter:title" content="{title}">\n'
                      f'<meta name="twitter:description" content="{desc}">')
    ld = f'\n<script type="application/ld+json">{LD}</script>'  # org schema on every page for entity SEO
    ld += extra_ld  # page-level FAQPage / Service / Breadcrumb blocks, see page_ld()
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{index_meta}
<meta name="google-site-verification" content="VYQlcefljOic4ThdXdbPbbdZ1O5wRNZ5QuVxPpeNEB4">
{'<meta name="robots" content="noindex">' if slug in NOINDEX else ''}
<meta name="theme-color" content="#fdfbf8">
<link rel="preload" href="/assets/fonts/newsreader.woff2" as="font" type="font/woff2" crossorigin>
<script>(function(d){{if(d.visibilityState==="visible"&&!matchMedia("(prefers-reduced-motion: reduce)").matches){{var h=d.documentElement;h.classList.add("anim");setTimeout(function(){{h.classList.remove("anim")}},2600)}}}})(document)</script>
<link rel="icon" href="/favicon.ico?v=goldleaf-20260521-1647">
<link rel="stylesheet" href="rco.css?v={asset_v('rco.css')}">
<noscript><style>[data-rv],.stagger>*{{opacity:1!important;transform:none!important}}</style></noscript>{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="hd">
  <div class="wrap bar">
    <a class="brand" href="index.html" aria-label="Rae &amp; Co Capital home"><img src="/assets/rae-co-logo-header.png" alt="Rae &amp; Co Capital Wealth Management" width="168" height="56"></a>
    <nav id="nav" aria-label="Main">
{nav}
      <div class="navcta">
        <a class="p" href="/book.html?type=intro">Book a free 30-minute call</a>
        <a class="s" href="tel:+18643653335">Call 864-365-3335</a>
        <small>Calls are returned the same business day.</small>
      </div>
    </nav>
    <span class="hdreach">
      <a class="callbtn" href="tel:+18643653335"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg><span class="num-t">864-365-3335</span><span class="sr"> Call</span></a>
      <a class="bookbtn" href="/book.html?type=intro">Book a call</a>
      <a class="mcall" href="tel:+18643653335" aria-label="Call 864-365-3335"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg></a>
      <button class="menu" type="button" aria-expanded="false" aria-controls="nav"><span class="bars" aria-hidden="true"></span><span class="sr">Menu</span></button>
    </span>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="ft">
  <div class="wrap">
    {'' if slug in NO_FTCTA else FTCTA}
    <div class="cols">
      <div>
        <img src="/assets/rae-co-logo-light.png" alt="Rae &amp; Co Capital">
        <p style="font:400 14px/1.6 var(--sans);margin:0;max-width:34ch;color:rgba(246,239,224,.72)">
          A South Carolina registered investment adviser that also places life insurance. One adviser, based in Greenville County, working by phone and video across the state.</p>
        {SOCIAL}
      </div>
      <nav aria-label="Start"><p class="ftlabel">Start</p>
        <a href="/life-insurance-quote.html">Quote &amp; apply</a>
        <a href="life-insurance-calculator.html">Coverage calculator</a>
        <a href="planning.html">Buy a plan</a>
      </nav>
      <nav aria-label="Firm"><p class="ftlabel">Firm</p>
        <a href="advisor.html">About Tyler</a>
        <a href="wealth.html">Investing</a>
        <a href="protection.html">Insurance</a>
        <a href="contact.html">Contact</a>
      </nav>
      <nav aria-label="Greenville"><p class="ftlabel">Greenville, SC</p>
        <a href="financial-advisor-greenville-sc.html">Financial advisor</a>
        <a href="life-insurance-greenville-sc.html">Life insurance</a>
        <a href="retirement-planning-greenville-sc.html">Retirement planning</a>
        <a href="investment-management-greenville-sc.html">Investment management</a>
        <a href="services.html">All services</a>
        <p class="fttowns">{TOWN_FOOTER}</p>
      </nav>
      <nav aria-label="Legal"><p class="ftlabel">Legal</p>
        <a href="disclosures.html">Disclosures</a>
        <a href="form-crs.html">Form CRS</a>
        <a href="/form-crs.pdf" target="_blank" rel="noopener">Form CRS (PDF)</a>
        <a href="privacy.html">Privacy</a>
        <a href="client-login.html">Client login</a>
      </nav>
    </div>
    <p class="legal">{LEGAL}</p>
  </div>
</footer>
<nav class="stick" aria-label="Quick actions">
  <a href="tel:+18643653335">Call</a>
  {stick_links(slug)}
</nav>
<script src="rco.js?v={asset_v('rco.js')}"></script>
<script src="/campaign-tracking.js?v={asset_v('campaign-tracking.js')}" defer></script>
<script src="/tracking-tags.js?v={asset_v('tracking-tags.js')}" defer></script>
{PAGE_SCRIPTS.get(slug, "")}</body>
</html>
"""

# ------------------------------------------------------------ FAQ + LOCAL DEPTH
# SEO depth pass, 2026-08-23. Two facts drove it: (1) the four Greenville pages
# were one template with the nouns swapped (488/488/490/524 words), which is the
# doorway-page fingerprint Google demotes; (2) the FAQPage schema that shipped
# 2026-08-10 did not survive the rebuild. FAQ copy lives once, in FAQS, and is
# rendered twice: visible <details> on the page (Google requires the answers to
# be on-page) and a FAQPage JSON-LD block in <head>. Every answer here is
# educational and carries no performance, guarantee, or fee-only language.
import json as _json, html as _html

def _plain(s):
    """HTML answer -> plain text for JSON-LD."""
    return _html.unescape(re.sub(r"<[^>]+>", "", s)).strip()

FAQS = {
 "life-insurance-greenville-sc.html": [
  ("How much does term life insurance cost in Greenville, SC?",
   "It depends on age, health, tobacco use, the amount, the term length and which carrier writes it. "
   "In August 2026 a healthy 35-year-old non-smoker running a $500,000, 20-year term quote through our tool saw starting rates around $25 a month. "
   "Your number will differ, and a quote is an estimate rather than an offer. <a href=\"life-insurance-quote.html\">Run your own quote</a> and you will see the actual range for your situation in about two minutes."),
  ("Is the life insurance I get through work enough?",
   "Usually not on its own. Group plans at most Upstate employers pay one or two times salary, sometimes with a cap, and the coverage ends when you leave the job. "
   "Add up the mortgage, the years of income your family would need, and anything you want set aside for the kids, then compare that to the group number. The <a href=\"life-insurance-calculator.html\">coverage calculator</a> does the arithmetic without asking for your name."),
  ("Can I get a life insurance quote without a phone call?",
   "Yes. The quote tool shows real carrier pricing and lets you apply online in the same sitting. Nobody calls you to unlock a number. If you want a second set of eyes before you buy, I do that too, and I will tell you if you already have enough."),
  ("Do I need a medical exam?",
   "Often not. Many carriers now use accelerated underwriting for healthy applicants under a certain age and amount, which means health questions and a records check instead of a paramedical exam. "
   "Larger amounts, older ages or certain health histories still get an exam. The quoter shows which path each carrier offers before you apply."),
  ("What is the difference between term and whole life?",
   "Term covers you for a set number of years at a fixed price and then ends. It is the cheapest way to buy a large death benefit while the mortgage and the kids are still there. "
   "Whole life is permanent, builds cash value, and costs many times more for the same death benefit. For most Greenville families with a mortgage and children, term comes first. The <a href=\"types-of-life-insurance.html\">types page</a> walks the whole menu, including when permanent coverage makes sense."),
  ("Do you only sell one company's policies?",
   "No. Coverage is shopped across 40+ carriers through one application, and you see the same pricing I see. Rae &amp; Co Capital is paid a commission by the carrier when a policy is placed. That is a conflict of interest, it is disclosed, and it is the reason the advice here starts with whether you need coverage at all."),
  ("What happens to my SGLI when I leave the military?",
   "SGLI coverage continues for 120 days after separation, then ends. You can convert to VGLI, or you can buy a private term policy, and for healthy people in their 20s and 30s private term is often the cheaper route for the same amount. "
   "Compare both before the 120 days are up. I am a Marine Corps veteran and this is a conversation I have often."),
 ],
 "financial-advisor-greenville-sc.html": [
  ("Do I need a financial advisor if I just have a 401(k) and a mortgage?",
   "Maybe not an ongoing one. A lot of households in that spot need one clear plan, not a relationship. That is what the $750 Foundations plan is for: cash flow, the debt-versus-invest question, a retirement savings roadmap, and a one-page action list. "
   "If you do not need me yet, I will say so on the first call."),
  ("What does a financial advisor cost in Greenville?",
   "It depends on how they are paid, and many will not tell you until after a meeting. Here the prices are published. Flat-fee planning is $750, $2,000 or $3,000 one time. Investment management is 1% per year of the assets I manage, with planning included. "
   "When insurance is placed through the firm, a carrier commission is paid and disclosed."),
  ("Are you a fiduciary?",
   "For advice, yes. I hold the Series 65 and act as an investment adviser representative, which carries a fiduciary duty to you. I am also licensed for life, accident and health insurance in South Carolina, and when a policy is placed I am paid by commission. "
   "I tell you which role I am in and how I am paid every time, and it is all in the Form CRS and disclosures."),
  ("Is everything virtual?",
   "Yes, by design. Meetings are by Zoom or phone, documents are shared securely, and you keep everything in writing. I am based in Greenville, and that lets me work with households across the Upstate and the rest of South Carolina without anyone driving anywhere."),
  ("What is the difference between a financial planner and a financial advisor?",
   "Legally, not much. Both titles are used loosely. What matters is how the person is registered and paid. An investment adviser representative owes you a fiduciary duty. A broker is held to a best-interest standard on recommendations. An insurance agent is paid by the carrier. "
   "Ask anyone you are considering which of those they are, and what the fee is, before the second meeting."),
  ("What should I bring to a first call?",
   "Your rough numbers are enough: income, what you owe, what you have saved, what insurance you carry through work, and the one or two decisions you are stuck on. No statements are needed for the first conversation. "
   "Please leave account numbers and Social Security numbers out of any form you send."),
  ("Do you work with people outside Greenville?",
   "Yes. Most clients are in the Upstate, including Spartanburg, Anderson, Easley, Greer, Simpsonville and Mauldin, and the firm works with households across South Carolina. If you live in another state, ask, and I will tell you whether I can help there."),
 ],
 "retirement-planning-greenville-sc.html": [
  ("Does South Carolina tax retirement income?",
   "South Carolina does not tax Social Security benefits and fully exempts military retirement pay from state income tax. Pension, 401(k) and IRA withdrawals are taxable, with a retirement income deduction and a further deduction once you reach 65. "
   "This is general information, not tax advice. Your tax preparer can tell you what applies to your return."),
  ("When should I take Social Security?",
   "There is no single right answer. Claiming at 62 gives a smaller check for longer. Waiting past full retirement age grows the check each year until 70. Health, whether you are still working, a spouse's record and what else you can draw on all change the answer. "
   "The retirement income plan works this out with your numbers rather than a rule of thumb."),
  ("How much do I need to retire in Greenville?",
   "Start with what you actually spend in a year, not a national average. A common starting point is yearly spending times 25, then stress-test it against your pension, Social Security and how the first few years of withdrawals would go in a bad market. "
   "The <a href=\"wealth.html#tool\">retirement income check</a> on the wealth page gives you a first read in about a minute."),
  ("Should I roll my 401(k) into an IRA when I leave my employer?",
   "Not automatically. You generally have four options: leave it, move it to a new employer's plan, roll it to an IRA, or cash out. Each has different costs, investment choices, creditor protection and tax consequences. "
   "Rolling it to an account I manage pays me 1% a year, so that is a conflict of interest. I will show you the leave-it-where-it-is math before anything moves."),
  ("What does retirement planning cost?",
   "On its own, it is a flat fee: $750, $2,000 or $3,000 one time, depending on scope, agreed in writing before work begins. If I manage your investments, planning is already included in the 1% and there is no second fee."),
  ("Do you sell annuities?",
   "Fixed and indexed annuities are placed when they fit a retirement income plan, and never as a requirement. When one is placed, the carrier pays a commission, which is disclosed. If a simpler answer works, that is the one you will get."),
 ],
 "investment-management-greenville-sc.html": [
  ("What does investment management cost?",
   "1% per year of the assets I manage, billed quarterly, with a $750 annual minimum, and financial planning is included. Fund expense ratios and any custodian charges are separate and shown to you. "
   "There are no commissions on managed accounts and no trading fee from me."),
  ("Where is my money held?",
   "At Charles Schwab, in an account in your name. I never take custody. You can log in to Schwab Alliance and see every holding and transaction at any time, and Schwab sends its own statements."),
  ("Is there a minimum?",
   "There is no hard minimum, but the $750 annual minimum fee means that below roughly $75,000 the fee is more than 1%. On a smaller balance I will tell you to buy a flat-fee plan and invest it yourself. "
   "That is a worse deal for me and the right one for you."),
  ("Do you pick stocks or try to beat the market?",
   "No. Portfolios are built from low-cost, diversified funds, set by the plan rather than by headlines, and rebalanced on a schedule. Investing involves risk, including loss of principal, and nobody can promise a return. "
   "The work I am paid for is the allocation, the tax placement, the withdrawal order, and keeping you from selling at the bottom."),
  ("Can you manage my 401(k) where it is?",
   "Generally no. Workplace plans stay with the plan's record keeper. I can review the fund lineup and recommend an allocation as part of planning. Old 401(k)s, IRAs, Roth IRAs and taxable accounts can be managed directly at Schwab."),
  ("How often will we talk?",
   "A scheduled review at least once a year, and more often when something changes: a job, a house, a child, an inheritance, a retirement date. Between reviews you call or email and I answer. The firm is deliberately small so that stays true."),
 ],
 "life-insurance-quote.html": [
  ("How much does life insurance cost in South Carolina?",
   "Cost depends on your age, health, coverage amount, term length, and the carrier's underwriting. Healthy applicants in their 30s are usually surprised by how little 20-year term costs. "
   "You can compare real quotes from major carriers yourself in about two minutes using the quoting tool on this page, with no phone call required."),
  ("Can I get a life insurance quote without talking to an agent?",
   "Yes. The quote tool on this page lets you run your own quotes across major carriers and start an application on your own. Rae &amp; Co Capital is available if you want a second set of eyes, but no call is required to see rates."),
  ("How much life insurance do I need?",
   "A common approach adds up debts including the mortgage, the income your family would need replaced for a set number of years, and goals for the children, then subtracts existing savings and coverage. "
   "The free <a href=\"life-insurance-calculator.html\">needs calculator</a> walks through this with no contact information required."),
  ("Is employer life insurance enough?",
   "Most group plans through work provide one to two times salary and typically end when the job ends. Many families find that amount falls short of replacing income, clearing a mortgage, and covering children's needs, which is why individual coverage is often reviewed alongside it."),
  ("What happens after I apply online?",
   "The carrier underwrites the application. For many healthy applicants that is a records check and no exam; others are asked for a short paramedical exam. Approval can take anywhere from a day to a few weeks depending on the carrier and your history. "
   "Nothing is in force until the carrier issues the policy and the first premium is paid."),
  ("Can I cancel if I change my mind?",
   "Yes. Policies delivered in South Carolina come with a free-look period, commonly 10 days from delivery and longer for some policies sold by mail, in which you can return the policy for a refund of premium. The exact window is printed in the policy. After that, term coverage can be cancelled at any time by stopping premium payments; there is no surrender charge on term."),
 ],
 "life-insurance-calculator.html": [
  ("How accurate is this life insurance calculator?",
   "It is an estimate built only from the numbers you enter. It does not know about a spouse's income, Social Security survivor benefits, savings, or taxes, so treat the result as a starting point for a conversation rather than a final number."),
  ("What number should I use for income replacement years?",
   "A common approach is the years until your youngest child is independent, or until the mortgage is paid off, whichever is longer. Some families plan to a spouse's retirement date instead. Pick the one that matches what you would want to happen."),
  ("Should I include my coverage through work?",
   "Yes, in the existing coverage field, but use the real number from your benefits summary. It is usually one or two times salary, and it ends when the job does, so many people choose not to count all of it."),
 ],
 "types-of-life-insurance.html": [
  ("Which type of life insurance is best for a young family?",
   "For most young families with a mortgage and children, level term is the right first policy. It buys the largest death benefit for the least money during the years the family is most exposed. Permanent coverage can make sense later, for specific reasons, after term is in place."),
  ("Is whole life a good investment?",
   "It is insurance first. Cash value grows slowly, early-year costs are high, and surrendering in the first several years usually returns less than was paid. It can fit estate, special-needs or business situations, or someone who wants a guaranteed death benefit for life. "
   "For investing, most people are better served by low-cost funds in a retirement account, and I will say that plainly when it is true."),
  ("How long a term should I buy?",
   "Match it to the obligation. If the youngest child is 3 and the mortgage has 27 years left, a 20- or 30-year term covers the window that matters. Shorter terms cost less per month but leave you re-qualifying later at an older age."),
  ("What is indexed universal life and should I buy it?",
   "IUL is permanent coverage whose cash value is credited based on an index, with caps and floors set by the carrier, and it carries internal costs that rise with age. It is sold hard, and I do not lead with it. "
   "Read the IUL section above, and if someone is pitching it to you as a retirement plan, get a second read first."),
  ("Can I have more than one life insurance policy?",
   "Yes. It is common to stack a term policy on top of group coverage, or to ladder two term policies with different lengths so coverage steps down as obligations shrink. Carriers will ask about existing coverage during underwriting and total coverage has to be justifiable by income and obligations."),
 ],
 "wealth.html": [
  ("What is included in the 1% management fee?",
   "Portfolio management, rebalancing, tax-aware account placement, withdrawal sequencing in retirement, and full financial planning. One fee per household, billed quarterly on the assets I manage, with a $750 annual minimum. Fund expenses and custodian charges are separate and disclosed."),
  ("Where are client assets held?",
   "At Charles Schwab, in accounts titled in your name. The firm never takes custody of client money. You can log in to Schwab at any time and see everything."),
  ("What does the retirement income check actually tell me?",
   "Whether the savings, the monthly contribution and the growth rate you assume add up to the income you want at the age you pick. The growth rate is yours to set because nobody can promise one, and moving it shows how much the answer depends on that one assumption."),
  ("When would you tell someone not to hire you for management?",
   "When the balance is small enough that the $750 minimum makes the fee a poor deal, when someone already runs a disciplined low-cost portfolio and just needs a plan, or when what they really want is a trader. In each case a flat-fee plan is the better buy and I will say so."),
 ],
 "planning.html": [
  ("Which plan should I pick?",
   "Most households land on Household at $2,000. If you have one or two specific questions, Foundations at $750 is enough. If you want help actually opening accounts and making the changes, Household + Implementation at $3,000 adds guided execution. "
   "If you are unsure, email me which one and I will tell you the cheaper answer when it is the right one."),
  ("Is planning included if you manage my investments?",
   "Yes. If I manage your assets, planning is already part of the 1% and you do not buy a flat-fee plan on top. These prices are for people who want the plan and will run it themselves."),
  ("What is not included in a flat-fee plan?",
   "Tax preparation, legal documents, trade execution, and ongoing investment management. Insurance is never required, and when it is placed through the firm a carrier commission is paid and disclosed."),
  ("What if we stop early?",
   "Every plan is a one-time engagement completed within six months. The fee is agreed in writing before any work begins, and if we stop early the unearned prepaid portion is returned."),
 ],
}

def faq_block(slug, kicker="Questions people ask", h2="Straight answers, before the call.", lede="", dark=False):
    items = FAQS[slug]
    rows = "".join(
        f'\n      <details><summary>{q}</summary><div class="faq-a"><p>{a}</p></div></details>'
        for q, a in items)
    lede_html = f'\n    <p class="lede" data-rv style="max-width:74ch">{lede}</p>' if lede else ""
    return f"""
<section class="section{' dark' if dark else ' cream'}" id="faq">
  <div class="wrap">
    {f'<p class="kicker" data-rv>{kicker}</p>' if kicker else ""}
    <h2 class="sub" data-rv>{h2}</h2>{lede_html}
    <div class="faq" data-rv>{rows}
    </div>
  </div>
</section>"""

def faq_ld(slug):
    return _json.dumps({
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": _plain(q),
                        "acceptedAnswer": {"@type": "Answer", "text": _plain(a)}}
                       for q, a in FAQS[slug]]}, ensure_ascii=False, separators=(",", ":"))

CALC_LD = _json.dumps({
  "@context":"https://schema.org","@type":"WebApplication",
  "name":"Life Insurance Needs Calculator","applicationCategory":"FinanceApplication",
  "operatingSystem":"Any","offers":{"@type":"Offer","price":"0","priceCurrency":"USD"},
  "url":"https://rcowealth.com/life-insurance-calculator.html",
  "description":"Free calculator that estimates how much life insurance coverage a household needs, with no contact information required.",
  "provider":{"@type":"FinancialService","name":"Rae & Co Capital, LLC","telephone":"+1-864-365-3335",
              "areaServed":{"@type":"State","name":"South Carolina"},"url":"https://rcowealth.com"}},
  separators=(",", ":"))

# Per-page Service + BreadcrumbList for the four Greenville pages. serviceType
# is the query the page targets; areaServed is the real service footprint.
GEO_SERVICE = {
 "financial-advisor-greenville-sc.html": ("Financial planning", "Financial planning"),
 "investment-management-greenville-sc.html": ("Investment management", "Investment management"),
 "retirement-planning-greenville-sc.html": ("Retirement income planning", "Retirement planning"),
 "life-insurance-greenville-sc.html": ("Life insurance planning", "Life insurance"),
}
# Town pages (2026-11-03) reuse the geo template with the town in the schema.
GEO_CITY = {}

def geo_ld(slug):
    stype, crumb = GEO_SERVICE[slug]
    city = GEO_CITY.get(slug, "Greenville")
    area = [{"@type":"City","name":city}] + [{"@type":"City","name":x} for x in ("Greenville","Spartanburg","Anderson") if x != city]
    svc = {"@context":"https://schema.org","@type":"Service","serviceType":stype,
           "name":f"{stype} in {city}, SC",
           "url":f"{ORIGIN}/{slug}",
           "provider":{"@type":"FinancialService","name":"Rae & Co Capital, LLC","url":ORIGIN,
                       "telephone":"+1-864-365-3335"},
           "areaServed":area + [{"@type":"State","name":"South Carolina"}],
           "availableChannel":{"@type":"ServiceChannel","serviceUrl":f"{ORIGIN}/{slug}",
                               "servicePhone":"+1-864-365-3335","availableLanguage":"en"}}
    bc = {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
           {"@type":"ListItem","position":1,"name":"Home","item":ORIGIN+"/"},
           {"@type":"ListItem","position":2,"name":"Services","item":ORIGIN+"/services.html"},
           {"@type":"ListItem","position":3,"name":f"{crumb} in {city}, SC","item":f"{ORIGIN}/{slug}"}]}
    return (_json.dumps(svc, separators=(",", ":")), _json.dumps(bc, separators=(",", ":")))

def page_ld(slug):
    """Everything that goes in <head> after the org block, as script tags."""
    blocks = []
    if slug in FAQS: blocks.append(faq_ld(slug))
    if slug in GEO_SERVICE: blocks.extend(geo_ld(slug))
    if slug == "life-insurance-calculator.html": blocks.append(CALC_LD)
    return "".join(f'\n<script type="application/ld+json">{b}</script>' for b in blocks)


# ---------------------------------------------------------------- HOME

# ---------------------------------------------------------------- VISUALS (2026-12-17 draft)
# Product visuals built in HTML so they stay sharp, scale on phones and need no
# image files. Every one is labeled as a sample with made-up names and numbers.
# Screen readers get one summary sentence (role="img" + aria-label), not the
# fake figures.
SAMPLE_PLAN = """<figure class="viz">
  <div class="doc" role="img" aria-label="Sample page from a written household plan: where the family stands today and four next steps in order. Names and numbers are made up.">
    <div class="doc-hd"><span class="doc-brand">Rae &amp; Co Capital</span><span class="doc-tag">Sample</span></div>
    <p class="doc-title">Household plan</p>
    <p class="doc-for">Prepared for Jordan and Casey &middot; page 2 of 14</p>
    <p class="doc-h">Where you stand today</p>
    <div class="doc-stats">
      <div><b>$7,400</b><span>Monthly take-home</span></div>
      <div><b>$6,150</b><span>Monthly spending</span></div>
      <div><b>2.1 mo</b><span>Emergency fund</span></div>
    </div>
    <div class="doc-bar"><span style="width:52%"></span><em>Emergency fund: 2.1 of 4 months</em></div>
    <p class="doc-h">Your next steps, in order</p>
    <ol class="doc-steps">
      <li><b>Build the emergency fund to 4 months</b><span>About $11,700 more, before any extra investing</span></li>
      <li><b>Add $500,000 of 20-year term for Jordan</b><span>Work coverage ends if the job does</span></li>
      <li><b>Raise the 401(k) to 6% to get the full match</b><span>Currently at 3%</span></li>
      <li><b>Name beneficiaries on every account</b><span>Two 401(k)s and the work life policy</span></li>
    </ol>
  </div>
  <figcaption>A sample page from a written plan. Names and numbers are made up.</figcaption>
</figure>"""

QUOTE_MOCK = """<figure class="viz">
  <a class="qmock" href="/life-insurance-quote.html" aria-label="See your real rates. Pictured: an illustration of the quote screen with term life prices from several carriers side by side, cheapest first. Not a real quote.">
    <div class="qm-hd"><b>Your term quotes</b><span class="doc-tag">Illustration</span></div>
    <p class="qm-for">Age 35 &middot; non-smoker &middot; $500,000 &middot; 20-year term</p>
    <div class="qm-row best"><span class="qm-c">Carrier A</span><span class="qm-p">$24.10<small>/mo</small></span><span class="qm-btn">Apply</span></div>
    <div class="qm-row"><span class="qm-c">Carrier B</span><span class="qm-p">$25.35<small>/mo</small></span><span class="qm-btn o">Apply</span></div>
    <div class="qm-row"><span class="qm-c">Carrier C</span><span class="qm-p">$26.80<small>/mo</small></span><span class="qm-btn o">Apply</span></div>
    <div class="qm-row"><span class="qm-c">Carrier D</span><span class="qm-p">$28.95<small>/mo</small></span><span class="qm-btn o">Apply</span></div>
    <p class="qm-foot">Health questions answered once &middot; e-sign online &middot; I review it before it goes in</p>
    <span class="qm-cta">See your real rates <i>&rarr;</i></span>
  </a>
  <figcaption>What the quote screen looks like. An illustration, not a quote: your price depends on age, health and underwriting.</figcaption>
</figure>"""

PAYCHECK_MOCK = """<figure class="viz">
  <div class="doc pay" role="img" aria-label="Sample retirement paycheck: monthly income from Social Security and a planned portfolio draw, with a cash reserve. Numbers are made up and no returns are projected.">
    <div class="doc-hd"><span class="doc-brand">Rae &amp; Co Capital</span><span class="doc-tag">Sample</span></div>
    <p class="doc-title">Your retirement paycheck</p>
    <p class="doc-for">Monthly, in today's dollars</p>
    <div class="pay-row"><span><i></i>Social Security, both of you</span><b>$3,900</b></div>
    <div class="pay-row"><span><i class="g"></i>Planned draw, IRA first</span><b>$2,600</b></div>
    <div class="pay-row tot"><span>Total each month</span><b>$6,500</b></div>
    <div class="pay-split" aria-hidden="true"><i style="flex:39"></i><i style="flex:26"></i></div>
    <div class="pay-note"><b>Cash reserve</b><span>18 months of draws set aside to cover a down market</span></div>
  </div>
  <figcaption>A sample of how a retirement income plan is laid out. Numbers are made up and no returns are projected.</figcaption>
</figure>"""

DEBT_PLAN = """<figure class="viz">
  <div class="doc" role="img" aria-label="Sample page from a Foundations plan: four debts ranked by interest rate, with which to pay off first. Names and numbers are made up.">
    <div class="doc-hd"><span class="doc-brand">Rae &amp; Co Capital</span><span class="doc-tag">Sample</span></div>
    <p class="doc-title">Pay down or invest?</p>
    <p class="doc-for">Prepared for Sam &middot; Foundations plan, page 3 of 6</p>
    <p class="doc-h">Your debts, ranked by what they cost you</p>
    <div class="dtab">
      <div class="dt-h"><span>Debt</span><span>Rate</span><span>What to do</span></div>
      <div class="dt-r first"><span>Credit card<small>$4,200</small></span><span>22.9%</span><span><b>Pay off first</b></span></div>
      <div class="dt-r"><span>Car loan<small>$14,600</small></span><span>6.4%</span><span>Extra payments next</span></div>
      <div class="dt-r"><span>Student loan<small>$21,000</small></span><span>4.1%</span><span>Minimum only</span></div>
      <div class="dt-r"><span>Mortgage<small>$212,000</small></span><span>3.25%</span><span>Minimum only</span></div>
    </div>
    <div class="pay-note"><b>The extra $400 a month</b><span>Goes to the card until it's gone, then the car loan. Keep the 401(k) at the full match the whole time.</span></div>
  </div>
  <figcaption>A sample page from a Foundations plan. Names and numbers are made up.</figcaption>
</figure>"""

def sc_photo(name, alt, place, cls=""):
    return (f'<figure class="scph {cls}"><img src="/assets/sc/{name}-sm.jpg" '
            f'srcset="/assets/sc/{name}-sm.jpg 900w, /assets/sc/{name}.jpg 1800w" '
            f'sizes="(max-width:700px) 100vw, 40vw" alt="{alt}" loading="lazy" decoding="async">'
            f'<figcaption>{place}</figcaption></figure>')

SC_BAND = """<section class="section scband" aria-labelledby="sc-h">
  <div class="wrap">
    <div class="shead">
      <h2 id="sc-h">From the Upstate to the coast</h2>
      <p>I'm based in Greenville County and work with families across South Carolina by phone and video. Same adviser, same prices, wherever you live.</p>
    </div>
    <div class="scgrid">
      """ + sc_photo("greenville-falls-park","The falls at Falls Park on the Reedy in downtown Greenville","Falls Park, Greenville","big fp") + """
      """ + sc_photo("congaree-boardwalk","The boardwalk trail through the forest at Congaree National Park","Congaree National Park") + """
      """ + sc_photo("charleston-ravenel-bridge","The Ravenel Bridge at sunset, seen from Mount Pleasant","Charleston") + """
    </div>
  </div>
</section>"""

SC_DUO = """<section class="section scband" aria-labelledby="sc2-h">
  <div class="wrap">
    <div class="shead">
      <h2 id="sc2-h">Working with families across South Carolina</h2>
      <p>Greenville is home, and every meeting happens by phone or video, so a family in Charleston gets the same adviser and the same prices as one in Greenville.</p>
    </div>
    <div class="scgrid duo">
      """ + sc_photo("greenville-downtown","Downtown Greenville with Paris Mountain in the distance","Downtown Greenville") + """
      """ + sc_photo("charleston-oak-avenue","A dirt road under an arch of live oaks in the Lowcountry","Lowcountry oaks") + """
    </div>
  </div>
</section>"""

HOME = """
<section class="hero">
  <div class="wrap grid-h">
    <div>
      <h1 class="in" style="--d:0">Life insurance and financial planning for South Carolina families</h1>
      <p class="lede in" style="--d:1">I'm Tyler Krause, a Marine Corps veteran and investment adviser based in the Upstate and serving clients across South Carolina. I help families put the right amount of life insurance in place at a fair price, manage their investments, and build a plan around their actual numbers.</p>
      <div class="acts in" style="--d:2">
        <a class="btn btn-gold" href="/life-insurance-quote.html">See my rates <span class="arr">&rarr;</span></a>
        <a class="btn btn-ghost" href="/book.html?type=intro">Book a free 30-minute call</a>
      </div>
      <p class="sub-acts in" style="--d:3">Compare quotes yourself in about ten minutes, no phone call needed. Prefer to talk? Call <a href="tel:+18643653335">864-365-3335</a>.</p>
      <div class="in" style="--d:4">{REVIEWS}</div>
    </div>
    <figure class="photo" style="margin:0">
      <div class="frame"><img src="/assets/tyler-krause.jpg" alt="Tyler Krause, founder of Rae &amp; Co Capital" width="960" height="1200" fetchpriority="high"></div>
    </figure>
  </div>
</section>

<section class="proof" aria-label="How the firm works">
  <ul class="wrap">
    <li><i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 10l9-6 9 6"/><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18"/></svg></i><div><b>Held at Charles Schwab</b><span>Your accounts, in your name</span></div></li>
    <li><i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/></svg></i><div><b>40+ life insurance carriers</b><span>One application, real quotes</span></div></li>
    <li><i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="7.5" r="1.3"/></svg></i><div><b>Every fee published</b><span>Written plans from a flat $750</span></div></li>
    <li><i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg></i><div><b>You work with me directly</b><span>Calls returned the same business day</span></div></li>
  </ul>
</section>

<section class="section" id="paths">
  <div class="wrap">
    <div class="shead">
      <h2>Three ways to work with me</h2>
      <p>Every price is published. Choose one, or book a call and I'll help you decide which fits.</p>
    </div>
    <div class="ways">
      <a class="way" href="protection.html">
        <i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l7 3v5c0 4.5-3 8.3-7 10-4-1.7-7-5.5-7-10V6l7-3z"/><path d="M9 12l2 2 4-4"/></svg></i>
        <h3>Life insurance</h3>
        <p class="price">No cost to quote</p>
        <p class="per">Paid by carrier commission</p>
        <p class="desc">Compare quotes from more than 40 carriers, then apply and sign online. I review your application before it goes to the carrier.</p>
        <span class="go">Compare quotes <i>&rarr;</i></span>
      </a>
      <a class="way" href="planning.html">
        <i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/></svg></i>
        <h3>A written financial plan</h3>
        <p class="price">$750 to $3,000</p>
        <p class="per">One flat fee, paid once</p>
        <p class="desc">The fee depends on how much the plan covers. There is no ongoing commitment and nothing to buy.</p>
        <span class="go">See what each plan covers <i>&rarr;</i></span>
      </a>
      <a class="way" href="wealth.html">
        <i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20h16"/><path d="M6 16l4-5 3 3 5-7"/><path d="M15 7h3v3"/></svg></i>
        <h3>Investment management</h3>
        <p class="price">1% a year</p>
        <p class="per">$750 annual minimum</p>
        <p class="desc">Ongoing portfolio management with financial planning included at no extra charge.</p>
        <span class="go">How management works <i>&rarr;</i></span>
      </a>
    </div>
    <div class="paid">
      <h3>How I'm paid</h3>
      <ul>
        <li><b>Financial plans</b>A flat fee, paid once and agreed in writing before work begins.</li>
        <li><b>Investment management</b>1% a year on assets I manage. Planning is included, so you never pay for both.</li>
        <li><b>Life insurance</b>A commission paid by the insurance company. Permanent policies pay more than term, a conflict of interest disclosed in <a href="form-crs.html">Form CRS</a>.</li>
      </ul>
    </div>
  </div>
</section>

<section class="section cream">
  <div class="wrap calcwrap">
    <div>
      <h2>How much life insurance would your family need?</h2>
      <p class="lede">Choose what you'd want covered and set your income. The estimate is five years of income plus what you selected. No name or email required.</p>
      <div class="note"><i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M12 11v5M12 8h.01"/></svg></i><p>Most people I meet have coverage through work worth one or two years of salary. That's usually where the gap is.</p></div>
    </div>
    <div class="tool">
      <h3 style="margin-bottom:18px">What would need to be covered?</h3>
      <div class="chips" role="group" aria-label="What are you protecting?">
        <button class="chip" type="button" aria-pressed="false" data-add="250000">The mortgage</button>
        <button class="chip" type="button" aria-pressed="false" data-add="80000">Kids' education</button>
        <button class="chip" type="button" aria-pressed="true" data-add="15000">Final expenses</button>
      </div>
      <div class="frow">
        <label for="inc">Your income <output id="incOut">$70,000</output></label>
        <input type="range" id="inc" min="20000" max="400000" step="5000" value="70000" aria-label="Your annual income">
      </div>
      <div class="readout">
        <div><small>Rough coverage need</small><span class="num" id="need" aria-live="polite">$365,000</span></div>
        <a id="full" href="life-insurance-calculator.html">Work out the full number &rarr;</a>
      </div>
      <p class="fine">Five years of income, plus what you selected. A starting point for a conversation, not advice.</p>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap money">
    <div>
      <h2>Why psychology is part of the plan</h2>
      <p class="lede">I went back for a master's in psychology because I kept watching capable people know the right answer and not act on it. A plan only works if you follow it, so I build around how you actually make decisions, not an ideal version of you.</p>
      <div class="acts" style="margin-top:6px"><a class="btn-line" href="advisor.html">More about my approach <span class="arr">&rarr;</span></a></div>
    </div>
    <div class="mlist">
      <div class="mrow"><i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6h11M9 12h11M9 18h11"/><path d="M4 6l1 1 2-2M4 12l1 1 2-2M4 18l1 1 2-2"/></svg></i><div><h3>A plan you'll actually follow</h3><p>Steps sized to your real habits, schedule and comfort with risk, so the plan holds up after the meeting ends.</p></div></div>
      <div class="mrow"><i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19h5v-5h5V9h6"/><path d="M17 6l3 3-3 3"/></svg></i><div><h3>One clear next step at a time</h3><p>Too many choices stall good intentions. You get a short, ordered list of what to do first and what can wait.</p></div></div>
      <div class="mrow"><i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/></svg></i><div><h3>Decisions made before the hard moments</h3><p>We agree ahead of time what you'll do when markets drop or life changes, so fear or pressure isn't making the call.</p></div></div>
    </div>
  </div>
</section>

<section class="section sand">
  <div class="wrap hiw">
    <div>
      <h2>How it works</h2>
      <p class="lede">There's no obligation at any step. You can stop whenever you have the answer you came for.</p>
      <ol class="vsteps">
        <li><span class="n">1</span><div><h3>See your numbers</h3><p>Use the calculator above, or compare life insurance quotes on your own. You can see rates without a phone call.</p></div></li>
        <li><span class="n">2</span><div><h3>Talk it through</h3><p>Book a free 30-minute call. We'll go over your goals, what you already have, and whether I'm the right fit.</p></div></li>
        <li><span class="n">3</span><div><h3>Get a plan you can act on</h3><p>A written plan with your next steps in order, like the sample here. Or apply for coverage, or simply take what you learned.</p></div></li>
      </ol>
    </div>
    """ + SAMPLE_PLAN + """
  </div>
</section>

<section class="section">
  <div class="wrap money">
    <div>
      <h2>Investments and retirement income</h2>
      <p class="lede">Your portfolio is built around what the money is for. Much of the work is on the income side: which account to draw from first, when to claim Social Security, and how much cash to keep on hand for a down market.</p>
      <div class="feecard"><span class="big">1%</span><p><b>A year on the assets I manage,</b> with a $750 annual minimum. Financial planning is included.</p></div>
      <div class="acts" style="margin-top:26px">
        <a class="btn btn-ink" href="wealth.html">How management works <span class="arr">&rarr;</span></a>
        <a class="btn-line" href="wealth.html#tool">Check your retirement number</a>
      </div>
    </div>
    <div class="mlist">
      <div class="mrow"><i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 10l9-6 9 6"/><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18"/></svg></i><div><h3>Held at Schwab, in your name</h3><p>I never hold your money, and you can see your accounts any time. Rebalancing happens when there's a reason, not on a schedule.</p></div></div>
      <div class="mrow"><i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="6" width="18" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/><path d="M7 12h.01M17 12h.01"/></svg></i><div><h3>Turning savings into a paycheck</h3><p>Withdrawal order, Social Security timing, cash reserves, and income for the surviving spouse.</p></div></div>
      <div class="mrow"><i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M8 12h8"/></svg></i><div><h3>When not to hire me</h3><p>On a smaller balance, the $750 minimum isn't a good value. A flat-fee plan you carry out yourself is the better choice, and I'll tell you that up front.</p></div></div>
    </div>
  </div>
</section>

<section class="section sand">
  <div class="wrap meet">
    <div>
      <h2>Who you'll work with</h2>
      <p class="lede">The person who builds your plan is the same person who answers your call. You won't be handed off to a service team after the first meeting.</p>
      <ul class="ticks" style="margin:0 0 30px">
        <li>Calls are returned the same business day.</li>
        <li>Every fee and commission is published here and in Form CRS.</li>
        <li>Meetings by phone or video, wherever you are in South Carolina.</li>
      </ul>
      <div class="acts"><a class="btn btn-ink" href="advisor.html">More about me <span class="arr">&rarr;</span></a><a class="btn-line" href="form-crs.html">Read Form CRS</a></div>
    </div>
    <div class="creds">
      <p class="cname"><b>Tyler Krause</b><span>Founder, Rae &amp; Co Capital</span></p>
      <div class="crow"><i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l2.4 2 3.1-.2.7 3 2.6 1.8-1.2 2.9 1.2 2.9-2.6 1.8-.7 3-3.1-.2L12 21l-2.4-2-3.1.2-.7-3-2.6-1.8L4.4 12 3.2 9.1l2.6-1.8.7-3 3.1.2z"/><path d="M9 12l2 2 4-4"/></svg></i><div><b>Series 65 investment adviser</b><span>Rae &amp; Co Capital, a South Carolina registered investment adviser</span></div></div>
      <div class="crow"><i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l7 3v5c0 4.5-3 8.3-7 10-4-1.7-7-5.5-7-10V6l7-3z"/><path d="M9 12l2 2 4-4"/></svg></i><div><b>Licensed for life, accident and health</b><span>South Carolina</span></div></div>
      <div class="crow"><i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 13h18"/></svg></i><div><b>More than 10 years in insurance and financial services</b><span>Including State Farm, before founding Rae &amp; Co</span></div></div>
      <div class="crow"><i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="14" r="5"/><path d="M8.5 10.5L6 3h4l2 4 2-4h4l-2.5 7.5"/></svg></i><div><b>U.S. Marine Corps veteran</b><span>Infantry, deployed to Iraq and Afghanistan</span></div></div>
      <div class="crow"><i class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c0 1.7 2.7 3 6 3s6-1.3 6-3v-5M22 9v6"/></svg></i><div><b>M.S. in Psychology</b><span>Arizona State University</span></div></div>
    </div>
  </div>
</section>
""" + SC_BAND + """
{CARRIERWALL}
{HOMEFORM}
"""

# ---------------------------------------------------------------- WEALTH
WEALTH = """
<section class="section phero">
  <div class="wrap split a">
   <div>
    <h1 style="font-size:clamp(36px,4.4vw,60px);line-height:1.06">Investment management and retirement income, at Schwab, in your name.</h1>
    <p class="lede">The fee is 1% per year of the assets I manage, with a $750 annual minimum, and financial planning is included. Most of the work is not picking funds. It is deciding which account to draw from first, when to take Social Security, how much cash to hold so a bad year does not force a sale, and not selling at the bottom.</p>
    <div class="acts">
      <a class="btn btn-ink" href="book.html?type=intro" target="_blank" rel="noopener">Book a portfolio review <span class="arr">&rarr;</span></a>
      <a class="btn-line" href="#tool">Check your retirement number first</a>
    </div>
    <p style="margin:22px 0 0;font:400 14px/1.7 var(--sans);color:var(--muted)">Accounts are held at Charles Schwab in your name. I never hold your money. No commissions on investments and no products to buy.</p>
   </div>
   """ + PAYCHECK_MOCK + """
  </div>
</section>

<section class="section cream" id="tool">
  <div class="wrap split a top">
    <div>
      <h2 style="font-size:clamp(30px,3.4vw,46px);line-height:1.08;max-width:20ch">Will your savings pay you enough to stop working?</h2>
      <p class="lede">Set your age, what you have saved, what you add each month and the income you want. The growth rate is yours to set, not mine to promise. Move it and watch how much the answer depends on it. No contact details are asked for.</p>
      <div class="acts">
        <a class="btn btn-ink" href="contact.html">Have the real numbers checked <span class="arr">&rarr;</span></a>
        <a class="btn-line" href="planning.html">Or buy a flat-fee plan</a>
      </div>
    </div>
    <div class="tool" data-rv>
      <h3 style="margin-bottom:18px">What would you retire on?</h3>
      <div class="chips" role="group" aria-label="Retirement age">
        <button class="rchip" type="button" aria-pressed="false" data-age="60">Retire at 60</button>
        <button class="rchip" type="button" aria-pressed="true"  data-age="65">at 65</button>
        <button class="rchip" type="button" aria-pressed="false" data-age="70">at 70</button>
      </div>
      <div class="frow"><label for="wAge">Your age now <output id="wAgeOut">40</output></label>
        <input type="range" id="wAge" min="22" max="69" step="1" value="40" aria-label="Your age now"></div>
      <div class="frow"><label for="wPot">Saved so far <output id="wPotOut">$150,000</output></label>
        <input type="range" id="wPot" min="0" max="2000000" step="10000" value="150000" aria-label="Amount saved so far"></div>
      <div class="frow"><label for="wAdd">Added each month <output id="wAddOut">$1,000</output></label>
        <input type="range" id="wAdd" min="0" max="6000" step="50" value="1000" aria-label="Added each month"></div>
      <div class="frow"><label for="wRet">Growth after inflation <output id="wRetOut">4.0%</output></label>
        <input type="range" id="wRet" min="0" max="7" step="0.5" value="4" aria-label="Assumed annual growth rate after inflation"></div>
      <div class="frow"><label for="wWant">Income you want <output id="wWantOut">$6,000/mo</output></label>
        <input type="range" id="wWant" min="1000" max="20000" step="250" value="6000" aria-label="Monthly income you want in retirement"></div>
      <div class="wresult" aria-live="polite">
        <p class="rlabel" id="wLabel">Monthly income these numbers support, in today's dollars</p>
        <p class="rbig" id="wNum">$0</p>
        <p class="wbar" aria-hidden="true"><span id="wFill"></span></p>
        <div class="rline"><span>Income you want</span><b id="wWantEcho">$0</b></div>
        <div class="rline"><span id="wGapLabel">Short each month</span><b id="wGap">$0</b></div>
        <div class="ractions" style="margin-top:18px">
          <a class="btn btn-gold" id="wCta" href="contact.html">Have the numbers checked <span class="arr">&rarr;</span></a>
        </div>
      </div>
      <p class="fine" id="wFine">An illustration built only from the numbers above, using your growth assumption and a 4% withdrawal rate. Growth is after inflation, so every figure is in today's dollars. It is not a projection of any actual portfolio, not a promise of returns, and not individualized advice. It ignores taxes, fees and Social Security.</p>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <h2 style="font-size:clamp(30px,3.4vw,46px);line-height:1.08;margin-bottom:28px">What the fee covers.</h2>
    <div class="grid g3">
      <div class="card"><h3>Portfolio management</h3>
        <p style="margin-bottom:14px">Built around what the money is for, not around a model number.</p>
        <ul class="ticks"><li>Allocation matched to the actual goal and time horizon</li><li>Tax-aware placement across taxable, Roth and traditional</li><li>Rebalancing with a reason, not on a calendar</li><li>Held at Charles Schwab in your name</li></ul></div>
      <div class="card"><h3>Retirement income</h3>
        <p style="margin-bottom:14px">The switch from saving to spending is where small mistakes get expensive.</p>
        <ul class="ticks"><li>Withdrawal order and sequencing</li><li>Social Security timing</li><li>Cash reserve sizing so a bad year is not a forced sale</li><li>Survivor income if one of you goes first</li></ul></div>
      <div class="card"><h3>Everything decided together</h3>
        <p style="margin-bottom:14px">Investments, insurance, taxes and the plan, looked at as one picture.</p>
        <ul class="ticks"><li>Beneficiaries and titling actually checked</li><li>Coverage gaps caught before they matter</li><li>One person accountable for the whole picture</li></ul></div>
    </div>
  </div>
</section>

<section class="section cream">
  <div class="wrap center">
    <h2 style="font-size:clamp(30px,3.4vw,46px);line-height:1.08">The fee: 1% a year on the accounts I manage.</h2>
    <p class="lede" style="margin-left:auto;margin-right:auto">$750 annual minimum, billed quarterly in arrears under a signed advisory agreement. It applies only to the accounts I manage. Management clients never pay the flat planning fees. Insurance is priced separately on its own page. There is no commission on investments and no sales quota behind me.</p>
    <div class="grid g3" style="margin-top:36px;text-align:left">
      <div class="card"><h3 style="font-size:22px">Charles Schwab holds the money</h3><p>In your name. I never hold it, and you can log in and see it any time.</p></div>
      <div class="card"><h3 style="font-size:22px">Fiduciary on advisory work</h3><p>Series 65. Held to a fiduciary standard on investment advice. Insurance commissions are a separate, disclosed conflict.</p></div>
      <div class="card"><h3 style="font-size:22px">When not to hire me</h3><p>On a small balance the $750 minimum is a poor deal. If that is you, buy a flat-fee plan and invest it yourself.</p></div>
    </div>
    <div class="acts" data-rv style="justify-content:center;margin-top:36px">
      <a class="btn btn-gold" href="book.html?type=intro" target="_blank" rel="noopener">Book a portfolio review <span class="arr">&rarr;</span></a>
      <a class="btn-line" href="planning.html">See flat-fee planning</a>
    </div>
    <p style="margin:26px auto 0;max-width:74ch;font:400 12px/1.65 var(--sans);color:rgba(244,239,228,.5)" data-rv>Advisory fees are 1% per year of assets under management with a $750 annual minimum, billed quarterly in arrears under a signed advisory agreement. Investing involves risk including possible loss of principal. No advice is provided until that agreement is in place.</p>
  </div>
</section>
"""

# ---------------------------------------------------------------- PROTECTION
PROTECTION = """
<section class="section phero">
  <div class="wrap split a">
   <div>
    <h1 style="font-size:clamp(36px,4.4vw,60px);line-height:1.06">Life insurance, disability and long-term care, explained before you buy.</h1>
    <p class="lede">Pick a product below. Each one says what it solves, what it costs you, and when it is the wrong tool. When you are ready, you can price term coverage from more than 40 carriers on this site without a phone call.</p>
    <div class="acts">
      <a class="btn btn-gold" href="/life-insurance-quote.html">See my rates <span class="arr">&rarr;</span></a>
      <a class="btn-line" href="life-insurance-calculator.html">Work out how much you need</a>
    </div>
    <p style="margin:22px 0 0;font:400 14px/1.7 var(--sans);color:var(--muted)">I am licensed for life, accident and health insurance in South Carolina and paid by commission on what is placed. Term pays me the least, and it is still what I recommend for most households under 50.</p>
   </div>
   """ + QUOTE_MOCK + """
  </div>
</section>

<section class="section">
  <div class="wrap">
    <h2 style="font-size:clamp(30px,3.4vw,46px);line-height:1.08;margin-bottom:26px">What each kind of coverage does.</h2>
    <div class="pgrid">
      <div class="plist" role="tablist" aria-label="Insurance products">
        <button class="pbtn" id="ptab-term" role="tab" aria-selected="true"  aria-controls="ppanel" data-p="term"><small>Start here</small>Term life</button>
        <button class="pbtn" id="ptab-di" role="tab" aria-selected="false" aria-controls="ppanel" tabindex="-1" data-p="di"><small>Income</small>Disability income</button>
        <button class="pbtn" id="ptab-perm" role="tab" aria-selected="false" aria-controls="ppanel" tabindex="-1" data-p="perm"><small>Permanent</small>Whole &amp; universal life</button>
        <button class="pbtn" id="ptab-iul" role="tab" aria-selected="false" aria-controls="ppanel" tabindex="-1" data-p="iul"><small>The complicated one</small>Indexed universal life</button>
        <button class="pbtn" id="ptab-ltc" role="tab" aria-selected="false" aria-controls="ppanel" tabindex="-1" data-p="ltc"><small>Later years</small>Long-term care</button>
        <button class="pbtn" id="ptab-fe" role="tab" aria-selected="false" aria-controls="ppanel" tabindex="-1" data-p="fe"><small>Small and specific</small>Final expense</button>
      </div>
      <div class="ppanel" id="ppanel" role="tabpanel" aria-labelledby="ptab-term" aria-live="polite"></div>
    </div>
  </div>
</section>

{CARRIERWALL}
"""

CARRIERWALL = """
<section class="section cream cwall">
  <div class="wrap center">
    <h2 class="cclaim" data-rv>More than 40 life insurance carriers, one application.</h2>
    <p class="lede" data-rv style="margin:14px auto 0;max-width:56ch">You answer the health questions once and see the pricing I see. Which carriers can write your case depends on your age, health and the product.</p>
    <div class="cgrid" data-rv>
{CELLS}
    </div>
    <p class="cmore" data-rv>{MORE}</p>
    <div class="acts" data-rv style="justify-content:center;margin-top:30px">
      <a class="btn btn-gold" href="/life-insurance-quote.html">Start my quote <span class="arr">&rarr;</span></a>
    </div>
    <div style="margin-top:14px">
      <button class="btn-line" type="button" data-carriers aria-expanded="false" aria-controls="carrierlist"
        style="background:none;border:0;cursor:pointer">See all carriers</button>
    </div>
    <div class="cnames" id="carrierlist">
{ROSTERCELLS}
    </div>
    <p class="cnote" id="carriernote">That is the complete list, verified against BackNine's carrier roster. Availability varies by product, state, health and underwriting, so not every carrier can write every case, and the quoter shows the ones that can write yours.</p>
    <p style="margin:30px auto 0;max-width:78ch;font:400 12px/1.65 var(--sans);color:rgba(244,239,228,.5);border-top:1px solid rgba(244,239,228,.11);padding-top:24px" data-rv>Rae &amp; Co Capital is compensated by commission on insurance placed, and permanent products generally pay more than term. That is a conflict of interest and it is disclosed in our Form CRS. Insurance is optional and never required to work with the firm. Availability, pricing and features vary by product, state, health and underwriting.</p>
  </div>
</section>
"""

CARRIERWALL = (CARRIERWALL
  .replace("{MORE}", f"+ {len(ROSTER)} more, all named below")
  .replace("{CELLS}", carrier_cells())
  .replace("{ROSTERCELLS}", "".join(f"<span>{n}</span>" for n in ROSTER)))
PROTECTION = PROTECTION.replace("{CARRIERWALL}", CARRIERWALL) + form_section(
  "", "Already have coverage? Have it checked first.",
  "Tell me what you own and who depends on you. If the answer is that you do not need more, "
  "that is the answer you will get. Leave policy numbers out of the form.",
  lead_form("protection-page","protection.html","life-insurance-planning",
            "Request a coverage review","Replies come from me, usually the same day.",
            "Insurance","Life insurance planning", cta="Request a review", insurance=True,
            placeholder="Example: 20 year term from 2015 plus group cover at work, "
                        "two kids under 10, and I am not sure it is still enough."))
PROTECTION = PROTECTION.replace(" data-rv", "").replace(" data-magnetic", "")
# Same wall closes the home page, with its own utm_content so the two entry
# points stay separable in reporting.
HOME = HOME.replace("{HOMEFORM}", form_section(
  "", "Not sure where to start? Send me a note.",
  "A sentence or two is plenty. I read every message and reply personally, "
  "usually the same day.",
  lead_form("website-general-consultation","index.html","consultation-request",
            "Send a note","Tell me a little about what you need.",
            "Not sure","Focused intro call", cta="Send message"), cream=True))
HOME = HOME.replace("{CARRIERWALL}", CARRIERWALL).replace("{REVIEWS}", reviews_strip())
# Home page de-AI pass (2026-10-29, Tyler: "screams AI made this"): no scroll
# fades, no kickers, no gold-italic headline word, no particle canvas, no
# generated-looking video. Content arrives rendered; the shared bands that
# still carry data-rv lose it here only.
HOME = HOME.replace(" data-rv", "")

# ---------------------------------------------------------------- PLANNING
TIERS = [
 ("Foundations","$750","For a clear starting plan around one or two priorities.",
  ["Discovery meeting plus a plan-delivery meeting","Cash flow and emergency fund review",
   "Debt pay-down vs invest analysis, ranked by your actual rates","Retirement savings starting roadmap",
   "Written one-page action plan you keep","30 days of email follow-up"],
  "start-plan.html?tier=foundations","Start Foundations",False),
 ("Household","$2,000","For a full picture, usually a couple with a few moving parts.",
  ["Four meetings in all: discovery, two working sessions, plan delivery",
   "Full household cash flow and net worth build-out",
   "Goal planning: retirement, major purchases, education","Insurance needs review, life and disability gaps",
   "Tax-aware account strategy, Roth vs traditional and contribution order",
   "Written household plan you keep, plus everything in Foundations",
   "60 days of email follow-up"],
  "start-plan.html?tier=household","Start Household",True),
 ("Household + Implementation","$3,000","For help executing, not just a document.",
  ["Everything in Household, plus","Guided implementation support","Account setup walkthroughs",
   "Beneficiary and titling review","Up to three additional working sessions",
   "You execute every account change; I guide, never take control"],
  "start-plan.html?tier=implementation","Start Implementation",False),
]
def tier_html(t):
    name,price,forwho,bullets,link,cta,best=t
    badge='<p class="tbadge">Fits most couples</p>' if best else ''
    lis="".join(f"<li>{b}</li>" for b in bullets)
    return f"""<div class="tier{' best' if best else ''}">{badge}
        <p class="ttag">{name}</p>
        <p class="tprice">{price} <small>one time</small></p>
        <p class="tfor">{forwho}</p>
        <ul class="ticks">{lis}</ul>
        <a class="tbuy" href="{link}" target="_blank" rel="noopener">{cta} <span class="arr">&rarr;</span></a>
      </div>"""

PLANNING = """
<section class="section phero">
  <div class="wrap split a">
    <div>
      <h1 style="font-size:clamp(36px,4.4vw,60px);line-height:1.06">A written financial plan for a flat fee: $750, $2,000 or $3,000.</h1>
      <p class="lede">Prices are on this page and you can pay by card and start today, with no discovery call first. If I manage your investments, planning is already included in the 1% fee. These flat fees are for people who will run the plan themselves.</p>
      <div class="acts"><a class="btn btn-ink" href="#tiers">Compare the three plans <span class="arr">&rarr;</span></a><a class="btn-line" href="book.html?type=intro">Or book a free call first</a></div>
    </div>
    """ + DEBT_PLAN + """
  </div>
</section>

<section class="section" id="tiers">
  <div class="wrap">
    <div class="tiergrid">
      """ + "\n      ".join(tier_html(t) for t in TIERS) + """
    </div>
    <p class="tnote" data-rv>Paying starts the engagement. The written planning agreement follows by email the same day for signature, and the discovery meeting is part of the work rather than a sales call you have to pass first.</p>
    <p class="tfine" data-rv>Every tier is a one-time engagement completed within six months; it is not a subscription. The flat fee is agreed in writing before any work begins. If we stop early, any unearned prepaid portion is returned. Insurance is optional and never required through the firm. Planning is analysis and education; there are no performance promises, and investing involves risk including loss of principal. <b>What is not included, in any tier:</b> tax preparation, legal documents, trade execution, and ongoing investment management. Management is a separate engagement at 1% per year of assets under management, and it includes planning, so these flat fees apply only when planning is bought on its own. I will tell you plainly if you do not need management.</p>
  </div>
</section>

<section class="section" style="padding-top:0">
  <div class="wrap center notsure">
    <h2 style="font-size:clamp(30px,3.4vw,46px);line-height:1.08">Not sure which one?</h2>
    <p class="lede" style="margin-left:auto;margin-right:auto">Household fits most couples with a few moving parts. If you have one or two questions, Foundations is enough. If in doubt, email me a sentence about your situation and I will tell you the cheaper answer when it is the right one.</p>
    <div class="acts" style="justify-content:center">
      <a class="btn btn-ink" href="mailto:info@rcowealth.com?subject=Which%20planning%20tier%20fits%3F">Email me which one fits <span class="arr">&rarr;</span></a>
      <a class="btn-line" href="wealth.html">Or see ongoing management</a>
    </div>
  </div>
</section>
""" + faq_block("planning.html", "", "Questions people ask before they buy a plan.")
PLANNING = PLANNING.replace(" data-rv", "").replace(" data-magnetic", "")

# ---------------------------------------------------------------- ADVISOR
ADVISOR = """
<section class="section" style="padding-bottom:0">
  <div class="wrap split b top">
    <figure style="margin:0">
      <img src="/assets/tyler-krause.jpg" alt="Tyler Krause" style="width:100%;aspect-ratio:7/10;object-fit:cover;object-position:50% 22%;border-radius:12px">
      <figcaption style="margin-top:12px;font:400 13.5px/1.6 var(--sans);color:var(--muted)">Greenville, South Carolina.</figcaption>
    </figure>
    <div>
      <h1 style="font-size:clamp(40px,5vw,68px);line-height:1.04">Tyler Krause</h1>
      <p style="font:400 16px/1.6 var(--sans);color:var(--muted);margin:0 0 24px">Founder, Rae &amp; Co Capital. Series 65 investment adviser. Licensed for life, accident and health insurance in South Carolina. U.S. Marine Corps veteran.</p>
      <p class="lede">I started Rae &amp; Co in 2025 after a career at State Farm and a master's degree in psychology. I keep the firm small on purpose. From the first call to the yearly review, you deal with me.</p>
      <p class="lede">I work with families, veterans and business owners across South Carolina, by phone and video, on a schedule that fits around work and kids.</p>
      <div class="acts"><a class="btn btn-ink" href="book.html?type=intro" target="_blank" rel="noopener">Book a call <span class="arr">&rarr;</span></a>
        <a class="btn-line" href="planning.html">See planning fees</a></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <h2 style="font-size:clamp(30px,3.4vw,46px);line-height:1.08;max-width:22ch">How I work.</h2>
    <div class="grid g3" style="margin-top:30px">
      <div class="card"><h3>The gap is rarely knowledge</h3>
        <p>Most people already know they should save more or buy coverage. What stops them is usually time, fear or too many choices at once, so my plans spell out one next step and make it easy to take.</p></div>
      <div class="card"><h3>Coverage before growth</h3>
        <p>A portfolio does not survive an uninsured disaster. Protection is the cheapest and least glamorous part of a plan, and it decides whether the rest survives a bad year.</p></div>
      <div class="card"><h3>No handoffs</h3>
        <p>You are not passed to a service team after the sale. The person who builds the plan is the person who picks up, which is only possible because the firm is small on purpose.</p></div>
    </div>
  </div>
</section>

<section class="section cream">
  <div class="wrap">
    <h2 style="font-size:clamp(30px,3.4vw,46px);line-height:1.08;max-width:22ch">What working together looks like.</h2>
    <div class="grid g3" style="margin-top:30px">
      <div class="card"><h3>1. We agree the scope</h3>
        <p>You tell me what you are trying to solve. We agree the engagement and the flat fee in writing before any work begins. If you do not need me yet, I will say so.</p></div>
      <div class="card"><h3>2. I build it on your real numbers</h3>
        <p>Not a template. We walk through the reasoning behind every recommendation so you can explain it to your spouse without me in the room.</p></div>
      <div class="card"><h3>3. You leave able to act</h3>
        <p>A written plan you keep, in an order you can follow. Implement it yourself or have me help. Both are fine, and only one of them costs more.</p></div>
    </div>
  </div>
</section>

""" + SC_DUO + """

<section class="section cream">
  <div class="wrap">
    <h2 style="font-size:clamp(30px,3.4vw,46px);line-height:1.08;max-width:18ch">What I will not do.</h2>
    <p class="lede">You learn more about an adviser from what they refuse than from a list of services. The details behind each of these are in Form CRS and on the disclosures page.</p>
    <div class="grid g2" style="margin-top:30px">
      <div class="card"><h3 style="font-size:22px">No open-ended fees</h3><p>Planning is a flat fee, agreed in writing, paid once, completed within six months. If we stop early, the unearned portion comes back to you.</p></div>
      <div class="card"><h3 style="font-size:22px">No required insurance</h3><p>Insurance is never a condition of working with me. When you do buy it here, I am paid a commission, and that conflict is disclosed rather than buried.</p></div>
      <div class="card"><h3 style="font-size:22px">No pushing management that does not fit</h3><p>Management is 1% per year of assets managed with a $750 annual minimum. On a small balance that is a poor deal, and I will tell you to buy a flat-fee plan and invest it yourself.</p></div>
      <div class="card"><h3 style="font-size:22px">No performance promises</h3><p>Planning is analysis and education. Investing involves risk, including loss of principal, and anyone promising otherwise is selling something.</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <h2 style="font-size:clamp(30px,3.4vw,46px);line-height:1.08;max-width:18ch">Credentials and licenses.</h2>
    <div class="badges" style="border-top:0;padding-top:8px">
      <div class="badge">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l7 3v5c0 4.4-3 8.4-7 10-4-1.6-7-5.6-7-10V6l7-3z"/><path d="M9 12l2 2 4-4"/></svg>
        <b>10+ years</b><span>Insurance and financial services</span></div>
      <div class="badge">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21h16M6 21V10M10 21V10M14 21V10M18 21V10M3 10h18L12 4 3 10z"/></svg>
        <b>Series 65</b><span>Investment Adviser Representative, fiduciary standard on advisory work</span></div>
      <div class="badge">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3.5" y="4" width="17" height="16" rx="2"/><circle cx="12" cy="12" r="3.4"/><path d="M12 10.2v1.8l1.2 1.2"/></svg>
        <b>Charles Schwab</b><span>Client assets held in your name</span></div>
    </div>
    <div class="clines two" style="margin-top:30px">
      <span><b>Licensed</b>South Carolina Life, Accident &amp; Health</span>
      <span><b>Credential</b>Certified Corporate Financial Planning Analyst (CCFPA)</span>
      <span><b>Education</b>M.S. in Psychology, Arizona State University</span>
      <span><b>Service</b>U.S. Marine Corps infantry, Iraq and Afghanistan</span>
      <span><b>Before this</b>State Farm, before founding Rae &amp; Co</span>
      <a href="form-crs.html"><b>Filed</b>Form CRS and disclosures, in full</a>
    </div>
  </div>
</section>
"""

# ---------------------------------------------------------------- CONTACT
CONTACT = """
<section class="section">
  <div class="wrap split c">
    <div>
      <h1 style="font-size:clamp(38px,4.6vw,64px);line-height:1.06">Call or write. I answer it myself.</h1>
      <p class="lede">Tell me what is on your mind and I will tell you whether I can help. If the answer is that you do not need me yet, that is the answer you will get. There is no pitch and no sales team.</p>
      <div data-rv>
      <div class="reachrow">
        <a class="reach" href="tel:+18643653335">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.2a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>
          <span><b>Call</b>864-365-3335</span>
        </a>
        <a class="reach" href="mailto:info@rcowealth.com">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>
          <span><b>Email</b>info@rcowealth.com</span>
        </a>
      </div>
      </div>
      <div class="clines" data-rv>
        <a href="book.html?type=intro" target="_blank" rel="noopener"><b>Book</b>Pick a time that suits you</a>
        <span><b>Where</b>Greenville, South Carolina. By phone and video anywhere in the state.</span>
        <span><b>When</b>Weekdays. Calls and emails get a reply, usually the same day.</span>
      </div>
    </div>
    <form class="lform campaign-form contact-lead-form" data-rv id="leadForm"
          action="https://mac-mini.tail34488a.ts.net/" method="POST"
          data-campaign="website-general-consultation" data-asset="contact.html" data-form-purpose="consultation-request">
      <input type="hidden" name="oid" value="00Dfn00000AW6kiEAD">
      <input type="hidden" name="retURL" value="https://rcowealth.com/thank-you.html">
      <input type="hidden" name="lead_source" value="Web">
      <input type="hidden" name="company" value="Individual / Household">
      <input type="hidden" name="00Nfn0000089jHR" value="Website">
      <label class="hp2" aria-hidden="true">Website<input name="website_url" autocomplete="off" tabindex="-1" data-honeypot="true"></label>
      <h2 class="sub">Send a note</h2>
      <p class="lsub">Replies come from me, usually the same day.</p>
      <div class="fgrid">
        <div class="fld2"><label for="first_name">First name</label><input id="first_name" name="first_name" autocomplete="given-name" required></div>
        <div class="fld2"><label for="last_name">Last name</label><input id="last_name" name="last_name" autocomplete="family-name" required></div>
        <div class="fld2"><label for="email">Email</label><input id="email" type="email" name="email" autocomplete="email" required></div>
        <div class="fld2"><label for="phone">Phone</label><input id="phone" type="tel" name="phone" autocomplete="tel"></div>
        <div class="fld2 full"><label for="interest">What is this about?</label>
          <select id="interest" name="00Nfn0000089jXZ"><option>Not sure yet</option><option>Investments</option><option>Life insurance / protection</option><option>Both investments and insurance</option></select></div>
        <div class="fld2 full"><label for="next_step">Preferred next step</label>
          <select id="next_step" name="preferred_next_step_display"><option>Focused intro call</option><option>Email reply first</option><option>Life insurance planning</option><option>Portfolio or retirement review</option></select></div>
        <div class="fld2 full"><label for="description">Anything useful to know</label>
          <textarea id="description" name="description" placeholder="Example: I am five years from retirement and want to know if the plan holds up."></textarea></div>
        <div class="checks2">
          <label class="ckline"><input type="checkbox" name="00NbV000003Urbb" value="1">Yes, I would like to receive Rae &amp; Co Capital market notes and educational updates.</label>
          <label class="ckline needs-phone"><input type="checkbox" name="call_consent" value="1">I agree that Rae &amp; Co Capital may call me at the phone number provided about my request, including a quick scheduling call from an automated or AI-assisted voice assistant. Consent is not required to work with Rae &amp; Co Capital, and I can say stop at any time.</label>
        </div>
      </div>
      <button class="btn btn-ink" type="submit" style="width:100%;margin-top:18px">Send it <span class="arr">&rarr;</span></button>
      <p class="lfine">Submitting this form does not create an advisory relationship. Do not include sensitive personal financial information. Rae &amp; Co Capital does not provide individualized advice until an advisory agreement is in place.</p>
    </form>
  </div>
</section>
"""
CONTACT = CONTACT.replace(" data-rv", "")


DISCLOSURES = legal_page("Disclosures","Legal",[
 ("Registration","Rae &amp; Co Capital, LLC (d/b/a RcoWealth) is registered as an investment adviser with the State of South Carolina. Registration does not imply a certain level of skill or training."),
 ("Investment risk","Investing involves risk, including possible loss of principal. Past performance is not indicative of future results. No strategy assures a profit or protects against loss."),
 ("Insurance","Insurance products are subject to underwriting and carrier approval. Rae &amp; Co Capital may receive commissions on insurance placed, which is a conflict of interest and is disclosed. Insurance is optional and is never required to work with the firm."),
 ("Advisory fees","Investment advisory services are billed at 1% per year of assets under management with a $750 annual minimum, charged quarterly under a signed advisory agreement. Financial planning is a flat, one-time fee agreed in writing before work begins and completed within six months; any unearned prepaid portion is refundable."),
 ("Not advice","This website is for informational purposes only and should not be treated as individualized investment, tax, legal, or insurance advice. No advice is provided until an advisory agreement is in place."),
 ("Third parties","Links to third parties, including carrier quoting and payment tools, are provided for convenience. Rae &amp; Co Capital does not control and is not responsible for the content or privacy practices of those sites."),
])

FORMCRS = legal_page("Form CRS Summary","Legal",[
 ("Relationship summary","Rae &amp; Co Capital, LLC (d/b/a RcoWealth) is registered as an investment adviser with the State of South Carolina. Investment advisory services and fees differ from brokerage services, and it is important that you understand the differences. Free and simple tools are available at Investor.gov/CRS."),
 ("Relationships and services","We provide discretionary and non-discretionary investment advisory services, financial planning, and insurance consulting. Services are ongoing and tailored to goals, time horizon, and risk tolerance."),
 ("Fees, costs, conflicts and standard of conduct","Our standard annual advisory fee is 1.00% of assets under management with a $750 annual minimum, billed quarterly. Financial planning is a flat one-time fee. We may also receive commissions on insurance placed, which is a conflict of interest because it creates an incentive to recommend insurance. You should understand and ask us about this conflict."),
 ("Questions worth asking","Given my financial situation, should I choose an investment advisory service? Why or why not? How will you choose investments to recommend? What is your relevant experience, and what do your licenses mean? How might your conflicts of interest affect me, and how will you address them?"),
 ("Full document","<a href='/form-crs.pdf' target='_blank' rel='noopener'><b>Download the complete Form CRS (PDF)</b></a>, version dated May 9, 2026. Also available: <a href='/form-adv-2a.pdf' target='_blank' rel='noopener'>Form ADV Part 2A Firm Brochure (PDF)</a> and <a href='/form-adv-2b.pdf' target='_blank' rel='noopener'>Form ADV Part 2B Brochure Supplement (PDF)</a>. All are also available through the "
  "<a href='https://adviserinfo.sec.gov/' target='_blank' rel='noopener'>Investment Adviser Public Disclosure website</a>. "
  "Free and simple tools to research firms and advisers are at "
  "<a href='https://www.investor.gov/CRS' target='_blank' rel='noopener'>Investor.gov/CRS</a>."),
])

PRIVACY = legal_page("Privacy Policy","Legal",[
 ("What we collect","Two kinds of information. First, what you type into a form: your name, contact details, and whatever you choose to tell us about your situation so we can do the work. Second, ordinary website data: the pages you visit, your device and browser, and how you arrived (a search, an ad, a link), collected by the analytics and advertising tools listed below. The coverage calculator asks for no name or email, and the number you work out is not sent to us unless you choose to submit it."),
 ("Analytics and advertising tools","This site uses Google Tag Manager, Google Analytics 4, Google Ads conversion tracking and the Meta (Facebook) Pixel. They set cookies and similar identifiers to measure traffic, show which pages and campaigns work, and let Google and Meta attribute a visit or a form submission to an ad you saw. Each of those companies has its own privacy policy. We also keep the campaign tags from the link you arrived on (such as utm codes or an ad click id) in your browser&rsquo;s session storage for the length of your visit, so that a form you submit can record where the inquiry came from."),
 ("Where form submissions go","Forms on this site post to Rae &amp; Co Capital&rsquo;s own lead intake server, which stores the submission in the firm&rsquo;s client relationship system and notifies the advisor. The analytics tools above only learn that a form was submitted, not what it said. We do not sell your information, ever."),
 ("How we use it","To respond to you, to provide the services you engage us for, and to meet our record-keeping obligations as a registered investment adviser."),
 ("Who else sees it","Only the parties needed to deliver the service: the custodian holding your accounts, an insurance carrier or the BackNine quoting platform processing an application you chose to start, and the service providers that host this site, run the analytics above, or deliver our email. Each has its own privacy practices."),
 ("Phone calls","If you tick the call consent box on a form, we may call you at the number you gave about your request. Consent is not a condition of working with Rae &amp; Co Capital. Ask us to stop at any time and we will. We do not send text messages, and we never share your phone number with third parties or affiliates for their marketing."),
 ("Your choices","You can ask what we hold about you, ask us to correct or delete it, or opt out of marketing messages at any time by replying to any message, emailing info@rcowealth.com, or calling 864-365-3335. You can block or clear cookies in your browser, and you can manage ad personalization at Google&rsquo;s Ads Settings and in your Meta ad preferences."),
 ("Security","Do not send account numbers, policy numbers, passwords, Social Security numbers, or other sensitive financial data through any website form. Use the secure channels we set up with you instead."),
 ("Updates","This policy was last updated December 8, 2026. If it changes, the new version is posted here with a new date."),
])

CLIENTLOGIN = legal_page("Client access","Portals",[
 ("Use the provider portal directly","Rae &amp; Co Capital does not ask for portal credentials. The firm can help point you in the right direction, but credential entry should happen only through the provider&rsquo;s own site."),
 ("Investment accounts","Schwab-custodied investment and retirement accounts live at Schwab Alliance, using the same login as Schwab.com. Never use a login link from an email; use this page or type the address yourself.<br><a class='btn btn-ink' style='margin-top:14px' href='https://www.schwaballiance.com' target='_blank' rel='noopener'>Log in at Schwab Alliance <span class='arr'>&rarr;</span></a>"),
 ("Insurance accounts","Policy, billing and customer access is handled through your carrier&rsquo;s own portal. Our preferred carrier is Mutual of Omaha, which uses Customer Access. For any other carrier, the portal depends on who issued the policy; ask and we will tell you.<br><a class='btn btn-ink' style='margin-top:14px' href='https://www.mutualofomaha.com/welcome/customer-access' target='_blank' rel='noopener'>Log in at Mutual of Omaha <span class='arr'>&rarr;</span></a>"),
 ("A warning worth repeating","Do not send account numbers, policy numbers, passwords, Social Security numbers, or sensitive financial data through any website form, including ours. If a message asks you to, it is not from us."),
])


# ---------------------------------------------------------------- CALCULATOR
# Ported into the shell because it was the LAST and worst one-way door: linked
# from every page footer, and it dropped a visitor onto the old layout with no
# route back. Field ids, the digit-stripping parse fix and the funnel
# wiring are preserved exactly; only the chrome changes.
CALCFIELDS = [
 ("income","Your annual income",True,0,400000,5000,70000,"$"),
 ("years","Years to replace it",False,0,40,1,5,""),
 ("mortgage","Mortgage balance",True,0,750000,5000,250000,"$"),
 ("debts","Other debt (cars, cards, loans)",True,0,150000,2500,25000,"$"),
 ("kids","Number of children",False,0,8,1,2,""),
 ("percollege","Education support per child",True,0,150000,5000,40000,"$"),
 ("final","Final expenses",True,0,40000,1000,15000,"$"),
 ("existing","Existing life insurance",True,0,1000000,10000,50000,"$"),
]
def calcfield(f):
    fid,label,money,lo,hi,step,val,cur=f
    curspan=f'<span class="sf-cur">{cur}</span>' if cur else ''
    return f"""<div class="slide-field">
        <label for="{fid}">{label}</label>
        <div class="sf-val">{curspan}<input id="{fid}" type="text" inputmode="numeric" value="{val:,}"></div>
        <input class="sf-range" type="range" min="{lo}" max="{hi}" step="{step}" value="{val}" data-for="{fid}" aria-label="{label}, slider">
      </div>"""

CALCULATOR = """
<section class="section" style="padding-bottom:0">
  <div class="wrap">
    <h1 style="font-size:clamp(38px,4.6vw,64px);line-height:1.06">How much life insurance do you need?</h1>
    <p class="lede">Most people guess, or assume what they have through work is enough. Put in your real numbers and the gap updates as you go. No name, no email, no account.</p>
  </div>
</section>

<section class="section">
  <div class="wrap calcgrid">
    <div class="calcpanel" data-rv>
      <div class="calcgroup">
        <h2 class="sub">Replacing your income</h2>
        <p class="ghint">The paycheck your family would lose, for the years until the kids are grown or the house is paid off.</p>
        <div class="calcrow">""" + calcfield(CALCFIELDS[0]) + calcfield(CALCFIELDS[1]) + """</div>
      </div>
      <div class="calcgroup">
        <h2 class="sub">Debts you would leave behind</h2>
        <p class="ghint">What would have to be paid off so nobody inherits a payment they cannot make.</p>
        <div class="calcrow">""" + calcfield(CALCFIELDS[2]) + calcfield(CALCFIELDS[3]) + """</div>
      </div>
      <div class="calcgroup">
        <h2 class="sub">Children</h2>
        <p class="ghint">If you want to help with school, put in what you would set aside per child.</p>
        <div class="calcrow">""" + calcfield(CALCFIELDS[4]) + calcfield(CALCFIELDS[5]) + """</div>
      </div>
      <div class="calcgroup">
        <h2 class="sub">Final expenses and what you already have</h2>
        <p class="ghint">Include coverage through work, and check the real number. Employer cover is usually smaller than people assume and it ends when the job does.</p>
        <div class="calcrow">""" + calcfield(CALCFIELDS[6]) + calcfield(CALCFIELDS[7]) + """</div>
      </div>
      <p class="ghint" style="margin-top:18px">This is an estimate built from the numbers you entered. It is a starting point for a conversation, not individualized advice, and it does not account for savings, taxes, Social Security survivor benefits, or a spouse's income. Life insurance is subject to underwriting and carrier approval.</p>
    </div>

    <aside class="resultcard" id="resultCard" data-rv>
      <p class="rlabel">Estimated coverage gap</p>
      <p class="rbig" id="gapOut">$0</p>
      <p class="rsub" id="gapNote">Drag any slider to begin.</p>
      <div class="rline"><span>Total need</span><b id="needOut">$0</b></div>
      <div class="rline"><span>Existing coverage</span><b id="haveOut">$0</b></div>
      <div class="ractions">
        <a class="btn btn-gold" href="/life-insurance-quote.html">Quote this amount <span class="arr">&rarr;</span></a>
        <a class="btn-line" href="protection.html">What kind should it be?</a>
      </div>
    </aside>
  </div>
</section>
""" + faq_block("life-insurance-calculator.html", "", "Questions people ask about the number.")

# ------------------------------------------------- TYPES OF LIFE INSURANCE
# The single strongest content asset on the property at 1,342 words, and the
# rebuild had deleted it. Ported whole. VUL stays out - Tyler's explicit call
# on licensing, "no leave the VUL out then", closed, do not re-raise.
TYPES = [
 ("Start here","Term life",
  "Coverage for a set number of years, usually 10, 20 or 30. If you die during the term, it pays. If you outlive it, it ends and pays nothing. That is the entire product, and it is why it costs the least per dollar of coverage by a wide margin.",
  [("What it solves","A mortgage, the years until children are grown, a business loan, an income that other people depend on."),
   ("What it costs you","Nothing builds up. When the term ends you have paid for protection you did not use, which is how insurance is supposed to work."),
   ("When it is wrong","When the need genuinely never ends, or when the policy has a job to do inside an estate or a business succession.")],
  "Where most people land","For most households under 50 with a mortgage and dependents, term does the job, and the money not spent on premium is usually better invested elsewhere. I will say that even though it pays me the least."),

 ("Permanent","Whole life",
  "Coverage for your whole life with a premium that does not change and a cash value that grows at a rate the insurer sets. Predictable, and expensive relative to term for the same death benefit.",
  [("What it solves","A need that does not expire: estate liquidity, a special-needs dependent, business continuity, final costs."),
   ("What it costs you","Premium is several times term for the same benefit, and early years are heavily front-loaded with costs."),
   ("When it is wrong","When it is bought as an investment. It is insurance with a savings component, not a portfolio.")],
  None,None),

 ("Permanent","Universal life",
  "Permanent coverage with a flexible premium. You can pay more or less within limits, and the policy draws its internal costs from the cash value. That flexibility is the feature and it is also the risk.",
  [("What it solves","A permanent need with income that varies year to year."),
   ("What it costs you","Attention. Underfund it for long enough and the policy can lapse, which is the worst outcome in insurance."),
   ("When it is wrong","When nobody is going to review it. A flexible policy left alone for twenty years is a problem waiting.")],
  None,None),

 ("Permanent &middot; the complicated one","Indexed universal life (IUL)",
  "Universal life where the cash value is credited based on the movement of a market index, subject to a cap on the upside and a floor that protects against index losses. It is the most oversold product in this industry, so here is the plain version.",
  [("What it solves","A permanent need for someone who wants index-linked crediting with a floor, and who will actually review the policy."),
   ("What it costs you","Caps, participation rates and spreads limit the credited amount, insurance charges rise with age, and the carrier can change some of those terms."),
   ("When it is wrong","When you have term needs, unused 401(k) or IRA space, or no emergency reserve. Those come first.")],
  "How to read an IUL illustration","The projected columns are not a forecast and are not guaranteed. Ask for the guaranteed column, ask what happens if the credited rate is lower than illustrated, and ask what the policy costs in years one through ten. If those answers are not offered without being asked for, that is information about the seller."),

 ("Income protection","Disability income",
  "Life insurance protects your family from losing you. Disability income protects them from losing your paycheck while you are still here, which is statistically the likelier event during working years. It replaces a percentage of income when illness or injury stops you working.",
  [("What it solves","The mortgage and the groceries during a long recovery, when the income stops but the bills do not."),
   ("What it costs you","Premium rises with how quickly benefits start, how long they last, and how strictly the policy defines disability."),
   ("When it is wrong","Rarely, during working years. The usual mistake is assuming a small group policy at work is enough.")],
  "The gap most people have","Employer coverage typically replaces around 60% of base pay, is taxable when the employer pays the premium, often excludes bonus and commission, and ends the day you leave the job."),

 ("Long-term care","Long-term care, and hybrid policies",
  "Standalone long-term care insurance pays for care at home or in a facility. A hybrid, sometimes called a linked-benefit policy, combines that with life insurance: if care is never needed, the policy pays a death benefit instead.",
  [("What it solves","Care costs that Medicare largely does not pay for, and the burden that otherwise lands on adult children."),
   ("What it costs you","Standalone premiums can be raised by the carrier. Hybrids fix that by charging more up front."),
   ("When it is wrong","When protection and retirement income are not handled first, or when assets are small enough that Medicaid is the realistic path.")],
  None,None),

 ("Variants worth knowing","Term variants, and accidental death",
  "Three products get sold as if they were ordinary term. They are not, and the differences matter more than the names suggest.",
  [("No-medical term","No exam, faster approval, and you generally pay more for the convenience. Useful when time or health makes a full exam impractical."),
   ("Return-of-premium term","Refunds premiums if you outlive the term. The premium is substantially higher, and the refund is not interest-bearing, so compare it against buying plain term and investing the difference."),
   ("Accidental death","Pays only if death is accidental, which is a small share of deaths. Cheap because it covers little. It is a supplement, never a substitute for real coverage.")],
  None,None),

 ("Small and specific","Final expense",
  "A small whole life policy, commonly $10,000 to $25,000, meant to cover a funeral, burial and the immediate bills that land on a family in the first few weeks. Underwriting is limited, which is the point.",
  [("What it solves","End-of-life costs for someone who cannot get, or does not need, a larger fully underwritten policy."),
   ("What it costs you","A high price per dollar of coverage, and many policies have a graded benefit for the first two years."),
   ("When it is wrong","When you are healthy enough to qualify for a normal policy, or when savings already cover it.")],
  None,None),
]

def types_page():
    blocks = []
    for i,(tag,h2,intro,cells,ct,cx) in enumerate(TYPES):
        callout = (f'<div class="callout" data-rv><b>{ct}</b> {cx}</div>' if ct else "")
        blocks.append(f"""
<section class="section{' cream' if i%2 else ''}" style="padding-top:clamp(44px,5vw,68px);padding-bottom:clamp(44px,5vw,68px)">
  <div class="wrap">
    <h2 style="font-size:clamp(28px,3.2vw,42px);line-height:1.1"><span style="display:block;font:600 13px/1.4 var(--sans);letter-spacing:0;color:var(--gold-ink);margin-bottom:8px">{tag}</span>{h2}</h2>
    <p class="lede" style="max-width:74ch">{intro}</p>
    <div class="prow">{"".join(f'<div><b>{a}</b><p>{b}</p></div>' for a,b in cells)}</div>
    {callout}
  </div>
</section>""")
    return f"""
<section class="section" style="padding-bottom:0">
  <div class="wrap">
    <h1 style="font-size:clamp(36px,4.4vw,60px);line-height:1.06;max-width:22ch">Every kind of life insurance I place, and what each one is for.</h1>
    <p class="lede">Most people are sold a product before anyone explains what the products are. Here is the range, simplest first, with the costs stated as plainly as the benefits.</p>
    <div class="acts" data-rv>
      <a class="btn btn-ink" data-magnetic href="life-insurance-calculator.html">Estimate what you need <span class="arr">&rarr;</span></a>
      <a class="btn-line" href="/life-insurance-quote.html">Compare real quotes</a>
    </div>
  </div>
</section>
{"".join(blocks)}
{faq_block("types-of-life-insurance.html", "", "Questions people ask when choosing between them.")}
<section class="section cream">
  <div class="wrap">
    <h2 style="font-size:clamp(28px,3.2vw,42px);line-height:1.1;max-width:22ch">How I am paid, so you can weigh the advice.</h2>
    <p class="lede" data-rv style="max-width:76ch">Rae &amp; Co Capital is compensated by commission on insurance placed. Different products pay different amounts, and permanent products generally pay more than term. That is a conflict of interest, it is disclosed in our Form CRS and disclosures, and it is the reason the term section above says what it says.</p>
    <p class="lede" data-rv style="max-width:76ch">Coverage is shopped across 40+ carriers rather than sold from one shelf. Availability, pricing and features vary by product, state, health and underwriting. Nothing on this page is individualized insurance, tax, legal or investment advice, and no coverage exists until a carrier issues a policy.</p>
    <p class="lede" data-rv style="max-width:76ch">Fixed and indexed annuities, including multi-year guaranteed annuities and income riders, are placed as part of retirement income planning rather than protection planning. Those are covered on the retirement planning page.</p>
    <div class="acts" data-rv style="margin-top:8px">
      <a class="btn btn-gold" href="life-insurance-calculator.html">Estimate your coverage need <span class="arr">&rarr;</span></a>
      <a class="btn-line" href="contact.html">Talk it through</a>
    </div>
  </div>
</section>
{form_section("", "Have what you own reviewed before you buy anything else.",
  "Send what you already have and I will tell you whether it still fits. If the answer is that you do not need anything, that is the answer you will get.",
  lead_form("types-of-life-insurance","types-of-life-insurance.html","life-insurance-planning",
            "Request a policy review","Replies come from me, usually the same day.",
            "Insurance","Life insurance planning", cta="Request a review", insurance=True,
            placeholder="Example: I have a 20 year term from 2015 and group cover at work, and I want to know if it still fits."), cream=True)}"""

# ------------------------------------------------------- REMAINING PORTS
# thank-you.html is NOT optional: every form on the site carries
# retURL=https://rcowealth.com/thank-you.html, so the moment the rebuild
# becomes the root this file has to exist or every submission 404s.
THANKYOU = """
<section class="section" style="padding-bottom:0">
  <div class="wrap" style="max-width:760px">
    <h1 style="font-size:clamp(38px,4.6vw,64px);line-height:1.06">Thank you. Your note is with me.</h1>
    <p class="lede">It did not go to a queue. I read them myself and reply personally, usually the same day. If it is urgent, call 864-365-3335.</p>
    <div class="reachrow" data-rv style="max-width:420px">
      <a class="reach" href="tel:+18643653335"><span><b>Call</b>864-365-3335</span></a>
      <a class="reach" href="mailto:info@rcowealth.com"><span><b>Email</b>info@rcowealth.com</span></a>
    </div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2 style="font-size:clamp(28px,3.2vw,42px);line-height:1.1;margin-bottom:24px">While you wait.</h2>
    <div class="grid g3">
      <a class="card" style="text-decoration:none" href="life-insurance-calculator.html"><h3>Run your coverage number</h3><p>Drag the sliders and see the gap. Nothing is stored and no contact details are asked for.</p></a>
      <a class="card" style="text-decoration:none" href="types-of-life-insurance.html"><h3>Read what the products do</h3><p>All eight, with what each costs you and when it is the wrong tool.</p></a>
      <a class="card" style="text-decoration:none" href="planning.html"><h3>See the planning fees</h3><p>Flat fees from $750, listed, no discovery call needed to find out.</p></a>
    </div>
    <div class="acts" data-rv style="margin-top:34px">
      <a class="btn btn-ink" href="index.html">Back to home <span class="arr">&rarr;</span></a>
      <a class="btn-line" href="client-login.html">Client access</a>
    </div>
  </div>
</section>
"""

QUOTE = f"""
<section class="section" id="see-rates" style="padding-top:clamp(40px,5vw,72px)">
  <div class="wrap split c">
    <div>
      <h1 style="font-size:clamp(36px,4.4vw,60px);line-height:1.06">Life insurance quotes from more than 40 carriers, priced online.</h1>
      <p class="lede">Your name and email, then the health questions once. You see the same carrier pricing I see, side by side, and you can apply and e-sign in the same sitting. Nobody has to call you first, and I check every application before it goes to the carrier.</p>
      <div class="acts" style="margin-bottom:0"><a class="btn-line" href="life-insurance-calculator.html">Not sure how much? Work out the amount first</a></div>
      {reviews_strip()}
      <p style="margin:22px 0 0;font:400 14px/1.7 var(--sans);color:var(--muted)">Quoting runs through BackNine, an independent brokerage. If a policy is placed the carrier pays me a commission, which is disclosed in Form CRS and does not change your price.</p>
    </div>
    <form class="lform campaign-form" id="ratesForm"
          action="https://mac-mini.tail34488a.ts.net/" method="POST"
          data-campaign="life-insurance-quote" data-asset="life-insurance-quote.html" data-form-purpose="life-insurance-quote-rates">
      <input type="hidden" name="formName" value="life-rates-request">
      <input type="hidden" name="oid" value="00Dfn00000AW6kiEAD">
      <input type="hidden" name="retURL" value="https://rcowealth.com/your-rates.html">
      <input type="hidden" name="lead_source" value="Web">
      <input type="hidden" name="company" value="Individual / Household">
      <input type="hidden" name="00Nfn0000089jHR" value="Website">
      <label class="hp2" aria-hidden="true">Website<input name="website_url" autocomplete="off" tabindex="-1" data-honeypot="true"></label>
      <input type="hidden" name="00Nfn0000089jXZ" value="Insurance">
      <input type="hidden" name="00NbV000002pcrh" value="Yes">
      <input type="hidden" name="preferred_next_step_display" value="Life insurance quote">
      <h2 class="sub">See my rates</h2>
      <p class="lsub">Four fields. Your rates load on the next screen.</p>
      <div class="fgrid">
        <div class="fld2"><label for="qr_first_name">First name</label><input id="qr_first_name" name="first_name" autocomplete="given-name" required></div>
        <div class="fld2"><label for="qr_last_name">Last name</label><input id="qr_last_name" name="last_name" autocomplete="family-name" required></div>
        <div class="fld2"><label for="qr_email">Email</label><input id="qr_email" type="email" name="email" autocomplete="email" required></div>
        <div class="fld2"><label for="qr_phone">Phone <span style="font-weight:400;color:var(--muted)">(optional)</span></label><input id="qr_phone" type="tel" name="phone" autocomplete="tel"></div>
{FORM_CHECKS}
      </div>
      <button class="btn btn-gold" type="submit" style="width:100%;margin-top:18px">Show my rates <span class="arr">&rarr;</span></button>
      <p class="lfine">Submitting this form does not create an advisory relationship and does not obligate you to buy anything. Pricing on the next screen is an estimate, not a binding offer, and all coverage is subject to underwriting and carrier approval.</p>
    </form>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2 style="font-size:clamp(30px,3.4vw,46px);line-height:1.08;margin-bottom:28px">What happens next.</h2>
    <div class="grid g3">
      <div class="card"><h3>1. Your name and contact</h3><p>So the quote is saved to you and the quoter opens with your details already filled in. Phone is optional.</p></div>
      <div class="card"><h3>2. Health questions, then pricing</h3><p>About two minutes of questions, no exam at this stage. The carriers that can write your case show their prices side by side.</p></div>
      <div class="card"><h3>3. Apply and e-sign</h3><p>In the same sitting if you want. The carrier underwrites after that, and nothing is in force until the policy is issued and the first premium is paid.</p></div>
    </div>
    <div class="callout" style="margin-top:30px"><b>If the quoter will not load</b>
      Some office networks block it. <a href="{B9}&amp;utm_content=quote_fallback" target="_blank" rel="noopener">Open it in a new window</a>, or call 864-365-3335 and I will send pricing by hand.</div>
    <p style="margin:26px 0 0;max-width:78ch;font:400 13px/1.7 var(--sans);color:var(--muted)">Quoting and applications are processed through BackNine Insurance. Pricing shown is an estimate, not a binding offer. All coverage is subject to underwriting and carrier approval, and final rates may differ from quoted rates. Rae &amp; Co Capital receives a commission on insurance placed, a conflict of interest that is disclosed. Rae &amp; Co Capital is licensed for life insurance in South Carolina; availability elsewhere depends on licensing and carrier approval.</p>
  </div>
</section>
{faq_block("life-insurance-quote.html", "", "Questions people ask before they quote.")}
{form_section("", "Want the number checked before you buy?",
  "Tell me what coverage you already have and who depends on you. I will tell you whether it fits, including when the answer is that you do not need more.",
  lead_form("life-insurance-quote","life-insurance-quote.html","life-insurance-planning",
            "Have it checked first","Replies come from me, usually the same day.",
            "Insurance","Life insurance planning", cta="Send it over", insurance=True), cream=True)}"""
QUOTE = QUOTE.replace(" data-rv", "").replace(" data-magnetic", "")

CHECK_ITEMS = [
 ("Income replacement","What income would need to continue, for whom, and for how long?"),
 ("Debt and liquidity","What debt, taxes, estate costs or cash needs could appear at the wrong time?"),
 ("Family obligations","Dependents, education, caregiving and long-term family priorities."),
 ("Business exposure","Key-person, buy-sell, continuity and ownership transition questions."),
 ("Beneficiaries","Ownership and beneficiary designations should match the planning intent."),
 ("Policy fit","Term, permanent, employer and legacy coverage all have different jobs."),
]

CHECKLIST = f"""
<section class="section" style="padding-bottom:0">
  <div class="wrap">
    <h1 style="font-size:clamp(36px,4.4vw,60px);line-height:1.06;max-width:24ch">Before you change a policy, know what the coverage is supposed to solve.</h1>
    <p class="lede" data-rv>A useful review starts with obligations, people, ownership, beneficiaries and liquidity. Not just premium and death benefit. Replacing a policy on price alone is how people lose coverage they cannot get back.</p>
    <div class="acts" data-rv>
      <a class="btn btn-ink" data-magnetic href="#ask">Request the checklist <span class="arr">&rarr;</span></a>
      <a class="btn-line" href="types-of-life-insurance.html">Read what each product does</a>
    </div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2 style="font-size:clamp(28px,3.2vw,42px);line-height:1.1;margin-bottom:24px">The six things worth checking.</h2>
    <div class="grid g3">
      {"".join(f'<div class="card"><h3 style="font-size:21px">{t}</h3><p>{b}</p></div>' for t,b in CHECK_ITEMS)}
    </div>
    <div class="callout" data-rv style="margin-top:30px"><b>One warning worth the whole page</b>
      Do not cancel existing coverage until replacement coverage is issued and in force. Health changes, and a policy you already own may be one you could no longer qualify for.</div>
  </div>
</section>
<div id="ask"></div>
{form_section("", "Ask for the checklist, or a full protection review.",
  "I will send the checklist and, if you want, walk your existing policies through it with you. Please leave policy numbers and Social Security numbers out of the form.",
  lead_form("life-insurance-checklist","life-insurance-review-checklist.html","lead-magnet-download",
            "Request the checklist","I send it myself, usually the same day.",
            "Insurance","Life insurance planning", cta="Request the checklist", insurance=True,
            placeholder="Example: I have a 20 year term from 2015 and group cover at work, and I am not sure if it is still enough."), cream=True)}"""

SERVICE_CARDS = [
 ("Portfolio","Investment management","Portfolio structure, liquidity, allocation and risk tied to the purpose of the money.","investment-management-greenville-sc.html"),
 ("Income","Retirement planning","Withdrawal strategy, reserves, income timing, and the transition from saving to spending.","retirement-planning-greenville-sc.html"),
 ("Planning","Financial planning","Cash flow, accounts, insurance, tax exposure, family needs and business decisions organized.","financial-advisor-greenville-sc.html"),
 ("Protection","Life insurance planning","Coverage reviewed against income, debt, dependents, business exposure and legacy.","life-insurance-greenville-sc.html"),
]

SERVICES = f"""
<section class="section" style="padding-bottom:0">
  <div class="wrap">
    <h1 style="font-size:clamp(36px,4.4vw,60px);line-height:1.06;max-width:20ch">Four services, one adviser.</h1>
    <p class="lede">Investments, retirement income, financial planning and life insurance, handled by one person so the decisions agree with each other. Handled separately, they often do not.</p>
    <div class="acts" data-rv>
      <a class="btn btn-ink" data-magnetic href="contact.html">Start a conversation <span class="arr">&rarr;</span></a>
      <a class="btn-line" href="planning.html">Or buy a plan outright</a>
    </div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2 style="font-size:clamp(28px,3.2vw,42px);line-height:1.1;margin-bottom:24px">Where each one goes deeper.</h2>
    <div class="grid g2">
      {"".join(f'<a class="card" style="text-decoration:none" href="{h}"><h3>{n}</h3><p style="margin-bottom:16px">{d}</p><span class="btn-line">Open page &rarr;</span></a>' for t,n,d,h in SERVICE_CARDS)}
    </div>
  </div>
</section>
<section class="section cream">
  <div class="wrap split c">
    <div>
      <h2 style="font-size:clamp(28px,3.2vw,42px);line-height:1.1;max-width:18ch">Not sure how much coverage your family would need?</h2>
      <p class="lede" data-rv>Start with the estimate, then compare real pricing. The calculator asks for no contact information and stores nothing.</p>
      <div class="acts" data-rv>
        <a class="btn btn-ink" href="life-insurance-calculator.html">Estimate your coverage need <span class="arr">&rarr;</span></a>
        <a class="btn-line" href="/life-insurance-quote.html">Compare real quotes</a>
      </div>
    </div>
    <div class="card" data-rv>
      <h3>Need a portal?</h3>
      <p style="margin-bottom:16px">Investment and insurance account access is handled through the provider portals, not through this site.</p>
      <a class="btn-line" href="client-login.html">Go to client access &rarr;</a>
    </div>
  </div>
</section>
"""

# The paid-search landing page. Kept separate from the geo page on purpose:
# this one takes ad traffic with buying intent, so it opens on the quoter
# rather than on education.
REVIEW = f"""
<section class="section" style="padding-bottom:0">
  <div class="wrap">
    <h1 style="font-size:clamp(36px,4.4vw,60px);line-height:1.06;max-width:22ch">Have your life insurance checked against what it needs to do.</h1>
    <p class="lede" data-rv>Families, homeowners and business owners get existing policies and coverage gaps reviewed against what the money is actually for. Price it yourself in a few minutes, or have what you already own checked first.</p>
    <div class="acts" data-rv>
      <a class="btn btn-gold" data-magnetic href="/life-insurance-quote.html">Get pricing now <span class="arr">&rarr;</span></a>
      <a class="btn-line" href="life-insurance-calculator.html">Work out the amount first</a>
    </div>
    <p style="margin:26px 0 0;font:600 13px/1.6 var(--sans);color:var(--muted)" data-rv>Mortgage protection &middot; Income replacement &middot; Family obligations &middot; Business-owner risk</p>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2 style="font-size:clamp(28px,3.2vw,42px);line-height:1.1;max-width:22ch">Coverage should match the job it needs to do.</h2>
    <p class="lede" data-rv style="max-width:74ch">People usually review after a mortgage, a marriage, a new child, a business change, a debt increase, a job change or a health change. Existing policies deserve a second look before they are replaced, reduced, borrowed against or allowed to lapse.</p>
    <div class="grid g3 stagger" data-rv style="margin-top:32px">
      <div class="card"><h3>Mortgage protection</h3><p>Whether a spouse or family could keep the home, refinance, or pay the debt down if the income stopped.</p></div>
      <div class="card"><h3>Income replacement</h3><p>Survivor income, children, caregiving, education, final costs and emergency liquidity.</p></div>
      <div class="card"><h3>Owner continuity</h3><p>Key-person, buy-sell, debt, succession and business-continuity exposure.</p></div>
    </div>
  </div>
</section>
<section class="section cream">
  <div class="wrap">
    <h2 style="font-size:clamp(28px,3.2vw,42px);line-height:1.1;max-width:22ch">A focused conversation before any application.</h2>
    <div class="grid g2 stagger" data-rv style="margin-top:30px">
      <div class="card"><h3>What we establish</h3>
        <ul class="ticks"><li>What the policy actually needs to protect</li><li>Current employer, term, permanent or legacy coverage</li><li>Rough budget and how long the need lasts</li><li>Health and the likely underwriting path</li></ul></div>
      <div class="card"><h3>What you get</h3>
        <ul class="ticks"><li>A gap and overlap summary in plain language</li><li>Carrier and product fit, with the reasoning shown</li><li>Replacement cautions before you change anything</li><li>Or a clear "you do not need more", when that is the answer</li></ul></div>
    </div>
    <div class="callout" data-rv style="margin-top:28px"><b>Before you replace anything</b>
      Do not cancel existing coverage until replacement coverage is issued and in force. Health changes, and a policy you already own may be one you could no longer qualify for.</div>
  </div>
</section>
{form_section("", "Have your coverage checked.",
  "Tell me what you already have and who depends on you. Please leave policy numbers and Social Security numbers out of the form.",
  lead_form("life-insurance-protection-review","life-insurance-protection-review.html",
            "paid-search-protection-review","Request a protection review",
            "Replies come from me, usually the same day.","Insurance","Life insurance planning",
            cta="Request a review", insurance=True,
            placeholder="Example: mortgage of $280k, two kids under 10, group cover at work and a term policy I cannot find the paperwork for."))}"""

# --------------------------------------------------------- GEO LANDING PAGES
# Ported from the live site, filenames unchanged so existing links and whatever
# ranking equity exists survive the swap. These four are the ONLY pages on the
# property built to rank for "greenville sc", and the rebuild had deleted all
# four. Titles now actually carry the geo term, which the live versions did not
# ("Financial Planning | Rae & Co Capital" cannot rank for a Greenville query).
# ------------------------------------------------------- GREENVILLE PAGES
# Four local-intent pages, each written as its own page rather than one
# template with the nouns swapped (that is what shipped 2026-08-10 and it is
# the doorway-page pattern Google's helpful-content system demotes). Every
# local fact below was checked 2026-08-23: SC does not tax Social Security,
# fully exempts military retired pay (TY2022+), gives a 10-day free look on
# delivered life policies (30 by mail), and the named employers are the
# region's largest per the Upstate SC Alliance. No guaranty-association
# mention anywhere: SC law bars using it in solicitation. No fee-only, no
# performance language, no individualized tax advice.
CROSS = [("financial-advisor-greenville-sc.html","Financial planning"),
         ("investment-management-greenville-sc.html","Investment management"),
         ("retirement-planning-greenville-sc.html","Retirement planning"),
         ("life-insurance-greenville-sc.html","Life insurance")]

GEO = [
 dict(slug="life-insurance-greenville-sc.html",
  title="Life Insurance in Greenville, SC | Quote 40+ Carriers Online",
  desc="Life insurance for Greenville and Upstate South Carolina families. See real term rates across 40+ carriers in minutes, or have what you already own checked first. Veteran-owned, SC-licensed.",
  kicker="Protection planning",
  h1="Life insurance for Greenville families, priced from more than 40 carriers.",
  lede="Most people here are covered through work for one or two years of salary, and most mortgages are bigger than that. Price the right amount yourself in a few minutes, or have what you already own checked first.",
  deep="life-insurance-quote.html", deep_cta="See my rates",
  alt="life-insurance-calculator.html", alt_cta="Run the coverage numbers",
  helps=["Existing policies and employer coverage","New term and permanent coverage needs",
         "Income replacement and debt exposure","Dependents, education, and family obligations",
         "Business-owner, buy-sell, or key-person risk",
         "Carrier fit, underwriting path, ownership, beneficiaries and estate coordination"],
  leave=["A coverage strategy tied to the financial plan","A gap and overlap summary",
         "Carrier, underwriting and application next steps when new coverage makes sense",
         "Replacement considerations before changing anything you already own"],
  sections=[
   dict(kicker="Greenville, specifically", h2="Why Upstate families usually have less coverage than they think.",
    paras=[
     "Most people I talk to in Greenville have life insurance through work and assume that box is checked. Prisma Health, Michelin's North American headquarters, GE's turbine plant, Bon Secours St. Francis, the school district, BMW up the interstate in Spartanburg: the big employers here all offer group life. It is usually one or two times salary, sometimes with a cap, and it is the least portable thing you own. It ends when you leave, and people change jobs.",
     "The second pattern is the mortgage. Greenville County has grown fast and home prices have followed. A household that bought in Simpsonville, Greer, Taylors or Travelers Rest in the last few years often carries a loan that is bigger than all of its group coverage combined. Paying that off is usually the first line in the math, before anyone talks about replacing income.",
     "The third is the small business. A lot of Upstate income comes from a shop, a practice or a trade with one or two owners. If one of them dies, the bank loan does not, and the surviving partner suddenly owns half of a business with the family of someone who is gone. That is where coverage comes in, before anyone talks about a portfolio.",
    ],
    cards=[("Through work","One to two times salary","Ends when the job does. Cannot be taken with you at the group price. Check the real number on your benefits summary, not the number you remember."),
           ("The house","Mortgage first","For most families the loan balance is the largest single obligation. Clear it in the math before you size the income piece."),
           ("The business","Partners and loans","Buy-sell funding and key-person cover are cheap compared with what happens without them. Most owners have neither.")]),
   dict(kicker="How the number works", h2="Three lines of arithmetic, then a quote.", cream=True,
    paras=[
     "Add up what would have to be paid off: the mortgage, car loans, anything with your name on it. Add the years of income your household would need, until the kids are grown or the house is paid, whichever is longer. Add what you want set aside for school. Subtract savings and the coverage you already have. The <a href=\"life-insurance-calculator.html\">coverage calculator</a> does this in about a minute and does not ask for your name.",
     "Then price it. In August 2026 a healthy 35-year-old non-smoker running a $500,000, 20-year term quote through our tool saw starting rates around $25 a month. Your number will differ with age, health, tobacco use, the amount, the term and the carrier, and a quote is an estimate rather than an offer. The point is that for most Greenville families the cost of closing the gap is a fraction of what they assume, and you can see your own range in two minutes without a phone call.",
     "If what comes back is higher than you expected, that is information too. Health, age and tobacco move the price a lot, and there are carriers that specialize in cases others rate up. That is the reason the quote runs across 40+ of them instead of one shelf.",
    ]),
   dict(kicker="South Carolina rules worth knowing", h2="What the state gives you, and what it does not.",
    paras=[
     "Policies delivered in South Carolina come with a free-look period, commonly 10 days from delivery and longer for some policies sold by mail, in which you can return the policy for a refund of premium. The exact window is printed in the policy. Read the policy in that window and send it back if it is not what you were told.",
     "Beneficiary designations generally control who receives a life insurance payout, regardless of what a will says. After a marriage, divorce, birth or death in the family, the designation is the first document to check. That is general information, not legal advice; an attorney can confirm how it applies to you.",
     "Rae &amp; Co Capital is licensed in South Carolina for life, accident and health insurance. Coverage is placed through BackNine Insurance across 40+ carriers, the carrier pays a commission when a policy issues, and that conflict of interest is disclosed. It is also why the advice here starts with whether you need coverage at all.",
    ]),
   dict(kicker="Who this is for", h2="Buy it if this is you. Skip it if it is not.", cream=True,
    cards=[("Buy it","A mortgage, kids, or a spouse who depends on your income","Term, sized by the calculator, bought while you are young and healthy. This is most of the Upstate families I meet."),
           ("Buy it","A business partner, a business loan, or a key employee","Buy-sell or key-person coverage, owned and structured so the money lands where the agreement says."),
           ("Buy it","Leaving the military","SGLI ends 120 days after separation. Compare VGLI against private term before the window closes. For healthy people in their 20s and 30s, private term is often cheaper for the same amount."),
           ("Skip it","No debt, no dependents, and nobody relying on your paycheck","You may need nothing yet, and I will tell you that on the first call rather than quote you anyway."),
           ("Skip it","You already own a term policy for the amount the calculator shows","Keep it. Review the beneficiary and move on. Replacing a policy you own is rarely the right move and never the first one."),
           ("Wait","You want permanent coverage as an investment","Read the <a href=\"types-of-life-insurance.html\">types page</a> first. Term almost always comes first, and permanent coverage is for specific reasons, not for growth.")]),
  ],
  faq_kicker="Questions people ask", faq_h2="Life insurance in Greenville, answered plainly.",
  campaign="life-insurance-family-protection", interest="Insurance", step="Life insurance planning",
  insurance=True,
  placeholder="Example: I have 2x salary through Prisma, a $340,000 mortgage and two kids under 10. Is that enough?"),

 dict(slug="financial-advisor-greenville-sc.html",
  title="Financial Advisor in Greenville, SC | Veteran-Owned Fiduciary",
  desc="A Series 65 fiduciary financial advisor in Greenville, South Carolina. Flat-fee planning from $750, published prices, virtual meetings. Investments, insurance, retirement and taxes decided in one order.",
  kicker="Financial planning",
  h1="A financial adviser in Greenville who publishes the price.",
  lede="Flat-fee planning at $750, $2,000 or $3,000. Investment management at 1% a year with planning included. Life insurance placed on commission, disclosed. All of it is printed here before the first call.",
  deep="planning.html", deep_cta="See flat-fee planning",
  alt="wealth.html#tool", alt_cta="Check your retirement number",
  helps=["Cash flow, savings, and debt decisions","Investment and retirement account structure",
         "Insurance and protection gaps","Business-owner or family obligations",
         "Estate, beneficiary, tax, and liquidity coordination points"],
  leave=["A clean decision map","A practical action sequence, ranked","Ongoing review as life changes"],
  sections=[
   dict(kicker="What the title means here", h2="Three different jobs share the words \"financial advisor.\"",
    paras=[
     "Search the phrase in Greenville and you get the branch offices on Main Street, the national directories, and a long list of people with the same title. Many of them are good at what they do. But the title covers three different jobs, and the difference shows up in how you pay. A broker is paid on what you buy. An insurance agent is paid by the carrier on what you are sold. An investment adviser representative is paid by you and owes you a fiduciary duty.",
     "I hold the Series 65 and act as an investment adviser representative, so for advice I am the third kind. I am also licensed for life, accident and health insurance in South Carolina, and when a policy is placed through the firm a carrier commission is paid. I tell you which role I am in and how I am being paid every time, and it is written in the <a href=\"form-crs.html\">Form CRS</a> and <a href=\"disclosures.html\">disclosures</a>, not just here.",
     "The practical test for anyone you are considering is simple. Ask what it costs before the second meeting. If you cannot get a number, you have learned something.",
    ]),
   dict(kicker="How I am paid", h2="Published, in one paragraph.", cream=True,
    paras=[
     "Flat-fee planning is $750, $2,000 or $3,000, one time, agreed in writing before any work begins and completed within six months. Investment management is 1% per year of the assets I manage, with planning included, so nobody pays both. Insurance is never required, and when it is placed through the firm the carrier pays a commission, which is disclosed. There is no hourly rate, no retainer, and no discovery call you have to pass before you are allowed to see a price. The prices are on the <a href=\"planning.html\">planning page</a> and you can buy one tonight.",
    ]),
   dict(kicker="Who I work with in the Upstate", h2="Life stages, not net worth.",
    paras=[
     "The households that get the most out of planning are usually at a turn. A first house in Simpsonville or Greer and the question of how much insurance the mortgage needs. A new baby and a 529 nobody has opened. A job change out of Prisma, Michelin, GE or BMW with a 401(k) decision attached. A Marine or soldier coming off active duty with SGLI ending and a TSP nobody explained. A small business in Mauldin or Easley that is finally profitable and has no plan for the owner's own retirement.",
     "The firm is virtual by design, which is why it works across Greenville, Spartanburg, Anderson, Pickens and the rest of South Carolina without anyone driving to an office. Meetings are by Zoom or phone, documents move securely, and everything you decide is written down so you can explain it to your spouse without me in the room.",
    ],
    cards=[("First house","Mortgage, insurance, cash reserve","The order matters more than the products. Protection first, then the reserve, then the rest."),
           ("New parents","529, term life, beneficiaries","Three decisions that take an afternoon and get put off for years."),
           ("Job change","401(k), benefits, group life","Four options for the old plan and a group life policy that just ended. Decide before the default decides for you."),
           ("Leaving service","TSP, SGLI to VGLI, SC tax treatment","South Carolina exempts military retired pay from state income tax. That changes the math on where to retire and what to draw first."),
           ("Business owner","Entity, retirement plan, buy-sell","Profitable is not the same as planned. The owner is usually the last person on the payroll with a retirement account."),
           ("Pre-retirement","Income, Social Security, withdrawals","The five years on either side of the date are where small mistakes get expensive. See the <a href=\"retirement-planning-greenville-sc.html\">retirement page</a>.")]),
   dict(kicker="The order of operations", h2="What gets decided first, and why.", cream=True,
    paras=[
     "Protection comes first because a portfolio does not survive an uninsured disaster. Then the cash reserve, sized to your actual job risk rather than a rule of thumb. Then high-cost debt, ranked by real rates against what the same dollars could earn. Then the tax-advantaged accounts in the order that fits your bracket: employer match, Roth or traditional, HSA if you have one. Then taxable investing. Then the estate basics, which for most households means beneficiaries, titling, a will and powers of attorney, not a trust.",
     "That sequence is the whole product. It is why a $750 plan gives you answers that are specific to you, which reading cannot. The information was never secret. Someone finally put it in an order and attached your numbers to it.",
    ]),
   dict(kicker="The first call", h2="Thirty minutes, no pitch, and you leave with a decision.",
    paras=[
     "Bring your rough numbers: income, what you owe, what you have saved, what insurance you carry through work, and the one or two decisions you are stuck on. No statements. I will tell you which plan fits, or that you do not need one yet, and I give that second answer often. If you would rather skip the call, <a href=\"planning.html\">buy the plan</a> and the discovery meeting is part of the work.",
    ]),
  ],
  faq_kicker="Questions people ask", faq_h2="Hiring a financial advisor in Greenville, answered plainly.",
  campaign="financial-advisor-greenville-sc", interest="Not sure", step="Focused intro call",
  insurance=False,
  placeholder="Example: we just bought in Greer, have a baby on the way, and have never talked to anyone about any of this."),

 dict(slug="retirement-planning-greenville-sc.html",
  title="Retirement Planning in Greenville, SC | Rae &amp; Co Capital",
  desc="Retirement income planning for Greenville and Upstate South Carolina. Withdrawal order, Social Security timing, SC tax treatment of retirement income and survivor income, decided before the paycheck stops.",
  kicker="Retirement planning",
  h1="Retirement income planning in Greenville, decided before the paycheck stops.",
  lede="Which account to draw from first, when to take Social Security, how much cash to hold, and what South Carolina does and does not tax. Most of these get locked in early, so they are worth deciding on purpose.",
  deep="wealth.html#tool", deep_cta="Check your retirement number",
  alt="planning.html", alt_cta="See flat-fee planning",
  helps=["Income sources and expected spending","Withdrawal sequencing and reserve strategy",
         "Portfolio risk during the retirement transition","Survivor needs and legacy considerations",
         "Flexibility for health, family, and market changes"],
  leave=["A retirement income map","A liquidity and reserve framework",
         "A decision list before the paycheck changes"],
  sections=[
   dict(kicker="Retiring in South Carolina", h2="Why people retire to the Upstate, and what it changes in the plan.",
    paras=[
     "South Carolina does not tax Social Security benefits. It fully exempts military retirement pay from state income tax. Pension, 401(k) and IRA withdrawals are taxable, but there is a retirement income deduction and a further deduction once you turn 65, and owner-occupied property tax here is low by national standards. Those are the reasons the Upstate keeps showing up on retirement lists, and they are also the reason the withdrawal order here is different from the one a national calculator assumes.",
     "None of that is individualized tax advice. Your tax preparer can tell you exactly what applies to your return. What the plan does is put the pieces in an order that uses them: which account to draw first, when to convert, when to claim, and how much of each year's income should come from where.",
    ]),
   dict(kicker="Five decisions that get locked in early", h2="Most of the damage is done before the first withdrawal.", cream=True,
    cards=[("Social Security","62, full retirement age, or 70","Claiming early gives a smaller check for longer. Waiting grows it each year until 70. Health, work, a spouse's record and what else you can draw on all move the answer."),
           ("Withdrawal order","Taxable, traditional, Roth","Which account pays for each year is a tax decision that compounds for decades. Getting the order right matters as much as which fund you pick."),
           ("The reserve","How many years in cash","Enough that a bad first few years in the market never forces a sale at the bottom. Too much and it quietly costs you. The number is personal."),
           ("Survivor income","What happens to the second person","Pension survivor options, Social Security survivor rules and life insurance all interact. Decide it once, on purpose, before the election is irrevocable."),
           ("Risk in the first five years","Sequence risk is the one that matters","The same average return in a different order produces a different retirement. The plan sizes risk to the date, not to a questionnaire."),
           ("Health and long-term care","The cost nobody budgets","Medicare timing, supplement choices and whether to insure long-term care or self-fund it belong in the plan, not in a panic at 72.")]),
   dict(kicker="Leaving a big Upstate employer", h2="The 401(k) decision, and the conflict in it.",
    paras=[
     "A lot of Greenville retirements start with a separation from Prisma Health, Michelin, GE, Bon Secours, BMW, Fluor or the school district, and a 401(k) or 403(b) that suddenly needs a decision. You generally have four options: leave it where it is, move it into a new employer's plan, roll it to an IRA, or cash it out. Each has different costs, investment menus, creditor protection and tax consequences, and for some people the old plan is the best deal available.",
     "Here is the conflict, stated plainly. If you roll it into an account I manage, I am paid 1% a year. That is why the leave-it-where-it-is math comes first, in writing, before anything moves. If your plan offers a pension or a lump sum, that election is usually irrevocable and deserves the same treatment.",
    ]),
   dict(kicker="Military retirement", h2="Retired pay, TSP, SBP, and the SGLI clock.", cream=True,
    paras=[
     "I am a Marine Corps veteran and the firm started with military families. South Carolina's full exemption of military retired pay changes the picture for anyone weighing where to live after service. The TSP is one of the lowest-cost retirement accounts in the country and there is often no reason to move it. The Survivor Benefit Plan election and what replaces SGLI after the 120-day window are the two decisions that most often get made by default, and both are hard to undo. They belong in the plan before the retirement ceremony, not after.",
    ]),
   dict(kicker="Start with the number", h2="A minute with the tool, then a real plan.",
    paras=[
     "The <a href=\"wealth.html#tool\">retirement income check</a> on the wealth page asks for your age, what you have saved, what you add each month and the growth rate you are willing to assume, and shows whether that adds up to the income you want at the age you pick. The growth rate is yours to set because nobody can promise one. When the answer is close, or when the real question is the order of withdrawals rather than the total, that is when a written plan earns its fee. Planning is a flat fee of $750, $2,000 or $3,000 on its own, and it is included if I manage the money.",
    ]),
  ],
  faq_kicker="Questions people ask", faq_h2="Retirement planning in Greenville, answered plainly.",
  campaign="retirement-planning-greenville-sc", interest="Investments", step="Portfolio or retirement review",
  insurance=False,
  placeholder="Example: I am 58, leaving Michelin in two years with a 401(k) and a pension option, and I do not know which to take."),

 dict(slug="investment-management-greenville-sc.html",
  title="Investment Management in Greenville, SC | Rae &amp; Co Capital",
  desc="Fiduciary investment management in Greenville, South Carolina. 1% per year, planning included, assets held at Charles Schwab in your name. Allocation, taxes and withdrawals run as one decision.",
  kicker="Investment management",
  h1="Investment management in Greenville, at Schwab, in your name.",
  lede="1% a year on the assets I manage, planning included, with a $750 annual minimum. The work is the allocation, the taxes and the withdrawals, run as one decision instead of three.",
  deep="wealth.html", deep_cta="See how management works",
  alt="wealth.html#tool", alt_cta="Check your retirement number",
  helps=["Current allocation and account structure","Risk exposure and concentration",
         "Liquidity needs and time horizon","Tax-sensitive investment decisions",
         "Rebalancing and ongoing review cadence"],
  leave=["A clearer investment policy","An implementation plan",
         "A review rhythm tied to life changes, not market noise"],
  sections=[
   dict(kicker="What 1% actually buys", h2="One fee, the whole job.",
    paras=[
     "Management is 1% per year of the assets I manage, billed quarterly, with a $750 annual minimum, and financial planning is included. On $300,000 that is $3,000 a year. For that you get the allocation, rebalancing on a schedule, tax-aware placement across taxable and retirement accounts, the withdrawal order once you are drawing, and one person who built the plan answering the phone. Fund expense ratios and any custodian charges are separate and shown to you. There are no commissions on managed accounts.",
     "If the balance is small enough that the $750 minimum makes the fee a poor deal, I will tell you to buy a <a href=\"planning.html\">flat-fee plan</a> and invest it yourself. That is a worse outcome for me and the right one for you, and it is in the Form ADV.",
    ]),
   dict(kicker="Where the money sits", h2="Charles Schwab, in your name, visible any time.", cream=True,
    paras=[
     "Client assets are held at Charles Schwab in accounts titled to you. I never take custody. You log in to Schwab Alliance and see every holding and every transaction, Schwab sends its own statements, and if you ever decide to leave, the account goes with you because it was always yours. That arrangement is the minimum you should accept from anyone managing your money.",
    ]),
   dict(kicker="How a portfolio gets built", h2="By the plan, not by the news.",
    paras=[
     "The allocation comes from the plan: when you need the money, how much of it, and how much of a bad year you can sit through without changing course. It is built from low-cost, diversified funds, written into an investment policy you keep, and rebalanced on a schedule rather than on a feeling. There is no stock picking and no promise of beating anything. Investing involves risk, including loss of principal, and anyone promising otherwise is selling something.",
     "The part that usually matters more than the funds is the behavior around them. I went and got a master's in psychology because I kept watching capable people know the right answer and not act on it, and most of the lost money I have seen in fifteen years was lost by selling after a drop or buying after a run. A large part of the fee is paying for someone whose job is to keep that from happening to you.",
    ]),
   dict(kicker="Upstate balance sheets", h2="The situations that come up most around Greenville.", cream=True,
    cards=[("Concentration","Too much in one company","If a meaningful share of your net worth is your employer's stock, or any single company, that is the first conversation, and unwinding it is a tax question as much as a risk one."),
           ("Old plans","The 401(k) you left at a previous employer","Four options, each with different costs and protections. Rolling it to me pays me 1%, so you see the leave-it math first."),
           ("Real estate heavy","A rental or two and not much else liquid","Common in the Upstate. The plan works out what the portfolio needs to do that the property cannot, and how much cash that requires."),
           ("Inherited accounts","An IRA with a ten-year clock","Inherited IRAs have withdrawal rules that can push income into high brackets if ignored. Sequencing them is planning, and it is included."),
           ("Taxable and retirement side by side","Which fund goes where","Bonds, stocks and funds that throw off income belong in different account types. Placement is a detail most portfolios skip, and it is one of the few that costs nothing to get right."),
           ("Drawing down","Turning a balance into a paycheck","The withdrawal order, the reserve and the Social Security date are one decision. See the <a href=\"retirement-planning-greenville-sc.html\">retirement page</a>.")]),
   dict(kicker="When not to hire me", h2="Three honest reasons to keep doing it yourself.",
    paras=[
     "If you already run a disciplined, low-cost portfolio and do not touch it when the market drops, you probably need a plan, not a manager. If the balance is small, the minimum fee makes me a poor deal. If what you want is someone to trade, I am the wrong person. In all three cases the <a href=\"planning.html\">flat-fee plan</a> is the better buy, and I would rather say so now than charge you for a year and have you work it out.",
    ]),
  ],
  faq_kicker="Questions people ask", faq_h2="Investment management in Greenville, answered plainly.",
  campaign="investment-management-greenville-sc", interest="Investments", step="Portfolio or retirement review",
  insurance=False,
  placeholder="Example: about $400k across a 401k and a rollover IRA, a lot of it in one stock, retiring in roughly eight years."),
]

# ------------------------------------------------------------ TOWN PAGES
# 2026-11-03. The competitor scan found that out-of-state agencies hold the
# Greenville life-insurance results with one page per Upstate town, while the
# firm, based in Mauldin, had no Mauldin page. Each town page carries its own
# local copy and FAQ so it is not a nouns-swapped doorway. Shared pieces are
# the lists and the lead form, which are navigation rather than content.
TOWN_HELPS = ["Existing policies and employer group coverage","New term and permanent coverage needs",
              "Income replacement, mortgage and debt exposure","Dependents, education and family obligations",
              "Business-owner, buy-sell or key-person risk",
              "Carrier fit, underwriting path, ownership and beneficiaries"]
TOWN_LEAVE = ["A coverage number tied to your actual obligations","A gap and overlap summary",
              "Carrier, underwriting and application next steps when new coverage makes sense",
              "A plain answer when you already have enough"]

def town_life(town, slug, title, desc, h1, lede, sections, faqs, placeholder, campaign):
    FAQS[slug] = faqs
    GEO_SERVICE[slug] = ("Life insurance planning", "Life insurance")
    GEO_CITY[slug] = town
    return dict(slug=slug, title=title, desc=desc, kicker="Protection planning", h1=h1, lede=lede,
      deep="life-insurance-quote.html", deep_cta="See my rates",
      alt="life-insurance-calculator.html", alt_cta="Run the coverage numbers",
      helps=TOWN_HELPS, leave=TOWN_LEAVE, sections=sections,
      faq_kicker="Questions people ask", faq_h2=f"Life insurance in {town}, answered plainly.",
      campaign=campaign, interest="Insurance", step="Life insurance planning", insurance=True,
      placeholder=placeholder)

GEO += [
 town_life("Mauldin", "life-insurance-mauldin-sc.html",
  "Life Insurance in Mauldin, SC | Local Adviser, 40+ Carriers",
  "Life insurance for Mauldin, SC families from an adviser who lives in Mauldin. Price term coverage across 40+ carriers online in minutes, or have what you already own checked first.",
  "Life insurance in Mauldin, from someone who lives here.",
  "I live in Mauldin and run the firm from here. Most families on this side of the county have one or two years of salary through work and a mortgage that is bigger than that. Price the right amount yourself in a few minutes, or have what you already own checked first.",
  [dict(h2="Mauldin, specifically.",
    paras=[
     "Mauldin is a commuter town. Most of the household income here is earned somewhere else: Prisma Health and the downtown offices up Laurens Road, the BMW plant and its suppliers out I-385 and I-85, Michelin, GE, the school district. That matters for insurance because almost all of it comes with group life, and group life is sized by the employer, not by your mortgage. One or two times salary is the normal number. It ends the day you leave, and people on this side of the county change jobs often.",
     "The second thing is the houses. Mauldin was an affordable in-between for a long time, and the subdivisions off Butler Road, Bethel Road and Fork Shoals filled with families who bought in the last ten years. Prices followed Greenville County up. A household that bought here in 2021 or later often carries a loan that is larger than every group policy in the house combined. Clearing that loan is the first line of the arithmetic, before anyone talks about replacing income.",
     "I am ten minutes from most of Mauldin. Meetings still happen by phone or Zoom, because that is faster for everyone and because the quote tool does the part that used to need a kitchen-table visit.",
    ],
    cards=[("Through work","One to two times salary","Check the real number on your benefits summary. Supplemental group coverage is often priced per year of age and gets expensive in your forties."),
           ("The house","The mortgage first","For most Mauldin families the loan balance is the single largest obligation. Size it in the calculator before the income piece."),
           ("The commute","Income earned elsewhere","If the paycheck comes from a plant or a hospital system, the group policy follows the job. Your own term policy follows you.")]),
   dict(h2="Three lines of arithmetic, then a quote.", cream=True,
    paras=[
     "Add what would have to be paid off: the mortgage, the cars, anything with your name on it. Add the years of income your household would need, until the kids are grown or the house is paid, whichever comes later. Add what you want set aside for school. Subtract savings and the coverage you already have. The <a href=\"life-insurance-calculator.html\">coverage calculator</a> does this in about a minute and asks for no name.",
     "Then price it. The ZIP code does not move the price. Age, health, tobacco, the amount and the term do, and so does the carrier, which is why the quote runs across more than 40 of them instead of one company's shelf. A quote is an estimate, not an offer, and nothing is in force until a policy is issued and paid.",
    ]),
  ],
  [("How much does term life insurance cost in Mauldin, SC?",
    "The same as anywhere else in South Carolina. Carriers price on age, health, tobacco use, the amount and the term length, not the town. In August 2026 a healthy 35-year-old non-smoker running a $500,000, 20-year term quote through our tool saw starting rates around $25 a month. Your number will differ, and a quote is an estimate rather than an offer. <a href=\"life-insurance-quote.html\">Run your own</a> and you will see the real range in about two minutes."),
   ("Do you have an office in Mauldin?",
    "No office, but I live in Mauldin and the firm is based here. Meetings are by phone or Zoom, which is faster for working parents than a drive and a waiting room."),
   ("Is the life insurance through my employer enough?",
    "Usually not on its own. Group plans at the big Upstate employers pay one or two times salary, sometimes capped, and the coverage ends when the job does. Compare that number to your mortgage plus the years of income your family would need. The <a href=\"life-insurance-calculator.html\">calculator</a> does the arithmetic without asking for your name."),
   ("Do I need a medical exam?",
    "Often not. Many carriers use accelerated underwriting for healthy applicants under a certain age and amount, which means health questions and a records check instead of a paramedical exam. Larger amounts, older ages and some health histories still get one. The quoter shows which path each carrier offers before you apply."),
  ],
  "Example: we live off Butler Road, I have 2x salary through work, the mortgage is $310,000 and we have a toddler.",
  "life-insurance-mauldin-sc"),

 town_life("Simpsonville", "life-insurance-simpsonville-sc.html",
  "Life Insurance in Simpsonville, SC | Term Quotes, 40+ Carriers",
  "Life insurance for Simpsonville and Five Forks families. New house, new baby, group coverage that does not cover the mortgage. See real term rates across 40+ carriers online, no call required.",
  "Life insurance for Simpsonville families, sized to a new house and a new baby.",
  "Simpsonville is where Greenville County's young families moved. New construction off Fairview Road and Five Forks, a baby on the way, and a group life policy at work that was never sized for any of it. Price the right amount yourself in a few minutes.",
  [dict(h2="Simpsonville, specifically.",
    paras=[
     "Simpsonville has been one of the fastest-growing towns in the state for a decade, and the growth is families. The subdivisions off Fairview Road, Harrison Bridge Road and out toward Five Forks are full of households that bought their first or second house in the last few years, often new construction, often with a thirty-year loan that started large. Heritage Park on a Saturday is the whole customer base of this page.",
     "The pattern I see most is one working spouse with group life through Prisma, Michelin, BMW or a downtown employer, and a second spouse with none, or with a stay-at-home role that has no policy at all. The group policy covers one or two years of salary. The mortgage is six or seven. And the parent at home has no coverage, even though replacing what they do costs real money every month.",
     "Both adults need a number, and the number is usually bigger on the house than on the paycheck. The calculator sizes each of you separately. Term coverage bought in your early thirties, while you are healthy, is the cheapest it will ever be, and that is the whole reason to do it this year rather than after the next move.",
    ],
    cards=[("New construction","A loan that started big","Thirty years at a high balance means the payoff line in the arithmetic is the one that matters for a long time."),
           ("Two parents","Two policies, two numbers","The parent at home needs coverage too. Childcare, housekeeping and the second income you would lose while rebuilding all cost money."),
           ("Hillcrest and the school district","Group life, sized by HR","One or two times salary, ending at separation. Check the benefits summary rather than the number you remember.")]),
   dict(h2="How the number works, then a quote.", cream=True,
    paras=[
     "Mortgage balance, plus the years of income the household would need, plus what you want set aside for school, minus savings and the coverage you already have. That is the <a href=\"life-insurance-calculator.html\">coverage calculator</a>, and it asks for no name. Then run the quote. It shows the same carrier pricing I see, side by side, and you can apply and e-sign in one sitting. A quote is an estimate, not an offer, and nothing is in force until the policy is issued and the first premium is paid.",
    ]),
  ],
  [("We just bought in Simpsonville and have a baby coming. Where do we start?",
    "With the number, not the product. Add the mortgage balance to the years of income your family would need, add what you want set aside for school, and subtract savings and the group coverage you already have. The <a href=\"life-insurance-calculator.html\">calculator</a> does it in a minute. Then price term for that amount for each parent. Most Simpsonville couples I talk to are done in an evening."),
   ("Does a stay-at-home parent need life insurance?",
    "Yes, in most households. Replacing the childcare, the school runs and the household work costs real money every month, and the working parent would have to pay for it while also earning. A term policy on the parent at home is usually inexpensive and it is the one most families skip."),
   ("Should we open a 529 or buy life insurance first?",
    "Protection first, then the 529. A 529 with five years of contributions does nothing for a family that loses an income tomorrow. Term coverage sized to the mortgage and the income gap is the floor; the 529 goes on top of it. Both can be done the same month. That is general education, not individual advice."),
   ("Do you come to Simpsonville?",
    "The firm is in Mauldin, ten minutes up Fairview Road. Meetings are by phone or Zoom because that is what works around nap time and shift schedules, and the quote tool does the part that used to need a visit."),
  ],
  "Example: we closed on a new build in Five Forks in March, baby due in January, and my wife has no coverage at all.",
  "life-insurance-simpsonville-sc"),

 town_life("Greer", "life-insurance-greer-sc.html",
  "Life Insurance in Greer, SC | For BMW and Plant Families",
  "Life insurance for Greer, SC households whose income comes from BMW, the suppliers, GSP or the hospital. Group life follows the job. See term rates across 40+ carriers online in minutes.",
  "Life insurance in Greer, where the paycheck comes from the plant.",
  "A lot of Greer runs on manufacturing wages: BMW, the supplier parks along I-85, the airport, the inland port, the hospital on Memorial Drive. Those jobs come with group life sized by the employer. Overtime, shift premiums and the mortgage on the house in Riverside are not in that number.",
  [dict(h2="Greer, specifically.",
    paras=[
     "Greer's income is unusual for the Upstate. A large share of households earn from BMW Manufacturing or one of the dozens of suppliers that grew up around it, from GSP and the inland port, from Prisma Health Greer Memorial, or from the trades that serve all of them. Those are good wages, and a lot of them are hourly with overtime and shift differentials. Group life insurance is almost always a multiple of base salary. The overtime that pays the mortgage is not in it.",
     "Plant work also means the coverage is tied to the badge. Change employers, move from a supplier to the plant, take a buyout, get hurt and go on long-term disability, and the group policy either ends or converts at a price that climbs every year. Supplemental group coverage is usually priced in five-year age bands and gets noticeably more expensive in your forties, exactly when the mortgage and the kids are at their peak.",
     "A term policy you own does none of that. It is priced once, at the age and health you have now, and it follows you to the next job, the next plant or the next town. For most Greer households the right structure is a personal term policy sized to the mortgage and the income gap, with the free group coverage as a bonus rather than the plan.",
    ],
    cards=[("Base salary only","What group life is built on","Overtime and shift premiums do not count toward the group benefit. Size your own coverage on what the household actually spends."),
           ("Tied to the badge","Ends or converts at separation","A buyout, a transfer to a supplier or a disability claim can end the group policy at the worst time."),
           ("Priced once","Your own term policy","Locked at today's age and health, portable, and usually cheaper than supplemental group coverage past forty.")]),
   dict(h2="Size it, then price it.", cream=True,
    paras=[
     "Mortgage, car loans and any business debt, plus the years of household spending your family would need to cover, plus what you want set aside for school, minus savings and the group coverage you can count on. The <a href=\"life-insurance-calculator.html\">calculator</a> does it without asking your name. Then run the <a href=\"life-insurance-quote.html\">quote</a>: more than 40 carriers priced side by side, apply and e-sign in one sitting if you want. Shift workers like that nobody has to call them at ten in the morning. A quote is an estimate, not an offer, and coverage is subject to underwriting.",
    ]),
  ],
  [("Is the group life insurance at BMW or a supplier enough?",
    "It is a good start and almost never the whole answer. Group plans pay a multiple of base salary, not of what the household actually earns with overtime, and the coverage ends or converts at a higher price when you leave. Compare the group number to your mortgage plus the years of income your family would need. The <a href=\"life-insurance-calculator.html\">calculator</a> does the arithmetic in a minute."),
   ("I work rotating shifts. Can I do this without a daytime phone call?",
    "Yes. The quote tool runs any hour, shows real carrier pricing, and lets you apply and e-sign in the same sitting. I review every application before it goes to the carrier. If you want to talk, call 864-365-3335 and we will find a time that fits the rotation."),
   ("Should I buy supplemental coverage through work or my own policy?",
    "Price both. Supplemental group life is convenient and needs no exam, but it is usually priced in age bands that step up every five years and it ends when the job does. A personal term policy is priced once at today's age and health and comes with you. For a healthy worker under about 45, the personal policy is often cheaper for the same amount. The quote shows you the number for your situation."),
   ("Does an injury or disability claim affect my group life?",
    "It can. Some group plans continue coverage during an approved disability and some do not, and conversion windows are short. Read the certificate, or send it to me and I will tell you what it says. Disability income insurance is a separate question and the <a href=\"protection.html\">insurance page</a> covers it."),
  ],
  "Example: I am on second shift at a supplier near the plant, 1x salary through work, and we just bought in Riverside.",
  "life-insurance-greer-sc"),

 town_life("Taylors", "life-insurance-taylors-sc.html",
  "Life Insurance in Taylors, SC | Review or Replace an Old Policy",
  "Life insurance for Taylors and Eastside Greenville families. Have an old whole-life or group policy reviewed before you change anything, or price new term coverage across 40+ carriers online.",
  "Life insurance in Taylors, including the policy your parents bought you.",
  "Taylors is older neighborhoods and newer ones side by side, and the insurance question here is as often about a policy somebody already owns as about a new one. Have it reviewed before you change anything, or price new coverage yourself in a few minutes.",
  [dict(h2="Taylors, specifically.",
    paras=[
     "Taylors grew up around the mill and along Wade Hampton Boulevard, and a lot of households here have been in the same house, or the same family, for decades. The newer subdivisions out toward Brushy Creek and the Eastside have filled in around them. That mix shows up in the insurance conversations. Younger families need the mortgage covered. Longer-tenured ones are holding a small whole-life policy a parent bought thirty years ago, a group certificate from a job that ended, or a policy on a spouse that was sized for a house that is now paid off.",
     "The first rule with an existing policy is do not cancel it to buy a new one until the new one is issued and in force. The second is that replacing a policy is rarely the right move and never the first one. A whole-life policy from 1995 may have cash value, a paid-up option or a guaranteed rate that no new policy will match. A term policy that still has ten years to run at a price set when you were 35 is not something to give up lightly.",
     "What usually needs doing is the review: who owns it, who the beneficiary is, whether the amount still fits the obligations, and whether a gap has opened since the kids and the mortgage arrived. The <a href=\"life-insurance-review-checklist.html\">review checklist</a> walks the six things to check. Send me the policy pages and I will tell you what it says and what, if anything, to do.",
    ],
    cards=[("The old policy","Review before you replace","Cash value, paid-up options and guaranteed rates do not come back once a policy is surrendered."),
           ("Beneficiaries","The document that controls the payout","After a marriage, divorce, birth or death, the designation is the first thing to check, before the will."),
           ("The gap","New obligations, old coverage","A policy sized for a 1998 mortgage does not cover a 2024 one. The calculator shows the difference.")]),
   dict(h2="If new coverage is the answer, price it here.", cream=True,
    paras=[
     "Add the mortgage and other debt, the years of income your household would need, and anything you want set aside for school. Subtract savings and the coverage you already own and intend to keep. The <a href=\"life-insurance-calculator.html\">calculator</a> does it in a minute with no name required. Then run the <a href=\"life-insurance-quote.html\">quote</a> across more than 40 carriers. Health and age move the price more than anything else, and there are carriers that specialize in cases others rate up, which is why the quote runs across all of them. A quote is an estimate, not an offer.",
    ]),
  ],
  [("I have a whole-life policy my parents bought me. Should I keep it?",
    "Usually yes, at least until someone has read it. Older whole-life policies often carry guaranteed rates, paid-up options or cash value that a new policy cannot match. The question is whether the amount still fits your obligations, not whether the product is fashionable. Send me the policy pages and I will tell you what it says. Never cancel a policy to buy a new one until the new one is issued and in force."),
   ("Should I replace my current life insurance with a cheaper one?",
    "Rarely, and never as the first step. Replacement starts a new contestability period, can cost you a guaranteed rate, and surrendering cash value can have tax consequences. Compare the real numbers first: what you pay now, what you would pay new at today's age and health, and what you give up. If the review says keep it and add a term policy on top, that is usually the cleaner answer."),
   ("How long a term should I buy?",
    "Long enough to outlast the obligation. If the mortgage has 24 years left and the youngest child is three, a 20-year term covers most of it and a 30-year term covers all of it. The price difference between the two is usually smaller than people expect, and you can see both in the quote tool."),
   ("Do you serve Taylors, or just Greenville?",
    "All of Greenville County and the state. The firm is in Mauldin and works by phone and Zoom, so Taylors, the Eastside and Wade Hampton are the same distance as everywhere else."),
  ],
  "Example: I have a $50,000 whole-life policy from 1996 and 2x salary through work, and we refinanced the house on Brushy Creek last year.",
  "life-insurance-taylors-sc"),

 town_life("Easley", "life-insurance-easley-sc.html",
  "Life Insurance in Easley, SC | Self-Employed and Trades",
  "Life insurance for Easley and Pickens County households, including the self-employed, the trades and small-business owners who have no group plan at all. Term quotes across 40+ carriers online.",
  "Life insurance in Easley, for people with no HR department.",
  "A lot of Pickens County income comes from a truck, a shop, a crew or a practice with one or two owners. There is no group plan behind it, and the loan on the equipment or the land does not care. Price the right amount yourself in a few minutes, or have what you own checked first.",
  [dict(h2="Easley, specifically.",
    paras=[
     "Easley sits between Greenville and Clemson on 123, and the households here split into two groups. The first commutes: Prisma Health Baptist Easley, the Clemson campus and its research park, the plants along the corridor and the Greenville employers twenty minutes east. Those jobs come with group life, usually one or two times salary, and the same gap as everywhere else between that number and the mortgage.",
     "The second group is the one this page is really for. Electricians, HVAC contractors, landscapers, truck owners, builders, a dental or veterinary practice, a farm with a land loan. Nobody hands them a benefits summary. If the owner dies, the income stops the same week, the equipment loan and the line of credit do not, and the family is left to sell a business at the worst possible moment. That is what life insurance is for, and it is cheaper than almost any other way of solving the problem.",
     "For an owner, the arithmetic has a few extra lines: the business debt that is personally guaranteed, the cost of replacing the owner's labor long enough to sell or wind down, and, where there is a partner, a buy-sell agreement funded so the surviving partner can actually buy the family out. Land and acreage, common out here, add a loan payoff line too. The calculator covers the household side; the business side is a short call.",
    ],
    cards=[("No group plan","You are the HR department","The coverage you own is the only coverage there is. Size it to the household and the business together."),
           ("Personal guarantees","The loan outlives the owner","Equipment loans, lines of credit and land notes with your signature on them belong in the number."),
           ("Partners","Buy-sell, funded","A buy-sell agreement without a policy behind it is a promise nobody can keep. Term coverage on each partner is usually the cheapest fix.")]),
   dict(h2="Size it, then price it, from the truck if you want.", cream=True,
    paras=[
     "Mortgage and land notes, business debt you have guaranteed, the years of income your household would need, school, minus savings and anything you already own. The <a href=\"life-insurance-calculator.html\">calculator</a> does the household side in a minute. Then run the <a href=\"life-insurance-quote.html\">quote</a>: more than 40 carriers side by side, apply and e-sign from a phone. Many carriers skip the exam for healthy applicants under a certain amount, and where one is needed the examiner comes to you. A quote is an estimate, not an offer, and coverage is subject to underwriting.",
    ]),
  ],
  [("I am self-employed in Easley with no group life. How much do I need?",
    "Start with the household: mortgage, the years of income your family would need, school, minus savings. Then add the business debt you have personally guaranteed and the cost of keeping the business running long enough to sell it in good order. The <a href=\"life-insurance-calculator.html\">calculator</a> handles the first part in a minute; the business lines are a short call. Owners are usually surprised how inexpensive term coverage for the full number is."),
   ("Can life insurance cover a business loan or an equipment note?",
    "Yes. Term coverage sized to the loan, owned so the proceeds go where the agreement says, is the usual structure. Some lenders ask for it as a condition of the loan. If there is a partner, a buy-sell agreement funded with a policy on each owner lets the survivor buy the family out instead of inheriting a co-owner."),
   ("Do I have to drive to Greenville for an exam?",
    "No. Many carriers use accelerated underwriting for healthy applicants under a certain age and amount, which means no exam at all. Where an exam is required, a paramedical examiner comes to your home or shop in Easley at a time you pick. The quoter shows which carriers offer which path."),
   ("Are rates different in Pickens County?",
    "No. Carriers price on age, health, tobacco use, amount and term, not on the county. What moves the number is health and the carrier, which is why the quote runs across more than 40 of them. A quote is an estimate rather than an offer."),
  ],
  "Example: I run an HVAC company out of Easley, two trucks on loans, a land note, and no life insurance at all.",
  "life-insurance-easley-sc"),

 town_life("Spartanburg", "life-insurance-spartanburg-sc.html",
  "Life Insurance in Spartanburg, SC | 40+ Carriers, Priced Online",
  "Life insurance for Spartanburg County families, from BMW and Spartanburg Regional households to Boiling Springs new-builds. Term quotes across 40+ carriers online, from a South Carolina licensed adviser.",
  "Life insurance in Spartanburg, priced from more than 40 carriers.",
  "Spartanburg has its own economy: BMW and the supplier belt, Spartanburg Regional, Milliken, the colleges, the distribution centers along I-85, and the fastest-growing subdivisions in the Upstate out Highway 9 toward Boiling Springs. The gap between group coverage and the mortgage is the same one I see in Greenville.",
  [dict(h2="Spartanburg, specifically.",
    paras=[
     "The firm is in Greenville County and licensed statewide, and Spartanburg is the second-largest piece of the work. The reasons are the same as across the county line: BMW and the suppliers, Spartanburg Regional Healthcare, Milliken, Denny's, Wofford, Converse and USC Upstate, and the warehouses and distribution centers strung along I-85. Those employers offer group life. It is sized at one or two times base salary, it ends at separation, and it was never built around a particular family's mortgage.",
     "The growth is north and east. Boiling Springs, the Highway 9 corridor and the subdivisions off 221 have added thousands of new houses in a few years, most of them bought by families in their twenties and thirties with thirty-year loans. Downtown, Drayton Mills and the Northside have brought younger professionals back into the city. Both groups have the same shape of problem: the biggest obligation they own is the house, and the only coverage they have is the group certificate.",
     "Everything on this site works the same from Spartanburg. The calculator sizes the number, the quote tool prices it across more than 40 carriers, and the application and e-signature happen in one sitting. Meetings are by phone or Zoom.",
    ],
    cards=[("Group life","One to two times base salary","Spartanburg Regional, BMW, Milliken and the colleges all offer it. Read the certificate for the real multiple and the cap."),
           ("Boiling Springs","New loans, new families","Thirty years at a high balance makes the payoff line the one that matters. Size the term to outlast it."),
           ("Statewide license","Same tool, same adviser","Licensed in South Carolina for life, accident and health. Spartanburg is served exactly like Greenville.")]),
   dict(h2="The arithmetic, then the quote.", cream=True,
    paras=[
     "Mortgage and debt, plus the years of income your household would need, plus school, minus savings and the coverage you already own. The <a href=\"life-insurance-calculator.html\">calculator</a> does it with no name required. Then run the <a href=\"life-insurance-quote.html\">quote</a>. You see the same carrier pricing I see, side by side, and nobody has to call you first. In August 2026 a healthy 35-year-old non-smoker quoting $500,000 of 20-year term saw starting rates around $25 a month; your number will differ with age, health, tobacco, amount and carrier. A quote is an estimate, not an offer.",
    ]),
  ],
  [("Do you work with families in Spartanburg, or only Greenville?",
    "Both, and the rest of the state. Rae &amp; Co Capital is licensed in South Carolina for life, accident and health insurance and works by phone and Zoom, so Spartanburg, Boiling Springs, Duncan and Inman are served exactly like Greenville."),
   ("Is the group life insurance at Spartanburg Regional or BMW enough?",
    "Usually not on its own. Group plans pay a multiple of base salary, often capped, and the coverage ends at separation or converts at a higher price. Compare the group number to the mortgage plus the years of income your family would need. The <a href=\"life-insurance-calculator.html\">calculator</a> shows the gap in a minute."),
   ("We bought a new house in Boiling Springs. How much term and for how long?",
    "Enough to pay off the loan and replace the income your family would lose, for a term that outlasts the mortgage and the youngest child's dependence. For a new thirty-year loan that usually means a 30-year term or a 20-year term plus a smaller second policy. The quote tool prices both so you can see the difference."),
   ("Are life insurance rates higher in Spartanburg?",
    "No. Carriers price on age, health, tobacco use, the amount and the term length, not the county. What moves your number is health and which carrier is best for your profile, which is why the quote runs across more than 40 of them."),
  ],
  "Example: we are in Boiling Springs, I work at BMW with 2x base salary through work, and the mortgage is $380,000.",
  "life-insurance-spartanburg-sc"),
]

# Mauldin planning page: the under-50 family niche, stated in the title, which
# no Upstate firm claims in search today.
FAQS["financial-advisor-mauldin-sc.html"] = [
 ("Do families under 50 actually need a financial advisor?",
  "Most need a plan, not a relationship. One written plan that puts the mortgage, the insurance, the 401(k) match, the 529 and the emergency fund in the right order is usually enough for several years. That is what the $750 Foundations plan is. If you do not need me yet, I will say so on the first call, and I say it often."),
 ("What does the $750 plan include?",
  "Cash flow, the debt-versus-invest question, a retirement savings roadmap, an insurance gap check, and a one-page action list in priority order, delivered in writing within six months of starting, usually much sooner. The full deliverables for all three plans are on the <a href=\"planning.html\">planning page</a>, and you can buy one tonight by card."),
 ("How are you paid?",
  "Flat-fee planning is $750, $2,000 or $3,000, agreed in writing before any work starts. Investment management is 1% a year of the assets I manage, planning included, with a $750 annual minimum. Life insurance placed through the firm pays a carrier commission, which is disclosed. There is no hourly rate and no retainer. It is all in the <a href=\"form-crs.html\">Form CRS</a>."),
 ("Do we need to meet in person?",
  "No. Meetings are by Zoom or phone because that is what works around two jobs and a toddler, and everything you decide is written down so you can explain it to your spouse without me in the room."),
]
GEO_SERVICE["financial-advisor-mauldin-sc.html"] = ("Financial planning", "Financial planning")
GEO_CITY["financial-advisor-mauldin-sc.html"] = "Mauldin"
GEO.append(dict(slug="financial-advisor-mauldin-sc.html",
  title="Financial Advisor in Mauldin, SC for Families Under 50 | Flat Fee",
  desc="A Series 65 financial adviser in Mauldin, South Carolina, for families under 50. Flat-fee plans at $750, $2,000 and $3,000, prices published, meetings by Zoom or phone. Protection, debt, 401(k), 529, in the right order.",
  kicker="Financial planning",
  h1="A financial adviser in Mauldin for families under 50, with the price printed.",
  lede="Most advisers in the Upstate want retirees with a portfolio to manage. I live in Mauldin and most of the people I work with are 28 to 50, with a mortgage, a 401(k) they have not looked at, and a group life policy they think is enough. Flat-fee planning starts at $750, and the price is on this site.",
  deep="planning.html", deep_cta="See flat-fee planning",
  alt="life-insurance-calculator.html", alt_cta="Check your coverage gap",
  helps=["Cash flow, savings rate and the debt question","401(k), match, Roth or traditional, and the old plan from the last job",
         "Life and disability coverage against the mortgage and the kids","529 and the order it comes in",
         "Beneficiaries, titling, a will and powers of attorney","Business-owner questions for the self-employed"],
  leave=["A written plan with the decisions in order","A one-page action list you can finish in a month","A clear answer on what to skip"],
  sections=[
   dict(h2="Why the under-50 years are the cheap years to plan.",
    paras=[
     "Almost every decision that matters most to a 35-year-old is small and boring: whether to take the full 401(k) match, whether the life insurance covers the mortgage, which debt to pay first, whether the 529 is open, who the beneficiaries are. None of them needs a portfolio manager. All of them compound for thirty years, and most households get to them late or by accident. That is the whole case for a flat-fee plan in your thirties rather than an asset-based relationship in your sixties.",
     "The Upstate advisory market is built the other way. Most firms around Greenville set minimums of a few hundred thousand dollars in investable assets, which rules out nearly everyone under 50 with a mortgage and young kids. I built the firm to take the opposite side of that. The plans are flat fee, the prices are published, and the first one is $750.",
    ],
    cards=[("Protection","The floor","Term life sized to the mortgage and the income gap, disability if the household depends on one paycheck. Before anything else."),
           ("The match","Free money, often half-claimed","The full employer match, then the Roth or traditional question, then the HSA if you have one. The order depends on your bracket."),
           ("The 529","Open it, automate it","Small, monthly and early beats large and late. South Carolina's Future Scholar plan has a state tax deduction worth checking with your preparer.")]),
   dict(h2="Three plans, one price each, published.", cream=True,
    paras=[
     "Foundations is $750: cash flow, debt order, savings roadmap, insurance gap check, and a one-page action list. The $2,000 and $3,000 plans add investment structure, tax coordination and business or equity questions for households where those exist. Every plan is written, agreed in advance, and finished within six months. Investment management, for households that want it later, is 1% a year with planning included. Insurance is never required, and when it is placed through the firm the carrier pays a commission, which is disclosed. The details are on the <a href=\"planning.html\">planning page</a> and in the <a href=\"form-crs.html\">Form CRS</a>.",
    ]),
   dict(h2="Mauldin, and the rest of the county, by Zoom.",
    paras=[
     "I live in Mauldin, off Butler Road, and the firm is based here. Meetings are by Zoom or phone because that is what works for two working parents, and the written plan means you do not have to remember what was said. The households I see most are a first or second house in Mauldin, Simpsonville or Five Forks, a job at Prisma, BMW, Michelin or the school district, a child or two, and a sense that they should have done something about all this already. Bring rough numbers to the first call: income, what you owe, what you have saved, what insurance you carry through work. No statements. You leave with a decision, including, sometimes, the decision that you do not need me yet.",
    ]),
  ],
  faq_kicker="Questions people ask", faq_h2="Financial planning for Mauldin families, answered plainly.",
  campaign="financial-advisor-mauldin-sc", interest="Not sure", step="Focused intro call",
  insurance=False,
  placeholder="Example: we are 34 and 36 in Mauldin, two kids, a mortgage, two 401(k)s we never look at, and no plan."))


def _cards(cards):
    # The label carries meaning on these pages ("Buy it" / "Skip it", "Through
    # work"), so it stays, as a quiet sentence-case line rather than a tracked
    # uppercase tag.
    return ('\n    <div class="grid g3" style="margin-top:28px">' +
            "".join(f'\n      <div class="card"><h3><span style="display:block;font:600 13px/1.4 var(--sans);letter-spacing:0;color:var(--gold-ink);margin-bottom:6px">{t}</span>{h}</h3><p>{p}</p></div>' for t,h,p in cards) +
            '\n    </div>')

def geo_section(s):
    paras = "".join(f'\n      <p>{p}</p>' for p in s.get("paras", []))
    prose = f'\n    <div class="prose" data-rv>{paras}\n    </div>' if paras else ""
    cards = _cards(s["cards"]) if s.get("cards") else ""
    return f"""
<section class="section{' cream' if s.get('cream') else ''}" style="padding-top:clamp(48px,5.5vw,76px);padding-bottom:clamp(48px,5.5vw,76px)">
  <div class="wrap">
    <h2 style="font-size:clamp(26px,3vw,40px);line-height:1.12;max-width:30ch">{s['h2']}</h2>{prose}{cards}
  </div>
</section>"""

def geo_page(g):
    slug = g["slug"]
    cross = "".join(f'<a class="xlink" href="{h}">{t} <span class="arr">&rarr;</span></a>'
                    for h, t in CROSS if h != slug)
    towns = " &middot; ".join(f'<a href="{s}" style="color:var(--ink)">{t}</a>' if s != slug else f"<b>{t}</b>"
                             for t, s in TOWN_LINKS)
    return f"""
<section class="section" style="padding-bottom:0">
  <div class="wrap">
    <h1 style="font-size:clamp(36px,4.4vw,60px);line-height:1.06;max-width:24ch">{g['h1']}</h1>
    <p class="lede">{g['lede']}</p>
    <div class="acts">
      <a class="btn btn-ink" href="{g['deep']}">{g['deep_cta']} <span class="arr">&rarr;</span></a>
      <a class="btn-line" href="{g['alt']}">{g['alt_cta']}</a>
    </div>
    {reviews_strip()}
  </div>
</section>

<section class="section">
  <div class="wrap">
    <h2 style="font-size:clamp(26px,3vw,40px);line-height:1.12;margin-bottom:26px">What gets looked at, and what you leave with.</h2>
    <div class="grid g2">
      <div class="card"><h3>What gets reviewed</h3>
        <ul class="ticks">{"".join(f"<li>{x}</li>" for x in g['helps'])}</ul></div>
      <div class="card"><h3>What you walk away with</h3>
        <ul class="ticks">{"".join(f"<li>{x}</li>" for x in g['leave'])}</ul></div>
    </div>
    <p class="lede" data-rv style="margin-top:34px;max-width:74ch">Portfolio, retirement income, insurance, cash flow, taxes and family obligations get reviewed together rather than handled as disconnected projects. That coordination is the whole reason one person does all of it.</p>
  </div>
</section>
{"".join(geo_section(s) for s in g['sections'])}
<section class="section" style="padding-top:0;padding-bottom:0">
  <div class="wrap"><div class="xrow" data-rv style="margin-top:0">{cross}</div>
  <p style="margin:18px 0 0;font:400 13.5px/1.8 var(--sans);color:var(--muted)">Life insurance by town: {towns}</p></div>
</section>
{faq_block(slug, "", g['faq_h2'])}
{form_section("", "Want to talk it through?",
  "Tell me what is on your mind and I will tell you whether I can help. Leave out account numbers, policy numbers and Social Security numbers.",
  lead_form(g['campaign'], slug, "consultation-request", "Request follow-up",
            "Replies come from me, usually the same day.", g['interest'], g['step'],
            cta="Request follow-up", insurance=g['insurance'], placeholder=g['placeholder']), cream=False)}"""


WEALTH = WEALTH + faq_block("wealth.html", "", "Questions people ask about the money side.") + form_section(
  "", "Want a second read on the portfolio?",
  "Tell me what you hold and what it is for. If a flat-fee plan serves you better than "
  "management, I will say so before you ask.",
  lead_form("wealth-page","wealth.html","consultation-request",
            "Request a portfolio review","Replies come from me, usually the same day.",
            "Investments","Portfolio or retirement review", cta="Request a review",
            placeholder="Example: about $400k across a 401k and a rollover IRA, "
                        "retiring in roughly eight years."), cream=True)
WEALTH = WEALTH.replace(" data-rv", "").replace(" data-magnetic", "")


# ------------------------------------------------------------ START-PLAN BRIDGE
# Tyler, on tier buttons deep-linking to bare square.link URLs: "it almost
# looks scammy to me so it will for sure to anyone else", and "we have to know
# about them at least bare bones". This page is the branded step between the
# tier card and Square: it captures name/email/phone as a real lead through the
# same Pi funnel as every other form (Telegram pings even if they never pay),
# then forwards to Square checkout.
#
# The Pi's safe_return whitelists rcowealth.com only, so the forward cannot
# ride retURL. Instead the form posts into a hidden iframe and the page
# navigates to Square 1.2s later. JS off = normal submit: lead still captured,
# visitor lands on thank-you and can be called. No server change required.
BRIDGE = """
<section class="section" style="padding-bottom:0">
  <div class="wrap" style="max-width:880px">
    <h1 style="font-size:clamp(40px,5vw,64px);line-height:1.04">Start <span id="bTierName">Household</span>.</h1>
    <p class="lede" data-rv>Two quick things, then Square&rsquo;s secure checkout. The charge shows as <b>Rae &amp; Co Capital, LLC</b> on your statement.</p>
  </div>
</section>
<section class="section">
  <div class="wrap split c" style="max-width:1020px">
    <div>
      <div class="card" data-rv style="margin-bottom:16px">
        <h2 class="sub" id="bSummaryName">Household</h2>
        <p style="margin:2px 0 10px;font-family:var(--serif);font-size:34px;color:var(--ink)" id="bPrice">$2,000</p>
        <p id="bBlurb">For a full picture, usually a couple with a few moving parts.</p>
      </div>
      <div class="card" data-rv>
        <h2 class="sub" style="margin-bottom:10px">What happens next</h2>
        <ul class="ticks" style="margin-top:6px">
          <li>Pay on Square&rsquo;s secure checkout. You get a receipt immediately.</li>
          <li>Sign the written planning agreement, which I email you the same day.</li>
          <li>Meet for discovery. It is part of the work, not a sales call you have to pass first.</li>
        </ul>
        <p style="margin:14px 0 0;font:400 12.5px/1.6 var(--sans);color:var(--muted)">One-time engagement completed within six months, not a subscription. If we stop early, any unearned prepaid portion is returned. Questions first? Call 864-365-3335.</p>
      </div>
    </div>
    <div>
    <form class="lform" data-rv id="bridgeForm" action="https://mac-mini.tail34488a.ts.net/" method="POST" target="paysink"
          data-campaign="planning-checkout" data-asset="start-plan.html" data-form-purpose="planning-purchase">
{FORM_HIDDEN}
      <input type="hidden" name="00Nfn0000089jXZ" value="Not sure yet">
      <input type="hidden" name="preferred_next_step_display" value="Buying a planning package">
      <input type="hidden" name="description" id="bDesc" value="Started checkout: Household ($2,000)">
      <h2 class="sub">Who is this plan for?</h2>
      <p class="lsub">So the agreement and the plan carry the right name from the start.</p>
      <div class="fgrid">
        <div class="fld2"><label for="bp_first">First name</label><input id="bp_first" name="first_name" autocomplete="given-name" required></div>
        <div class="fld2"><label for="bp_last">Last name</label><input id="bp_last" name="last_name" autocomplete="family-name" required></div>
        <div class="fld2"><label for="bp_email">Email</label><input id="bp_email" type="email" name="email" autocomplete="email" required></div>
        <div class="fld2"><label for="bp_phone">Phone</label><input id="bp_phone" type="tel" name="phone" autocomplete="tel" required></div>
{FORM_CHECKS}
      </div>
      <button class="btn btn-gold" type="submit" style="width:100%;margin-top:18px">Continue to secure payment <span class="arr">&rarr;</span></button>
      <p class="lfine" id="bWait" style="display:none">Opening Square checkout&hellip; <a id="bFallback" href="#">continue manually</a> if nothing happens.</p>
      <p class="lfine">{FORM_FINE}</p>
    </form>
    <iframe name="paysink" title="hidden" aria-hidden="true" tabindex="-1" style="position:absolute;left:-9999px;width:1px;height:1px"></iframe>
    </div>
  </div>
</section>
<script>
(function(){
  var TIERS={
    foundations:{name:"Foundations",price:"$750",blurb:"For a clear starting plan around one or two priorities.",pay:"https://square.link/u/VJZxUhJ9"},
    household:{name:"Household",price:"$2,000",blurb:"For a full picture, usually a couple with a few moving parts.",pay:"https://square.link/u/23AsoUVF"},
    implementation:{name:"Household + Implementation",price:"$3,000",blurb:"For help executing, not just a document.",pay:"https://square.link/u/oUQEsSoQ"}
  };
  var key=(new URLSearchParams(location.search).get("tier")||"household").toLowerCase();
  var t=TIERS[key]||TIERS.household;
  document.getElementById("bTierName").textContent=t.name;
  document.getElementById("bSummaryName").textContent=t.name;
  document.getElementById("bPrice").textContent=t.price+" one time";
  document.getElementById("bBlurb").textContent=t.blurb;
  document.getElementById("bDesc").value="Started checkout: "+t.name+" ("+t.price+")";
  var f=document.getElementById("bridgeForm");
  f.setAttribute("data-campaign","planning-checkout-"+key);
  document.getElementById("bFallback").href=t.pay;
  // Leave for Square only once the hidden-iframe POST has landed (its load
  // event), with a 4 s ceiling so a slow intake never strands the visitor.
  // The old fixed 1.2 s timer could unload the frame mid-request and lose the
  // "Started checkout" lead.
  var sink=document.querySelector('iframe[name="paysink"]'),submitted=false,gone=false;
  function go(){ if(gone) return; gone=true; window.location.href=t.pay; }
  if(sink) sink.addEventListener("load",function(){ if(submitted) go(); });
  f.addEventListener("submit",function(e){
    if(e.defaultPrevented) return;
    submitted=true;
    document.getElementById("bWait").style.display="block";
    setTimeout(go,4000);
  });
})();
</script>
"""
BRIDGE = (BRIDGE.replace("{FORM_HIDDEN}", FORM_HIDDEN)
                .replace("{FORM_CHECKS}", FORM_CHECKS)
                .replace("{FORM_FINE}", FORM_FINE))


# --------------------------------------------------------------- LEAD MAGNETS
# The worksheet and checklist funnels, ported into the shell 2026-08-10 so the
# last four old-shell pages could retire along with styles.css/site.js. Same
# URLs, same campaigns, same gated-download flow: email-first form (no phone -
# magnet forms convert on the shortest field set), retURL to the magnet's own
# thank-you page where the PDF link lives.
def magnet_form(retpage, asset, purpose, cta):
    return f"""<form class="lform" data-rv id="magnetForm" action="https://mac-mini.tail34488a.ts.net/" method="POST"
          data-campaign="{purpose}" data-asset="{asset}" data-form-purpose="{purpose}">
      <input type="hidden" name="oid" value="00Dfn00000AW6kiEAD">
      <input type="hidden" name="retURL" value="{ORIGIN}/{retpage}">
      <input type="hidden" name="lead_source" value="Web">
      <input type="hidden" name="company" value="Individual / Household">
      <input type="hidden" name="00Nfn0000089jHR" value="Website">
      <input type="hidden" name="00Nfn0000089jXZ" value="Insurance">
      <input type="hidden" name="00NbV000002pcrh" value="Yes">
      <input type="hidden" name="preferred_next_step_display" value="Lead magnet download">
      <label class="hp2" aria-hidden="true">Website<input name="website_url" autocomplete="off" tabindex="-1" data-honeypot="true"></label>
      <h2 class="sub">{cta}</h2>
      <p class="lsub">Enter your name and email and the download opens on the next page. No spam, no pressure.</p>
      <div class="fgrid">
        <div class="fld2"><label for="mg_first">First name</label><input id="mg_first" name="first_name" autocomplete="given-name" required></div>
        <div class="fld2"><label for="mg_last">Last name</label><input id="mg_last" name="last_name" autocomplete="family-name" required></div>
        <div class="fld2 full"><label for="mg_email">Email</label><input id="mg_email" type="email" name="email" autocomplete="email" required></div>
        <div class="checks2">
          <label class="ckline"><input type="checkbox" name="00NbV000003Urbb" value="1">Yes, I would like to receive Rae &amp; Co Capital market notes and educational updates.</label>
        </div>
      </div>
      <button class="btn btn-gold" type="submit" style="width:100%;margin-top:18px">{cta} <span class="arr">&rarr;</span></button>
      <p class="lfine">In a hurry? Skip ahead: <a href="/life-insurance-quote.html">See my rates &rarr;</a></p>
      <p class="lfine">Submitting this form does not create an advisory relationship. The download is educational only and its results are estimates, not individualized advice.</p>
    </form>"""

def magnet_landing(kicker, h1, lede, chips, steps_kicker, steps_h2, steps, retpage, asset, purpose, cta):
    chiprow = "".join(f'<span class="xlink" style="cursor:default">{c}</span>' for c in chips)
    stepcards = "".join(f'<div class="card"><h3><span style="display:block;font:600 13px/1.4 var(--sans);letter-spacing:0;color:var(--gold-ink);margin-bottom:6px">{t}</span>{h}</h3><p>{b}</p></div>'
                        for t, h, b in steps)
    return f"""
<section class="section" style="padding-bottom:0">
  <div class="wrap split c">
    <div>
      <h1 style="font-size:clamp(36px,4.4vw,58px);line-height:1.06">{h1}</h1>
      <p class="lede" data-rv>{lede}</p>
      <div class="xrow" data-rv style="border-top:0;padding-top:0;margin-top:6px">{chiprow}</div>
    </div>
    {magnet_form(retpage, asset, purpose, cta)}
  </div>
</section>
<section class="section cream">
  <div class="wrap">
    <h2 style="font-size:clamp(28px,3.2vw,42px);line-height:1.1;max-width:24ch">{steps_h2}</h2>
    <div class="grid g3" style="margin-top:32px">{stepcards}</div>
    <div class="acts" data-rv style="margin-top:32px">
      <a class="btn btn-ink" href="life-insurance-calculator.html">Run the numbers online instead <span class="arr">&rarr;</span></a>
      <a class="btn-line" href="/life-insurance-quote.html">See my rates</a>
    </div>
  </div>
</section>
"""

def magnet_thanks(h1, lede, pdf, label, camp):
    return f"""
<section class="section" style="padding-bottom:0">
  <div class="wrap" style="max-width:820px">
    <h1 style="font-size:clamp(38px,4.6vw,60px);line-height:1.06">{h1}</h1>
    <p class="lede" data-rv>{lede}</p>
    <div class="acts" data-rv>
      <a class="btn btn-gold" href="/{pdf}" target="_blank" rel="noopener">{label} <span class="arr">&rarr;</span></a>
    </div>
  </div>
</section>
<section class="section">
  <div class="wrap" style="max-width:820px">
    <h2 class="sub" data-rv style="margin-bottom:10px">When you have your number, see what coverage actually costs.</h2>
    <p class="lede" data-rv>Real quotes from major carriers, yourself, right now. No phone call required. If you would rather have a second set of eyes first, that is here too.</p>
    <div class="acts" data-rv>
      <a class="btn btn-ink" href="/life-insurance-quote.html">See my rates <span class="arr">&rarr;</span></a>
      <a class="btn-line" href="life-insurance-calculator.html?utm_source=site&amp;utm_medium=magnet&amp;utm_campaign={camp}&amp;utm_content=thankyou_calculator">Run my numbers</a>
      <a class="btn-line" href="book.html?type=life&amp;utm_source=site&amp;utm_medium=magnet&amp;utm_campaign={camp}&amp;utm_content=thankyou_schedule" target="_blank" rel="noopener">Schedule a free review</a>
    </div>
  </div>
</section>
"""

WORKSHEET = magnet_landing(
  "Free worksheet",
  "Work out your household&rsquo;s real life insurance number.",
  "Most families guess at coverage, or take whatever work offers. This one-page worksheet walks the same four questions an adviser would ask, so the number you land on is yours. It takes about ten minutes.",
  ["Debts and mortgage","Income replacement","The kids","What you already have"],
  "Why a worksheet",
  "Why a worksheet, when work already gives you coverage.",
  [("Step 1","Add up the need","Debts, income replacement years, and goals for the kids, in plain numbers you already know."),
   ("Step 2","Subtract what you have","Savings, existing policies, and the coverage through work, counted honestly."),
   ("Step 3","See your gap","One number. If you want a second set of eyes on it, a free 20-minute review is available. No pitch.")],
  "thank-you-worksheet.html","life-insurance-worksheet.html","lead-magnet-life-worksheet","Send me the worksheet")

CHECKLIST_MAGNET = magnet_landing(
  "Free checklist",
  "New house, new baby, new job. Is the family covered?",
  "Every big life event quietly adds financial risk before it adds wealth. This one-page checklist covers the ten things young families should have handled before worrying about picking investments. Protection comes before portfolios.",
  ["Coverage on both parents","Beneficiaries done right","The emergency cushion","A veteran-family section"],
  "What&rsquo;s inside",
  "Ten checkboxes. Five minutes to read. A real picture of where you stand.",
  [("Protect","The people first","Both parents covered, employer coverage understood, disability income considered."),
   ("Paperwork","Then the details","Beneficiaries, wills, guardianship, powers of attorney. The unglamorous things that matter most."),
   ("Build","Then keep building","Emergency cushion, debt plan, retirement contributions still running, nothing forgotten at old jobs.")],
  "thank-you-checklist.html","family-protection-checklist.html","lead-magnet-family-checklist","Send me the checklist")

TY_WORKSHEET = magnet_thanks(
  "Here is your worksheet.",
  "Ten minutes, four questions, one honest number. Grab last month&rsquo;s budget and your latest statements before you start.",
  "assets/Rae-Co-Life-Insurance-Needs-Worksheet.pdf","Download the worksheet (PDF)","life-worksheet")

TY_CHECKLIST = magnet_thanks(
  "Here is your checklist.",
  "Ten boxes, five minutes. Check what is done, circle what is not, and you know exactly what to fix next.",
  "assets/Rae-Co-Young-Family-Protection-Checklist.pdf","Download the checklist (PDF)","family-checklist")


# 2026-12-08: own booking page (Zoom Scheduler retired). Slots and bookings come from
# the intake server on the mini (lead-intake/booking.py): busy times from every calendar,
# a free Zoom link per booking, confirmation + calendar invite by email.
BOOK = """
<section class="section" style="padding-bottom:0">
  <div class="wrap" style="max-width:900px">
    <h1 style="font-size:clamp(36px,4.4vw,60px);line-height:1.06">Book a time with me.</h1>
    <p class="lede">Pick the meeting and a time that works. You get the Zoom link and a calendar invite by email right away. Every meeting runs 40 minutes or less.</p>
  </div>
</section>
<section class="section" style="padding-top:28px">
  <div class="wrap" style="max-width:900px">
    <div class="bk-types" id="bkTypes">
      <button type="button" class="bk-type" data-type="intro"><b>Introductory Consultation</b><span>30 min, free. Your goals and whether we are a fit.</span></button>
      <button type="button" class="bk-type" data-type="life"><b>Life Insurance Review</b><span>30 min, free. The coverage you have and the coverage you need.</span></button>
      <button type="button" class="bk-type" data-type="protection"><b>Free Protection Review</b><span>30 min. How your family is covered if something happens to you.</span></button>
      <button type="button" class="bk-type" data-type="quarterly"><b>Quarterly Review</b><span>40 min. For current clients.</span></button>
    </div>
    <h2 class="sub" style="margin:34px 0 12px">Pick a day</h2>
    <div class="bk-days" id="bkDays"><p class="bk-note">Loading open times&hellip;</p></div>
    <div id="bkTimesWrap" hidden>
      <h2 class="sub" style="margin:26px 0 12px">Pick a time <span class="bk-tz">(Eastern)</span></h2>
      <div class="bk-times" id="bkTimes"></div>
    </div>
    <p class="bk-err" id="bkErr" role="alert" hidden></p>
    <form class="lform" id="bkForm" hidden style="margin-top:30px;max-width:620px">
      <h2 class="sub" id="bkSummary">Your details</h2>
      <label class="hp2" aria-hidden="true">Website<input name="website_url" autocomplete="off" tabindex="-1"></label>
      <div class="fgrid">
        <div class="fld2"><label for="bk_name">Full name</label><input id="bk_name" name="name" autocomplete="name" required></div>
        <div class="fld2"><label for="bk_email">Email</label><input id="bk_email" type="email" name="email" autocomplete="email" required></div>
        <div class="fld2"><label for="bk_phone">Phone <span style="font-weight:400;color:var(--muted)">(optional)</span></label><input id="bk_phone" type="tel" name="phone" autocomplete="tel"></div>
        <div class="fld2" style="grid-column:1/-1"><label for="bk_notes">Anything that helps me prepare <span style="font-weight:400;color:var(--muted)">(optional)</span></label><textarea id="bk_notes" name="notes" rows="3"></textarea></div>
      </div>
      <button class="btn btn-gold" type="submit" id="bkSubmit" style="width:100%;margin-top:18px">Book it <span class="arr">&rarr;</span></button>
      <p class="lfine">Booking a meeting does not create an advisory relationship and does not obligate you to buy anything. Your details go only to Rae &amp; Co Capital.</p>
    </form>
    <div class="callout" id="bkDone" hidden style="margin-top:30px"></div>
    <p class="bk-note" style="margin-top:30px">Rather talk now? Call <a href="tel:+18643653335">864-365-3335</a>.</p>
  </div>
</section>
<style>
.bk-types{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.bk-type{all:unset;cursor:pointer;display:block;background:var(--white);border:1px solid var(--line);border-radius:16px;padding:18px}
.bk-type b{display:block;font:700 16px/1.3 var(--sans);color:var(--ink);margin-bottom:6px}
.bk-type span{font:400 13.5px/1.5 var(--sans);color:var(--muted)}
.bk-type[aria-pressed=true]{border-color:var(--gold);box-shadow:0 0 0 2px var(--gold) inset;background:var(--paper)}
.bk-days,.bk-times{display:flex;flex-wrap:wrap;gap:10px}
.bk-days button,.bk-times button{all:unset;cursor:pointer;font:600 14px/1 var(--sans);color:var(--ink);background:var(--white);border:1px solid var(--line);border-radius:999px;padding:12px 16px}
.bk-days button[aria-pressed=true],.bk-times button[aria-pressed=true]{background:var(--navy);color:var(--white);border-color:var(--navy)}
.bk-days button.bk-full{cursor:default;color:var(--muted);background:transparent;border-style:dashed;opacity:.75}
.bk-days button.bk-full small{font:500 11px/1 var(--sans);margin-left:6px}
.bk-note,.bk-tz{font:400 14px/1.6 var(--sans);color:var(--muted)}
.bk-err{font:600 14px/1.5 var(--sans);color:#a3302a;margin:12px 0 0}
</style>
"""

PAGES = [
 ("start-plan.html","Start Your Plan | Rae &amp; Co Capital","Confirm your details and continue to secure checkout for your flat-fee financial plan.",BRIDGE),
 ("life-insurance-worksheet.html","Free Life Insurance Needs Worksheet | Rae &amp; Co Capital","A one-page worksheet that walks the four questions an adviser would ask, so the coverage number you land on is yours.",WORKSHEET),
 ("family-protection-checklist.html","Free Young Family Protection Checklist | Rae &amp; Co Capital","Ten things young families should have handled before picking investments. Protection comes before portfolios.",CHECKLIST_MAGNET),
 ("thank-you-worksheet.html","Your Worksheet Is Ready | Rae &amp; Co Capital","Download the life insurance needs worksheet.",TY_WORKSHEET),
 ("thank-you-checklist.html","Your Checklist Is Ready | Rae &amp; Co Capital","Download the young family protection checklist.",TY_CHECKLIST),
 ("index.html","Rae &amp; Co Capital | Life Insurance and Financial Planning, Greenville SC","Tyler Krause, Marine Corps veteran and Series 65 adviser in Greenville County. Life insurance quotes from 40+ carriers, investment management at Schwab, flat-fee financial plans. Fees published.",HOME),
 ("wealth.html","Investment Management and Retirement Income, Greenville SC | Rae &amp; Co Capital","Portfolio management and retirement income planning from a Series 65 adviser in Greenville County. 1% per year of assets managed, $750 annual minimum, planning included. Accounts at Charles Schwab.",WEALTH),
 ("protection.html","Life Insurance, Disability and Long-Term Care Explained | Rae &amp; Co Capital","Term, disability income, whole and universal life, indexed universal life, long-term care and final expense, each explained plainly by a Greenville SC adviser. Quote term from 40+ carriers online.",PROTECTION),
 ("planning.html","Flat-Fee Financial Planning, Greenville SC | Rae &amp; Co Capital","A written financial plan for a flat fee of $750, $2,000 or $3,000 from a Series 65 adviser in Greenville County. Prices and deliverables published. Pay by card and start today.",PLANNING),
 ("advisor.html","About Tyler Krause | Rae &amp; Co Capital, Greenville SC","Tyler Krause is a Marine Corps veteran, Series 65 investment adviser and licensed life insurance agent in Greenville, South Carolina. One adviser, no handoffs. Fees and conflicts published.",ADVISOR),
 ("book.html","Book a Time | Rae &amp; Co Capital","Book a free introductory consultation or life insurance review with Tyler Krause. Pick a time, get a Zoom link by email. Meetings run 40 minutes or less.",BOOK),
 ("contact.html","Contact Tyler Krause | Rae &amp; Co Capital, Greenville SC","Call 864-365-3335, book a time, or send a note. Tyler Krause answers himself, usually the same day. Greenville, South Carolina, by phone and video statewide.",CONTACT),
 ("disclosures.html","Disclosures | Rae &amp; Co Capital","Registration, risk, fees and conflicts, stated plainly.",DISCLOSURES),
 ("form-crs.html","Form CRS Summary | Rae &amp; Co Capital","Relationship summary, services, fees and conflicts.",FORMCRS),
 ("privacy.html","Privacy Policy | Rae &amp; Co Capital","What we collect, how it is used, and what we never do with it.",PRIVACY),
 ("client-login.html","Client Access | Rae &amp; Co Capital","Go to your custodian or carrier portal directly.",CLIENTLOGIN),
 ("life-insurance-calculator.html","Life Insurance Calculator | Rae &amp; Co Capital","Drag the sliders and see your coverage gap. No name, no email, no signup.",CALCULATOR),
 ("types-of-life-insurance.html","Types of Life Insurance, Explained Plainly | Rae &amp; Co Capital","Term, whole, universal, IUL, disability income, long-term care, term variants and final expense. What each solves, what it costs you, and when it is the wrong tool.",types_page()),
 ("life-insurance-quote.html","Life Insurance Quotes Online, South Carolina | Rae &amp; Co Capital","Compare life insurance quotes from more than 40 carriers and apply online in one sitting. Priced by an independent Greenville adviser. No phone call needed to see rates.",QUOTE),
 ("life-insurance-review-checklist.html","Life Insurance Review Checklist | Rae &amp; Co Capital","Six things to check before you change or replace a life insurance policy. Obligations, ownership, beneficiaries and liquidity, not just premium.",CHECKLIST),
 ("services.html","Services | Rae &amp; Co Capital","Investment management, retirement planning, financial planning and life insurance, coordinated in one virtual advisory relationship.",SERVICES),
 ("thank-you.html","Thank You | Rae &amp; Co Capital","Your message reached Rae &amp; Co Capital.",THANKYOU),
 ("life-insurance-protection-review.html","Life Insurance Protection Review | Rae &amp; Co Capital","Have existing life insurance and coverage gaps reviewed against income, debt, dependents and business exposure. Greenville, South Carolina.",REVIEW),
]

for g in GEO:
    PAGES.append((g["slug"],g["title"],g["desc"],geo_page(g).replace(" data-rv", "").replace(" data-magnetic", "")))

for i,(slug,title,desc,body) in enumerate(PAGES):
    if slug == "life-insurance-calculator.html":
        PAGES[i] = (slug, title, desc, body + form_section(
          "", "Want it turned into real pricing?",
          "Send the figure you just worked out and I will come back with what it actually "
          "costs across the carriers that can write your case.",
          lead_form("needs-calculator","life-insurance-calculator.html","needs-calculator",
                    "Price this amount","Replies come from me, usually the same day.",
                    "Insurance","Life insurance planning", cta="Send my number",
                    insurance=True,
                    placeholder="Example: the calculator said about $600,000 and I am 38, "
                                "non-smoker, in good health."), cream=True))

# 2026-10-29: the scroll-reveal (data-rv), stagger and magnetic-hover
# decorations are retired sitewide. Content arrives rendered. A stagger grid
# without its reveal hid every card on the planning page once, so this strip
# runs on every page rather than per template.
for slug,title,desc,body in PAGES:
    body = body.replace(" data-rv", "").replace(" data-magnetic", "").replace(" stagger", "")
    # 2026-12 redesign: headings are titles, not sentences, so no closing period
    # on any h1/h2/h3 (question marks stay). One rule sitewide instead of per page.
    body = re.sub(r'\.(\s*</h[123]>)', r'\1', body)
    (OUT/slug).write_text(shell(slug,title,desc,body,extra_ld=page_ld(slug)),encoding="utf-8")
    print("wrote",slug)
print("done:",len(PAGES),"pages")

# Sitemap is generated from PAGES so it can never drift from what was built.
# Only emitted once STAGING is off, because a sitemap that advertises noindex
# pages just wastes crawl budget.
if not STAGING:
    PRIORITY = {"index.html":"1.0","life-insurance-greenville-sc.html":"0.9",
                "financial-advisor-greenville-sc.html":"0.9",
                "investment-management-greenville-sc.html":"0.9",
                "retirement-planning-greenville-sc.html":"0.9",
                "life-insurance-calculator.html":"0.8","life-insurance-quote.html":"0.8",
                **{s:"0.7" for _, s in TOWN_LINKS},
                "types-of-life-insurance.html":"0.8","wealth.html":"0.8",
                "protection.html":"0.8","planning.html":"0.8"}
    SKIP = {"thank-you.html", "start-plan.html", "thank-you-worksheet.html", "thank-you-checklist.html"}
    allslugs = [s for s,_,_,_ in PAGES if s not in SKIP]
    urls = "\n".join(
      f"  <url><loc>{ORIGIN}/{'' if s=='index.html' else s}</loc>"
      f"<priority>{PRIORITY.get(s,'0.6')}</priority></url>"
      for s in allslugs)
    (OUT/"sitemap.xml").write_text(
      '<?xml version="1.0" encoding="UTF-8"?>\n'
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + urls + "\n</urlset>\n")
    print("wrote sitemap.xml (%d urls)" % (len(PAGES)-len(SKIP)))
else:
    print("STAGING=True: noindex on, sitemap NOT regenerated")
