import asyncio
import csv
import os
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from scripts import scout_mcp_server as sms
from scripts.scout_agent_tool import REQUIRED_COLUMNS, read_evidence, read_leads


def _write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=REQUIRED_COLUMNS)
        writer.writeheader()
        for row in rows:
            full = {col: "" for col in REQUIRED_COLUMNS}
            full.update(row)
            writer.writerow(full)


class ScoutMcpServerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        (self.repo / "evidence").mkdir()
        (self.repo / "regions").mkdir()
        (self.repo / "reports").mkdir()
        (self.repo / "do-not-contact.csv").write_text("venue_name,city\n", encoding="utf-8")
        (self.repo / "regions" / "malibu-calabasas.md").write_text(
            "# Malibu & Calabasas\nPriority 1 circuit.\n", encoding="utf-8"
        )
        _write_csv(
            self.repo / "scout-leads.csv",
            [
                {
                    "lead_id": "CAL-001",
                    "venue_name": "The Canyon Club",
                    "city": "Agoura Hills",
                    "county": "LA County",
                    "region_priority": "1",
                    "status": "ready_to_contact",
                    "lead_score": "90",
                    "gig_type": "club",
                    "source_type": "venue_website",
                    "source_url": "https://example.com/canyon",
                    "similar_bands_seen": "Fast Times",
                    "booking_contact_name": "Talent Buyer",
                    "booking_contact_email": "booking@example.com",
                    "lead_owner": "Mike Miller",
                    "next_action": "Review draft pitch",
                    "last_checked": "2026-09-03",
                    "notes": "Full staging for 6-piece band.",
                },
                {
                    "lead_id": "VC-004",
                    "venue_name": "Camarillo Concerts in the Park",
                    "city": "Camarillo",
                    "county": "Ventura County",
                    "region_priority": "1",
                    "status": "researching",
                    "lead_score": "85",
                    "gig_type": "municipal",
                    "source_type": "parks_rec",
                    "source_url": "https://example.com/404",
                    "lead_owner": "Mike Miller",
                    "next_action": "Check 2027 window",
                    "last_checked": "2026-09-03",
                    "notes": "Summer park series.",
                },
            ],
        )
        self.env_patch = patch.dict(os.environ, {"SCOUT_REPO_DIR": str(self.repo)})
        self.env_patch.start()

    def tearDown(self):
        self.env_patch.stop()
        self.tmp.cleanup()

    def test_validate_summary_search_get_and_rubric(self):
        val = sms.scout_validate()
        self.assertEqual(val["status"], "success")
        self.assertEqual(val["row_errors"], [])

        summary = sms.scout_summary()
        self.assertTrue(summary["ok"])
        self.assertEqual(summary["total_leads"], 2)
        self.assertEqual(summary["by_status"]["ready_to_contact"], 1)

        search = sms.scout_search_leads(county="Ventura", min_score=80)
        self.assertEqual(search["count"], 1)
        self.assertEqual(search["leads"][0]["lead_id"], "VC-004")

        got = sms.scout_get_lead("cal-001")
        self.assertTrue(got["found"])
        self.assertEqual(got["lead"]["venue_name"], "The Canyon Club")

        rubric = sms.scout_scoring_rubric(
            books_live_bands=True,
            similar_bands_seen=True,
            target_region_fit=True,
            clear_booking_contact=True,
            music_style_fit=True,
            supports_six_piece=True,
        )
        self.assertEqual(rubric["score"], 95)
        self.assertEqual(rubric["band"], "high_priority")

    def test_read_region_and_traversal_guard(self):
        listing = sms.scout_read_region()
        self.assertTrue(listing["ok"])
        self.assertEqual(listing["regions"], ["malibu-calabasas"])

        dossier = sms.scout_read_region("malibu-calabasas")
        self.assertTrue(dossier["ok"])
        self.assertIn("Priority 1 circuit", dossier["content"])

        blocked = sms.scout_read_region("../scout-leads.csv")
        self.assertFalse(blocked["ok"])

    def test_upsert_lead_create_update_and_protected_guardrail(self):
        blocked = sms.scout_upsert_lead(
            lead_id="SB-010",
            venue_name="Test Room",
            city="Santa Barbara",
            county="Santa Barbara County",
            region_priority="1",
            status="booked",
        )
        self.assertFalse(blocked["ok"])
        self.assertIn("protected", blocked["error"].lower())

        created = sms.scout_upsert_lead(
            lead_id="sb-010",
            venue_name="Test Room",
            city="Santa Barbara",
            county="Santa Barbara County",
            region_priority="1",
            status="discovered",
            lead_score=45,
            gig_type="club",
            source_type="venue_website",
            source_url="https://example.com/test-room",
            notes="Initial discovery.",
        )
        self.assertTrue(created["ok"])
        self.assertEqual(created["action"], "created")
        self.assertEqual(created["lead"]["lead_id"], "SB-010")
        self.assertEqual(created["lead"]["lead_owner"], "unassigned")

        updated = sms.scout_upsert_lead(
            lead_id="SB-010",
            venue_name="Test Room",
            city="Santa Barbara",
            county="Santa Barbara County",
            region_priority="1",
            status="qualified",
            lead_score=70,
        )
        self.assertTrue(updated["ok"])
        self.assertEqual(updated["action"], "updated")
        self.assertEqual(updated["lead"]["notes"], "Initial discovery.")

    def test_add_evidence_and_reject_bad_signal(self):
        added = sms.scout_add_evidence(
            lead_id="CAL-001",
            source_type="venue_website",
            source_url="https://example.com/canyon",
            signal="books_live_bands",
            claim="Calendar lists weekly live bands.",
            confidence="high",
            verification_state="observed",
        )
        self.assertTrue(added["ok"])
        self.assertTrue(added["record"]["evidence_id"].startswith("EV-"))

        bad = sms.scout_add_evidence(
            lead_id="CAL-001",
            source_type="venue_website",
            source_url="https://example.com/canyon",
            signal="made_up_signal",
            claim="Invalid signal.",
        )
        self.assertFalse(bad["ok"])

    def test_generate_report_writes_file(self):
        res = sms.scout_generate_report(write_to_reports=True)
        self.assertTrue(res["ok"])
        out_path = Path(res["report_path"])
        self.assertTrue(out_path.is_file())
        self.assertIn("The Canyon Club", res["markdown"])

    def test_check_links_records_evidence_and_refreshes_only_ok_dates(self):
        def fake_check(url: str, timeout: float = 10.0, fetcher=None):
            if "canyon" in url:
                return {
                    "url": url,
                    "liveness_state": "ok",
                    "http_status": 200,
                    "final_url": url,
                    "detail": "HTTP 200",
                }
            return {
                "url": url,
                "liveness_state": "not_found",
                "http_status": 404,
                "final_url": url,
                "detail": "HTTP 404",
            }

        with patch.object(sms.sat, "check_url_liveness", side_effect=fake_check):
            res = sms.scout_check_links(
                lead_ids=["CAL-001", "VC-004"],
                record_evidence=True,
                refresh_healthy_dates=True,
            )

        self.assertTrue(res["ok"])
        self.assertEqual(res["checked_count"], 2)
        self.assertEqual(res["evidence_appended"], 2)
        self.assertEqual(res["refreshed_lead_ids"], ["CAL-001"])

        rows, _ = read_leads(self.repo / "scout-leads.csv")
        by_id = {r["lead_id"]: r for r in rows}
        self.assertEqual(by_id["CAL-001"]["last_checked"], date.today().strftime("%Y-%m-%d"))
        self.assertEqual(by_id["VC-004"]["last_checked"], "2026-09-03")

        ev_records, ev_errs = read_evidence(self.repo / "evidence" / "scout-evidence.jsonl")
        self.assertEqual(ev_errs, [])
        self.assertEqual(len(ev_records), 2)

        triage_md = sms.scout_triage(only_flagged=True, format="markdown")
        self.assertIn("VC-004", triage_md)
        self.assertIn("source_url_unhealthy", triage_md)

    def test_suggested_prompt_builders_return_actionable_prompts(self):
        self.assertIn("scout_check_links", sms.weekly_scout_pass())
        self.assertIn("scout_triage", sms.triage_priority_gaps())
        self.assertIn("ventura-county", sms.prospect_region("ventura-county"))
        self.assertIn("Area 51", sms.prospect_peer_band("Area 51"))
        self.assertIn("source_url_unhealthy", sms.fix_unhealthy_links())
        self.assertIn("SB-001", sms.draft_pitch_for_review("SB-001"))

    @unittest.skipUnless(sms.mcp is not None, "fastmcp is only installed in Hermes venv Python")
    def test_fastmcp_registers_all_eleven_tools_and_six_prompts(self):
        tools = asyncio.run(sms.mcp.list_tools())
        names = {t.name for t in tools}
        expected = {
            "scout_validate",
            "scout_summary",
            "scout_triage",
            "scout_check_links",
            "scout_generate_report",
            "scout_search_leads",
            "scout_get_lead",
            "scout_upsert_lead",
            "scout_add_evidence",
            "scout_scoring_rubric",
            "scout_read_region",
        }
        self.assertEqual(names, expected)

        prompts = asyncio.run(sms.mcp.list_prompts())
        prompt_names = {p.name for p in prompts}
        expected_prompts = {
            "weekly_scout_pass",
            "triage_priority_gaps",
            "prospect_region",
            "prospect_peer_band",
            "fix_unhealthy_links",
            "draft_pitch_for_review",
        }
        self.assertEqual(prompt_names, expected_prompts)


if __name__ == "__main__":
    unittest.main()
