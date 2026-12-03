# AI_WORKLOG.md

This file is the shared project memory for humans and AI tools.

Keep it concise. Record project state, meaningful changes, decisions, blockers, and next steps. Do not paste full transcripts.

## Current State

Last known status:
- Agent named **`Neon_Gig_Agent_v1`** (Scout Agent lane for Neon Blonde). Repository migrated to `https://github.com/Neon-Blonde/Neon_GigAgent_V1`, tracking 41 California leads (`scout-leads.csv`) with Phase 1 evidence ledger (`evidence/scout-evidence.jsonl`, 104 records), URL liveness checks, `--triage` CLI, and repo-backed FastMCP server (`scripts/scout_mcp_server.py`, 11 `scout_*` tools + 6 suggested MCP prompts).
- On 2026-12-02, all 7 high-score leads (`CAL-001`, `CAL-002`, `MAL-001`, `VC-001`, `SB-001`, `VC-004`, `SB-004`) were assigned to `Mike Miller`, both HTTP 404 URLs (`CAL-002`, `VC-004`) were fixed, and the `neon_scout` Hermes Agent profile (`deepseek-v4-pro`, `/Users/mike/.local/bin/neon_scout`, 6 `/scout-*` slash-command skills, custom welcome banner skin, interactive `menu`, and Monday 9:00 AM PT cron `437e4809cd59`) was wired and verified running on the host gateway. 5 non-404 unhealthy URLs remain (`MAL-001`, `VC-001`, `VC-002`, `VC-003`, `SB-001`).

Current priority:
- Remediate the remaining 5 non-404 unhealthy `source_url` entries (`MAL-001` HTTP 500, `VC-001` DNS error, `VC-002` HTTP 403, `VC-003` DNS error, `SB-001` JS shell) and authorize outreach drafts for healthy `ready_to_contact` leads (`CAL-001`, `CAL-002`).

Next recommended action:
- Mike to decide remediation for the 5 remaining unhealthy URLs and approve outreach drafts for `CAL-001` and `CAL-002`.

Important warnings:
- Hard rule: Scout leads are prospects only. Outreach, booking commitments, and calendar updates require Mike's explicit approval.

Open questions:
- Remediation approach for the 5 remaining non-404 unhealthy URLs (`MAL-001`, `VC-001`, `VC-002`, `VC-003`, `SB-001`).

## Project Facts

- Bot name: `Neon_Gig_Agent_v1`
- Project owner: Mike Miller
- Main project folder: `/Volumes/VADER/Projects/008_Neon_GigAgent`
- GitHub repository: `https://github.com/Neon-Blonde/Neon_GigAgent_V1`
- Primary output or deliverable: Qualified venue leads in `scout-leads.csv`, append-only evidence in `evidence/scout-evidence.jsonl`, and weekly Scout reports
- Important external systems: Neon V2 Ecosystem, Booking Pipeline, Venue Agent

---

## Session Log

### 2026-08-04 - Hermes Agent

#### Goal
- Keep all worklog system files together instead of placing them in the project root.

#### Context Read
- `.ai/AGENTS.md`
- `.ai/AI_WORKLOG.md`
- `.ai/README.md`
- `.ai/install-ai-worklog.sh`

#### Changes Made
- Moved the worklog system files and supporting index documentation into `.ai/`.
- Updated documentation, prompts, and the installer to use `.ai/` paths.

#### Files Touched
- `.ai/AGENTS.md`
- `.ai/AI_WORKLOG.md`
- `.ai/README.md`
- `.ai/prompts.md`
- `.ai/handoff.md`
- `.ai/install-ai-worklog.sh`

#### Commands Or Checks
```txt
`bash -n .ai/install-ai-worklog.sh`
Installer smoke test into a temporary directory.
```

#### Result
- The installer created all four operational files under the target project's `.ai/` directory.

#### Next Step
- Begin using `.ai/AI_WORKLOG.md` for the actual project goal and session handoffs.

### 2026-08-04 - Hermes Agent

#### Goal
- Move the worklog system from the Desktop into the home folder.

#### Context Read
- `.ai/AI_WORKLOG.md`
- `.ai/install-ai-worklog.sh`

#### Changes Made
- Moved the system folder to `/Users/mike/Worklog System`.
- Confirmed there were no embedded references to the old Desktop path.

#### Files Touched
- `.ai/AI_WORKLOG.md`

#### Commands Or Checks
```txt
Verified the old Desktop path is absent and the installer exists at the new location.
```

#### Result
- The worklog system is now located in the home folder.

### 2026-09-03 - Antigravity Agent

#### Goal
- Add Malibu and Calabasas to target regions in `SCOUT_AGENT_HANDOFF.md` and adjust regional priorities (deprioritize general Los Angeles due to venue volume in Malibu/Calabasas).

#### Context Read
- `ai/AGENTS.md`
- `ai/AI_WORKLOG.md`
- `SCOUT_AGENT_HANDOFF.md`

#### Changes Made
- Updated target region prioritization in `SCOUT_AGENT_HANDOFF.md` to add Malibu & Calabasas to Priority 1 and noted general Los Angeles is a lower target.
- Updated `ai/AI_WORKLOG.md` current state and session log.

#### Files Touched
- `SCOUT_AGENT_HANDOFF.md`
- `ai/AI_WORKLOG.md`

#### Result
- Target regions reflect Malibu and Calabasas as high-priority prospecting areas alongside Ventura and Santa Barbara Counties.

### 2026-09-03 - Antigravity Agent (Operational Setup)

#### Goal
- Build out full operational capabilities for Scout Agent in `Neon_GigAgent`.

#### Context Read
- `SCOUT_AGENT_HANDOFF.md`
- `ai/AGENTS.md`
- `ai/AI_WORKLOG.md`
- `schemas/scout_leads_schema.json`
- `scripts/scout_agent_tool.py`

#### Changes Made
- Created `schemas/scout_leads_schema.json` with updated region prefixes (`MAL`, `CAL`, `VC`, `SB`, `SFV`, `LA`, `CC`).
- Created `scripts/scout_agent_tool.py` supporting schema validation, scoring calculations, stale-lead tracking, summary statistics, and weekly report generation.
- Created `tests/test_scout_agent_tool.py` and confirmed test suite passes (`unittest`).
- Created `do-not-contact.csv` and `scout-leads.csv` with 10 initial verified Priority 1 venue leads (Calabasas, Malibu, Ventura County, Santa Barbara County).
- Created `SCOUT_AGENT.md` operating manual.
- Created region guide dossiers in `regions/` (`malibu-calabasas.md`, `ventura-county.md`, `santa-barbara-county.md`, `la-valley.md`, `central-coast.md`).
- Generated first weekly report: `reports/2026-09-03-scout-report.md`.

#### Files Touched
- `schemas/scout_leads_schema.json`
- `scripts/scout_agent_tool.py`
- `tests/test_scout_agent_tool.py`
- `do-not-contact.csv`
- `scout-leads.csv`
- `SCOUT_AGENT.md`
- `regions/malibu-calabasas.md`
- `regions/ventura-county.md`
- `regions/santa-barbara-county.md`
- `regions/la-valley.md`
- `regions/central-coast.md`
- `reports/2026-09-03-scout-report.md`
- `ai/AI_WORKLOG.md`

#### Commands Or Checks
```txt
python3 -m unittest discover -s tests -p 'test_*.py' -> Ran 5 tests in 0.004s, OK
python3 scripts/scout_agent_tool.py scout-leads.csv -> status: "success", 0 warnings, 0 row errors
python3 scripts/scout_agent_tool.py --report scout-leads.csv > reports/2026-09-03-scout-report.md -> Clean generation
```

#### Result
- Scout Agent is fully operational and verified.

#### Next Step
- Review top leads with Mike to authorize outreach drafts for Booking Pipeline.

### 2026-09-03 - Antigravity Agent (Global Env Setup)

#### Goal
- Export GitHub token globally in shell environment.

#### Context Read
- `~/.zshrc`
- `gh auth status`

#### Changes Made
- Configured explicit `GITHUB_TOKEN` and `GH_TOKEN` environment variable exports in `~/.zshrc`.

#### Files Touched
- `~/.zshrc`
- `ai/AI_WORKLOG.md`

#### Commands Or Checks
```txt
zsh -n ~/.zshrc
zsh -i -c 'echo "GITHUB_TOKEN prefix: ${GITHUB_TOKEN:0:7}"' -> GITHUB_TOKEN prefix: ghp_CNN
```

#### Result
- `GITHUB_TOKEN` and `GH_TOKEN` are exported in the global shell environment.

### 2026-09-03 - Antigravity Agent (Repository Creation)

#### Goal
- Initialize git repository and create remote GitHub repo `Neon_GigAgent_V1`.

#### Context Read
- Workspace files
- `~/.zshrc`

#### Changes Made
- Created `.gitignore` and `README.md`.
- Initialized local git repository on branch `main`.
- Created public remote repository `https://github.com/mlmil/Neon_GigAgent_V1` via GitHub API / `gh`.
- Pushed all files, tests, scripts, regions, and operational docs to remote `main`.

#### Files Touched
- `.gitignore`
- `README.md`
- `ai/AI_WORKLOG.md`

#### Commands Or Checks
```txt
git status -> clean
git push -u origin main -> synced
```

#### Result
- Codebase is published and live at https://github.com/mlmil/Neon_GigAgent_V1

### 2026-09-03 - Antigravity Agent (Reach Expansion: SF to SD)

#### Goal
- Expand `Neon_Gig_Agent_v1` reach to span from San Francisco down to San Diego.

#### Context Read
- `schemas/scout_leads_schema.json`
- `SCOUT_AGENT.md`
- `SCOUT_AGENT_HANDOFF.md`
- `README.md`
- `ai/PROJECT_CONTEXT.md`

#### Changes Made
- Updated `schemas/scout_leads_schema.json` with region prefixes for San Diego (`SD`), Orange County (`OC`), and San Francisco / Bay Area (`SF`).
- Created regional guides: `regions/san-diego.md`, `regions/orange-county.md`, and `regions/san-francisco-bay-area.md`.
- Updated `SCOUT_AGENT.md`, `SCOUT_AGENT_HANDOFF.md`, `README.md`, and `ai/PROJECT_CONTEXT.md` to reflect the full California coastal corridor reach (San Francisco to San Diego).

#### Files Touched
- `schemas/scout_leads_schema.json`
- `regions/san-diego.md`
- `regions/orange-county.md`
- `regions/san-francisco-bay-area.md`
- `SCOUT_AGENT.md`
- `SCOUT_AGENT_HANDOFF.md`
- `README.md`
- `ai/PROJECT_CONTEXT.md`
- `ai/AI_WORKLOG.md`

#### Commands Or Checks
```txt
python3 -m unittest discover -s tests -p 'test_*.py' -> Ran 5 tests, OK
python3 scripts/scout_agent_tool.py scout-leads.csv -> status: "success", 0 warnings, 0 errors
```

#### Result
- `Neon_Gig_Agent_v1` reach is configured from San Francisco to San Diego.

### 2026-09-03 - Antigravity Agent (Brainstorming Session)

#### Goal
- Create `BRAINSTORMING_SESSION.md` capturing future vision, automation concepts, and strategies for `Neon_Gig_Agent_v1`.

#### Context Read
- `SCOUT_AGENT.md`
- `ai/PROJECT_CONTEXT.md`

#### Changes Made
- Created `BRAINSTORMING_SESSION.md` detailing lead harvesting, similar-band tracking, weekend mini-run routing, smart pitch drafting, and Neon V2 integration.
- Committed and pushed to GitHub.

#### Files Touched
- `BRAINSTORMING_SESSION.md`
- `ai/AI_WORKLOG.md`

#### Result
- Brainstorming session document is live in repo.

### 2026-09-03 - Antigravity Agent (Deep Brainstorming & Codex Handoff)

#### Goal
- Conduct deep brainstorming covering unorthodox venue discovery, social media scraping pipelines, contact resolution waterfalls, penetration plays, code prototypes, and handoff prompt for Codex.

#### Context Read
- `BRAINSTORMING_SESSION.md`

#### Changes Made
- Expanded `BRAINSTORMING_SESSION.md` with Part 1 (Antigravity deep dive):
  - 5 Unorthodox discovery angles (ABC liquor license filings, FOH sound engineer tags, municipal noise permit filings, Yelp review NLP extraction, luxury winery preferred vendor lists).
  - Social media & peer band radar architecture (10 peer tribute bands, Instagram flyer vision/OCR pipeline, municipal concerts in the park harvester).
  - 5-Tier waterfall contact resolution engine.
  - 3 Venue penetration plays.
  - Python prototype code sketches for municipal crawler and pitch generator.
  - Antigravity sign-off and structured prompt for Codex in Part 2.
- Committed and pushed to GitHub.

#### Files Touched
- `BRAINSTORMING_SESSION.md`
- `ai/AI_WORKLOG.md`

#### Result
- Multi-agent brainstorming document is initialized, signed off by Antigravity, and ready for Codex.

### 2026-09-03 (9:23 PM) - Formal Handoff from Antigravity to Codex

#### State of Project at Handoff
- **Agent Name**: `Neon_Gig_Agent_v1`
- **Reach**: San Francisco to San Diego (Priority 1: Ventura, Santa Barbara, Malibu, Calabasas; Priority 2: LA, SFV, OC; Priority 3: SD, CC, SF).
- **Core Assets**:
  - `schemas/scout_leads_schema.json` (Prefixes: `VC`, `SB`, `MAL`, `CAL`, `SFV`, `LA`, `OC`, `SD`, `CC`, `SF`).
  - `scripts/scout_agent_tool.py` (CLI validation, 0-100 scoring, stale check, report generator).
  - `scout-leads.csv` (10 seeded & verified Priority 1 leads, passing validation).
  - `regions/` (8 regional dossiers covering SF to SD).
  - `tests/test_scout_agent_tool.py` (5/5 unit tests passing).
  - `BRAINSTORMING_SESSION.md` (Part 1 completed by Antigravity; prompt ready for Codex in Part 2).
  - GitHub Repo: `https://github.com/mlmil/Neon_GigAgent_V1` (fully synced on `main`).

#### Handoff Action
- Mike formally handed off the project from **Antigravity** to **Codex** on **September 3, 2026 at 9:23 PM PDT**.
- Next Agent: **Codex** to execute Part 2 of `BRAINSTORMING_SESSION.md`.

### 2026-12-02 - Antigravity Agent (Org Migration, Liveness Refresh & Report)

#### Goal
- Migrate `origin` remote to `https://github.com/Neon-Blonde/Neon_GigAgent_V1.git`, sync local commits, run live URL liveness checks and triage across all 41 leads, generate a fresh Scout report, and update the worklog.

#### Context Read
- `ai/AI_WORKLOG.md`
- `ai/AGENTS.md`
- `ai/PROJECT_CONTEXT.md`
- `SCOUT_AGENT.md`
- `scout-leads.csv`
- `evidence/scout-evidence.jsonl`

#### Changes Made
- Repointed git `origin` to `https://github.com/Neon-Blonde/Neon_GigAgent_V1.git` and pushed pending local commits (`5202eb0`, `bf374ef`, `cac30e9`) to `main`.
- Ran `--check-links --record-evidence evidence/scout-evidence.jsonl` across all 41 leads (appended 41 liveness records, 102 total; 34 `ok`, 2 `not_found`, 1 `server_error`, 2 `network_error`, 1 `blocked_or_bot_wall`, 1 `js_shell_or_empty`).
- Refreshed `last_checked` to `2026-12-02` in `scout-leads.csv` for the 3 stale leads that returned HTTP 200 `ok` (`CAL-001`, `MAL-002`, `SB-002`); kept `2026-09-03` on the 7 unhealthy URLs (`CAL-002`, `MAL-001`, `VC-001`, `VC-002`, `VC-003`, `SB-001`, `VC-004`).
- Generated `reports/2026-12-02-scout-report.md` and updated `ai/AI_WORKLOG.md`.

#### Files Touched
- `evidence/scout-evidence.jsonl`
- `scout-leads.csv`
- `reports/2026-12-02-scout-report.md`
- `ai/AI_WORKLOG.md`

#### Commands Or Checks
```txt
git push -u origin main -> synced ec6dbbb..cac30e9 to Neon-Blonde/Neon_GigAgent_V1
python3 scripts/scout_agent_tool.py --check-links --format json --record-evidence evidence/scout-evidence.jsonl scout-leads.csv -> 41 checked (34 ok, 7 unhealthy)
python3 scripts/scout_agent_tool.py --triage scout-leads.csv --evidence evidence/scout-evidence.jsonl -> 41 triaged, 11 flagged
python3 scripts/scout_agent_tool.py --report scout-leads.csv > reports/2026-12-02-scout-report.md
```

#### Result
- Repository is synced to `Neon-Blonde/Neon_GigAgent_V1`, liveness evidence is recorded, healthy stale leads are refreshed, and `reports/2026-12-02-scout-report.md` is ready for review.

#### Next Step
- Mike to assign `lead_owner` (`Mike Miller` or `Alfred Morlaes`) to the 7 unassigned high-score leads (`CAL-001`, `CAL-002`, `MAL-001`, `VC-001`, `SB-001`, `VC-004`, `SB-004`) and decide remediation for the 7 unhealthy URLs.

### 2026-12-02 - Antigravity Agent (Owner Assignment & 404 Fixes)

#### Goal
- Assign `lead_owner` to `Mike Miller` on all 7 high-score leads and replace both HTTP 404 `source_url` entries (`CAL-002`, `VC-004`) with live official URLs.

#### Context Read
- `scout-leads.csv`
- `evidence/scout-evidence.jsonl`
- `ai/AI_WORKLOG.md`

#### Changes Made
- Assigned `lead_owner = Mike Miller` on `CAL-001`, `CAL-002`, `MAL-001`, `VC-001`, `SB-001`, `VC-004`, and `SB-004` in `scout-leads.csv`.
- Replaced `CAL-002` `source_url` with `https://www.sagebrushcantina.com/this-months-events` and `VC-004` `source_url` with `https://www.pvrpd.org/summer-concert-series-band-application`, updating `last_checked` to `2026-12-02`.
- Recorded 2 new `ok` HTTP 200 liveness evidence entries in `evidence/scout-evidence.jsonl` (104 total records, 0 errors).
- Regenerated `reports/2026-12-02-scout-report.md` and updated `ai/AI_WORKLOG.md`.

#### Files Touched
- `scout-leads.csv`
- `evidence/scout-evidence.jsonl`
- `reports/2026-12-02-scout-report.md`
- `ai/AI_WORKLOG.md`

#### Commands Or Checks
```txt
python3 -m unittest discover -s tests -p 'test_*.py' -> 19 tests OK
python3 scripts/scout_agent_tool.py scout-leads.csv -> status: "success", 0 owner warnings, 5 stale warnings
python3 scripts/scout_agent_tool.py --triage scout-leads.csv --evidence evidence/scout-evidence.jsonl -> 0 high_score_unassigned flags
```

#### Result
- All 7 high-score leads are owned by `Mike Miller` and both 404 URLs are resolved and verified HTTP 200 `ok`.

#### Next Step
- Decide remediation for the 5 remaining non-404 unhealthy URLs (`MAL-001`, `VC-001`, `VC-002`, `VC-003`, `SB-001`) and approve outreach for `CAL-001` and `CAL-002`.

### 2026-12-02 - Antigravity Agent (Hermes Profile & FastMCP Server)

#### Goal
- Wire up a standalone `neon_scout` Hermes Agent profile with a repo-backed FastMCP server, tailored `SOUL.md`, operating skill, and weekly automated Scout cron job.

#### Context Read
- `scripts/scout_agent_tool.py`
- `tests/test_scout_agent_tool.py`
- `README.md`
- `ai/AI_WORKLOG.md`

#### Changes Made
- Built `scripts/scout_mcp_server.py` exposing 11 FastMCP stdio tools (`scout_validate`, `scout_summary`, `scout_triage`, `scout_check_links`, `scout_generate_report`, `scout_search_leads`, `scout_get_lead`, `scout_upsert_lead`, `scout_add_evidence`, `scout_scoring_rubric`, `scout_read_region`) with protected-status and path-traversal guardrails.
- Added unit tests in `tests/test_scout_mcp_server.py` covering all 11 tools, CSV atomic writes, evidence appends, protected-status rejection, and FastMCP registration.
- Created Hermes profile `neon_scout` (`deepseek-v4-pro`, CLI wrapper `/Users/mike/.local/bin/neon_scout`), configured `neon-gig-scout` MCP plus `crawl4ai-local`/`browse`, scoped `filesystem` to the repo, disabled unrelated/write-risk MCP servers (`apple-mail`, `apple-calendar`, `vapi`, `blender`, `composio`, etc.), appended the operating charter to `~/.hermes/profiles/neon_scout/SOUL.md`, and created `~/.hermes/profiles/neon_scout/skills/neon-gig-scout/SKILL.md`.
- Scheduled weekly Monday 9:00 AM PT cron job `weekly-neon-scout` (`437e4809cd59`) with `--continuity` and `--deliver local`.
- Documented Hermes usage in `README.md` and updated `ai/AI_WORKLOG.md`.

#### Files Touched
- `scripts/scout_mcp_server.py`
- `tests/test_scout_mcp_server.py`
- `README.md`
- `ai/AI_WORKLOG.md`

#### Commands Or Checks
```txt
python3 -m unittest discover -s tests -p 'test_*.py' -> 26 tests ran (25 ok, 1 skipped)
/Users/mike/.hermes/hermes-agent/venv/bin/python -m unittest discover -s tests -p 'test_*.py' -> 26 tests ran, OK
Live MCP stdio ClientSession test -> 11 tools listed, scout_summary returned total_leads: 41
hermes -p neon_scout cron doctor -> 0 issues (1 active job, next run 2026-12-07T09:00:00-08:00)
```

#### Result
- `neon_scout` is live on the multiplexed gateway with full Scout MCP tooling and weekly automation.

#### Next Step
- Invoke `neon_scout` interactively or trigger `hermes -p neon_scout cron run 437e4809cd59` when ready to run an on-demand Scout pass.

### 2026-12-02 - Antigravity Agent (Suggested Prompts Integration)

#### Goal
- Build suggested prompts into `neon_scout` across MCP prompts, `/` slash-command skills, startup welcome banner skin, and interactive `SOUL.md` menu.

#### Context Read
- `scripts/scout_mcp_server.py`
- `tests/test_scout_mcp_server.py`
- `README.md`
- `ai/AI_WORKLOG.md`

#### Changes Made
- Added 6 MCP prompt builders (`weekly_scout_pass`, `triage_priority_gaps`, `prospect_region`, `prospect_peer_band`, `fix_unhealthy_links`, `draft_pitch_for_review`) to `scripts/scout_mcp_server.py` and tests to `tests/test_scout_mcp_server.py`.
- Enabled `tools.prompts: true` on `neon-gig-scout` and `display.skin: neon_scout` in `~/.hermes/profiles/neon_scout/config.yaml`.
- Created 6 slash-command skills (`scout-triage`, `scout-weekly`, `scout-prospect`, `scout-fix-links`, `scout-pitch-review`, `scout-report`), custom skin `~/.hermes/profiles/neon_scout/skins/neon_scout.yaml`, and appended `Suggested Prompts Menu` to `~/.hermes/profiles/neon_scout/SOUL.md`.
- Updated `README.md` and `ai/AI_WORKLOG.md`.

#### Files Touched
- `scripts/scout_mcp_server.py`
- `tests/test_scout_mcp_server.py`
- `README.md`
- `ai/AI_WORKLOG.md`

#### Commands Or Checks
```txt
python3 -m unittest discover -s tests -p 'test_*.py' -> 27 tests ran (26 ok, 1 skipped)
/Users/mike/.hermes/hermes-agent/venv/bin/python -m unittest discover -s tests -p 'test_*.py' -> 27 tests ran, OK
Live MCP stdio ClientSession -> 11 tools + 6 prompts verified
load_skin('neon_scout') -> loaded Neon Scout welcome banner cleanly
hermes -p neon_scout skills list -> all 6 scout-* skills + neon-gig-scout enabled
```

#### Result
- `neon_scout` exposes suggested prompts in its startup welcome banner, `/` slash-command autocomplete, MCP prompt endpoints, and interactive `menu` command.

#### Next Step
- Run `neon_scout` and use any `/scout-*` slash command or type `menu`.








