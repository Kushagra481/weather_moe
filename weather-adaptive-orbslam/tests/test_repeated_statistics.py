"""Analytic regression fixtures only: these values are never benchmark evidence."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from scripts.evaluate import evaluate_record, save_statistics
from scripts.repeated_statistics import (
    add_paired_differences, aggregate_runs, paired_uncertainty, run_identity,
)
from scripts.run_benchmark import repetition_schedule, selected_association, verify_frozen_artifacts


def analytic_row(mode="baseline", repetition=1, **changes):
    row = {
        "run_id": f"analytic_{mode}_{repetition}", "mode": mode, "condition": "rain",
        "split": "test", "source_variant": "compat", "checkpoint_sha256": "checkpoint-A",
        "binary_sha256": f"{mode}-binary", "protocol_sha256": "protocol-A",
        "frozen_artifacts_sha256": "lock-A", "experiment_id": "analytic-experiment",
        "pair_id": f"pair-{repetition}", "repetition": repetition, "run_seed": 100 + repetition,
        "status": "completed", "actual_cpp_execution": True, "is_repeated_run": True,
        "evaluation_scope": "held-out test", "ate_rmse_m": float(repetition),
        "rpe_translation_rmse_m_1s": float(repetition) / 10,
        "rpe_rotation_rmse_deg_1s": float(repetition),
        "tracking_mean_ms": float(repetition) * 10,
    }
    row.update(changes)
    return row


class RepetitionScheduleTests(unittest.TestCase):
    def test_reproducible_balanced_order_and_matched_native_seeds(self):
        schedule = repetition_schedule(["clean", "rain"], ["baseline", "moe"], 6, 2026)
        self.assertEqual(schedule, repetition_schedule(["clean", "rain"], ["baseline", "moe"], 6, 2026))
        self.assertNotEqual(schedule, repetition_schedule(["clean", "rain"], ["baseline", "moe"], 6, 2027))
        self.assertEqual(len(schedule), 24)
        for condition in ("clean", "rain"):
            first = [entry["mode"] for entry in schedule if entry["condition"] == condition and entry["position_in_pair"] == 1]
            self.assertEqual(first.count("baseline"), 3)
            self.assertEqual(first.count("moe"), 3)
        for first, second in zip(schedule[::2], schedule[1::2]):
            self.assertEqual(first["run_seed"], second["run_seed"])
            self.assertEqual(first["condition"], second["condition"])
            self.assertNotEqual(first["mode"], second["mode"])
        self.assertEqual(len({entry["run_seed"] for entry in schedule}), 6)

    def test_odd_repetitions_differ_by_at_most_one(self):
        schedule = repetition_schedule(["clean"], ["baseline", "moe"], 5, 2)
        first = [entry["mode"] for entry in schedule[::2]]
        self.assertEqual(abs(first.count("baseline") - first.count("moe")), 1)
        with self.assertRaises(ValueError):
            repetition_schedule(["clean"], ["baseline", "moe"], 4, 2)

    def test_chronological_selection_not_random_frame_order(self):
        config = {"dataset": {"split": {"train_end": .7, "validation_end": .85}}}
        rows = [f"{i} rgb/{i}.png {i} depth/{i}.png" for i in range(100)]
        self.assertEqual(selected_association(rows, "test", config, 0), rows[85:])
        self.assertEqual(selected_association(rows, "test", config, 5), rows[85:90])
        with self.assertRaises(ValueError):
            selected_association(rows[::-1], "full", config, 0)

    def test_hash_drift_fails_instead_of_mixing_builds(self):
        with patch("scripts.run_benchmark.frozen_artifacts", return_value={"checkpoint": "changed"}):
            with self.assertRaisesRegex(RuntimeError, "Pinned"):
                verify_frozen_artifacts({}, {"checkpoint": "original"})


class RepeatedAggregationTests(unittest.TestCase):
    def metric(self, summaries, metric="ate_rmse_m"):
        return [row for row in summaries if row["metric"] == metric]

    def test_medians_variation_and_all_run_ids_not_best_run(self):
        rows = [analytic_row(repetition=i) for i in range(1, 7)]
        summary, = self.metric(aggregate_runs(rows))
        self.assertEqual(summary["attempts"], 6)
        self.assertEqual(summary["median"], 3.5)
        self.assertEqual(summary["min"], 1.)
        self.assertEqual(summary["max"], 6.)
        self.assertEqual(summary["iqr"], 2.5)
        self.assertAlmostEqual(summary["std"], np.std(np.arange(1, 7), ddof=1))
        self.assertEqual(len(summary["run_ids"]), 6)

    def test_every_model_split_source_build_and_protocol_has_own_group(self):
        for field in ("checkpoint_sha256", "split", "source_variant", "binary_sha256",
                      "experiment_id", "protocol_sha256", "condition", "mode", "frozen_artifacts_sha256"):
            with self.subTest(field=field):
                first = analytic_row()
                other = analytic_row(repetition=2, **{field: "different"})
                summary = self.metric(aggregate_runs([first, other]))
                self.assertEqual(len(summary), 2)
                self.assertTrue(all(row["attempts"] == 1 for row in summary))

    def test_failed_missing_nan_and_infinite_metrics_remain_unavailable(self):
        rows = [
            analytic_row(ate_rmse_m=None),
            analytic_row(repetition=2, ate_rmse_m=np.nan),
            analytic_row(repetition=3, ate_rmse_m=np.inf),
            analytic_row(repetition=4, status="failed", ate_rmse_m=0.),
            analytic_row(repetition=5, actual_cpp_execution=False, ate_rmse_m=0.),
        ]
        summary, = self.metric(aggregate_runs(rows))
        self.assertEqual(summary["attempts"], 5)
        self.assertEqual(summary["available_runs"], 0)
        self.assertEqual(summary["unavailable_runs"], 5)
        self.assertEqual(summary["failed_or_incomplete_runs"], 1)
        for metric in ("median", "std", "iqr", "mad", "min", "max"):
            self.assertIsNone(summary[metric])

    def test_zero_is_valid_error_but_does_not_allow_division_by_zero(self):
        rows = [analytic_row(ate_rmse_m=0), analytic_row(mode="moe", ate_rmse_m=0)]
        add_paired_differences(rows)
        self.assertNotIn("ate_reduction_vs_baseline_percent", rows[1])
        summary, = self.metric(paired_uncertainty(rows))
        self.assertEqual(summary["delta_median"], 0)
        self.assertIsNone(summary["ci95_low"])

    def test_paired_bootstrap_uses_whole_pairs_and_correct_direction(self):
        rows = []
        for i in range(1, 7):
            rows.extend([analytic_row(repetition=i), analytic_row(mode="moe", repetition=i, ate_rmse_m=i - .25)])
        # Input order cannot change pairing or uncertainty.
        first, = self.metric(paired_uncertainty(rows))
        second, = self.metric(paired_uncertainty(rows[::-1]))
        self.assertEqual(first["available_pairs"], 6)
        self.assertEqual(first["delta_median"], -.25)
        self.assertEqual(first["ci95_low"], -.25)
        self.assertEqual(first["ci95_high"], -.25)
        self.assertEqual(first["ci95_low"], second["ci95_low"])
        self.assertEqual(sorted(first["baseline_run_ids"]), sorted(second["baseline_run_ids"]))

    def test_nonconstant_bootstrap_matches_independent_analytic_resampling(self):
        rows = []
        differences = [-2., -1., 0., 1., 3., 8.]
        for i, delta in enumerate(differences, 1):
            rows.extend([analytic_row(repetition=i), analytic_row(mode="moe", repetition=i, ate_rmse_m=i + delta)])
        result, = self.metric(paired_uncertainty(rows, bootstrap_seed=8, bootstrap_samples=1000))
        reordered, = self.metric(paired_uncertainty(rows[::-1], bootstrap_seed=8, bootstrap_samples=1000))
        rng = np.random.default_rng(8)
        sample = np.asarray(differences)[rng.integers(0, 6, size=(1000, 6))]
        low, high = np.percentile(np.median(sample, axis=1), [2.5, 97.5])
        self.assertEqual((result["ci95_low"], result["ci95_high"]), (low, high))
        self.assertEqual((reordered["ci95_low"], reordered["ci95_high"]), (low, high))

    def test_no_pairing_across_models_splits_protocols_seeds_or_experiments(self):
        for field in ("checkpoint_sha256", "split", "experiment_id", "condition",
                      "protocol_sha256", "frozen_artifacts_sha256", "run_seed", "repetition", "pair_id"):
            with self.subTest(field=field):
                other = analytic_row(mode="moe")
                other[field] = "different"
                rows = [analytic_row(), other]
                paired = self.metric(paired_uncertainty(rows))
                self.assertTrue(all(row["available_pairs"] == 0 for row in paired))
                add_paired_differences(rows)
                self.assertNotIn("moe_overhead_mean_tracking_ms", rows[1])

    def test_source_and_binary_variant_pairs_never_pool(self):
        rows = []
        for i in range(1, 7):
            rows.extend([
                analytic_row(repetition=i),
                analytic_row(mode="moe", repetition=i, source_variant="port-A" if i < 4 else "port-B",
                             binary_sha256="moe-A" if i < 4 else "moe-B"),
            ])
        summaries = self.metric(paired_uncertainty(rows))
        self.assertEqual(sorted(row["available_pairs"] for row in summaries), [3, 3])

    def test_unavailable_rpe_does_not_drop_valid_ate_or_latency(self):
        rows = [analytic_row(), analytic_row(mode="moe", rpe_translation_rmse_m_1s=None)]
        rpe, = self.metric(paired_uncertainty(rows), "rpe_translation_rmse_m_1s")
        ate, = self.metric(paired_uncertainty(rows))
        self.assertEqual(rpe["available_pairs"], 0)
        self.assertEqual(rpe["excluded_pairs"], 1)
        self.assertIsNone(rpe["delta_median"])
        self.assertEqual(ate["available_pairs"], 1)

    def test_missing_or_duplicate_partner_is_not_silently_selected(self):
        for rows in ([analytic_row()], [analytic_row(), analytic_row(), analytic_row(mode="moe")]):
            summary, = self.metric(paired_uncertainty(rows))
            self.assertEqual(summary["available_pairs"], 0)
            self.assertEqual(summary["excluded_pairs"], 1)
            self.assertIsNone(summary["ci95_low"])

    def test_legacy_is_preserved_but_not_counted_as_a_repetition(self):
        legacy = analytic_row(is_repeated_run=False, experiment_id="legacy-experiment")
        rows = [legacy, analytic_row(), analytic_row(mode="moe")]
        self.assertEqual(sum(row["attempts"] for row in self.metric(aggregate_runs(rows))), 3)
        paired, = self.metric(paired_uncertainty(rows))
        self.assertEqual(paired["available_pairs"], 1)
        record = {"run_id": "old_moe_clean_full", "mode": "moe", "split": "full"}
        identity = run_identity(record)
        self.assertFalse(identity["is_repeated_run"])
        self.assertEqual(identity["evaluation_scope"], "in-sample diagnostic")

    def test_all_unavailable_latency_log_has_no_fps_keyerror(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "analytic.csv"
            path.write_text("tracking_ms,pose_valid,tracking_state,keypoints,tracked_map_points\n,1,2,8,4\n")
            record = {
                "run_id": "analytic_baseline_test", "mode": "baseline", "condition": "clean",
                "split": "test", "frame_log": str(path), "status": "completed",
                "actual_cpp_execution": True,
            }
            row = evaluate_record(record, {})
            self.assertNotIn("tracking_mean_ms", row)
            self.assertIsNone(row["tracking_fps"])
            self.assertNotIn("frame_log_evaluation_error", row)

    def test_json_csv_keep_failures_and_missing_values_without_nan_literals(self):
        with tempfile.TemporaryDirectory() as directory:
            rows = [analytic_row(ate_rmse_m=np.nan), analytic_row(mode="moe", status="failed")]
            save_statistics(Path(directory), rows)
            raw = json.loads((Path(directory) / "all_runs.json").read_text())
            self.assertEqual(len(raw), 2)
            self.assertIsNone(raw[0]["ate_rmse_m"])
            paired = json.loads((Path(directory) / "paired_summary.json").read_text())
            summary, = self.metric(paired)
            self.assertEqual(summary["available_pairs"], 0)
            self.assertIn("failed", (Path(directory) / "summary.csv").read_text())


if __name__ == "__main__":
    unittest.main()
