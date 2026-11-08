import json
import unittest
from pathlib import Path

import nbformat
import numpy as np
import torch

from moe.augmentations import CONDITION_TO_EXPERT, degrade
from moe.dataset import frame_ranges, repeatability_target
from moe.model import WeatherMoE
from scripts.evaluate import evaluate_trajectory, fixed_time_rpe
from scripts.verify_upstream import verify


class ResearchInvariantTests(unittest.TestCase):
    """Correctness checks, never substitute these synthetic inputs for SLAM results."""

    def test_sparse_inference_invokes_only_two_heads(self):
        model = WeatherMoE().eval()
        calls = []
        handles = [
            expert.register_forward_hook(lambda _m, _a, _o, idx=idx: calls.append(idx))
            for idx, expert in enumerate(model.experts)
        ]
        with torch.no_grad():
            output = model.forward_sparse(torch.rand(1, 1, 48, 64))
        for handle in handles:
            handle.remove()
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls, output.selected_ids[0].tolist())
        self.assertAlmostEqual(output.selected_weights.sum().item(), 1.0, places=6)

    def test_top2_fusion_propagates_router_gradients(self):
        model = WeatherMoE().train()
        _, _, fused = model.forward_train(torch.rand(2, 1, 48, 64))
        fused.mean().backward()
        gradient = model.router.classifier[-1].weight.grad
        self.assertIsNotNone(gradient)
        self.assertTrue(torch.isfinite(gradient).all())
        self.assertGreater(float(gradient.abs().sum()), 0)

    def test_experts_have_independent_parameters(self):
        model = WeatherMoE()
        addresses = [next(expert.parameters()).data_ptr() for expert in model.experts]
        self.assertEqual(len(set(addresses)), 5)

    def test_weather_is_deterministic_and_does_not_mutate_clean_frame(self):
        image = np.random.default_rng(7).integers(0, 256, (96, 128), dtype=np.uint8)
        original = image.copy()
        for condition in CONDITION_TO_EXPERT:
            first = degrade(image, condition, 42)
            second = degrade(image, condition, 42)
            self.assertTrue(np.array_equal(first, second))
            self.assertTrue(np.array_equal(image, original))

    def test_chronological_splits_are_disjoint(self):
        ranges = frame_ranges(792)
        indices = {name: set(range(*bounds)) for name, bounds in ranges.items()}
        self.assertFalse(indices["train"] & indices["validation"])
        self.assertFalse(indices["train"] & indices["test"])
        self.assertFalse(indices["validation"] & indices["test"])
        self.assertEqual(set.union(*indices.values()), set(range(792)))

    def test_repeatability_is_derived_from_real_orb_correspondences(self):
        image = np.random.default_rng(19).integers(0, 256, (240, 320), dtype=np.uint8)
        target = repeatability_target(image, image.copy(), (30, 40))
        self.assertEqual(target.shape, (30, 40))
        self.assertGreater(float(target.sum()), 0)
        self.assertGreaterEqual(float(target.min()), 0)
        self.assertLessEqual(float(target.max()), 1)

    def test_missing_trajectory_does_not_become_zero_error(self):
        result, _ = evaluate_trajectory("absent-groundtruth.txt", "absent-estimate.txt", 100)
        self.assertEqual(result["trajectory_status"], "unavailable")
        self.assertNotIn("ate_rmse_m", result)

    def test_fixed_time_rpe_agrees_with_evo_for_one_second_samples(self):
        from evo.core import metrics
        from evo.core.trajectory import PoseTrajectory3D
        timestamps = np.arange(5, dtype=float)
        positions = np.stack([timestamps, timestamps * 0, timestamps * 0], axis=1)
        quaternions = np.tile([1., 0., 0., 0.], (5, 1))
        reference = PoseTrajectory3D(positions_xyz=positions, orientations_quat_wxyz=quaternions, timestamps=timestamps)
        estimate = PoseTrajectory3D(positions_xyz=positions * 1.1, orientations_quat_wxyz=quaternions, timestamps=timestamps)
        actual = fixed_time_rpe(reference, estimate)
        evaluator = metrics.RPE(metrics.PoseRelation.translation_part, delta=1, delta_unit=metrics.Unit.frames)
        evaluator.process_data((reference, estimate))
        self.assertAlmostEqual(actual["rpe_translation_rmse_m_1s"], evaluator.get_all_statistics()["rmse"], places=10)
        self.assertAlmostEqual(actual["rpe_translation_rmse_m_1s"], 0.1, places=10)

    def test_vendored_baseline_sources_are_untouched(self):
        self.assertGreater(len(verify()["files"]), 100)

    def test_compiler_only_allocator_correction_is_identical_in_both_copies(self):
        from scripts.compiler_compatibility import OLD, NEW
        original = Path("ORB_SLAM2/include/LoopClosing.h").read_text()
        for directory in ("ORB_SLAM2_baseline_compat", "ORB_SLAM2_moe"):
            if not (Path(directory) / ".compiler_compatibility.json").is_file():
                self.skipTest("Both compiler-compatible copies are not yet prepared")
            actual = (Path(directory) / "include/LoopClosing.h").read_text()
            self.assertEqual(actual, original.replace(OLD, NEW, 1))

    def test_notebook_is_a_valid_script_driven_notebook(self):
        notebook = nbformat.read("notebooks/weather_moe_orbslam2.ipynb", as_version=4)
        nbformat.validate(notebook)
        commands = "\n".join(cell.source for cell in notebook.cells if cell.cell_type == "code")
        for required in ("scripts.train_moe", "scripts.export_onnx", "scripts.run_benchmark", "scripts.evaluate"):
            self.assertIn(required, commands)

    @unittest.skipUnless(Path("models/weather_moe.pt").is_file(), "No trained checkpoint present")
    def test_actual_checkpoint_updated_router_and_every_expert(self):
        checkpoint = torch.load("models/weather_moe.pt", map_location="cpu", weights_only=True)
        torch.manual_seed(checkpoint["training"]["seed"])
        initial = WeatherMoE(**checkpoint["model"]).state_dict()
        state = checkpoint["state_dict"]
        for prefix in ["router.", *(f"experts.{idx}." for idx in range(5))]:
            changed = [
                not torch.equal(initial[name], state[name])
                for name in initial if name.startswith(prefix) and initial[name].is_floating_point()
            ]
            self.assertTrue(any(changed), f"No trained parameters changed in {prefix}")


if __name__ == "__main__":
    unittest.main()
