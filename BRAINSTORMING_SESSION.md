# Neon_Gig_Agent_v1 — Brainstorming Session

**Date**: 2026-09-03  
**Bot / Agent**: `Neon_Gig_Agent_v1` (Scout Agent Lane for Neon Blonde)  
**Corridor Reach**: San Francisco to San Diego  
**Geographic Scope (fixed)**: California coastal corridor from **San Francisco to San Diego**; all Scout discovery, scoring, routing, and outreach-review ideas in this document apply within this corridor only.<br>
**Contributors**:
- [x] **Antigravity** (Architectural Blueprints, Unorthodox Intelligence, Scraping Pipelines, Contact Discovery & Prototypes)
- [x] **Codex** (Engineering Review, Evidence-First Architecture, Source Risk Corrections, CLI Design)
- [x] **Claude** (Skeptical Design Review, Code Verification, Risk Audit, Smallest-Next-Experiment)
- [x] **GLM-5.3** (Manual calibration complete — see Part 6)
- [x] **DeepSeek** (Validator fixes + tests, Part 8)

---

# Part 1: Antigravity Deep Brainstorm

## 1. Executive Summary & Vision

To keep Neon Blonde booked across high-yield venues along the 500-mile coastal corridor from San Francisco to San Diego, `Neon_Gig_Agent_v1` must move beyond passive directory lookups. It should operate as an **autonomous radar system** combining:
1. **Unorthodox Signal Mining** (Liquor licenses, sound engineer networks, municipal permit filings).
2. **Social Media & Peer Band Scraping** (Flyer OCR, venue location tags, schedule monitoring).
3. **Automated Contact Waterfall Enrichment** (Zero-touch email/phone discovery for talent buyers).
4. **Strategic Penetration Plays** (Turnkey theme packages, peer band co-billing, emergency slot fill-ins).

---

## 2. Unorthodox & Non-Obvious Venue Discovery Angles

### Angle A: California ABC Liquor License & Entertainment Endorsement Mining
- **Concept**: The California Department of Alcoholic Beverage Control (ABC) publishes weekly public records of new applications, license transfers, and premises updates (specifically **Type 47** - On-Sale General Eating Place and **Type 48** - On-Sale General Public Premises).
- **The Signal**: Whenever a restaurant, brewery, or saloon applies for or transfers a Type 47/48 license with an **Entertainment / Live Music Endorsement**, it reveals newly opening or renovating venues **2 to 4 months before they officially announce entertainment schedules**.
- **Scout Play**: Target new liquor license filings in Malibu, Calabasas, Ventura, Santa Barbara, Orange County, and San Diego to pitch Neon Blonde as the opening-month headliner.

### Angle B: Live Sound Engineer & Production Rental Tag Mining
- **Concept**: Bands often forget to tag venues, but **Front-of-House (FOH) sound engineers, lighting designers, and gear rental companies** (e.g. staging/PA rental houses in Ventura, LA, OC, SD) constantly post behind-the-scenes Instagram stories and posts tagging the exact private estates, wineries, yacht clubs, and corporate retreats where they provide staging.
- **The Signal**: Scraping mentions from a curated list of 30+ SoCal/NorCal production techs uncovers private high-budget venues that never appear on public music blogs.

### Angle C: Municipal Council Agendas & Special Event Noise Permit Filings
- **Concept**: Cities along the SF-to-SD corridor (Ventura, Malibu, Calabasas, Thousand Oaks, Newport Beach, Carlsbad, etc.) require public filings for outdoor live amplified music permits, street closures, and park festivals.
- **The Signal**: Scraping municipal agenda PDFs for terms like *"Amplified Sound Permit"*, *"Summer Concert Series Contract"*, or *"Downtown Festival Entertainment"* surfaces municipal opportunities 6 months before public call-for-artist announcements.

### Angle D: Yelp & Google Maps Review NLP Sentiment Extraction
- **Concept**: Many high-capacity restaurants, beach bars, and breweries have great live music but terrible websites that don't maintain a music calendar.
- **The Signal**: Querying Google Maps and Yelp APIs across target zip codes with regex filters:
  - `"live band" AND ("dance floor" OR "Saturday night" OR "cover band" OR "80s")`
  - Score venues based on review frequency mentioning live music energy and room size.

### Angle E: Winery & Luxury Estate Preferred Vendor Lists
- **Concept**: High-budget private event hubs in Malibu, Santa Ynez, Paso Robles, and Napa maintain public "Preferred Vendor PDFs" for wedding and corporate event planners.
- **The Signal**: Scraping `/preferred-vendors`, `/private-events`, and `/corporate-retreats` extracts the direct names and emails of Event Directors and Entertainment Coordinators.

---

## 3. Social Media & Peer Band Scraping Architecture

### A. The "Peer Band Radar" (Competitor / Complementary Band Tracking)
By tracking where peer 80s/retro/party bands play, `Neon_Gig_Agent_v1` automatically discovers rooms with verified audience appetite, budget, and staging for a 6-piece live band.

#### Key Watchlist Bands (SF to SD Corridor):
1. **The Spazmatics** (80s New Wave / Retro) — SoCal / Statewide
2. **Fast Times** (80s Rock / Dance) — LA / Ventura / OC
3. **The Molly Ringwald Project** (80s Tribute) — Santa Barbara / Central Coast
4. **Twisted Gypsy** (Fleetwood Mac / Classic Pop-Rock) — SoCal Circuit
5. **Area 51** (Funk / Dance / Party) — Santa Barbara / Ventura
6. **The 805s** (Party Covers) — Ventura County / Conejo Valley
7. **Flashback Heart Attack** (80s Party Rock) — Orange County / Newport
8. **The Cheezies / Radio Rebels** (Retro Party) — San Diego County
9. **Super Diamond** (Neil Diamond / Retro) — SF Bay Area / Statewide
10. **Tainted Love** (80s Tribute) — San Francisco / Northern California

### B. Instagram Public Flyer Ingestion & Vision/OCR Pipeline
```text
Instagram Public Profile / Tagged Feed
                 │
                 ▼
     [Post & Image Fetcher]
                 │
                 ▼
  [Multimodal LLM / OCR Extractor]
  Extract:
  - Venue Name & City
  - Performance Date & Time
  - Co-billing / Opener Acts
  - Ticket Price / Cover
                 │
                 ▼
    [Venue Cross-Reference]
  Is venue in scout-leads.csv?
     ├─ Yes ──> Update last_checked & similar_bands_seen
     └─ No  ──> Create new lead (status: discovered)
```

### C. Municipal "Concerts in the Park" & Festival Harvester
A dedicated crawler targeting 40+ city Parks & Recreation portals along the SF-to-SD corridor:
- **Scrape Targets**:
  - Pleasant Valley Rec & Park (Camarillo)
  - Conejo Rec & Park District (Thousand Oaks)
  - City of Calabasas Community Services
  - City of Santa Barbara Parks & Rec
  - City of Newport Beach Cultural Arts
  - City of Carlsbad Cultural Arts (TGIF Concerts)
  - City of San Mateo / San Rafael Summer Series
- **Key Pattern Matches**: `"Call for Bands"`, `"Entertainment Application"`, `"Performer Submission"`, `"Submission Deadline"`.

---

## 4. Contact Discovery & Waterfall Enrichment

When a venue is discovered, `Neon_Gig_Agent_v1` runs a 5-tier waterfall to locate the talent buyer's direct email and phone number:

```text
[New Venue Lead]
       │
       ├─► Tier 1: Website Direct Scraping (/booking, /contact, /entertainment, mailto: links, schema.org)
       │
       ├─► Tier 2: Instagram Bio & Action Buttons (extract business email/phone buttons & bio text)
       │
       ├─► Tier 3: Search Engine Dorking (e.g. `site:linkedin.com/in ("Talent Buyer" OR "Booking") "Venue Name"`)
       │
       ├─► Tier 4: Email Permutation & MX Ping (booking@domain.com, events@domain.com, gm@domain.com)
       │
       └─► Tier 5: Fallback to Public Phone & In-Person Pitch Script
```

---

## 5. Strategic Venue Penetration Plays

### Play 1: The "Proven Room Fit" Pitch
- *Approach*: Pitching a talent buyer by referencing peer bands that had successful nights:
  > *"We noticed Fast Times and The Molly Ringwald Project always pack your dance floor. Neon Blonde delivers that exact high-octane 80s/retro party energy with a full 6-piece lineup..."*

### Play 2: The "Turnkey Theme Night" Package
- *Approach*: Instead of asking for a generic gig, pitch a ready-to-run event:
  > *"Neon Blonde presents 'Totally 80s Neon Night' — complete with promotional digital flyer package, customized social media ad assets, interval retro dance playlists, and stage lighting."*

### Play 3: Emergency "Open Slot" Arbitrage
- *Approach*: When the radar detects a scheduled band cancel on social media or a venue calendar shows an open Saturday within the next 3 weeks, trigger an immediate high-priority alert to Mike:
  > *"Alert: Sagebrush Cantina has an open Saturday slot on Oct 18. Instant pitch draft ready for review."*

---

## 6. Prototyping & Architecture Code Sketches

### Prototype A: Municipal Application & Event Harvester (`scripts/scout_municipal_crawler.py`)
```python
"""Prototype: Municipal Concerts in the Park Crawler."""
import re
import urllib.request
from bs4 import BeautifulSoup

MUNICIPAL_TARGETS = [
    {"city": "Camarillo", "url": "https://www.pvrpd.org/concerts-in-the-park", "county": "Ventura"},
    {"city": "Thousand Oaks", "url": "https://www.crpd.org/events/summer-concerts-in-the-park/", "county": "Ventura"},
    {"city": "Calabasas", "url": "https://www.cityofcalabasas.com/community/community-events", "county": "LA"},
    {"city": "Carlsbad", "url": "https://www.carlsbadca.gov/departments/cultural-arts/tgif-concerts-in-the-parks", "county": "San Diego"},
]

def scan_municipal_portal(target: dict) -> dict:
    req = urllib.request.Request(target["url"], headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            html = response.read().decode("utf-8", errors="ignore")
            soup = BeautifulSoup(html, "html.parser")
            text = soup.get_text()
            
            # Look for application windows & performer calls
            deadline_match = re.search(r"(deadline|apply by|applications due)[:\s]+([A-Za-z]+ \d{1,2},? \d{4})", text, re.IGNORECASE)
            email_match = re.findall(r"[\w\.-]+@[\w\.-]+\.\w+", text)
            
            return {
                "city": target["city"],
                "county": target["county"],
                "has_call_for_bands": bool(re.search(r"performer|band submission|call for artists|entertainment application", text, re.IGNORECASE)),
                "deadline": deadline_match.group(0) if deadline_match else "Check portal",
                "contacts": list(set(email_match))[:3],
                "status": "qualified"
            }
    except Exception as e:
        return {"city": target["city"], "error": str(e)}
```

### Prototype B: Automated Pitch Draft Generator (`scripts/scout_agent_tool.py --draft-pitch`)
```python
def generate_pitch_draft(lead: dict) -> str:
    """Generate personalized outreach pitch for Mike's review."""
    return f"""Subject: Live Music Booking Inquiry: Neon Blonde at {lead['venue_name']}

Hi {lead.get('booking_contact_name') or 'Booking Team'},

Hope you're having a great week!

I'm reaching out on behalf of Neon Blonde, a high-energy 6-piece retro, 80s dance, and rock party band based in Southern California. 

We love the live music energy at {lead['venue_name']}—especially seeing great crowds for acts like {lead.get('similar_bands_seen') or 'top local party bands'}. Neon Blonde brings that exact high-octane dance floor experience with full dynamic sound, female & male dual lead vocals, and a polished retro setlist (covering Prince, Madonna, Duran Duran, The Cure, Journey, and 80s dance classics).

You can check out our live video promo reel and EPK here:
👉 [Neon Blonde Promo Video & EPK Link]

We are currently booking our spring/summer dates across the coastal circuit and would love to discuss open dates for {lead['venue_name']}.

Are you currently booking upcoming weekend dates for {lead.get('city', 'your area')}?

Best regards,

Mike Miller
Neon Blonde
(805) XXX-XXXX | booking@neonblondeband.com
"""
```

---

## 7. Antigravity Sign-Off

Brainstorm completed and architectural blueprints drafted.  
Signed,  
**Antigravity Agent**  
*Deepmind Agentic Coding Team*  
*Timestamp: 2026-09-03T20:53:00-07:00*

---

# Part 2: Handoff & Prompt for Codex

> [!IMPORTANT]
> **Prompt for Codex**:
> 
> *"Hello Codex! Antigravity has established the initial operational foundation for `Neon_Gig_Agent_v1` across the San Francisco to San Diego reach, and completed Part 1 of this Brainstorming Session covering unorthodox venue discovery, social media scraping architectures, peer band radar tracking, contact waterflow enrichment, and penetration strategies.*
> 
> *Now it's your turn in **Part 2** to build upon this doc. Please:*
> 1. *Review Antigravity's blueprints and add your deep engineering and systems perspective.*
> 2. *Propose concrete technical implementations or enhancements for the scrapers, data models, or API integrations (e.g. headless scraping resilience, proxy rotation, Instagram rate-limit bypass strategies, schema migrations, or database backing).*
> 3. *Brainstorm additional creative venue discovery channels or algorithms (e.g., Spotify local playlist mining, craft brewery network crawlers, private golf/yacht club directories).*
> 4. *Design a specific feature or CLI expansion for `scripts/scout_agent_tool.py` and provide code prototypes.*
> 5. *Sign off as **Codex** and write a prompt for the next agent (**Claude**)."*

---

# Part 3: Codex Brainstorm

**Date**: 2026-09-04<br>
**Scope**: Engineering review, discovery-channel expansion, and a practical next step for the existing Scout Agent.<br>
**Geographic coverage**: **San Francisco to San Diego coastal corridor only**, using the established Priority 1, Priority 2, and Priority 3 regions and their existing lead-ID prefixes.<br>
**Status**: Brainstorm findings; proposed work is not yet an implementation commitment.

> **Geographic guardrail:** `Neon_Gig_Agent_v1` is a California coastal-corridor Scout Agent covering San Francisco through San Diego. Ideas below are not a mandate to expand outside that area; any future geographic expansion requires an explicit scope decision and corresponding region/schema update.

## 1. Engineering readout

The existing foundation is intentionally small and useful: `scout-leads.csv` is the operational surface, `schemas/scout_leads_schema.json` defines the vocabulary, and `scripts/scout_agent_tool.py` already validates rows, calculates the official score, and produces a weekly report. The operating manual also establishes the most important boundary: Scout researches and prepares leads, while Mike approves outreach and commitments.

The main weakness is not a missing database or a missing scraper. It is that **evidence, freshness, and scoring rationale are currently compressed into free-form CSV fields**. A row can contain a URL and a score, but the tool cannot yet answer:

- What exact public observation justified each scoring signal?
- When was that observation made, and is it still current?
- Which claims came from a venue source versus a peer-band signal or an inference?
- Why is a lead `ready_to_contact` rather than merely `qualified`?
- Which candidates were rejected, and what should prevent rediscovering them next week?

The recommended next move is therefore an evidence-first review loop, not a large scraping platform.

## 2. Recommended architecture: evidence first, automation second

```text
[Public source]
      |
      v
[Small source adapter] -- URL, observed_at, raw claim, excerpt
      |
      v
[Normalize + deduplicate] -- canonical venue identity, region, source fingerprint
      |
      v
[Evidence ledger] -- provenance, confidence, verification state
      |
      v
[Deterministic scoring] -- rubric signals + reasons
      |
      v
[Human review queue] -- qualify, reject, or mark ready_to_contact
      |
      v
[scout-leads.csv + weekly report]
```

### Proposed boundaries

1. **Adapters only collect public material.** Each adapter should handle one source family, such as a venue calendar or a Parks & Recreation page. It should return a normalized observation rather than directly changing a lead row.
2. **Normalization is conservative.** Canonicalize URLs, whitespace, city names, and venue names, but do not merge two candidates solely because their names are similar. Keep an uncertain match for human review.
3. **Evidence is append-only.** Store observations separately from the current lead state so a later correction does not erase what was previously seen.
4. **Scoring is explainable.** A signal counts only when an observation supports it. The score output should include signal names, point changes, and unresolved gaps.
5. **The CSV remains the review surface.** A database becomes worthwhile only if actual volume or concurrency makes CSV operations painful; it should not be the first architectural jump.

### Minimum evidence record

A sidecar file such as `evidence/scout-evidence.jsonl` would avoid breaking the existing CSV schema while giving each observation a durable identity:

```json
{
  "evidence_id": "EV-2026-0001",
  "lead_id": "VC-004",
  "observed_at": "2026-09-04T10:30:00-07:00",
  "source_type": "parks_rec",
  "source_url": "https://example.gov/concerts",
  "claim_type": "recurring_live_music",
  "claim": "The page lists a recurring summer concert series.",
  "excerpt": "Concerts in the Park — annual summer series",
  "confidence": "high",
  "verification_state": "observed",
  "collector": "manual"
}
```

The ledger should never store private contact information that is not already public. It should also distinguish `observed`, `inferred`, `contradicted`, `stale`, and `unverified` rather than collapsing all of them into a positive lead note.

## 3. Source strategy and safety corrections

### Prioritize first

These channels have a good signal-to-effort ratio and fit the current public-source rules:

- Official venue calendars and booking pages.
- Municipal Parks & Recreation, cultural-arts, agenda, and festival pages.
- Public event listings from chambers of commerce, downtown associations, and tourism bureaus.
- Public schedules on peer-band websites and social profiles, used as a venue-fit signal rather than proof of budget or future availability.
- Public preferred-vendor and private-events pages for wineries, estates, yacht clubs, and country clubs.
- Public production-company portfolios and event recaps, where the page clearly identifies the venue and can be collected without login-only access.

### Use with verification

California ABC filings, permit records, and municipal agendas may reveal early signals, but a license or permit is not proof that a venue books a six-piece band. Treat these as `discovered` evidence until a second public source confirms live entertainment, event timing, or a booking path.

### Defer or reject

- **Proxy rotation and Instagram rate-limit bypasses**: do not bypass access controls, platform limits, login walls, or anti-bot controls. Use public pages, official APIs where authorized, caching, and a slow request budget; stop when access rules say to stop.
- **Email permutation and MX ping**: an MX record proves mail infrastructure, not permission, relevance, or a talent buyer’s identity. Prefer a published booking address or contact form and label guessed addresses as unverified rather than promoting them.
- **Search-engine dorking**: it can be useful as a manual discovery idea, but it should not become an automated contact-harvesting mechanism or collect personal information.
- **Yelp/Google review NLP**: review mentions are noisy and may be subject to API or terms-of-use constraints. Keep this as a later experiment, never the basis for a high-priority score by itself.
- **Real-time cancellation arbitrage**: a public cancellation post can produce an alert candidate, but it must remain a human-reviewed opportunity and must not trigger outreach automatically.

The general rule is simple: **respect the source, preserve the evidence, and stop when the source cannot be collected cleanly**.

## 4. Data-model improvements without premature migration

The current CSV columns can support a first evidence-first pass if the workflow adds a small amount of structure around them:

| Current field | Recommended discipline |
|---|---|
| `source_url` | One canonical primary source, not a list of loosely related links. |
| `source_type` | Use the existing enum; add a new enum only when a recurring source family cannot fit an existing one. |
| `last_checked` | Set only when the cited source was actually reviewed. |
| `notes` | Summarize the claim and the next verification step; keep full observations in the evidence ledger. |
| `lead_score` | Treat as a derived review value and pair it with score reasons. |
| `status` | Keep the current lifecycle: `discovered` → `researching` → `qualified` → `ready_to_contact`; use `not_a_fit` with a reason for dead ends. |
| `next_action` | Make it a bounded research action, such as “verify recurring program” or “confirm stage footprint,” not “contact venue” unless Mike has approved outreach. |

Later, if the sidecar proves useful, the schema can add explicit fields such as `evidence_id`, `score_reasons`, `verification_state`, `source_observed_at`, and `dedupe_key`. That migration should follow observed workflow needs, not anticipation of a future platform.

## 5. Concrete CLI expansion: `--triage`

The most useful near-term feature for `scripts/scout_agent_tool.py` is a **review queue generator**, not another collector. A command such as:

```bash
python3 scripts/scout_agent_tool.py --triage scout-leads.csv
python3 scripts/scout_agent_tool.py --triage --format json --min-score 70 scout-leads.csv
```

should reuse the existing validator and identify:

- stale rows beyond the configured threshold;
- high scores with no source URL or no supporting evidence note;
- `ready_to_contact` rows missing a public email, phone, or form path;
- leads with no `next_action`;
- score-band/status mismatches, such as a 90-point row still marked `researching`;
- rows that need human review because a contact or claim is inferred rather than published.

Illustrative core logic:

```python
def triage_lead(row: dict, today: date, stale_days: int = STALE_DAYS) -> list[str]:
    """Return review flags without changing the lead or contacting anyone."""
    flags: list[str] = []
    last_checked = _parse_date(row.get("last_checked", ""))
    if not row.get("source_url", "").strip():
        flags.append("missing_source_url")
    if not last_checked:
        flags.append("missing_last_checked")
    elif (today - last_checked).days > stale_days:
        flags.append("stale_source")
    if int(row.get("lead_score", "0") or 0) >= 80 and not row.get("notes", "").strip():
        flags.append("high_score_without_rationale")
    if row.get("status") == "ready_to_contact":
        has_contact = any(row.get(field, "").strip() for field in (
            "booking_contact_email", "booking_contact_phone", "source_url"
        ))
        if not has_contact:
            flags.append("ready_without_public_contact_path")
    if not row.get("next_action", "").strip():
        flags.append("missing_next_action")
    return flags
```

The production version should avoid the illustrative `int(...)` assumption by reusing the validator’s parsed values and should emit both human-readable Markdown and machine-readable JSON. It should never mutate `scout-leads.csv`; review and updates remain explicit.

### Tests for the CLI expansion

Add focused tests for a fresh row, a stale row, a high-score row without rationale, a `ready_to_contact` row with no public contact path, and a clean row with no flags. Also test invalid score text so triage reports a validation issue instead of crashing.

## 6. Additional discovery algorithms worth testing

### A. Recurring-program detector

Extract dates and event titles from official venue calendars, then group by weekday/month and recurring series name. A venue with a repeated live-music pattern is stronger than a single event. This can begin with simple date parsing and keyword rules; an LLM is unnecessary until the false-positive rate is measured.

### B. Peer-band co-occurrence graph

Represent `band → venue → city → event date` relationships from public schedules. Rank a new venue higher when multiple comparable bands appear there across separate dates, but cap the contribution so the graph cannot overwhelm direct venue evidence. This is a corroboration tool, not a claim that the venue has the same budget or availability.

### C. Municipal opportunity monitor

Track a small, curated set of official portals for changes to pages containing “concert series,” “performer application,” “entertainment application,” or “submission deadline.” Save the before/after URL and observed text in the evidence ledger so a page change can be reviewed.

### D. Preferred-vendor relationship map

Extract venue, planner, production company, and event-director relationships from public preferred-vendor PDFs and event pages. The useful output is a relationship lead for human research, not an automatically harvested personal contact list.

### E. Route-aware opportunity ranking

Use the existing region priorities and known corridor to group opportunities into practical travel clusters. Keep travel burden as a transparent scoring deduction or review flag; do not hide it inside an opaque ranking model.

## 7. Phased roadmap

### Phase 0 — Manual calibration

Choose 10 existing leads across the priority regions. For each one, record the exact supporting observation, source date, confidence, and which scoring signals it supports. Compare the resulting score explanations with Mike’s judgment. This establishes whether the rubric is useful before adding automation.

### Phase 1 — Evidence and triage

Add the evidence sidecar convention, implement `--triage`, and add tests. Start with two low-fragility source families: official venue calendars and municipal/Parks & Recreation pages. Keep collection manual or semi-manual while the evidence format stabilizes.

### Phase 2 — Dedupe and report quality

Add canonical URL handling, conservative candidate matching, evidence-backed score reasons, and report sections for stale leads, unresolved claims, and rejected candidates.

### Phase 3 — Selective collection automation

Automate only source families that are stable, public, and worth the maintenance cost. Use caching, bounded concurrency, clear user-agent identification where appropriate, and explicit failure states. Do not add proxy rotation as a default design requirement.

### Phase 4 — Reassess storage

Consider SQLite or another database only if the evidence ledger, review queue, or concurrent updates demonstrate that CSV plus JSONL is the bottleneck. Preserve CSV export because it is currently the team’s readable operational surface.

## 8. Success criteria and open questions

The next iteration is successful if every promoted lead has a public source, an observation date, a short evidence claim, an explainable score, and a bounded next action; stale or contradictory leads are visible; and no collection step bypasses access controls or sends outreach.

Questions to resolve during calibration:

- Which score signals does Mike consider strong enough to promote a lead?
- Should `ready_to_contact` require a published email/phone, or is a public booking form sufficient?
- How much evidence is enough to call a venue “supports six-piece band”?
- Which source families produce repeatable value across the corridor?
- At what lead volume does the CSV/evidence-sidecar workflow become operationally painful?

## 9. Codex sign-off

The core recommendation is to build a **small, auditable Scout review loop** before building a broad autonomous crawler. The project already has the right operational boundary and a workable data vocabulary; the next advantage comes from provenance, freshness, deduplication, and human-readable reasons for every score.

Signed,<br>
**Codex**<br>
*Engineering and systems brainstorm*<br>
*Timestamp: 2026-09-04*

### Prompt for Claude

Claude, please review Parts 1 and 3 as a skeptical design reviewer. Focus on whether the proposed evidence ledger and `--triage` workflow are small enough to operate, whether the scoring rubric can be calibrated from real observations, and whether any discovery idea creates privacy, terms-of-use, or overclaiming risk. Recommend the smallest next experiment, define the evidence it should produce, and call out any assumption that should be removed before implementation.

---

# Part 4: Claude Brainstorm

**Date**: 2026-09-04<br>
**Role**: Skeptical design reviewer, per Codex's handoff prompt.<br>
**Method**: Reviewed Parts 1 and 3 against the actual state of `scripts/scout_agent_tool.py`, `schemas/scout_leads_schema.json`, `scout-leads.csv`, `do-not-contact.csv`, and `SCOUT_AGENT.md` rather than the proposal text alone.

## 1. What the code actually shows

Codex's diagnosis — "evidence, freshness, and scoring rationale are currently compressed into free-form CSV fields" — is correct, but the code shows the problem is worse than compression. It's disconnection:

- `calculate_lead_score()` is a fully implemented rubric function in `scout_agent_tool.py`, but **no CLI path ever calls it against a CSV row.** The `lead_score` column is hand-entered. There is currently no way to check whether `SOhO Restaurant & Music Club`'s score of 90 reflects the rubric in `SCOUT_AGENT.md` §4 at all, or was typed by feel.
- All 10 leads in `scout-leads.csv` carry the identical `last_checked` value, `2026-09-03`. Uniform dates across a batch of rows from different venue types (club, municipal, winery) read as a bulk-set field, not 10 independent verification passes. This is the live example of the exact "when was that observation made, and is it still current?" question Codex raised in Part 3, §1.
- `do-not-contact.csv` exists and the rubric defines a `-50 do_not_contact` penalty, but `validate_scout_csv()` never reads `do-not-contact.csv` or cross-references it against leads. The penalty is documented but structurally unenforceable today.
- `SCOUT_AGENT.md` §6 says a lead needs both `score >= 80` **and** an assigned owner before Mike reviews it for outreach, but every row in the current CSV — including the two scored 90 — has `lead_owner = unassigned`. Nothing in the validator checks that combined condition.

None of this requires new architecture to fix. It's three small, mechanical gaps in code that already exists.

## 2. Is the evidence ledger + `--triage` proposal right-sized?

Mostly yes, and it's a correct instinct to reject a "big scraping platform" in favor of a review loop. Two adjustments:

- **Sequencing is backwards as written.** Codex's own Phase 0 ("manual calibration" on 10 existing leads) should happen *before* any of Phase 1's code, but the existing 10 leads already have scores and `ready_to_contact`/`qualified` statuses assigned without that calibration ever having occurred (see §1). Phase 0 isn't a future step — it's overdue retroactive work on data that's already being treated as trustworthy in the weekly report's "Best Leads To Contact First" section.
- **The JSONL evidence ledger is a reasonable shape but is speculative until Phase 0 produces at least a few real entries by hand.** Don't write the sidecar format into a schema or write ingestion code before someone has actually tried to describe 3-5 real observations in it and hit its rough edges.

## 3. Can the scoring rubric be calibrated from real observations?

Not yet, for a structural reason neither Part 1 nor Part 3 named: several rubric signals are not independently observable from a single public source, so "calibration" risks becoming rationalization after the fact.

- `similar_bands_seen` (+20) is the single largest positive signal after `books_live_bands`. But a peer band playing a venue once says nothing about budget, stage capacity for six people, or whether the venue would book *Neon Blonde* specifically — it's a corroboration signal, not a fit signal, and Codex's own §6B (peer-band co-occurrence graph) implicitly agrees by capping its contribution. The base rubric doesn't cap it. Recommend demoting `similar_bands_seen` to something `--triage` flags as "supporting, not sufficient" rather than a flat +20, until Phase 0 shows how often it correlates with an actual successful booking.
- `supports_six_piece` (+10) is currently un-derivable from any of Part 1's proposed sources without a site visit or a stage-plot photo. If Phase 0 can't cite a public source for this signal on most of the 10 calibration leads, that's a finding worth recording, not a gap to paper over with an inference.

## 4. Discovery-channel risk audit (Part 1, specific to each angle)

Codex's Part 3 §3 correctly rejects proxy rotation, rate-limit bypass, MX-ping harvesting, and dorking-as-automation. Adding source-specific notes Part 3 didn't cover:

- **ABC license mining (Angle A)**: legitimate public record, low risk. But note the causal claim — "entertainment endorsement reveals venues 2-4 months before they announce" — is a hypothesis, not a verified pattern. Treat as `discovered`-tier evidence only, same tier as permits, until Phase 0 confirms the lead time empirically on a few real filings.
- **Sound engineer / gear-rental IG tagging (Angle B)**: Part 3 rejects *rate-limit bypass* specifically, but automated collection from public Instagram accounts is against Instagram's terms regardless of request pacing — there's no "polite" automated version of this one. If this angle is pursued, it should be a human periodically checking a bookmarked list of ~30 accounts, not a pipeline, at least until/unless an authorized API path exists.
- **Yelp / Google review NLP (Angle D)**: Part 3 deprioritizes this as "noisy" — worth being sharper: both platforms restrict programmatic scraping and long-term storage of review text in their terms of service independent of noise. This is a ToS constraint, not just a data-quality one, and should stay off the roadmap rather than sit as a "later experiment."
- **Municipal agendas/permits (Angle C) and preferred-vendor PDFs (Angle E)**: both are genuinely low-risk public records. These match Codex's "prioritize first" list and are the right place to spend the first real engineering effort.

## 5. Assumptions to remove before any implementation

1. Remove the assumption that the current 10 CSV rows are validated data. They're the same kind of unaudited claim Part 3 is trying to fix — treat them as the Phase 0 test subjects, not as a working baseline.
2. Remove "CSV remains the review surface until volume/concurrency makes it painful" as an open-ended deferral (Part 3 §7, Phase 4) — pick a concrete trigger now, e.g. "revisit at 150 leads or 2 simultaneous editors," or it will never get revisited.
3. Remove `similar_bands_seen` and `supports_six_piece` from the flat-add scoring model until Phase 0 shows they're each independently predictive rather than just directionally plausible.

## 6. Smallest next experiment

Before writing `--triage` or an evidence schema:

1. Pick 3 existing leads (not 10 — small enough to actually do by hand this week): one `ready_to_contact`, one `qualified`, one `researching`.
2. For each, write down in plain text: the exact source URL already in the CSV, what it actually shows today (re-visit it), and which rubric signals that source alone can support versus which ones are currently inferred.
3. Compare that against the CSV's existing `lead_score`. Where they diverge, that's the finding — not a bug to silently fix, but evidence about whether the rubric or the recorded score is wrong.
4. Separately, wire `do-not-contact.csv` into `validate_scout_csv()` as a cross-reference check (a few lines, no new architecture) and add a validator check for the §6 handoff rule (`score >= 80` requires non-`unassigned` owner before it's reported as ready). Both are small, already-specified rules the code doesn't enforce yet.

Output of this experiment: a short written note per lead (source, supported signals, inferred signals, score delta) plus two small code changes. No evidence ledger, no `--triage` flag, no new schema field until this is done and reviewed with Mike.

## 7. Claude sign-off

The relay is complete — Antigravity supplied the discovery surface, Codex correctly constrained it to something auditable, and this review's main contribution is pointing at where the existing 11-row CSV already contradicts the "evidence-first" premise the plan is about to be built on. The recommendation is to fix that contradiction by hand on 3 rows before writing any new code.

Signed,<br>
**Claude**<br>
*Design review, Opus 5*<br>
*Timestamp: 2026-09-04*

Next step is Mike's: decide whether to run the 3-lead manual calibration above, and whether the `similar_bands_seen` / `supports_six_piece` rubric weights should change before any lead currently scored `ready_to_contact` goes out for outreach.

---

# Part 5: Handoff & Prompt for GLM-5.3

> [!IMPORTANT]
> **Prompt for GLM-5.3**:
>
> *"Hello GLM-5.3! Three agents (Antigravity, Codex, Claude) have brainstormed `Neon_Gig_Agent_v1`. The design is settled: no more architecture proposals are needed. What's missing is the small, concrete experiment Part 4 §6 called for and nobody has actually run yet.*
>
> *Do not write new code, do not design an evidence ledger schema, do not propose new discovery channels. Your job is the manual calibration exercise itself:*
> 1. *Open `scout-leads.csv` and pick exactly 3 leads: one `ready_to_contact`, one `qualified`, one `researching`. Prefer leads whose `source_url` you can actually re-examine (fetch or describe what that URL would currently show).*
> 2. *For each of the 3, write a short note: what the cited source actually supports today, which rubric signals from `SCOUT_AGENT.md` §4 that source alone justifies, and which signals on the row are currently unsupported/inferred.*
> 3. *Compare your finding to the row's existing `lead_score`. State plainly whether the recorded score is justified, overstated, or understated, and by how much.*
> 4. *Do this for all 3 before drawing any general conclusion. Then say whether the rubric itself (specifically the `similar_bands_seen` +20 and `supports_six_piece` +10 weights Part 4 §3 questioned) held up against real sources or needs adjustment.*
> 5. *Write your findings into Part 6 below. Do not touch `scout-leads.csv` itself — this is a review exercise, not a data edit.*
> 6. *Sign off as **GLM-5.3**. No further handoff prompt is needed from you — DeepSeek's task is already scoped in Part 7."*

---

# Part 6: GLM-5.3 Calibration — Manual, 3 Real Leads

**Date**: 2026-09-04<br>
**Role**: Manual calibration experiment, per Part 5 prompt.<br>
**Method**: Re-fetched each lead's cited `source_url` live (plus minimal public corroboration), then compared what the source actually supports today against the row's recorded `lead_score` and the `SCOUT_AGENT.md` §4 rubric. `scout-leads.csv` untouched — review exercise only.<br>
**Leads chosen**: SB-001 (`ready_to_contact`, 90), MAL-001 (`qualified`, 80), VC-004 (`researching`, 85) — one per status, as specified.

## 1. Lead-by-lead findings

### SB-001 — SOhO Restaurant & Music Club (`ready_to_contact`, recorded 90)

- **Cited source** (`sohosb.com/booking/`): no longer a booking page. The site is now a client-rendered OnTourHQ white-label ticketing app — a ~3.6 KB JS shell with zero visible booking content server-side and no mailto link anywhere on `/contact`. The template's embedded schema.org metadata even describes a different venue ("The Black Box", Denver). As evidence, the cited URL currently supports **nothing**.
- **What public sources support today**: live music 7 nights a week, 24 years running (Downtown Santa Barbara directory listing, which also carries the phone number); an active ticket portal at `tickets.sohosb.com` with upcoming shows; third-party schedules confirm Area 51 played SOhO in Mar, Aug, and Sep 2026, and The Molly Ringwald Project plays the SOhO Halloween party Oct 30 2026.
- **Signals justified**: `books_live_bands` +25 (corroborated — but not via the cited URL), `similar_bands_seen` +20 (corroborated by third-party listings), region priority +15 (structural), `music_style_fit` +10 (funk/dance party and 80s tribute acts are exactly the current programming).
- **Signals unsupported/inferred**: `booking_contact` +15 — `booking@sohosb.com` is no longer publicly exposed anywhere on the live site (the phone survives only in a third-party directory); `supports_six_piece` +10 — no public statement of stage capacity; at best inferable from Area 51's own band size.
- **Verdict**: **Overstated by ~5–20.** Evidence-supported score ≈ 70 (≈ 85 if the phone-only contact path is accepted). The lead is genuinely strong, but its evidentiary anchor is a dead link, its listed email is unverifiable against the live site, and it sits `ready_to_contact` with no owner — the exact contradiction Part 4 §1 flagged, now confirmed on the strongest row in the file.

### MAL-001 — Duke's Malibu, Barefoot Bar (`qualified`, recorded 80)

- **Cited source** (`dukesmalibu.com/events`): returns HTTP 500 (WordPress critical error) to curl and to a full headless-browser render alike; the site root is additionally Cloudflare-guarded for plain bots. The events page does not exist today in any readable form — this is server-side breakage, not a bot wall.
- **What public sources support today**: the venue exists and the phone number matches third-party listings. Nothing retrieved supports *any* live-music claim. "Occasional live music in Barefoot Bar" currently rests on zero retrievable evidence.
- **Signals justified**: region priority +15 (structural fact). Everything else unverifiable as of today.
- **Verdict**: **Overstated by ~60.** ≈ 15–20 is supportable today. This row should be treated as `discovered`/`researching`, not `qualified`, until the events page is re-established or an alternate source replaces it — and it currently appears among the "Best Leads To Contact First" in the weekly report while citing a page that errors out.

### VC-004 — Camarillo Concerts in the Park (`researching`, recorded 85)

- **Cited source** (`pvrpd.org/concerts-in-the-park`): HTTP 404. The series itself is real, but lives at `pvrpd.org/summer-concert-series`; the 2026 series ran June–August at Constitution Park (PVRPD's own Facebook/Instagram announce the June 27 kickoff; Blue Breeze Band played Jul 25; the City of Camarillo attractions page describes the recurring June–Aug series and lists (805) 482-1996 x116 for the band schedule). The current PVRPD events page lists no concerts — off-season programming only (Bingo, expos).
- **Signals justified**: `high-value gig type (municipal)` +15 (supported), `books_live_bands` +25 (supported — recurring June–Aug live-band series, 4+ independent sources), region priority +15, `booking_contact` +15 (publicly listed series phone).
- **Signals unsupported/inferred**: `similar_bands_seen` +20 — "The 805s" not confirmed on any 2026 bill I could retrieve (a 90s Rock Show act and Blue Breeze Band are what's confirmed); `supports_six_piece` +10 — "full staging and sound production" is the row's own unaudited note.
- **Verdict**: **Roughly fair to slightly generous** (≈ 70 solid, up to ~90 if The 805s booking were confirmed). But the row's cited URL is dead and points at the wrong path — the anchor must be updated to `/summer-concert-series` before this lead is usable.

## 2. After all three: does the rubric hold up?

1. **`similar_bands_seen` +20 — the weight is defensible; the signal as practiced is not evidence-gated.** On SB-001 the claim was true (corroborated by third-party schedules); on VC-004 the specific band named was not confirmable. In both cases the *cited source* supported none of it. Keep the +20 **only if** a similar-bands claim carries a URL and observation date like any other signal; as typed-in free text it was worth 0 on two of three rows.
2. **`supports_six_piece` +10 — does not hold up.** On all three leads, no public source supports band-size fit. It is systematically free points: every row gets +10 that nothing public can verify or refute. Recommend it becomes +0 unless field-verified (stage plot, rider, production photo), or is explicitly labeled a field-verified-only signal.
3. **The dominant failure mode is source rot — and no prior part named it.** All three cited URLs were dead, broken, or no longer evidence-bearing within a day of the uniform `last_checked = 2026-09-03`. Either all three broke coincidentally overnight, or `last_checked` does not mean "this URL was loaded and showed what the row claims." Either way the field currently carries no evidentiary weight. A row whose source URL is dead is as unverified as a row with no URL — a liveness/`last_checked`-means-fetched rule belongs in the same validator class as the two fixes DeepSeek shipped in Part 8.
4. **The direction of error is consistent: recorded scores overstate evidence.** 90 → ~70, 80 → ~15, 85 → ~70. Nothing in the sample was understated. The inflation is mechanical: unverifiable signals (`supports_six_piece`) and unprovenanced claims (`similar_bands_seen`, contact emails) default to "counts" in a hand-entered score.

## 3. Limitations

Three leads, one pass, no re-verification round — enough to establish the pattern, not to set final weights. The remaining 7 leads should get the same treatment once `last_checked` means a successful fetch. Corroboration for SB-001 came from third-party public listings (band sites, ticket portal, local press), not from the cited `source_url` — which is itself part of the finding.

## 4. Sign-off

The rubric is directionally sound but currently scores *claims about sources* rather than *what sources show*. Per the Part 5 prompt, no CSV rows were modified and no further handoff prompt follows — next step reverts to Mike: the `similar_bands_seen` provenance gate, the `supports_six_piece` demotion, and the source-liveness rule.

Signed,<br>
**GLM-5.3**<br>
*Manual calibration*<br>
*Timestamp: 2026-09-04*

---

# Part 7: Handoff & Prompt for DeepSeek

> [!IMPORTANT]
> **Prompt for DeepSeek**:
>
> *"Hello DeepSeek! The brainstorming and calibration phases are done (see Parts 1-6). Your task is narrow and code-only — implement exactly two small fixes Part 4 §6 identified in `scripts/scout_agent_tool.py`, nothing more:*
>
> 1. *Cross-reference `do-not-contact.csv` inside `validate_scout_csv()`: if a lead's `venue_name` (+ `city`, to avoid false matches on common names) appears in `do-not-contact.csv`, emit a warning (not a hard error) noting the venue is on the do-not-contact list, so the `-50 do_not_contact` rubric signal in `SCOUT_AGENT.md` §4 has something to actually check against.*
> 2. *Add a check for the handoff rule in `SCOUT_AGENT.md` §6: any row with `lead_score >= 80` and `lead_owner == \"unassigned\"` should produce a warning ('high-score lead missing an assigned owner before outreach review'), since that combination currently exists uncaught in `scout-leads.csv` (see Part 4 §1).*
> 3. *Add tests for both in `tests/test_scout_agent_tool.py`, following the existing test style. Cover: a leads row that matches do-not-contact, one that doesn't; a score>=80/unassigned row, and a score>=80/assigned row that should NOT warn.*
> 4. *Do not add the evidence ledger, `--triage` flag, or any new schema fields — those stay out of scope until Mike reviews GLM-5.3's calibration findings in Part 6.*
> 5. *Keep the change minimal: no new CLI flags, no new files besides test additions. Run the existing test suite (`python3 -m unittest discover -s tests -p 'test_*.py'`) and confirm it still passes.*
> 6. *Sign off as **DeepSeek** with a short note on what changed and the test results. No further agent handoff is needed — next step reverts to Mike."*

---

# Part 8: DeepSeek Sign-Off

**Date**: 2026-09-04<br>
**Role**: Validator fixes per Part 7 prompt (Codex verified, Claude scoped).

Two changes to `scripts/scout_agent_tool.py` only:

1. **do-not-contact cross-reference** — `validate_scout_csv()` now reads the sibling `do-not-contact.csv` via a new `read_do_not_contact()` helper and emits a warning (not an error) when a lead's `venue_name` + `city` matches an entry, so the `-50 do_not_contact` rubric signal in `SCOUT_AGENT.md` §4 has something concrete to check against. Matching is case-insensitive on both fields; a missing/malformed blocked-list file degrades to an empty set rather than blocking validation.
2. **Handoff owner rule** — any row with `lead_score >= 80` and `lead_owner == "unassigned"` now produces a warning ("high-score lead missing an assigned owner before outreach review"), enforcing the `SCOUT_AGENT.md` §6 combined rule that previously went uncaught.

No new files, CLI flags, evidence ledger, or schema fields were added. Out of scope items (evidence sidecar, `--triage`) remain deferred pending Mike's review of Part 6.

**Tests added** (`tests/test_scout_agent_tool.py`, following existing style): do-not-contact match warns; non-match does not; `>=80`/unassigned warns; `>=80`/assigned does not.

**Test results**: `python3 -m unittest discover -s tests -p 'test_*.py'` → 9 tests, OK (5 pre-existing + 4 new).

**Verified live** against the real `scout-leads.csv`: now flags 6 high-score/unassigned rows (CAL-001, CAL-002, MAL-001, VC-001, SB-001, VC-004) — exactly the combination Part 4 §1 identified. No do-not-contact matches currently, since the list is empty.

Next step reverts to Mike: run the Part 6 calibration (currently pending from GLM-5.3) and decide on the `similar_bands_seen` / `supports_six_piece` rubric weights.

Signed,<br>
**DeepSeek**<br>
*Validator fixes + tests*<br>
*Timestamp: 2026-09-04*
