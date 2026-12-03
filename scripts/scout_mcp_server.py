#!/usr/bin/env python3
"""FastMCP stdio server exposing Neon_Gig_Agent_v1 Scout tools to Hermes Agent."""
from __future__ import annotations

import csv
import os
import sys
import tempfile
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import scout_agent_tool as sat  # noqa: E402

try:
    from fastmcp import FastMCP
except ImportError:  # pragma: no cover - allows unit tests under system python3
    FastMCP = None  # type: ignore[assignment]


PROTECTED_STATUSES = {
    "contacted",
    "follow_up",
    "warm",
    "booked",
    "converted_to_venue_agent",
}


def get_repo_dir() -> Path:
    """Return the active Neon_GigAgent repository root directory."""
    env_dir = os.environ.get("SCOUT_REPO_DIR", "").strip()
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    return SCRIPT_DIR.parent


def _leads_path() -> Path:
    return get_repo_dir() / "scout-leads.csv"


def _evidence_path() -> Path:
    return get_repo_dir() / "evidence" / "scout-evidence.jsonl"


def _regions_dir() -> Path:
    return get_repo_dir() / "regions"


def _reports_dir() -> Path:
    return get_repo_dir() / "reports"


def _load_leads() -> tuple[list[dict[str, str]], list[str]]:
    """Read lead rows and return any missing required columns."""
    rows, fieldnames = sat.read_leads(_leads_path())
    missing = [col for col in sat.REQUIRED_COLUMNS if col not in fieldnames]
    return rows, missing


def _write_leads_csv(path: Path, rows: list[dict[str, str]]) -> None:
    """Atomically write lead rows using the canonical 19-column schema."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".scout-leads-", suffix=".csv", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=sat.REQUIRED_COLUMNS, extrasaction="ignore")
            writer.writeheader()
            for row in rows:
                writer.writerow({col: row.get(col, "") for col in sat.REQUIRED_COLUMNS})
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink()
        raise


def scout_validate(check_scores: bool = False) -> dict[str, Any]:
    """Validate scout-leads.csv against the schema, do-not-contact list, and owner rules."""
    return sat.validate_scout_csv(_leads_path(), check_scores=check_scores)


def scout_summary() -> dict[str, Any]:
    """Return total lead count and breakdowns by status, region_priority, and lead_owner."""
    rows, missing = _load_leads()
    if missing:
        return {"ok": False, "error": f"Missing required columns: {missing}"}
    by_status = Counter((r.get("status") or "").strip() or "unknown" for r in rows)
    by_priority = Counter((r.get("region_priority") or "").strip() or "unknown" for r in rows)
    by_owner = Counter((r.get("lead_owner") or "").strip() or "unassigned" for r in rows)
    return {
        "ok": True,
        "total_leads": len(rows),
        "by_status": dict(sorted(by_status.items())),
        "by_region_priority": dict(sorted(by_priority.items())),
        "by_lead_owner": dict(sorted(by_owner.items())),
    }


def scout_triage(
    min_score: int | None = None,
    stale_days: int = sat.STALE_DAYS,
    only_flagged: bool = False,
    format: str = "json",
) -> dict[str, Any] | str:
    """Run explainable evidence-backed triage across scout-leads.csv without mutating it."""
    evidence_path = _evidence_path()
    result = sat.triage_scout_csv(
        _leads_path(),
        evidence_path=evidence_path if evidence_path.exists() else None,
        stale_days=stale_days,
        min_score=min_score,
    )
    if result.get("status") == "blocked":
        return result

    if only_flagged:
        result["items"] = [item for item in result["items"] if item["flags"]]

    if format.lower() == "markdown":
        return sat.format_triage_markdown(result)
    return result


def scout_check_links(
    lead_ids: list[str] | None = None,
    record_evidence: bool = False,
    refresh_healthy_dates: bool = False,
    timeout: float = sat.DEFAULT_LINK_TIMEOUT,
) -> dict[str, Any]:
    """Check public source_url liveness, optionally logging evidence and refreshing healthy dates."""
    leads_path = _leads_path()
    rows, missing = _load_leads()
    if missing:
        return {"ok": False, "error": f"Missing required columns: {missing}"}

    if lead_ids:
        wanted = {lid.strip().upper() for lid in lead_ids if lid and lid.strip()}
        results: list[dict[str, Any]] = []
        for row in rows:
            lid = row.get("lead_id", "").strip()
            if lid.upper() not in wanted:
                continue
            res = sat.check_url_liveness(row.get("source_url", ""), timeout=timeout)
            source_type = row.get("source_type", "").strip()
            if source_type not in sat.ALLOWED_SOURCE_TYPES:
                source_type = "venue_website"
            results.append({
                "lead_id": lid,
                "venue_name": row.get("venue_name", "").strip(),
                "source_type": source_type,
                **res,
            })
    else:
        results = sat.check_leads_liveness(leads_path, timeout=timeout)

    evidence_appended = 0
    if record_evidence and results:
        ev_path = _evidence_path()
        existing, ev_errs = sat.read_evidence(ev_path)
        if ev_errs:
            return {"ok": False, "error": f"Existing evidence parse errors: {ev_errs}"}
        new_recs = sat.build_liveness_evidence_records(results, existing, today=date.today())
        sat.append_evidence_records(ev_path, new_recs)
        evidence_appended = len(new_recs)

    refreshed_lead_ids: list[str] = []
    if refresh_healthy_dates and results:
        ok_ids = {r["lead_id"] for r in results if r["liveness_state"] == "ok"}
        today_str = date.today().strftime(sat.DATE_FORMAT)
        changed = False
        for row in rows:
            lid = row.get("lead_id", "").strip()
            if lid in ok_ids and row.get("last_checked", "").strip() != today_str:
                row["last_checked"] = today_str
                refreshed_lead_ids.append(lid)
                changed = True
        if changed:
            _write_leads_csv(leads_path, rows)

    by_state = Counter(r["liveness_state"] for r in results)
    return {
        "ok": True,
        "checked_count": len(results),
        "by_state": dict(sorted(by_state.items())),
        "refreshed_lead_ids": refreshed_lead_ids,
        "evidence_appended": evidence_appended,
        "results": results,
    }


def scout_generate_report(write_to_reports: bool = False) -> dict[str, Any]:
    """Generate the weekly Markdown Scout report and optionally save it under reports/."""
    markdown = sat.generate_report_markdown(_leads_path())
    report_path: str | None = None
    if write_to_reports:
        reports_dir = _reports_dir()
        reports_dir.mkdir(parents=True, exist_ok=True)
        out_path = reports_dir / f"{date.today().strftime(sat.DATE_FORMAT)}-scout-report.md"
        out_path.write_text(markdown, encoding="utf-8")
        report_path = str(out_path)
    return {"ok": True, "report_path": report_path, "markdown": markdown}


def scout_search_leads(
    region_priority: str | None = None,
    status: str | None = None,
    county: str | None = None,
    lead_owner: str | None = None,
    min_score: int | None = None,
    query: str | None = None,
) -> dict[str, Any]:
    """Search and filter leads in scout-leads.csv sorted by lead_score descending."""
    rows, missing = _load_leads()
    if missing:
        return {"ok": False, "error": f"Missing required columns: {missing}"}

    matches: list[dict[str, Any]] = []
    county_q = county.strip().lower() if county else None
    text_q = query.strip().lower() if query else None
    status_q = status.strip() if status else None
    owner_q = lead_owner.strip() if lead_owner else None
    priority_q = str(region_priority).strip() if region_priority is not None else None

    for row in rows:
        if priority_q and row.get("region_priority", "").strip() != priority_q:
            continue
        if status_q and row.get("status", "").strip() != status_q:
            continue
        if owner_q and row.get("lead_owner", "").strip() != owner_q:
            continue
        if county_q and county_q not in row.get("county", "").strip().lower():
            continue
        if min_score is not None:
            raw_score = row.get("lead_score", "").strip()
            try:
                score_val = int(raw_score)
            except ValueError:
                continue
            if score_val < min_score:
                continue
        if text_q:
            haystack = " ".join(
                row.get(k, "")
                for k in ("lead_id", "venue_name", "city", "county", "similar_bands_seen", "notes")
            ).lower()
            if text_q not in haystack:
                continue
        matches.append(row)

    def _score_key(row: dict[str, str]) -> int:
        try:
            return int(row.get("lead_score", "").strip())
        except ValueError:
            return -1

    matches.sort(key=_score_key, reverse=True)
    return {"ok": True, "count": len(matches), "leads": matches}


def scout_get_lead(lead_id: str) -> dict[str, Any]:
    """Return full CSV row, matching evidence records, and triage status for one lead_id."""
    target = lead_id.strip().upper()
    rows, missing = _load_leads()
    if missing:
        return {"ok": False, "error": f"Missing required columns: {missing}"}

    found_row = next((r for r in rows if r.get("lead_id", "").strip().upper() == target), None)
    if found_row is None:
        return {"ok": True, "found": False, "lead": None, "evidence": [], "triage": None}

    ev_path = _evidence_path()
    ev_records, _ = sat.read_evidence(ev_path) if ev_path.exists() else ([], [])
    lead_evidence = [r for r in ev_records if r.get("lead_id", "").strip().upper() == target]
    blocked = sat.read_do_not_contact(get_repo_dir() / "do-not-contact.csv")
    triage = sat.triage_lead(
        found_row,
        today=date.today(),
        evidence_records=ev_records,
        blocked=blocked,
    )
    return {
        "ok": True,
        "found": True,
        "lead": found_row,
        "evidence": lead_evidence,
        "triage": triage,
    }


def scout_upsert_lead(
    lead_id: str,
    venue_name: str,
    city: str,
    county: str,
    region_priority: str,
    status: str,
    lead_score: int | str | None = None,
    gig_type: str | None = None,
    source_type: str | None = None,
    source_url: str | None = None,
    similar_bands_seen: str | None = None,
    booking_contact_name: str | None = None,
    booking_contact_email: str | None = None,
    booking_contact_phone: str | None = None,
    lead_owner: str | None = None,
    next_action: str | None = None,
    follow_up_date: str | None = None,
    last_checked: str | None = None,
    notes: str | None = None,
    allow_protected_status: bool = False,
) -> dict[str, Any]:
    """Insert or update a lead in scout-leads.csv while enforcing schema and approval guardrails."""
    clean_id = lead_id.strip().upper()
    clean_status = status.strip()
    clean_priority = str(region_priority).strip()

    if not all([clean_id, venue_name.strip(), city.strip(), county.strip(), clean_priority, clean_status]):
        return {"ok": False, "error": "lead_id, venue_name, city, county, region_priority, and status are required."}

    if clean_status in PROTECTED_STATUSES and not allow_protected_status:
        return {
            "ok": False,
            "error": (
                f"Status '{clean_status}' is protected and requires Mike Miller's explicit approval "
                "(pass allow_protected_status=True only after human approval)."
            ),
        }

    if clean_status not in sat.ALLOWED_STATUSES:
        return {"ok": False, "error": f"Invalid status '{clean_status}'. Allowed: {sorted(sat.ALLOWED_STATUSES)}"}
    if clean_priority not in sat.ALLOWED_REGION_PRIORITIES:
        return {"ok": False, "error": f"Invalid region_priority '{clean_priority}'. Allowed: 1, 2, 3"}

    if gig_type is not None and gig_type.strip() and gig_type.strip() not in sat.ALLOWED_GIG_TYPES:
        return {"ok": False, "error": f"Invalid gig_type '{gig_type}'. Allowed: {sorted(sat.ALLOWED_GIG_TYPES)}"}
    if source_type is not None and source_type.strip() and source_type.strip() not in sat.ALLOWED_SOURCE_TYPES:
        return {"ok": False, "error": f"Invalid source_type '{source_type}'. Allowed: {sorted(sat.ALLOWED_SOURCE_TYPES)}"}
    if lead_owner is not None and lead_owner.strip() and lead_owner.strip() not in sat.ALLOWED_OWNERS:
        return {"ok": False, "error": f"Invalid lead_owner '{lead_owner}'. Allowed: {sorted(sat.ALLOWED_OWNERS)}"}

    if lead_score is not None and str(lead_score).strip() != "":
        try:
            score_int = int(str(lead_score).strip())
        except ValueError:
            return {"ok": False, "error": f"lead_score must be an integer 0..100, got '{lead_score}'."}
        if not 0 <= score_int <= 100:
            return {"ok": False, "error": f"lead_score out of bounds (0..100): {score_int}"}

    for label, date_val in (("follow_up_date", follow_up_date), ("last_checked", last_checked)):
        if date_val is not None and date_val.strip() and sat._parse_date(date_val.strip()) is None:
            return {"ok": False, "error": f"{label} must use YYYY-MM-DD format, got '{date_val}'."}

    leads_path = _leads_path()
    rows, missing = _load_leads()
    if missing:
        return {"ok": False, "error": f"Missing required columns: {missing}"}

    existing = next((r for r in rows if r.get("lead_id", "").strip().upper() == clean_id), None)
    action = "updated" if existing is not None else "created"
    base: dict[str, str] = dict(existing) if existing is not None else {col: "" for col in sat.REQUIRED_COLUMNS}

    base["lead_id"] = clean_id
    base["venue_name"] = venue_name.strip()
    base["city"] = city.strip()
    base["county"] = county.strip()
    base["region_priority"] = clean_priority
    base["status"] = clean_status

    optional_updates: dict[str, str | None] = {
        "lead_score": str(lead_score).strip() if lead_score is not None else None,
        "gig_type": gig_type.strip() if gig_type is not None else None,
        "source_type": source_type.strip() if source_type is not None else None,
        "source_url": source_url.strip() if source_url is not None else None,
        "similar_bands_seen": similar_bands_seen.strip() if similar_bands_seen is not None else None,
        "booking_contact_name": booking_contact_name.strip() if booking_contact_name is not None else None,
        "booking_contact_email": booking_contact_email.strip() if booking_contact_email is not None else None,
        "booking_contact_phone": booking_contact_phone.strip() if booking_contact_phone is not None else None,
        "lead_owner": lead_owner.strip() if lead_owner is not None else None,
        "next_action": next_action.strip() if next_action is not None else None,
        "follow_up_date": follow_up_date.strip() if follow_up_date is not None else None,
        "last_checked": last_checked.strip() if last_checked is not None else None,
        "notes": notes.strip() if notes is not None else None,
    }
    for key, val in optional_updates.items():
        if val is not None:
            base[key] = val

    if not base.get("lead_owner"):
        base["lead_owner"] = "unassigned"
    if action == "created" and not base.get("last_checked"):
        base["last_checked"] = date.today().strftime(sat.DATE_FORMAT)

    if existing is not None:
        existing.update(base)
        saved_row = existing
    else:
        rows.append(base)
        saved_row = base

    _write_leads_csv(leads_path, rows)
    validation = sat.validate_scout_csv(leads_path)
    return {
        "ok": validation["status"] != "blocked" and not validation["row_errors"],
        "action": action,
        "lead": saved_row,
        "validation": validation,
    }


def scout_add_evidence(
    lead_id: str,
    source_type: str,
    source_url: str,
    signal: str,
    claim: str,
    confidence: str = "medium",
    verification_state: str = "observed",
    collector: str = "hermes_scout",
    excerpt: str = "",
    http_status: int | None = None,
    liveness_state: str | None = None,
) -> dict[str, Any]:
    """Append a validated evidence record to evidence/scout-evidence.jsonl for an existing lead."""
    clean_id = lead_id.strip().upper()
    rows, missing = _load_leads()
    if missing:
        return {"ok": False, "error": f"Missing required columns: {missing}"}
    if not any(r.get("lead_id", "").strip().upper() == clean_id for r in rows):
        return {"ok": False, "error": f"Lead '{clean_id}' not found in scout-leads.csv."}

    ev_path = _evidence_path()
    existing, ev_errs = sat.read_evidence(ev_path) if ev_path.exists() else ([], [])
    if ev_errs:
        return {"ok": False, "error": f"Existing evidence parse errors: {ev_errs}"}

    today = date.today()
    seq = sat.next_evidence_id(existing, today=today)
    record: dict[str, Any] = {
        "evidence_id": f"EV-{today.year}-{seq:04d}",
        "lead_id": clean_id,
        "observed_at": today.strftime(sat.DATE_FORMAT),
        "source_type": source_type.strip(),
        "source_url": source_url.strip(),
        "signal": signal.strip(),
        "claim": claim.strip(),
        "confidence": confidence.strip(),
        "verification_state": verification_state.strip(),
        "collector": collector.strip(),
    }
    if excerpt.strip():
        record["excerpt"] = excerpt.strip()
    if http_status is not None:
        record["http_status"] = http_status
    if liveness_state is not None and liveness_state.strip():
        record["liveness_state"] = liveness_state.strip()

    errs = sat.validate_evidence_record(record, len(existing) + 1)
    if errs:
        return {"ok": False, "error": "; ".join(errs)}

    sat.append_evidence_records(ev_path, [record])
    return {"ok": True, "record": record}


def scout_scoring_rubric(
    books_live_bands: bool = False,
    similar_bands_seen: bool = False,
    target_region_fit: bool = False,
    clear_booking_contact: bool = False,
    music_style_fit: bool = False,
    supports_six_piece: bool = False,
    high_value_gig_type: bool = False,
    warm_connection_notes: bool = False,
    no_clear_contact: bool = False,
    wrong_music_programming: bool = False,
    too_far: bool = False,
    one_off_no_recurring: bool = False,
    do_not_contact: bool = False,
) -> dict[str, Any]:
    """Return the official 0-100 Scout scoring rubric and compute a score/band from signal flags."""
    score = sat.calculate_lead_score(
        books_live_bands=books_live_bands,
        similar_bands_seen=similar_bands_seen,
        target_region_fit=target_region_fit,
        clear_booking_contact=clear_booking_contact,
        music_style_fit=music_style_fit,
        supports_six_piece=supports_six_piece,
        high_value_gig_type=high_value_gig_type,
        warm_connection_notes=warm_connection_notes,
        no_clear_contact=no_clear_contact,
        wrong_music_programming=wrong_music_programming,
        too_far=too_far,
        one_off_no_recurring=one_off_no_recurring,
        do_not_contact=do_not_contact,
    )
    return {
        "rubric": sat.SCORING_RUBRIC,
        "score": score,
        "band": sat.score_band(score),
    }


def scout_read_region(region: str | None = None) -> dict[str, Any]:
    """List regional intelligence dossiers or read one region dossier safely from regions/."""
    regions_dir = _regions_dir().resolve()
    if not regions_dir.is_dir():
        return {"ok": False, "error": f"Regions directory not found: {regions_dir}"}

    if region is None or not region.strip():
        files = sorted(p.name for p in regions_dir.glob("*.md"))
        return {"ok": True, "regions": [Path(f).stem for f in files], "files": files}

    raw = region.strip()
    if Path(raw).is_absolute() or "/" in raw or "\\" in raw or ".." in raw:
        return {"ok": False, "error": "Invalid region name: path separators and '..' are not allowed."}

    filename = raw if raw.endswith(".md") else f"{raw}.md"
    candidate = (regions_dir / filename).resolve()
    if candidate.parent != regions_dir or not candidate.is_file():
        available = sorted(p.stem for p in regions_dir.glob("*.md"))
        return {"ok": False, "error": f"Region '{raw}' not found. Available: {available}"}

    return {
        "ok": True,
        "region": candidate.stem,
        "path": str(candidate),
        "content": candidate.read_text(encoding="utf-8"),
    }


def weekly_scout_pass() -> str:
    """Suggested prompt: Run the full weekly Scout maintenance pass and write a dated report."""
    return (
        "Run the weekly Neon_Gig_Agent_v1 Scout maintenance pass:\n"
        "1. Call scout_check_links(record_evidence=True, refresh_healthy_dates=True) across all leads.\n"
        "2. Call scout_validate() and scout_triage(only_flagged=True).\n"
        "3. Call scout_generate_report(write_to_reports=True).\n"
        "4. Update ai/AI_WORKLOG.md with the run outcome.\n"
        "Summarize newly unhealthy URLs, evidence gaps, and top ready_to_contact leads awaiting Mike Miller's outreach approval. "
        "Never send outreach or set protected statuses (contacted, follow_up, warm, booked, converted_to_venue_agent)."
    )


def triage_priority_gaps() -> str:
    """Suggested prompt: Inspect flagged triage gaps and unhealthy links grouped by region priority."""
    return (
        "Inspect current Scout triage gaps:\n"
        "1. Call scout_validate() and scout_triage(only_flagged=True).\n"
        "2. Group flagged leads by region_priority (Priority 1 first) and list exact unhealthy URLs, missing owners, and evidence-vs-score gaps.\n"
        "3. Recommend the top 3 concrete fixes without modifying protected statuses or sending outreach."
    )


def prospect_region(region: str = "malibu-calabasas") -> str:
    """Suggested prompt: Discover and qualify new public live music venues in a target California region."""
    return (
        f"Prospect public live music venues in region '{region}':\n"
        f"1. Call scout_read_region('{region}') and scout_search_leads() to review existing leads and avoid duplicates.\n"
        "2. Research public venue websites, calendars, Parks & Rec series, and Chamber listings using web/crawl4ai-local/browse.\n"
        "3. Score candidates with scout_scoring_rubric() using verified public signals only.\n"
        "4. Save new prospects via scout_upsert_lead() (status in discovered/researching/qualified/ready_to_contact, lead_owner='unassigned') "
        "and log supporting observations via scout_add_evidence().\n"
        "5. Run scout_validate() and summarize new leads added."
    )


def prospect_peer_band(band_name: str = "The Spazmatics") -> str:
    """Suggested prompt: Mine public tour dates for a peer 80s/retro band to find proven rooms."""
    return (
        f"Discover proven venues from public tour dates for '{band_name}':\n"
        f"1. Search public event listings, venue calendars, and public social posts for upcoming or recent California dates by '{band_name}'.\n"
        "2. Call scout_search_leads() to deduplicate against existing venues in scout-leads.csv.\n"
        "3. For newly discovered California venues, call scout_scoring_rubric(), save via scout_upsert_lead(), and log dated public proof via scout_add_evidence(signal='similar_bands_seen', ...).\n"
        "4. Run scout_validate() and summarize newly discovered rooms."
    )


def fix_unhealthy_links() -> str:
    """Suggested prompt: Find and replace unhealthy source_url entries with verified HTTP 200 official pages."""
    return (
        "Remediate unhealthy source_url entries:\n"
        "1. Call scout_triage(only_flagged=True) and collect every lead flagged with source_url_unhealthy or stale_source.\n"
        "2. For each flagged venue, locate its current public official website, live music calendar, or Parks & Rec application URL.\n"
        "3. Update source_url via scout_upsert_lead() and verify with scout_check_links(lead_ids=[...], record_evidence=True, refresh_healthy_dates=True).\n"
        "4. Only update last_checked when liveness_state == 'ok'. Report resolved vs still-blocked venues."
    )


def draft_pitch_for_review(lead_id: str = "CAL-001") -> str:
    """Suggested prompt: Draft a Neon Blonde booking pitch email for Mike Miller's review only."""
    return (
        f"Draft a booking outreach pitch for lead '{lead_id}' for Mike Miller's review ONLY:\n"
        f"1. Call scout_get_lead('{lead_id}') to inspect venue details, public contact, similar_bands_seen, notes, and evidence.\n"
        "2. Draft a concise, high-energy Neon Blonde pitch email tailored to that room (citing verified peer bands and 6-piece full-band fit if supported by evidence).\n"
        "3. Present Subject, To, and Body for Mike Miller's approval. Do NOT send any email and do NOT change status to contacted."
    )


TOOL_FUNCTIONS = [
    scout_validate,
    scout_summary,
    scout_triage,
    scout_check_links,
    scout_generate_report,
    scout_search_leads,
    scout_get_lead,
    scout_upsert_lead,
    scout_add_evidence,
    scout_scoring_rubric,
    scout_read_region,
]

PROMPT_FUNCTIONS = [
    weekly_scout_pass,
    triage_priority_gaps,
    prospect_region,
    prospect_peer_band,
    fix_unhealthy_links,
    draft_pitch_for_review,
]

mcp = FastMCP("neon-gig-scout") if FastMCP is not None else None
if mcp is not None:
    for _fn in TOOL_FUNCTIONS:
        mcp.tool()(_fn)
    for _pfn in PROMPT_FUNCTIONS:
        mcp.prompt()(_pfn)


if __name__ == "__main__":
    if mcp is None:
        raise RuntimeError("fastmcp is required to run scout_mcp_server.py")
    mcp.run(transport="stdio")
