import csv
import json
import tempfile
import unittest
import urllib.error
from datetime import date
from pathlib import Path

from scripts.scout_agent_tool import (
    REQUIRED_COLUMNS,
    append_evidence_records,
    build_liveness_evidence_records,
    calculate_lead_score,
    check_leads_liveness,
    check_url_liveness,
    classify_http_response,
    read_evidence,
    score_band,
    score_lead_from_evidence,
    triage_lead,
    triage_scout_csv,
    validate_evidence_record,
    validate_scout_csv,
)


class ScoutAgentToolTests(unittest.TestCase):
    def test_valid_empty_csv_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scout-leads.csv"
            path.write_text(",".join(REQUIRED_COLUMNS) + "\n")
            result = validate_scout_csv(path)
            self.assertEqual(result["status"], "success")

    def test_missing_column_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scout-leads.csv"
            path.write_text("lead_id,venue_name,status\n")
            result = validate_scout_csv(path)
            self.assertEqual(result["status"], "blocked")
            self.assertEqual(result["code"], "SCOUT_SOURCE_INCOMPLETE")

    def test_invalid_status_needs_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scout-leads.csv"
            with path.open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=REQUIRED_COLUMNS)
                writer.writeheader()
                row = {column: "" for column in REQUIRED_COLUMNS}
                row["lead_id"] = "VC-001"
                row["venue_name"] = "Example Room"
                row["city"] = "Ventura"
                row["county"] = "Ventura"
                row["region_priority"] = "1"
                row["status"] = "maybe"
                writer.writerow(row)
            result = validate_scout_csv(path)
            self.assertEqual(result["status"], "needs_review")
            self.assertTrue(any("maybe" in e for e in result["row_errors"]))

    def test_score_calculation(self):
        score = calculate_lead_score(
            books_live_bands=True,
            similar_bands_seen=True,
            target_region_fit=True,
            clear_booking_contact=True,
            music_style_fit=True,
            supports_six_piece=True,
        )
        self.assertEqual(score, 95)
        self.assertEqual(score_band(score), "high_priority")

    def test_score_deductions(self):
        score = calculate_lead_score(
            books_live_bands=True,
            wrong_music_programming=True,
            no_clear_contact=True,
        )
        self.assertEqual(score, 0)
        self.assertEqual(score_band(score), "weak")

    @staticmethod
    def _write_lead_csv(path: Path, rows: list[dict]) -> None:
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=REQUIRED_COLUMNS)
            writer.writeheader()
            for row in rows:
                writer.writerow({column: "" for column in REQUIRED_COLUMNS} | row)

    @staticmethod
    def _valid_row(**overrides) -> dict:
        return {
            "lead_id": "VC-001",
            "venue_name": "The Lookout Bar & Grill",
            "city": "Oxnard",
            "county": "Ventura",
            "region_priority": "1",
            "status": "qualified",
            "lead_score": "75",
            "lead_owner": "Mike Miller",
        } | overrides

    def test_do_not_contact_match_warns(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmpd = Path(tmp)
            path = tmpd / "scout-leads.csv"
            self._write_lead_csv(path, [self._valid_row(venue_name="The Lookout Bar & Grill", city="Oxnard")])
            (tmpd / "do-not-contact.csv").write_text(
                "venue_name,city,reason,date_added\nthe lookout bar & grill,oxnard,contract dispute,2026-09-01\n"
            )
            result = validate_scout_csv(path)
            self.assertEqual(result["status"], "success")
            self.assertTrue(
                any("do-not-contact" in w.lower() and "Lookout" in w for w in result["warnings"])
            )

    def test_do_not_contact_no_match_no_warn(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmpd = Path(tmp)
            path = tmpd / "scout-leads.csv"
            self._write_lead_csv(path, [self._valid_row(venue_name="The Lookout Bar & Grill", city="Oxnard")])
            (tmpd / "do-not-contact.csv").write_text(
                "venue_name,city,reason,date_added\nsome other venue,ventura,cancelled,2026-09-01\n"
            )
            result = validate_scout_csv(path)
            self.assertEqual(result["status"], "success")
            self.assertTrue(
                all("do-not-contact" not in w.lower() for w in result["warnings"])
            )

    def test_high_score_unassigned_warns(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scout-leads.csv"
            self._write_lead_csv(path, [self._valid_row(lead_score="85", lead_owner="unassigned")])
            result = validate_scout_csv(path)
            self.assertEqual(result["status"], "success")
            self.assertTrue(
                any("assigned owner" in w and "85" in w for w in result["warnings"])
            )

    def test_high_score_assigned_no_warn(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scout-leads.csv"
            self._write_lead_csv(path, [self._valid_row(lead_score="85", lead_owner="Mike Miller")])
            result = validate_scout_csv(path)
            self.assertEqual(result["status"], "success")
            self.assertTrue(
                all("assigned owner" not in w for w in result["warnings"])
            )

    @staticmethod
    def _evidence_record(**overrides) -> dict:
        return {
            "evidence_id": "EV-2026-0001",
            "lead_id": "VC-001",
            "observed_at": "2026-09-04",
            "source_type": "venue_calendar",
            "source_url": "https://example.com/calendar",
            "signal": "books_live_bands",
            "claim": "Venue lists weekly live bands.",
            "confidence": "high",
            "verification_state": "observed",
            "collector": "manual",
        } | overrides

    def test_read_evidence_valid_malformed_and_invalid_enum(self):
        with tempfile.TemporaryDirectory() as tmp:
            ev_path = Path(tmp) / "scout-evidence.jsonl"
            valid = json.dumps(self._evidence_record())
            bad_enum = json.dumps(self._evidence_record(evidence_id="EV-2026-0002", confidence="certain"))
            ev_path.write_text(f"{valid}\nnot-json\n{bad_enum}\n", encoding="utf-8")

            records, errors = read_evidence(ev_path)
            self.assertEqual(len(records), 1)
            self.assertEqual(records[0]["evidence_id"], "EV-2026-0001")
            self.assertEqual(len(errors), 2)
            self.assertTrue(any("invalid JSON" in e for e in errors))
            self.assertTrue(any("invalid confidence" in e for e in errors))

    def test_validate_evidence_record_rejects_bad_signal(self):
        errs = validate_evidence_record(self._evidence_record(signal="made_up_signal"), 1)
        self.assertTrue(any("invalid signal" in e for e in errs))

    def test_score_lead_similar_bands_gated_on_dated_url(self):
        row = self._valid_row(
            similar_bands_seen="Area 51",
            region_priority="1",
            source_url="https://example.com",
        )
        unverified = score_lead_from_evidence(row, [])
        self.assertEqual(unverified["evidence_score"], 15)
        self.assertIn("similar_bands_seen_unverified_claim", unverified["unresolved_gaps"])

        no_url_ev = [self._evidence_record(signal="similar_bands_seen", source_url="not-a-url")]
        still_unverified = score_lead_from_evidence(row, no_url_ev)
        self.assertEqual(still_unverified["evidence_score"], 15)

        dated_url_ev = [
            self._evidence_record(
                signal="similar_bands_seen",
                source_url="https://example.com/shows",
                observed_at="2026-09-04",
            )
        ]
        verified = score_lead_from_evidence(row, dated_url_ev)
        self.assertEqual(verified["evidence_score"], 35)
        self.assertNotIn("similar_bands_seen_unverified_claim", verified["unresolved_gaps"])

    def test_score_lead_supports_six_piece_requires_field_verified(self):
        row = self._valid_row(region_priority="1", source_url="https://example.com")
        observed_only = score_lead_from_evidence(
            row, [self._evidence_record(signal="supports_six_piece", verification_state="observed")]
        )
        self.assertEqual(observed_only["evidence_score"], 15)
        self.assertIn("supports_six_piece_requires_field_verification", observed_only["unresolved_gaps"])

        field_verified = score_lead_from_evidence(
            row, [self._evidence_record(signal="supports_six_piece", verification_state="field_verified")]
        )
        self.assertEqual(field_verified["evidence_score"], 25)
        self.assertNotIn("supports_six_piece_requires_field_verification", field_verified["unresolved_gaps"])

    def test_score_lead_structural_do_not_contact_and_clamping(self):
        row = self._valid_row(
            region_priority="1",
            gig_type="municipal",
            venue_name="Blocked Club",
            city="Ventura",
        )
        blocked = {("blocked club", "ventura")}
        res = score_lead_from_evidence(row, [], blocked=blocked)
        # 15 + 15 - 50 = -20 -> clamped to 0
        self.assertEqual(res["evidence_score"], 0)
        self.assertEqual(res["band"], "weak")

    def test_triage_clean_fresh_evidenced_row_has_no_flags(self):
        today = date(2026, 9, 10)
        row = self._valid_row(
            lead_score="55",
            status="qualified",
            source_url="https://example.com/calendar",
            last_checked="2026-09-04",
            next_action="Confirm stage size",
            notes="Books live bands weekly.",
        )
        ev = [
            self._evidence_record(signal="books_live_bands"),
            self._evidence_record(evidence_id="EV-2026-0002", signal="clear_booking_contact"),
            self._evidence_record(
                evidence_id="EV-2026-0003",
                signal="url_liveness",
                liveness_state="ok",
                http_status=200,
            ),
        ]
        res = triage_lead(row, today=today, evidence_records=ev, blocked=set())
        self.assertEqual(res["flags"], [])
        self.assertEqual(res["evidence_score"], 55)

    def test_triage_flags_stale_missing_invalid_and_overstated(self):
        today = date(2026, 12, 1)
        stale_row = self._valid_row(
            lead_score="90",
            status="researching",
            lead_owner="unassigned",
            source_url="",
            last_checked="2026-09-01",
            next_action="",
            notes="",
        )
        res = triage_lead(stale_row, today=today, evidence_records=[], blocked=set())
        for expected in (
            "missing_source_url",
            "stale_source",
            "high_score_without_rationale",
            "high_score_unassigned",
            "missing_next_action",
            "score_status_mismatch",
            "no_evidence_records",
        ):
            self.assertIn(expected, res["flags"])

        bad_ready = self._valid_row(
            lead_score="not-a-num",
            status="ready_to_contact",
            source_url="",
            booking_contact_email="",
            booking_contact_phone="",
            last_checked="2026-11-20",
            next_action="Send pitch",
        )
        res_bad = triage_lead(bad_ready, today=today, evidence_records=None, blocked=set())
        self.assertIn("invalid_lead_score", res_bad["flags"])
        self.assertIn("ready_without_public_contact_path", res_bad["flags"])

        unhealthy_ev = [
            self._evidence_record(
                signal="url_liveness",
                verification_state="contradicted",
                liveness_state="not_found",
                http_status=404,
            )
        ]
        overstated = self._valid_row(
            lead_score="85",
            status="qualified",
            source_url="https://example.com/dead",
            last_checked="2026-11-25",
            next_action="Fix link",
            notes="Recorded high without evidence",
        )
        res_over = triage_lead(overstated, today=today, evidence_records=unhealthy_ev, blocked=set())
        self.assertIn("source_url_unhealthy", res_over["flags"])
        self.assertIn("score_overstated_vs_evidence", res_over["flags"])

    def test_triage_scout_csv_with_sidecar(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmpd = Path(tmp)
            csv_path = tmpd / "scout-leads.csv"
            ev_dir = tmpd / "evidence"
            ev_dir.mkdir()
            self._write_lead_csv(csv_path, [
                self._valid_row(
                    lead_id="VC-001",
                    lead_score="85",
                    status="qualified",
                    source_url="https://example.com",
                    last_checked="2026-11-25",
                    next_action="Verify contact",
                    notes="Has note",
                )
            ])
            (ev_dir / "scout-evidence.jsonl").write_text(
                json.dumps(self._evidence_record(lead_id="VC-001", observed_at="2026-11-25")) + "\n",
                encoding="utf-8",
            )
            res = triage_scout_csv(csv_path, today=date(2026, 12, 1))
            self.assertEqual(res["total_triaged"], 1)
            self.assertEqual(res["items"][0]["evidence_score"], 40)
            self.assertIn("score_overstated_vs_evidence", res["items"][0]["flags"])

    def test_classify_http_response_and_liveness_mocked(self):
        ok_html = "<html><body><h1>Live Music Calendar</h1><p>" + ("Great live bands every Friday night. " * 4) + "</p></body></html>"
        js_shell = "<html><head><script src='/app.js'></script></head><body><div id='root'></div></body></html>"
        wp_err = "<html><body><p>There has been a critical error on this website.</p></body></html>"
        cf_page = "<html><head><title>Just a moment...</title></head><body>cf-browser-verification</body></html>"

        self.assertEqual(classify_http_response(200, ok_html, "text/html")[0], "ok")
        self.assertEqual(classify_http_response(200, js_shell, "text/html")[0], "js_shell_or_empty")
        self.assertEqual(classify_http_response(200, wp_err, "text/html")[0], "server_error")
        self.assertEqual(classify_http_response(500, "err", "text/html")[0], "server_error")
        self.assertEqual(classify_http_response(404, "missing", "text/html")[0], "not_found")
        self.assertEqual(classify_http_response(403, "forbidden", "text/html")[0], "blocked_or_bot_wall")
        self.assertEqual(classify_http_response(200, cf_page, "text/html")[0], "blocked_or_bot_wall")

        self.assertEqual(check_url_liveness("")["liveness_state"], "missing_url")

        def timeout_fetcher(url: str, timeout: float):
            raise urllib.error.URLError("timed out")

        net_res = check_url_liveness("https://example.com", fetcher=timeout_fetcher)
        self.assertEqual(net_res["liveness_state"], "network_error")

    def test_build_and_append_liveness_evidence_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmpd = Path(tmp)
            csv_path = tmpd / "scout-leads.csv"
            ev_path = tmpd / "evidence" / "scout-evidence.jsonl"
            self._write_lead_csv(csv_path, [
                self._valid_row(lead_id="VC-001", source_url="https://good.example.com"),
                self._valid_row(lead_id="VC-002", source_url="https://dead.example.com"),
            ])

            def fake_fetcher(url: str, timeout: float):
                if "good" in url:
                    return 200, "<html><body>" + ("Live bands every weekend at our venue. " * 4) + "</body></html>", "text/html", url
                return 404, "Not Found", "text/html", url

            results = check_leads_liveness(csv_path, fetcher=fake_fetcher)
            records = build_liveness_evidence_records(results, [], today=date(2026, 12, 2))
            append_evidence_records(ev_path, records)

            loaded, errors = read_evidence(ev_path)
            self.assertEqual(errors, [])
            self.assertEqual(len(loaded), 2)
            self.assertEqual(loaded[0]["evidence_id"], "EV-2026-0001")
            self.assertEqual(loaded[0]["verification_state"], "observed")
            self.assertEqual(loaded[1]["evidence_id"], "EV-2026-0002")
            self.assertEqual(loaded[1]["verification_state"], "contradicted")
            self.assertEqual(loaded[1]["liveness_state"], "not_found")


if __name__ == "__main__":
    unittest.main()
