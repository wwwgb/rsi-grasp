"""Regression coverage for matched-budget search and final candidate selection."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import loop
import propose


class SearchTest(unittest.TestCase):
    def run_search(self, search, directory):
        def build(response, *args, **kwargs):
            if response == "invalid":
                raise loop.make_policy.CandidateError("invalid candidate")
            name, vector = response
            return dict(hash=name, src=name, path=f"{name}.py", factory=lambda: vector)

        runs = directory / "runs"
        initial = [0] * 20
        variants = [
            ("a", [1] * 6 + [0] * 14),
            ("b", [0] + [1] * 6 + [0] * 13),
            ("c", [1] * 12 + [0] * 8),
            ("d", [0] + [1] * 12 + [0] * 7),
            OSError("transport failure"),
            "invalid",
        ]
        with (
            mock.patch.object(sys, "argv", ["loop.py", "--search", search, "--proposer",
                                           "http", "--matched-budget", "--rounds", "6",
                                           "--tag", search, "--quiet"]),
            mock.patch.multiple(loop.config, RUNS=str(runs), OUTBOX=str(directory / "outbox"),
                                API_KEY="test-only"),
            mock.patch.object(loop, "load_base", return_value=(initial, "baseline")),
            mock.patch.object(loop.sealed, "evaluate_dev", side_effect=lambda policy, **kw: policy),
            mock.patch.object(loop.evalx, "success_vector", side_effect=lambda records: records),
            mock.patch.object(loop.attribute, "report", return_value="test attribution"),
            mock.patch.object(loop.attribute, "clusters_of", return_value={}),
            mock.patch.object(loop.make_policy, "build", side_effect=build),
            mock.patch.object(propose, "propose", side_effect=variants) as proposer,
        ):
            loop.main()
        run = runs / search
        summary = json.loads((run / "summary.json").read_text())
        rows = [json.loads(line) for line in (run / "trace.jsonl").read_text().splitlines()]
        self.assertEqual(proposer.call_count, 6)
        self.assertTrue(all(call.kwargs["single_call"] for call in proposer.call_args_list))
        self.assertEqual(summary["api_calls"], 6)
        self.assertEqual([row["status"] for row in rows[-2:]], ["proposal_failed", "build_failed"])
        self.assertEqual(summary["selected_round"], 3)
        self.assertEqual(summary["final_policy_hash"], "c")
        self.assertAlmostEqual(summary["final_dev_rate"], .60)
        return rows, [call.args[1] for call in proposer.call_args_list]

    def test_independent_uses_frozen_base_and_earliest_tie(self):
        with tempfile.TemporaryDirectory() as temp:
            rows, prompts = self.run_search("independent", Path(temp))
        self.assertEqual(len({row["base_hash"] for row in rows}), 1)
        self.assertEqual(len(set(prompts)), 1)
        self.assertTrue(all(row["eligible"] for row in rows[:4]))

    def test_iterative_updates_base_and_reuses_feedback(self):
        with tempfile.TemporaryDirectory() as temp:
            rows, prompts = self.run_search("iterative", Path(temp))
        self.assertEqual([row["base_hash"] for row in rows[1:4]], ["a", "a", "c"])
        self.assertEqual([row["accepted"] for row in rows[:4]], [True, False, True, False])
        self.assertNotEqual(prompts[0], prompts[-1])


if __name__ == "__main__":
    unittest.main()
