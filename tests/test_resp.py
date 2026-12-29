"""Unit tests for canadian_resp."""

from __future__ import annotations

import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from canadian_resp import compare_resp_strategies, generate_html_report, query_lm_studio_resp_brief, simulate_resp_plan


class _MockHTTPResponse:
    def __init__(self, payload: dict) -> None:
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._raw

    def __enter__(self) -> "_MockHTTPResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


class TestCanadianRESP(unittest.TestCase):
    def test_steady_and_hybrid_capture_exact_7200_cesg_cap(self) -> None:
        steady, hybrid, lump = compare_resp_strategies(annual_return=0.065)
        self.assertAlmostEqual(steady.total_cesg_grants, 7_200.0, places=2)
        self.assertAlmostEqual(hybrid.total_cesg_grants, 7_200.0, places=2)
        self.assertAlmostEqual(lump.total_cesg_grants, 500.0, places=2)
        self.assertAlmostEqual(hybrid.total_contributed, 50_000.0, places=2)

    def test_lifetime_contribution_cap_enforced_at_50000(self) -> None:
        res = simulate_resp_plan("Over", [40_000.0, 40_000.0], annual_return=0.05)
        self.assertAlmostEqual(res.total_contributed, 50_000.0, places=2)

    def test_catch_up_grant_allows_1000_in_second_year(self) -> None:
        # Year 0: $0 contrib (carries $500 room); Year 1: $5,000 contrib -> $1,000 CESG
        res = simulate_resp_plan("CatchUp", [0.0, 5_000.0], annual_return=0.0, start_age=0, target_age=2)
        self.assertAlmostEqual(res.total_cesg_grants, 1_000.0, places=2)

    def test_lm_studio_live_mock_and_offline_fallback(self) -> None:
        results = compare_resp_strategies()
        mock_resp = _MockHTTPResponse({"choices": [{"message": {"content": "Hybrid front-loading captures the full $7,200 CESG grant."}}]})
        with patch("urllib.request.urlopen", return_value=mock_resp):
            txt, mode = query_lm_studio_resp_brief(results)
        self.assertEqual(mode, "lm_studio_live")
        self.assertIn("7,200", txt)

        with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
            fb, mode_fb = query_lm_studio_resp_brief(results)
        self.assertEqual(mode_fb, "offline_fallback")
        self.assertIn("Offline Deterministic", fb)

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_resp_plan("Bad", [-500.0])
        with self.assertRaises(ValueError):
            simulate_resp_plan("BadAge", [2500.0], start_age=20, target_age=18)

    def test_warm_svg_html_report_generation(self) -> None:
        results = compare_resp_strategies()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "resp.html"
            doc = generate_html_report(results, "Family brief", "offline_fallback", output_path=out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)
            self.assertIn("Canadian RESP", doc)


if __name__ == "__main__":
    unittest.main()
