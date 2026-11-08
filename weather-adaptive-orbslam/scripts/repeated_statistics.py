"""Run-level statistics. Analytic test inputs must never be reported as native evidence."""
from collections import defaultdict
import hashlib
import json

import numpy as np


METRICS = (
    "ate_rmse_m", "rpe_translation_rmse_m_1s", "rpe_rotation_rmse_deg_1s",
    "tracking_mean_ms", "tracking_median_ms", "tracking_p95_ms", "tracking_p99_ms",
)
GROUP_FIELDS = (
    "experiment_id", "condition", "split", "mode", "source_variant",
    "checkpoint_sha256", "binary_sha256", "protocol_sha256", "frozen_artifacts_sha256",
)
PAIR_FIELDS = (
    "experiment_id", "condition", "split", "checkpoint_sha256",
    "protocol_sha256", "frozen_artifacts_sha256",
)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def run_identity(record):
    host = record.get("environment", {})
    # Old records remain single-run observations, never extra repetitions.
    experiment = record.get("experiment_id") or "legacy_" + record["run_id"].split("_")[0]
    return {
        "experiment_id": experiment,
        "is_repeated_run": bool(record.get("experiment_id")),
        "checkpoint_sha256": host.get("checkpoint_sha256"),
        "binary_sha256": record.get("binary_sha256"),
        "protocol_sha256": record.get("protocol_sha256") or digest({
            "config": host.get("config"), "sequence": record.get("sequence"),
            "expected_frames": record.get("expected_frames"), "split": record.get("split"),
        }),
        "frozen_artifacts_sha256": digest(record["frozen_artifacts"]) if record.get("frozen_artifacts") else None,
        "evaluation_scope": record.get("evaluation_scope") or (
            "in-sample diagnostic" if record["split"] == "full" and record["mode"] == "moe"
            else "full-sequence comparator" if record["split"] == "full" else "held-out test"),
        **{key: record.get(key) for key in (
            "repetition", "run_seed", "schedule_seed", "pair_id", "mode_order",
            "position_in_pair", "execution_index", "repetitions_planned",
        )},
    }


def available(row, metric):
    value = row.get(metric)
    return (row.get("status") == "completed" and row.get("actual_cpp_execution") is True
            and isinstance(value, (float, int, np.number)) and np.isfinite(value))


def distribution(values):
    values = np.asarray(values, dtype=float)
    if not len(values):
        return {name: None for name in ("median", "min", "max", "std", "iqr", "mad")}
    median = float(np.median(values))
    return {
        "median": median, "min": float(values.min()), "max": float(values.max()),
        "std": float(values.std(ddof=1)) if len(values) > 1 else None,
        "iqr": float(np.percentile(values, 75) - np.percentile(values, 25)),
        "mad": float(np.median(np.abs(values - median))),
    }


def aggregate_runs(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row.get(key) for key in GROUP_FIELDS)].append(row)
    results = []
    for key, group in sorted(groups.items(), key=lambda item: str(item[0])):
        identity = dict(zip(GROUP_FIELDS, key))
        for metric in METRICS:
            values = [row[metric] for row in group if available(row, metric)]
            results.append({
                **identity, "evaluation_scope": group[0]["evaluation_scope"],
                "is_repeated_run": group[0]["is_repeated_run"], "metric": metric,
                "attempts": len(group), "available_runs": len(values),
                "unavailable_runs": len(group) - len(values),
                "failed_or_incomplete_runs": sum(row.get("status") != "completed" for row in group),
                "run_ids": [row["run_id"] for row in group],
                **distribution(values),
            })
    return results


def paired_uncertainty(rows, bootstrap_seed=2026, bootstrap_samples=20000):
    """Pair only the exact scheduled seed/repetition within one frozen experiment.

    Resample entire run pairs, not frames. Bounds are descriptive percentile 95%
    bootstrap CIs for the median MoE-minus-baseline delta, not a significance test.
    """
    slots = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if not row.get("is_repeated_run"):
            continue
        key = tuple(row.get(field) for field in PAIR_FIELDS)
        slot = (row.get("pair_id"), row.get("repetition"), row.get("run_seed"))
        slots[(key, slot)][row["mode"]].append(row)
    groups = defaultdict(list)
    for (identity, slot), modes in slots.items():
        baseline, moe = modes.get("baseline", []), modes.get("moe", [])
        # A duplicate is an ambiguity, not permission to select the best/latest.
        baseline_row = baseline[0] if len(baseline) == 1 else None
        moe_row = moe[0] if len(moe) == 1 else None
        variants = tuple(
            (mode, tuple(sorted({(row.get("source_variant"), row.get("binary_sha256"))
                                 for row in modes.get(mode, [])}, key=str)))
            for mode in ("baseline", "moe")
        )
        groups[(identity, variants)].append((slot, baseline_row, moe_row))
    results = []
    for (key, variants), pairs in sorted(groups.items(), key=lambda item: str(item[0])):
        identity = dict(zip(PAIR_FIELDS, key))
        pairs = sorted(pairs, key=lambda item: str(item[0]))
        for metric in METRICS:
            valid, excluded = [], []
            for slot, baseline, moe in pairs:
                if (all(value is not None for value in slot)
                        and all(identity.get(field) is not None for field in PAIR_FIELDS)
                        and baseline and moe and available(baseline, metric) and available(moe, metric)):
                    valid.append((baseline, moe))
                else:
                    excluded.append({"pair_id": slot[0], "repetition": slot[1], "run_seed": slot[2],
                                     "reason": "missing/ambiguous partner, identity, failed run or unavailable metric"})
            differences = [moe[metric] - baseline[metric] for baseline, moe in valid]
            lower = upper = None
            if len(differences) >= 2:
                rng = np.random.default_rng(bootstrap_seed)
                sample = rng.choice(differences, size=(bootstrap_samples, len(differences)), replace=True)
                lower, upper = map(float, np.percentile(np.median(sample, axis=1), [2.5, 97.5]))
            results.append({
                **identity, "source_and_binary_variants": dict(variants), "metric": metric,
                "evaluation_scope": "in-sample diagnostic" if identity["split"] == "full" else "held-out test",
                "scheduled_pairs_observed": len(pairs), "available_pairs": len(differences),
                "excluded_pairs": len(excluded), "exclusions": excluded,
                "baseline_run_ids": [baseline["run_id"] for baseline, _ in valid],
                "moe_run_ids": [moe["run_id"] for _, moe in valid],
                "moe_minus_baseline": differences,
                **{f"delta_{name}": value for name, value in distribution(differences).items()},
                "ci95_low": lower, "ci95_high": upper,
                "bootstrap_seed": bootstrap_seed, "bootstrap_samples": bootstrap_samples,
                "uncertainty_status": "descriptive; small sample" if len(differences) >= 2 else "unavailable: fewer than two pairs",
            })
    return results


def add_paired_differences(rows):
    """Attach per-run differences only with a unique protocol-matched partner."""
    baseline = defaultdict(list)
    for row in rows:
        if row["mode"] == "baseline":
            key = tuple(row.get(field) for field in PAIR_FIELDS) + (
                row.get("source_variant"), row.get("pair_id"), row.get("run_seed"), row.get("repetition"),
            )
            baseline[key].append(row)
    for row in rows:
        key = tuple(row.get(field) for field in PAIR_FIELDS) + (
            row.get("source_variant"), row.get("pair_id"), row.get("run_seed"), row.get("repetition"),
        )
        candidates = baseline.get(key, [])
        if row["mode"] != "moe" or len(candidates) != 1:
            continue
        reference = candidates[0]
        if available(row, "tracking_mean_ms") and available(reference, "tracking_mean_ms"):
            row["moe_overhead_mean_tracking_ms"] = row["tracking_mean_ms"] - reference["tracking_mean_ms"]
        if available(row, "ate_rmse_m") and available(reference, "ate_rmse_m") and reference["ate_rmse_m"] > 0:
            row["ate_reduction_vs_baseline_percent"] = 100 * (
                reference["ate_rmse_m"] - row["ate_rmse_m"]) / reference["ate_rmse_m"]
