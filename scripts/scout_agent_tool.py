#!/usr/bin/env python3
"""Scout Agent lead CSV validator, scoring tool, and report generator.

Usage:
  python3 scripts/scout_agent_tool.py <csv_path>                       # validate CSV
  python3 scripts/scout_agent_tool.py --score <csv_path>               # validate + emit stale/score warnings
  python3 scripts/scout_agent_tool.py --calc-score                     # print scoring rubric help
  python3 scripts/scout_agent_tool.py --report <csv_path>              # generate weekly markdown report
  python3 scripts/scout_agent_tool.py --summary <csv_path>             # print summary stats
  python3 scripts/scout_agent_tool.py --triage <csv_path>              # generate review queue
  python3 scripts/scout_agent_tool.py --check-links <csv_path>         # check source_url liveness
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import re
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from pathlib import Path


# ---------------------------------------------------------------------------
# Schema constants
# ---------------------------------------------------------------------------

REQUIRED_COLUMNS = [
    "lead_id",
    "venue_name",
    "city",
    "county",
    "region_priority",
    "status",
    "lead_score",
    "gig_type",
    "source_type",
    "source_url",
    "similar_bands_seen",
    "booking_contact_name",
    "booking_contact_email",
    "booking_contact_phone",
    "lead_owner",
    "next_action",
    "follow_up_date",
    "last_checked",
    "notes",
]

REQUIRED_NONEMPTY = ["lead_id", "venue_name", "city", "county", "region_priority", "status"]

ALLOWED_STATUSES = {
    "discovered",
    "researching",
    "qualified",
    "ready_to_contact",
    "contacted",
    "follow_up",
    "warm",
    "not_a_fit",
    "booked",
    "converted_to_venue_agent",
}

ALLOWED_GIG_TYPES = {"club", "festival", "municipal", "private_club"}

ALLOWED_SOURCE_TYPES = {
    "venue_website",
    "venue_calendar",
    "venue_social",
    "local_event_listing",
    "band_social",
    "chamber_of_commerce",
    "parks_rec",
    "fraternal_org",
    "referral",
    "other",
}

ALLOWED_OWNERS = {"Mike Miller", "Alfred Morlaes", "Curtis Clyde", "unassigned"}

ALLOWED_REGION_PRIORITIES = {"1", "2", "3"}

STALE_DAYS = 60
DATE_FORMAT = "%Y-%m-%d"

ALLOWED_CONFIDENCE = {"high", "medium", "low"}

ALLOWED_VERIFICATION_STATES = {
    "observed",
    "field_verified",
    "inferred",
    "contradicted",
    "stale",
    "unverified",
}

REQUIRED_EVIDENCE_FIELDS = [
    "evidence_id",
    "lead_id",
    "observed_at",
    "source_type",
    "source_url",
    "signal",
    "claim",
    "confidence",
    "verification_state",
    "collector",
]

LIVENESS_USER_AGENT = "NeonGigAgent-Scout/1.0 (+link-check; public-calendar-verification)"
DEFAULT_LINK_TIMEOUT = 10.0
DEFAULT_MAX_WORKERS = 4
MAX_RESPONSE_BYTES = 65536


# ---------------------------------------------------------------------------
# Scoring rubric
# ---------------------------------------------------------------------------

SCORING_RUBRIC = {
    "adds": {
        "books_live_bands":          25,
        "similar_bands_seen":        20,
        "target_region_fit":         15,
        "clear_booking_contact":     15,
        "music_style_fit":           10,
        "supports_six_piece":        10,
        "high_value_gig_type":       15,
        "warm_connection_notes":      5,
    },
    "subtracts": {
        "no_clear_contact":         -20,
        "wrong_music_programming":  -20,
        "too_far":                  -15,
        "one_off_no_recurring":     -15,
        "do_not_contact":           -50,
    },
    "bands": {
        "high_priority":  (80, 100),
        "qualified":      (60, 79),
        "research_more":  (40, 59),
        "weak":           (0, 39),
    },
}

ALLOWED_EVIDENCE_SIGNALS = (
    set(SCORING_RUBRIC["adds"]) | set(SCORING_RUBRIC["subtracts"]) | {"url_liveness"}
)


def calculate_lead_score(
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
) -> int:
    """Calculate a Scout lead score (0-100) from known signals."""
    r = SCORING_RUBRIC
    score = 0
    if books_live_bands:       score += r["adds"]["books_live_bands"]
    if similar_bands_seen:     score += r["adds"]["similar_bands_seen"]
    if target_region_fit:      score += r["adds"]["target_region_fit"]
    if clear_booking_contact:  score += r["adds"]["clear_booking_contact"]
    if music_style_fit:        score += r["adds"]["music_style_fit"]
    if supports_six_piece:     score += r["adds"]["supports_six_piece"]
    if high_value_gig_type:    score += r["adds"]["high_value_gig_type"]
    if warm_connection_notes:  score += r["adds"]["warm_connection_notes"]
    if no_clear_contact:       score += r["subtracts"]["no_clear_contact"]
    if wrong_music_programming: score += r["subtracts"]["wrong_music_programming"]
    if too_far:                score += r["subtracts"]["too_far"]
    if one_off_no_recurring:   score += r["subtracts"]["one_off_no_recurring"]
    if do_not_contact:         score += r["subtracts"]["do_not_contact"]
    return max(0, min(100, score))


def score_band(score: int) -> str:
    """Return human-readable priority band for a score."""
    if score >= 80:
        return "high_priority"
    if score >= 60:
        return "qualified"
    if score >= 40:
        return "research_more"
    return "weak"


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def _parse_date(val: str) -> date | None:
    try:
        return datetime.strptime(val.strip(), DATE_FORMAT).date()
    except (ValueError, AttributeError):
        return None


def read_leads(path: Path) -> tuple[list[dict], list[str]]:
    """Read rows and fieldnames from CSV."""
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)
    return rows, fieldnames


def read_do_not_contact(path: Path) -> set[tuple[str, str]]:
    """Read the do-not-contact list as a set of (venue_name, city) pairs (lowercased).

    A missing or malformed file degrades to an empty set so it never blocks
    leads validation; the do-not-contact penalty simply isn't cross-checked.
    """
    blocked: set[tuple[str, str]] = set()
    if not path.exists():
        return blocked
    try:
        with path.open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                name = (row.get("venue_name") or "").strip().lower()
                city = (row.get("city") or "").strip().lower()
                if name or city:
                    blocked.add((name, city))
    except (csv.Error, OSError):
        pass
    return blocked


def validate_scout_csv(path: Path, check_scores: bool = False) -> dict:
    """Validate the Scout lead CSV."""
    warnings: list[str] = []
    row_errors: list[str] = []

    if not path.exists():
        return {
            "status": "blocked",
            "code": "FILE_NOT_FOUND",
            "failure_reason": f"File not found: {path}",
            "warnings": [],
            "row_errors": [],
        }

    rows, fieldnames = read_leads(path)

    # Column presence check
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in fieldnames]
    if missing_cols:
        return {
            "status": "blocked",
            "code": "SCOUT_SOURCE_INCOMPLETE",
            "failure_reason": f"Missing columns: {', '.join(missing_cols)}",
            "warnings": [],
            "row_errors": [],
        }

    today = date.today()
    seen_lead_ids = set()
    blocked = read_do_not_contact(path.parent / "do-not-contact.csv")

    for i, row in enumerate(rows, start=2):
        lead_id = row.get("lead_id", "").strip()
        ref = f"Row {i} ({lead_id or '?'} / {row.get('venue_name', '?')})"
        venue_name_key = row.get("venue_name", "").strip().lower()
        city_key = row.get("city", "").strip().lower()

        # Duplicate ID check
        if lead_id:
            if lead_id in seen_lead_ids:
                row_errors.append(f"{ref}: duplicate lead_id '{lead_id}'")
            seen_lead_ids.add(lead_id)

        # Required non-empty fields
        for field in REQUIRED_NONEMPTY:
            if not row.get(field, "").strip():
                row_errors.append(f"{ref}: '{field}' is empty")

        # Status
        status = row.get("status", "").strip()
        if status and status not in ALLOWED_STATUSES:
            row_errors.append(f"{ref}: invalid status '{status}'")

        # Gig type
        gig_type = row.get("gig_type", "").strip()
        if gig_type and gig_type not in ALLOWED_GIG_TYPES:
            row_errors.append(f"{ref}: invalid gig_type '{gig_type}'")

        # Source type
        source_type = row.get("source_type", "").strip()
        if source_type and source_type not in ALLOWED_SOURCE_TYPES:
            row_errors.append(f"{ref}: invalid source_type '{source_type}'")

        # Lead owner
        owner = row.get("lead_owner", "").strip()
        if owner and owner not in ALLOWED_OWNERS:
            row_errors.append(f"{ref}: invalid lead_owner '{owner}'")

        # Region priority
        priority = row.get("region_priority", "").strip()
        if priority and priority not in ALLOWED_REGION_PRIORITIES:
            row_errors.append(f"{ref}: invalid region_priority '{priority}' (must be 1, 2, or 3)")

        # Lead score range
        score_raw = row.get("lead_score", "").strip()
        score_val: int | None = None
        if score_raw:
            try:
                score_val = int(score_raw)
                if not (0 <= score_val <= 100):
                    row_errors.append(f"{ref}: lead_score {score_val} out of range (0-100)")
            except ValueError:
                row_errors.append(f"{ref}: lead_score '{score_raw}' is not an integer")

        # Do-not-contact cross-reference (SCOUT_AGENT.md §4, -50 signal)
        if (venue_name_key, city_key) in blocked:
            warnings.append(
                f"{ref}: venue is on the do-not-contact list (assess -50 do_not_contact signal)"
            )

        # Handoff rule (SCOUT_AGENT.md §6): score >= 80 requires an assigned owner
        if score_val is not None and score_val >= 80 and owner == "unassigned":
            warnings.append(
                f"{ref}: high-score lead ({score_val}) missing an assigned owner before outreach review"
            )

        # Date fields
        for date_field in ("follow_up_date", "last_checked"):
            val = row.get(date_field, "").strip()
            if val and _parse_date(val) is None:
                row_errors.append(f"{ref}: {date_field} '{val}' not in YYYY-MM-DD format")

        # Stale lead warning
        last_checked_val = row.get("last_checked", "").strip()
        if last_checked_val:
            last_checked_date = _parse_date(last_checked_val)
            if last_checked_date and (today - last_checked_date).days > STALE_DAYS:
                days_old = (today - last_checked_date).days
                warnings.append(
                    f"{ref}: last_checked is {days_old} days ago (>{STALE_DAYS} day threshold)"
                )

    if row_errors:
        return {
            "status": "needs_review",
            "code": "SCOUT_ROW_ERRORS",
            "failure_reason": f"{len(row_errors)} row error(s) found",
            "warnings": warnings,
            "row_errors": row_errors,
        }

    return {
        "status": "success",
        "warnings": warnings,
        "row_errors": [],
    }


# ---------------------------------------------------------------------------
# Report generation & Summary
# ---------------------------------------------------------------------------

def generate_report_markdown(path: Path) -> str:
    """Generate Markdown Scout report from leads CSV."""
    rows, _ = read_leads(path)
    
    # Sort leads by score descending
    valid_rows = []
    for r in rows:
        try:
            score = int(r.get("lead_score", "0"))
        except ValueError:
            score = 0
        valid_rows.append((score, r))
    valid_rows.sort(key=lambda x: x[0], reverse=True)

    today_str = date.today().strftime("%Y-%m-%d")
    lines = [
        f"# Scout Agent Weekly Report - {today_str}",
        "",
        "## Executive Summary",
        f"- **Total Active Leads Tracked**: {len(rows)}",
        f"- **High Priority Leads (Score 80+)**: {sum(1 for s, _ in valid_rows if s >= 80)}",
        f"- **Qualified Leads (Score 60-79)**: {sum(1 for s, _ in valid_rows if 60 <= s < 80)}",
        "",
        "## Top New Leads",
        "| Lead ID | Venue Name | City / County | Score | Status | Next Action |",
        "|---|---|---|---|---|---|",
    ]

    for score, row in valid_rows[:10]:
        lines.append(
            f"| `{row.get('lead_id')}` | **{row.get('venue_name')}** | {row.get('city')}, {row.get('county')} | {score} | `{row.get('status')}` | {row.get('next_action')} |"
        )

    lines.extend([
        "",
        "## Best Leads To Contact First (Ready For Outreach Review)",
    ])
    ready_leads = [row for score, row in valid_rows if row.get("status") in ("ready_to_contact", "qualified") and score >= 70]
    if ready_leads:
        for row in ready_leads[:5]:
            lines.extend([
                f"### {row.get('venue_name')} ({row.get('city')}, {row.get('county')}) - Score: {row.get('lead_score')}",
                f"- **Gig Type**: {row.get('gig_type')}",
                f"- **Contact**: {row.get('booking_contact_name') or 'N/A'} ({row.get('booking_contact_email') or row.get('booking_contact_phone') or 'No direct email'})",
                f"- **Source URL**: [{row.get('source_type')}]({row.get('source_url')})",
                f"- **Similar Bands**: {row.get('similar_bands_seen') or 'None noted'}",
                f"- **Notes**: {row.get('notes')}",
                "",
            ])
    else:
        lines.append("_No leads currently marked ready_to_contact._\n")

    lines.extend([
        "## Similar Bands / Venue Signals",
        "- Bands spotted across target circuit: " + ", ".join(sorted(set(
            b.strip() for _, r in valid_rows for b in r.get("similar_bands_seen", "").split(",") if b.strip()
        ))) or "_None recorded yet._",
        "",
        "## Follow-Ups Due",
    ])
    followups = [row for _, row in valid_rows if row.get("follow_up_date")]
    if followups:
        for row in followups:
            lines.append(f"- **{row.get('venue_name')}**: Follow-up scheduled for {row.get('follow_up_date')} (`{row.get('status')}`)")
    else:
        lines.append("- _No specific follow-up dates pending._")

    lines.extend([
        "",
        "## Dead Ends / Not A Fit",
    ])
    not_fits = [row for _, row in valid_rows if row.get("status") == "not_a_fit"]
    if not_fits:
        for row in not_fits:
            lines.append(f"- **{row.get('venue_name')}**: {row.get('notes')}")
    else:
        lines.append("- _No disqualified venues recorded in this period._")

    lines.extend([
        "",
        "## Needs Mike Decision",
        "- Review `ready_to_contact` leads above for outreach approval.",
        "- Confirm booking owner assignment before any communication is drafted.",
        "",
    ])

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Evidence sidecar helpers (JSONL)
# ---------------------------------------------------------------------------

def _parse_iso_date(val: str) -> date | None:
    """Parse a YYYY-MM-DD date or ISO-8601 timestamp into a date."""
    if not isinstance(val, str):
        return None
    text = val.strip()
    if not text:
        return None
    if len(text) >= 10:
        parsed = _parse_date(text[:10])
        if parsed is not None:
            return parsed
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).date()
    except ValueError:
        return None


def validate_evidence_record(record: dict, line_no: int) -> list[str]:
    """Validate one parsed JSONL evidence record."""
    errors: list[str] = []
    ref = f"Evidence line {line_no} ({record.get('evidence_id') or '?'})"
    if not isinstance(record, dict):
        return [f"Evidence line {line_no}: record must be a JSON object"]

    for field in REQUIRED_EVIDENCE_FIELDS:
        if not str(record.get(field, "")).strip():
            errors.append(f"{ref}: '{field}' is required")

    source_type = str(record.get("source_type", "")).strip()
    if source_type and source_type not in ALLOWED_SOURCE_TYPES:
        errors.append(f"{ref}: invalid source_type '{source_type}'")

    signal = str(record.get("signal", "")).strip()
    if signal and signal not in ALLOWED_EVIDENCE_SIGNALS:
        errors.append(f"{ref}: invalid signal '{signal}'")

    confidence = str(record.get("confidence", "")).strip()
    if confidence and confidence not in ALLOWED_CONFIDENCE:
        errors.append(f"{ref}: invalid confidence '{confidence}'")

    vstate = str(record.get("verification_state", "")).strip()
    if vstate and vstate not in ALLOWED_VERIFICATION_STATES:
        errors.append(f"{ref}: invalid verification_state '{vstate}'")

    observed_at = str(record.get("observed_at", "")).strip()
    if observed_at and _parse_iso_date(observed_at) is None:
        errors.append(f"{ref}: observed_at '{observed_at}' is not a valid ISO date")

    return errors


def read_evidence(path: Path) -> tuple[list[dict], list[str]]:
    """Read and validate JSONL evidence records without crashing on bad lines."""
    if not path.exists():
        return [], []
    records: list[dict] = []
    errors: list[str] = []
    with path.open(encoding="utf-8") as f:
        for line_no, raw in enumerate(f, start=1):
            stripped = raw.strip()
            if not stripped:
                continue
            try:
                rec = json.loads(stripped)
            except json.JSONDecodeError as exc:
                errors.append(f"Evidence line {line_no}: invalid JSON ({exc.msg})")
                continue
            rec_errors = validate_evidence_record(rec, line_no)
            if rec_errors:
                errors.extend(rec_errors)
            else:
                records.append(rec)
    return records, errors


def append_evidence_records(path: Path, records: list[dict]) -> None:
    """Append evidence records to a JSONL sidecar file."""
    if not records:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def next_evidence_id(existing: list[dict], today: date | None = None) -> int:
    """Return the next sequential integer suffix for EV-{year}-{NNNN} IDs."""
    year = (today or date.today()).year
    prefix = f"EV-{year}-"
    max_num = 0
    for rec in existing:
        ev_id = str(rec.get("evidence_id", ""))
        if ev_id.startswith(prefix):
            tail = ev_id[len(prefix):]
            if tail.isdigit():
                max_num = max(max_num, int(tail))
    return max_num + 1


# ---------------------------------------------------------------------------
# Calibrated evidence-backed scoring
# ---------------------------------------------------------------------------

def _latest_records_by_signal(lead_records: list[dict]) -> dict[str, dict]:
    """Return the latest evidence record per signal for a single lead."""
    indexed: dict[str, tuple[tuple[date, int], dict]] = {}
    for idx, rec in enumerate(lead_records):
        sig = str(rec.get("signal", "")).strip()
        obs_date = _parse_iso_date(str(rec.get("observed_at", ""))) or date.min
        key = (obs_date, idx)
        if sig not in indexed or key >= indexed[sig][0]:
            indexed[sig] = (key, rec)
    return {sig: pair[1] for sig, pair in indexed.items()}


def _is_http_url(url: str) -> bool:
    lower = url.strip().lower()
    return lower.startswith("http://") or lower.startswith("https://")


def score_lead_from_evidence(
    row: dict,
    evidence_records: list[dict],
    blocked: set[tuple[str, str]] | None = None,
    today: date | None = None,
) -> dict:
    """Compute a calibrated, explainable lead score (0-100) from evidence + structural fields."""
    _ = today  # reserved for future freshness weighting
    lead_id = row.get("lead_id", "").strip()
    lead_records = [r for r in evidence_records if r.get("lead_id", "").strip() == lead_id]
    latest_by_signal = _latest_records_by_signal(lead_records)

    breakdown: list[dict] = []
    unresolved_gaps: list[str] = []
    raw_score = 0

    def add_point(signal: str, points: int, reason: str, evidence_id: str | None = None) -> None:
        nonlocal raw_score
        raw_score += points
        breakdown.append({
            "signal": signal,
            "points": points,
            "reason": reason,
            "evidence_id": evidence_id,
        })

    # Structural signals from row
    if row.get("region_priority", "").strip() == "1":
        add_point(
            "target_region_fit",
            SCORING_RUBRIC["adds"]["target_region_fit"],
            "Priority 1 target region",
        )

    gig_type = row.get("gig_type", "").strip()
    if gig_type in {"municipal", "festival", "private_club"}:
        add_point(
            "high_value_gig_type",
            SCORING_RUBRIC["adds"]["high_value_gig_type"],
            f"High-value gig type ({gig_type})",
        )

    # Standard observed positive signals
    for sig in ("books_live_bands", "clear_booking_contact", "music_style_fit", "warm_connection_notes"):
        rec = latest_by_signal.get(sig)
        if rec and rec.get("verification_state") in {"observed", "field_verified"}:
            add_point(
                sig,
                SCORING_RUBRIC["adds"][sig],
                str(rec.get("claim", "")).strip(),
                rec.get("evidence_id"),
            )

    # Calibration Gate 1: similar_bands_seen (+20) requires observed/field_verified + dated http(s) source_url
    sim_rec = latest_by_signal.get("similar_bands_seen")
    sim_ok = (
        sim_rec is not None
        and sim_rec.get("verification_state") in {"observed", "field_verified"}
        and _is_http_url(str(sim_rec.get("source_url", "")))
        and _parse_iso_date(str(sim_rec.get("observed_at", ""))) is not None
    )
    if sim_ok and sim_rec is not None:
        add_point(
            "similar_bands_seen",
            SCORING_RUBRIC["adds"]["similar_bands_seen"],
            str(sim_rec.get("claim", "")).strip(),
            sim_rec.get("evidence_id"),
        )
    elif row.get("similar_bands_seen", "").strip():
        unresolved_gaps.append("similar_bands_seen_unverified_claim")

    # Calibration Gate 2: supports_six_piece (+10) requires field_verified state
    six_rec = latest_by_signal.get("supports_six_piece")
    if six_rec is not None and six_rec.get("verification_state") == "field_verified":
        add_point(
            "supports_six_piece",
            SCORING_RUBRIC["adds"]["supports_six_piece"],
            str(six_rec.get("claim", "")).strip(),
            six_rec.get("evidence_id"),
        )
    else:
        unresolved_gaps.append("supports_six_piece_requires_field_verification")

    # Do-not-contact check (-50)
    venue_key = row.get("venue_name", "").strip().lower()
    city_key = row.get("city", "").strip().lower()
    dnc_rec = latest_by_signal.get("do_not_contact")
    in_blocked = blocked is not None and (venue_key, city_key) in blocked
    if in_blocked:
        add_point(
            "do_not_contact",
            SCORING_RUBRIC["subtracts"]["do_not_contact"],
            "Matched do-not-contact.csv",
        )
    elif dnc_rec and dnc_rec.get("verification_state") in {"observed", "field_verified"}:
        add_point(
            "do_not_contact",
            SCORING_RUBRIC["subtracts"]["do_not_contact"],
            str(dnc_rec.get("claim", "")).strip(),
            dnc_rec.get("evidence_id"),
        )

    # Other negative signals
    for sig in ("wrong_music_programming", "too_far", "one_off_no_recurring"):
        rec = latest_by_signal.get(sig)
        if rec and rec.get("verification_state") in {"observed", "field_verified"}:
            add_point(
                sig,
                SCORING_RUBRIC["subtracts"][sig],
                str(rec.get("claim", "")).strip(),
                rec.get("evidence_id"),
            )

    no_contact_rec = latest_by_signal.get("no_clear_contact")
    has_any_contact_or_url = any(
        row.get(f, "").strip()
        for f in ("booking_contact_email", "booking_contact_phone", "source_url")
    )
    clear_contact_evidenced = (
        latest_by_signal.get("clear_booking_contact", {}).get("verification_state")
        in {"observed", "field_verified"}
    )
    if no_contact_rec and no_contact_rec.get("verification_state") in {"observed", "field_verified"}:
        add_point(
            "no_clear_contact",
            SCORING_RUBRIC["subtracts"]["no_clear_contact"],
            str(no_contact_rec.get("claim", "")).strip(),
            no_contact_rec.get("evidence_id"),
        )
    elif not has_any_contact_or_url and not clear_contact_evidenced:
        add_point(
            "no_clear_contact",
            SCORING_RUBRIC["subtracts"]["no_clear_contact"],
            "No booking email, phone, or source URL present",
        )

    evidence_score = max(0, min(100, raw_score))
    recorded_score: int | None = None
    score_raw = row.get("lead_score", "").strip()
    if score_raw:
        try:
            recorded_score = int(score_raw)
        except ValueError:
            recorded_score = None

    delta = (recorded_score - evidence_score) if recorded_score is not None else None
    return {
        "evidence_score": evidence_score,
        "recorded_score": recorded_score,
        "delta": delta,
        "band": score_band(evidence_score),
        "breakdown": breakdown,
        "unresolved_gaps": unresolved_gaps,
        "evidence_count": len(lead_records),
    }


# ---------------------------------------------------------------------------
# URL Liveness Checker
# ---------------------------------------------------------------------------

def classify_http_response(status_code: int, body: str, content_type: str = "") -> tuple[str, str]:
    """Classify an HTTP status code and response body into an explicit liveness state."""
    if status_code in (404, 410):
        return "not_found", f"HTTP {status_code}"
    if status_code in (401, 403, 429):
        return "blocked_or_bot_wall", f"HTTP {status_code}"
    if 500 <= status_code <= 599:
        return "server_error", f"HTTP {status_code}"
    if 200 <= status_code <= 299:
        lower = body.lower()
        bot_markers = (
            "just a moment...",
            "cf-browser-verification",
            "attention required! | cloudflare",
        )
        if any(marker in lower for marker in bot_markers):
            return "blocked_or_bot_wall", "bot challenge page"
        if "there has been a critical error on this website" in lower:
            return "server_error", "WordPress critical error"

        is_html = "html" in content_type.lower() or "<html" in lower
        has_script = "<script" in lower
        if is_html and has_script:
            no_scripts = re.sub(
                r"<(script|style)\b[^>]*>.*?</\1>",
                " ",
                body,
                flags=re.IGNORECASE | re.DOTALL,
            )
            no_tags = re.sub(r"<[^>]+>", " ", no_scripts)
            visible = " ".join(html.unescape(no_tags).split())
            if len(visible) < 80:
                return (
                    "js_shell_or_empty",
                    f"HTTP {status_code}, minimal visible text ({len(visible)} chars)",
                )
        return "ok", f"HTTP {status_code}"
    return "network_error", f"Unexpected HTTP {status_code}"


def _default_url_fetcher(url: str, timeout: float) -> tuple[int, str, str, str]:
    """Fetch a public URL using stdlib urllib without bypassing access controls."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": LIVENESS_USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(MAX_RESPONSE_BYTES)
            ctype = resp.headers.get("Content-Type", "")
            body = raw.decode("utf-8", errors="replace")
            return resp.status, body, ctype, resp.geturl()
    except urllib.error.HTTPError as exc:
        raw = exc.read(MAX_RESPONSE_BYTES) if exc.fp is not None else b""
        ctype = exc.headers.get("Content-Type", "") if exc.headers else ""
        body = raw.decode("utf-8", errors="replace")
        return exc.code, body, ctype, exc.geturl() or url


def check_url_liveness(
    url: str,
    timeout: float = DEFAULT_LINK_TIMEOUT,
    fetcher=None,
) -> dict:
    """Check whether a public source URL responds cleanly with readable content."""
    clean_url = (url or "").strip()
    if not _is_http_url(clean_url):
        return {
            "url": clean_url,
            "liveness_state": "missing_url",
            "http_status": None,
            "final_url": None,
            "detail": "missing or invalid URL",
        }
    active_fetcher = fetcher or _default_url_fetcher
    try:
        status_code, body, content_type, final_url = active_fetcher(clean_url, timeout)
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        return {
            "url": clean_url,
            "liveness_state": "network_error",
            "http_status": None,
            "final_url": None,
            "detail": str(exc),
        }

    state, detail = classify_http_response(status_code, body, content_type)
    return {
        "url": clean_url,
        "liveness_state": state,
        "http_status": status_code,
        "final_url": final_url,
        "detail": detail,
    }


def check_leads_liveness(
    path: Path,
    timeout: float = DEFAULT_LINK_TIMEOUT,
    max_workers: int = DEFAULT_MAX_WORKERS,
    fetcher=None,
) -> list[dict]:
    """Check source_url liveness concurrently across all rows in a leads CSV."""
    rows, _ = read_leads(path)
    if not rows:
        return []

    def _check_row(row: dict) -> dict:
        res = check_url_liveness(row.get("source_url", ""), timeout=timeout, fetcher=fetcher)
        source_type = row.get("source_type", "").strip()
        if source_type not in ALLOWED_SOURCE_TYPES:
            source_type = "venue_website"
        return {
            "lead_id": row.get("lead_id", "").strip(),
            "venue_name": row.get("venue_name", "").strip(),
            "source_type": source_type,
            **res,
        }

    with ThreadPoolExecutor(max_workers=max(1, max_workers)) as pool:
        return list(pool.map(_check_row, rows))


def build_liveness_evidence_records(
    results: list[dict],
    existing_evidence: list[dict],
    today: date | None = None,
) -> list[dict]:
    """Convert URL liveness check results into append-only evidence records."""
    obs_date = today or date.today()
    obs_str = obs_date.strftime(DATE_FORMAT)
    seq = next_evidence_id(existing_evidence, today=obs_date)
    records: list[dict] = []

    for res in results:
        state = res["liveness_state"]
        if state == "ok":
            vstate = "observed"
            confidence = "high"
        elif state in {"not_found", "server_error", "js_shell_or_empty"}:
            vstate = "contradicted"
            confidence = "high"
        else:
            vstate = "unverified"
            confidence = "medium"

        source_type = res.get("source_type", "venue_website")
        if source_type not in ALLOWED_SOURCE_TYPES:
            source_type = "venue_website"

        rec = {
            "evidence_id": f"EV-{obs_date.year}-{seq:04d}",
            "lead_id": res["lead_id"],
            "observed_at": obs_str,
            "source_type": source_type,
            "source_url": res["url"] or "none",
            "signal": "url_liveness",
            "claim": f"URL liveness check returned {state} ({res['detail']}).",
            "confidence": confidence,
            "verification_state": vstate,
            "collector": "liveness_check",
            "http_status": res["http_status"],
            "liveness_state": state,
        }
        records.append(rec)
        seq += 1

    return records


# ---------------------------------------------------------------------------
# Triage engine
# ---------------------------------------------------------------------------

def triage_lead(
    row: dict,
    today: date,
    stale_days: int = STALE_DAYS,
    evidence_records: list[dict] | None = None,
    blocked: set[tuple[str, str]] | None = None,
) -> dict:
    """Return triage flags and explainable evidence scoring without mutating the lead."""
    flags: list[str] = []
    source_url = row.get("source_url", "").strip()
    if not source_url:
        flags.append("missing_source_url")

    last_checked_raw = row.get("last_checked", "").strip()
    last_checked = _parse_date(last_checked_raw)
    if not last_checked:
        flags.append("missing_last_checked")
    elif (today - last_checked).days > stale_days:
        flags.append("stale_source")

    score_raw = row.get("lead_score", "").strip()
    score_val: int | None = None
    if score_raw:
        try:
            score_val = int(score_raw)
        except ValueError:
            flags.append("invalid_lead_score")

    if score_val is not None and score_val >= 80 and not row.get("notes", "").strip():
        flags.append("high_score_without_rationale")

    owner = row.get("lead_owner", "").strip()
    if score_val is not None and score_val >= 80 and owner == "unassigned":
        flags.append("high_score_unassigned")

    status = row.get("status", "").strip()
    if status == "ready_to_contact":
        has_contact = any(
            row.get(field, "").strip()
            for field in ("booking_contact_email", "booking_contact_phone", "source_url")
        )
        if not has_contact:
            flags.append("ready_without_public_contact_path")

    if not row.get("next_action", "").strip():
        flags.append("missing_next_action")

    if score_val is not None and (
        (score_val >= 80 and status in {"discovered", "researching"})
        or (score_val < 60 and status == "ready_to_contact")
    ):
        flags.append("score_status_mismatch")

    venue_key = row.get("venue_name", "").strip().lower()
    city_key = row.get("city", "").strip().lower()
    if blocked is not None and (venue_key, city_key) in blocked:
        flags.append("do_not_contact_match")

    evidence_score: int | None = None
    delta: int | None = None
    breakdown: list[dict] = []
    unresolved_gaps: list[str] = []

    if evidence_records is not None:
        lead_id = row.get("lead_id", "").strip()
        lead_records = [r for r in evidence_records if r.get("lead_id", "").strip() == lead_id]
        latest_by_signal = _latest_records_by_signal(lead_records)

        liveness_rec = latest_by_signal.get("url_liveness")
        if liveness_rec and (
            liveness_rec.get("liveness_state") not in (None, "ok")
            or liveness_rec.get("verification_state") in {"contradicted", "unverified"}
        ):
            flags.append("source_url_unhealthy")

        scored = score_lead_from_evidence(row, evidence_records, blocked=blocked, today=today)
        evidence_score = scored["evidence_score"]
        delta = scored["delta"]
        breakdown = scored["breakdown"]
        unresolved_gaps = scored["unresolved_gaps"]

        if scored["evidence_count"] == 0:
            flags.append("no_evidence_records")
        elif delta is not None and delta >= 15:
            flags.append("score_overstated_vs_evidence")

        if "similar_bands_seen_unverified_claim" in unresolved_gaps:
            flags.append("similar_bands_unverified")

    return {
        "lead_id": row.get("lead_id", "").strip(),
        "venue_name": row.get("venue_name", "").strip(),
        "city": row.get("city", "").strip(),
        "status": status,
        "recorded_score": score_val,
        "evidence_score": evidence_score,
        "delta": delta,
        "flags": flags,
        "breakdown": breakdown,
        "unresolved_gaps": unresolved_gaps,
    }


def triage_scout_csv(
    path: Path,
    evidence_path: Path | None = None,
    stale_days: int = STALE_DAYS,
    min_score: int | None = None,
    today: date | None = None,
) -> dict:
    """Run validation and triage across all leads in a Scout CSV."""
    validation = validate_scout_csv(path)
    if validation["status"] == "blocked":
        return validation

    rows, _ = read_leads(path)
    blocked = read_do_not_contact(path.parent / "do-not-contact.csv")

    resolved_evidence = evidence_path
    if resolved_evidence is None:
        default_evidence = path.parent / "evidence" / "scout-evidence.jsonl"
        if default_evidence.exists():
            resolved_evidence = default_evidence

    evidence_records: list[dict] = []
    evidence_errors: list[str] = []
    if resolved_evidence is not None:
        evidence_records, evidence_errors = read_evidence(resolved_evidence)

    active_today = today or date.today()
    items: list[dict] = []
    for row in rows:
        item = triage_lead(
            row,
            today=active_today,
            stale_days=stale_days,
            evidence_records=evidence_records,
            blocked=blocked,
        )
        if min_score is not None:
            rec_score = item["recorded_score"]
            if rec_score is None or rec_score < min_score:
                continue
        items.append(item)

    items.sort(
        key=lambda item: (
            len(item["flags"]),
            item["recorded_score"] if item["recorded_score"] is not None else -1,
        ),
        reverse=True,
    )

    return {
        "status": validation["status"],
        "row_errors": validation["row_errors"],
        "evidence_path": str(resolved_evidence) if resolved_evidence else None,
        "evidence_errors": evidence_errors,
        "total_triaged": len(items),
        "flagged_count": sum(1 for i in items if i["flags"]),
        "items": items,
    }


def format_triage_markdown(triage_result: dict) -> str:
    """Format triage output as human-readable Markdown."""
    lines = [
        "# Scout Agent Triage Queue",
        "",
        f"- **Leads Triaged**: {triage_result['total_triaged']}",
        f"- **Flagged for Review**: {triage_result['flagged_count']}",
        f"- **Evidence Source**: {triage_result['evidence_path'] or 'None'}",
        "",
    ]
    if triage_result.get("evidence_errors"):
        lines.append("## Evidence Parse Warnings")
        for err in triage_result["evidence_errors"]:
            lines.append(f"- {err}")
        lines.append("")

    lines.extend([
        "| Lead ID | Venue | Status | Recorded | Evidence | Delta | Flags |",
        "|---|---|---|---:|---:|---:|---|",
    ])
    for item in triage_result["items"]:
        rec = "-" if item["recorded_score"] is None else str(item["recorded_score"])
        ev = "-" if item["evidence_score"] is None else str(item["evidence_score"])
        delta = "-" if item["delta"] is None else f"{item['delta']:+d}"
        flags = ", ".join(f"`{f}`" for f in item["flags"]) if item["flags"] else "_clean_"
        lines.append(
            f"| `{item['lead_id']}` | **{item['venue_name']}** ({item['city']}) | `{item['status']}` | {rec} | {ev} | {delta} | {flags} |"
        )
    return "\n".join(lines)


def format_liveness_markdown(results: list[dict]) -> str:
    """Format URL liveness check results as human-readable Markdown."""
    lines = [
        "# Scout Agent URL Liveness Check",
        "",
        f"- **Total URLs Checked**: {len(results)}",
        f"- **Healthy (`ok`)**: {sum(1 for r in results if r['liveness_state'] == 'ok')}",
        f"- **Unhealthy / Unverified**: {sum(1 for r in results if r['liveness_state'] != 'ok')}",
        "",
        "| Lead ID | Venue | State | Status | Detail | URL |",
        "|---|---|---|---:|---|---|",
    ]
    for res in results:
        code = "-" if res["http_status"] is None else str(res["http_status"])
        lines.append(
            f"| `{res['lead_id']}` | {res['venue_name']} | `{res['liveness_state']}` | {code} | {res['detail']} | {res['url']} |"
        )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate Scout lead CSV, score leads, check links, and triage review queues."
    )
    parser.add_argument("csv_path", nargs="?", help="Path to scout-leads.csv")
    parser.add_argument(
        "--score",
        action="store_true",
        help="Include stale-lead warnings in output",
    )
    parser.add_argument(
        "--calc-score",
        action="store_true",
        help="Print scoring rubric and exit",
    )
    parser.add_argument(
        "--report",
        action="store_true",
        help="Generate weekly Markdown report",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Print summary statistics of the leads file",
    )
    parser.add_argument(
        "--triage",
        action="store_true",
        help="Generate explainable review queue without mutating CSV",
    )
    parser.add_argument(
        "--check-links",
        action="store_true",
        help="Check public source_url liveness for all leads",
    )
    parser.add_argument(
        "--evidence",
        type=Path,
        default=None,
        help="Path to JSONL evidence sidecar (used by --triage)",
    )
    parser.add_argument(
        "--record-evidence",
        type=Path,
        default=None,
        help="Append --check-links results to this JSONL evidence file",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format for --triage and --check-links (default: text)",
    )
    parser.add_argument(
        "--min-score",
        type=int,
        default=None,
        help="Minimum recorded lead_score filter for --triage",
    )
    parser.add_argument(
        "--stale-days",
        type=int,
        default=STALE_DAYS,
        help=f"Stale threshold in days for --triage (default: {STALE_DAYS})",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_LINK_TIMEOUT,
        help=f"HTTP timeout in seconds for --check-links (default: {DEFAULT_LINK_TIMEOUT})",
    )
    args = parser.parse_args()

    if args.calc_score:
        print(json.dumps(SCORING_RUBRIC, indent=2))
        return 0

    if not args.csv_path:
        parser.print_help()
        return 1

    path = Path(args.csv_path)
    result = validate_scout_csv(path, check_scores=args.score)

    if args.check_links:
        if result["status"] == "blocked":
            print(json.dumps(result, indent=2))
            return 1
        liveness_results = check_leads_liveness(path, timeout=args.timeout)
        if args.record_evidence is not None:
            existing_ev, _ = read_evidence(args.record_evidence)
            new_records = build_liveness_evidence_records(liveness_results, existing_ev)
            append_evidence_records(args.record_evidence, new_records)
        if args.format == "json":
            print(json.dumps({"results": liveness_results}, indent=2))
        else:
            print(format_liveness_markdown(liveness_results))
        return 0

    if args.triage:
        triage_result = triage_scout_csv(
            path,
            evidence_path=args.evidence,
            stale_days=args.stale_days,
            min_score=args.min_score,
        )
        if triage_result["status"] == "blocked":
            print(json.dumps(triage_result, indent=2))
            return 1
        if args.format == "json":
            print(json.dumps(triage_result, indent=2))
        else:
            print(format_triage_markdown(triage_result))
        return 0

    if args.report:
        if result["status"] == "blocked":
            print(json.dumps(result, indent=2))
            return 1
        print(generate_report_markdown(path))
        return 0

    if args.summary:
        if result["status"] == "blocked":
            print(json.dumps(result, indent=2))
            return 1
        rows, _ = read_leads(path)
        print(f"Total leads: {len(rows)}")
        statuses: dict[str, int] = {}
        for r in rows:
            st = r.get("status", "unknown")
            statuses[st] = statuses.get(st, 0) + 1
        for st, count in sorted(statuses.items()):
            print(f"  {st}: {count}")
        return 0

    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "success" else 1


if __name__ == "__main__":
    raise SystemExit(main())
