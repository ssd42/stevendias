# Making awrgroupinc.com discoverable to AI assistants

Findings from probing the live site on 2026-10-16. Ordered by impact, and the
first item isn't SEO at all.

---

## 0. The contact email is dead

`info@awrgroup.com` appears on the live site, in the footer and the contact CTA.

**`awrgroup.com` has zero MX records.** It cannot receive mail. With no MX, a
sending server falls back to the domain's A record — `100.24.208.97`, which is
AW Rostamani Group's web host in Dubai, not a mail server. Anything sent there
is undeliverable.

Meanwhile `awrgroupinc.com` has real, enterprise mail:

```
0   d355963a.ess.barracudanetworks.com     (Barracuda filtering)
10  d355963b.ess.barracudanetworks.com
80  awrgroupinc-com.mail.protection.outlook.com   (Microsoft 365)
```

So AWR's actual mail lives on `awrgroupinc.com`, and the address advertised on
their own website almost certainly goes nowhere. **Confirm the correct address
with Ronald before launch** — probably `info@awrgroupinc.com`, but I have not
changed it, because guessing a contact address is worse than flagging it.

---

## 1. The brand name collides with a much larger company

Searching "AWR Group" surfaces **AW Rostamani Group** — a Dubai conglomerate
spanning automotive, real estate and logistics, which owns `awrgroup.com`. It
massively outweighs a NYC contractor in every signal an AI model uses.

Any assistant asked "who is AWR Group" will answer with the Dubai company.

**Done:** the JSON-LD now carries `legalName`, `alternateName`, and an explicit
`disambiguatingDescription` stating that AWR Group Inc. is a New York building
restoration contractor founded in 1947 and is *unrelated* to AW Rostamani Group.
That is exactly the kind of statement an entity extractor can use.

**Still to do, and it matters more than the markup:** use **"AWR Group Inc."**
— with the "Inc." — consistently everywhere off-site too. Directory listings,
LinkedIn, invoices, the Google Business Profile. The distinguishing token is
"Inc." plus "New York".

---

## 2. Four pages of boilerplate are indexed under the brand

The sitemap advertises five URLs. Four of them are live WordPress pages left
over from an unfinished theme:

| URL | Status | Actual headings |
| --- | ------ | --------------- |
| `/about/` | 200 | — |
| `/services/` | 200 | "Create amazing moments with our assistance", "Organisation", "Tools" |
| `/projects/` | 200 | — |
| `/contact/` | 200 | — |

`/services/` does not mention awnings, windows, roofing or any actual service.
These are ~180 KB WordPress pages of theme filler, and Yoast is actively
submitting them to search engines.

This is the single biggest thing *working against* the site. An AI model
crawling awrgroupinc.com finds one good page and four pages of lorem-grade
filler, and averages them. Options, best first:

1. **Delete the four WordPress pages.** The static homepage covers all of it.
2. Set them to `noindex` in Yoast and remove them from the sitemap.
3. Replace their content with real per-service copy (see §4 — this is actually
   the strongest long-term play).

---

## 3. There is no address anywhere on the site

No street address, no city, no postal code, no map, no geo coordinates. For a
local trade business this is the biggest gap in the entire setup.

"NAP" — Name, Address, Phone — is the backbone of how both search engines and
AI assistants resolve a local business. Right now AWR has N and P but no A.

**Highest-leverage single action, and it isn't on the website:** claim and fill
out the **Google Business Profile**. Assistants lean heavily on it for local
business facts — hours, service area, location, reviews. It outweighs anything
in the page markup.

Once there's an address, add to the JSON-LD:

```json
"address": { "@type": "PostalAddress", "streetAddress": "...",
             "addressLocality": "...", "addressRegion": "NY",
             "postalCode": "...", "addressCountry": "US" },
"geo": { "@type": "GeoCoordinates", "latitude": 0, "longitude": 0 },
"openingHoursSpecification": [ ... ],
"sameAs": ["https://www.linkedin.com/company/...", "https://www.google.com/maps/place/..."]
```

`sameAs` is how you tie the website, the Google listing and the LinkedIn page
into one entity. Without it they're three unconnected things.

---

## 4. One page means one citable URL

AI assistants cite specific URLs. Everything currently lives on `/` behind
`#anchors`, so there is exactly one thing to cite no matter what was asked.

A page per service — `/services/facade-restoration/`, `/services/roofing/`,
`/services/garage-repairs/` — gives a model something precise to retrieve and
quote for "who does parapet repair in Manhattan". This also solves §2: instead
of deleting the WordPress pages, replace them with real content.

Not a small job, but it's the difference between being *a* result and being
*the* answer.

---

## 5. Publish answers, not just claims

Models quote text that reads like an answer. Marketing copy — "unmatched
craftsmanship", "elegant, seamless project management" — is unquotable. Specific
facts are quotable.

The portfolio list is already the strongest asset on the site: real buildings
with real addresses (Woolworth, Flatiron, 250 Cabrini, 1285 6th Avenue…). That
is exactly the kind of concrete, verifiable detail that gets retrieved. Keep it
and expand it.

What would help most is an **FAQ section** with genuinely useful answers:

- What does a Local Law 11 / FISP facade inspection involve?
- How long does a parapet rebuild take?
- Do you work on landmarked buildings?
- What boroughs and counties do you cover?
- Are you licensed and insured in New York?

Then wrap it in `FAQPage` schema. **I have not written these** — the answers
have to come from AWR. Invented answers to regulatory questions would be worse
than no FAQ.

---

## 6. Housekeeping

- **Crawlers are not blocked.** Verified GPTBot, ClaudeBot, PerplexityBot,
  OAI-SearchBot and Google-Extended all receive `200`. robots.txt is
  `Allow: all`. Nothing to fix.
- **`llms.txt`** — an emerging convention for a plain-text site summary at
  `/llms.txt`. Cheap to add, but adoption is unproven and no major assistant
  commits to reading it. Worth doing only after the items above.
- **Sitemap mismatch.** Yoast's sitemap is generated by WordPress and describes
  WordPress pages, not the static site. Once §2 is resolved, regenerate it.

---

## What changed in the page

Only the structured data. The new JSON-LD adds `legalName`, `alternateName`,
`disambiguatingDescription` (the AW Rostamani distinction), `slogan`,
`areaServed` for NY/NJ/CT, and a `hasOfferCatalog` listing all eight services as
individual `Service` offers tied back to the organisation `@id`.

Deliberately **not** added, because the facts aren't established: `address`,
`geo`, `openingHours`, `sameAs`, `aggregateRating`. Fabricated structured data
is worse than absent structured data — it gets surfaced as fact.

---

# Tracking: do robots.txt / sitemap.xml need adding, and can ChatGPT referrals be measured?

## robots.txt and sitemap.xml — no, leave them

Yoast already serves both from the WordPress install at the root, and both work:

- `awrgroupinc.com/robots.txt` → `User-agent: * / Disallow:` (allows everything)
- `awrgroupinc.com/sitemap_index.xml` → 200

Dropping a static `robots.txt` into `public_html` would **override** Yoast's
virtual one and become a second thing to keep in sync. No benefit — the existing
one is already permissive, and explicitly allowing GPTBot and friends is
redundant when `*` is allowed.

The sitemap problem solves itself: it currently advertises the four filler pages,
and deleting them makes Yoast regenerate with just `/`.

**Revisit only if WordPress is removed.** Templates are ready in
`deploy/robots.txt` and `deploy/sitemap.xml`, and `build.py` emits them
automatically whenever `--base` is `/` (a plain docroot) instead of `/custom/`.

## Tracking AI referrals — yes, and it's real

ChatGPT appends **`?utm_source=chatgpt.com`** to links it surfaces, and sends
`chatgpt.com` as the `Referer`. Perplexity does the same with its own value.
So the traffic is identifiable.

**But nothing is recording it.** Verified: no analytics on the static homepage,
none on the WordPress pages, none in our build. Zero visibility today.

### Option A — zero install, works right now

Bluehost already keeps raw Apache logs: **cPanel → Metrics → Raw Access Logs**.
Download the `.gz` and run:

```bash
python3 demos/awrgroup-concepts/tools/ai-traffic.py ~/Downloads/awrgroupinc.com-ssl_log.gz
```

It separates two things that are easy to conflate:

- **Referrals** — a human arrived from an assistant. This is the number that
  means an assistant *recommended* the site.
- **Crawlers** — GPTBot, ClaudeBot, PerplexityBot, OAI-SearchBot,
  Google-Extended, CCBot, Applebot-Extended, meta-externalagent and others
  fetching pages. No human involved, but it's the leading indicator: if the
  crawlers never come, the assistants can never cite you.

Matches on both the `utm_source` parameter and the `Referer` header, ignores
same-site and ordinary search referrals, and takes `--days N` to window it.

### Option B — ongoing, one script tag

For continuous tracking, add lightweight analytics. Plausible or Fathom are a
single tag, no cookie banner needed, and show UTM sources natively — a
"chatgpt.com" row appears on its own. GA4 is free but heavier and needs consent
handling. Say the word and I'll add whichever to the build.

### What to expect

Referrals will be zero at first and that is normal — assistants have to crawl
and index a site before they can cite it, and index refreshes take weeks. Watch
the **crawler** section first. Crawlers arriving but no referrals means the
content isn't winning the recommendation. No crawlers at all after a few weeks
means a discoverability problem, not a content one.

---

# Adding Google Analytics 4

## What you need from Google (the only part I can't do)

1. [analytics.google.com](https://analytics.google.com) → sign in
2. **Admin** (gear, bottom-left) → **Create** → **Property**
   - Name: `AWR Group Inc.`
   - Time zone: `(GMT-05:00) New York` · Currency: `US Dollar`
3. Pick an industry (`Real Estate` or `Jobs & Education` both fit) and business size
4. **Create a data stream** → **Web**
   - URL: `https://awrgroupinc.com`
   - Stream name: `AWR website`
5. Copy the **Measurement ID** at the top right — it looks like `G-XXXXXXXXXX`

That ID is the only thing I need.

## Then

```bash
python3 demos/awrgroup-concepts/build.py \
  --domain awrgroupinc.com --base /custom/ --ga G-XXXXXXXXXX
```

Upload the resulting zip as usual. That's it.

### Why it's a build flag and not in the HTML

The working file (`04-hybrid.html`) stays clean, so the dev copy on
stevendias.com never sends hits to AWR's live property and skews their numbers.
The ID only exists in the built output. The flag validates the format and
refuses anything that isn't a real `G-` ID, so a typo fails loudly at build
instead of silently collecting nothing.

Verified in a browser: gtag loads, `dataLayer` initialises, a collect hit fires,
and the page is otherwise unaffected (10 cards, 0 broken images).

## Seeing ChatGPT traffic once it's live

GA4 picks up the `?utm_source=chatgpt.com` parameter automatically. No setup.

**Reports → Acquisition → Traffic acquisition**, then switch the dimension to
**Session source / medium**. `chatgpt.com` appears as its own row. Same for
`perplexity.ai`, `copilot.microsoft.com` and so on.

Two caveats worth knowing up front:

- **Realtime is the only instant report.** Standard reports lag 24–48 hours, so
  don't panic on day one. Use **Reports → Realtime** to confirm it's working:
  load the site on your phone and watch yourself appear.
- **Don't filter out `chatgpt.com` as spam.** It is easy to mistake AI referrals
  for junk referral traffic and exclude them, which defeats the point.

## Privacy

GA4 sets cookies and sends data to Google. For a US contractor with US clients
that is standard practice and generally fine without a consent banner. If AWR
expects EU visitors, GDPR applies and they'd need consent handling — at which
point **Plausible or Fathom** are worth considering instead: no cookies, no
banner required, and they show UTM sources just as clearly. Both are paid
(~$9/mo) where GA4 is free. Say the word and I'll swap the build flag over.
