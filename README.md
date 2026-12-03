# Neon_GigAgent_V1

`Neon_Gig_Agent_v1` is the dedicated venue prospecting and lead discovery agent for **Neon Blonde** (a 6-piece energetic retro, dance, and rock party band).

## Overview

Scout Agent identifies, qualifies, scores, and tracks potential live music venues, private clubs, festival stages, and municipal concert series before they enter the booking pipeline.

### Target Regions (Reach: San Francisco to San Diego)
- **Priority 1**: Ventura County, Santa Barbara County, Malibu & Calabasas (High venue density & core circuit)
- **Priority 2**: San Fernando Valley, Greater Los Angeles, Orange County
- **Priority 3**: San Diego County, Central Coast, San Francisco & Bay Area (Destination & tour runs)

---

## Directory Structure

```text
Neon_GigAgent_V1/
├── SCOUT_AGENT.md                 # Operating Handbook & Rules
├── SCOUT_AGENT_HANDOFF.md         # Context & Agent Handoff
├── scout-leads.csv                # Primary Leads Database
├── do-not-contact.csv             # Excluded / Blacklisted Venues
├── evidence/
│   └── scout-evidence.jsonl       # Append-only evidence ledger
├── schemas/
│   ├── scout_leads_schema.json    # JSON Schema definition
│   └── scout_evidence_schema.json # Evidence JSONL schema definition
├── scripts/
│   └── scout_agent_tool.py        # CLI validator, scorer, liveness, triage, and report generator
├── regions/                       # Regional dossiers & notes
│   ├── malibu-calabasas.md        # Priority 1
│   ├── ventura-county.md          # Priority 1
│   ├── santa-barbara-county.md    # Priority 1
│   ├── la-valley.md               # Priority 2
│   └── central-coast.md           # Priority 3
├── reports/                       # Weekly generated Scout reports
├── tests/                         # Unit tests
└── ai/                            # Worklog system & project context
```

---

## Quick Start & Commands

```bash
# 1. Validate leads database
python3 scripts/scout_agent_tool.py scout-leads.csv

# 2. Print summary breakdown
python3 scripts/scout_agent_tool.py --summary scout-leads.csv

# 3. Run triage review queue (with evidence sidecar)
python3 scripts/scout_agent_tool.py --triage scout-leads.csv

# 4. Check public source_url liveness
python3 scripts/scout_agent_tool.py --check-links scout-leads.csv

# 5. Generate weekly Scout markdown report
python3 scripts/scout_agent_tool.py --report scout-leads.csv

# 6. Run test suite
python3 -m unittest discover -s tests -p 'test_*.py'
```

---

## Hermes Agent Profile & MCP Server

`scripts/scout_mcp_server.py` exposes 11 FastMCP stdio tools (`scout_validate`, `scout_summary`, `scout_triage`, `scout_check_links`, `scout_generate_report`, `scout_search_leads`, `scout_get_lead`, `scout_upsert_lead`, `scout_add_evidence`, `scout_scoring_rubric`, `scout_read_region`) and 6 MCP suggested prompts (`weekly_scout_pass`, `triage_priority_gaps`, `prospect_region`, `prospect_peer_band`, `fix_unhealthy_links`, `draft_pitch_for_review`) wired to the `neon_scout` Hermes profile (`deepseek-v4-pro`).

### Slash Commands & Suggested Prompts

- `/scout-triage` (`triage_priority_gaps`) — Inspect flagged gaps and unhealthy links grouped by priority
- `/scout-weekly` (`weekly_scout_pass`) — Run the full weekly liveness, triage, and report pass
- `/scout-prospect` (`prospect_region` / `prospect_peer_band`) — Discover and score public venues by region or peer band
- `/scout-fix-links` (`fix_unhealthy_links`) — Replace unhealthy URLs with verified live pages
- `/scout-pitch-review` (`draft_pitch_for_review`) — Draft a booking pitch for Mike Miller's approval only
- `/scout-report` — Generate a fresh weekly Markdown report

```bash
# Interactive Scout bot CLI (with suggested prompt welcome banner and 'menu')
neon_scout

# Single-shot prompt
neon_scout chat -q "Run scout_triage(only_flagged=True) and summarize Priority 1 gaps"

# Weekly Monday 9:00 AM PT cron job
hermes -p neon_scout cron list
hermes -p neon_scout cron run 437e4809cd59
```

---

## Safety & Boundaries

- **Scout scope**: Prospecting and intelligence only.
- **Protected actions**: Outreach sends, booking confirmations, rate negotiations, and calendar updates require band leadership (Mike Miller) approval.
