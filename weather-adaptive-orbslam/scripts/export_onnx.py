#!/usr/bin/env python3
"""Export the trained network, validate ONNX, and verify sparse inference parity."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import onnx
import onnxruntime as ort
import torch
import yaml
from torch import nn

from moe.model import WeatherMoE


class EncoderRouter(nn.Module):
    def __init__(self, model):
        super().__init__()
        self.encoder, self.router = model.encoder, model.router

    def forward(self, image):
        features = self.encoder(image)
        return features, torch.softmax(self.router(features), dim=1)


class ProbabilityRouter(nn.Module):
    def __init__(self, router):
        super().__init__()
        self.router = router

    def forward(self, features):
        return torch.softmax(self.router(features), dim=1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("configs/experiment.yaml"))
    parser.add_argument("--checkpoint", type=Path, default=Path("models/weather_moe.pt"))
    parser.add_argument("--output-dir", type=Path, default=Path("models"))
    args = parser.parse_args()
    config = yaml.safe_load(args.config.read_text())
    checkpoint = torch.load(args.checkpoint, map_location="cpu", weights_only=True)
    model = WeatherMoE(**checkpoint["model"]).eval()
    model.load_state_dict(checkpoint["state_dict"])
    height = int(config["model"]["input_height"])
    width = int(config["model"]["input_width"])
    generator = torch.Generator().manual_seed(int(config["project"]["seed"]))
    image = torch.rand((1, 1, height, width), generator=generator)
    with torch.no_grad():
        features, _ = model.encode_and_route(image)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    def export(module, example, filename, inputs, outputs):
        path = args.output_dir / filename
        module.eval()
        torch.onnx.export(
            module, example, str(path), input_names=inputs, output_names=outputs,
            opset_version=17, dynamo=False,
        )
        onnx.checker.check_model(onnx.load(str(path)))
        return path

    paths = [
        export(EncoderRouter(model), image, "encoder_router.onnx", ["image"], ["features", "probabilities"]),
        export(model.encoder, image, "encoder.onnx", ["image"], ["features"]),
        export(ProbabilityRouter(model.router), features, "router.onnx", ["features"], ["probabilities"]),
    ]
    paths.extend(
        export(expert, features, f"expert_{idx}.onnx", ["features"], ["reliability_logits"])
        for idx, expert in enumerate(model.experts)
    )
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    shared = ort.InferenceSession(str(paths[0]), options, providers=["CPUExecutionProvider"])
    ort_features, probabilities = shared.run(None, {"image": image.numpy()})
    selected = np.argsort(probabilities[0])[-2:][::-1].copy()
    weights = probabilities[0, selected]
    weights /= weights.sum()
    fused = np.zeros((1, 1, height // 8, width // 8), np.float32)
    executed = []
    for expert_id, weight in zip(selected, weights):
        session = ort.InferenceSession(
            str(args.output_dir / f"expert_{expert_id}.onnx"),
            options, providers=["CPUExecutionProvider"],
        )
        logits = session.run(None, {"features": ort_features})[0]
        fused += weight / (1.0 + np.exp(-logits))
        executed.append(int(expert_id))
    with torch.no_grad():
        model.eval()
        expected = model.forward_sparse(image).reliability.numpy()
    error = float(np.max(np.abs(fused - expected)))
    if error > 1e-4:
        raise RuntimeError(f"PyTorch/ONNX sparse fusion mismatch: maximum absolute error {error}")
    manifest = {
        "checkpoint_sha256": hashlib.sha256(args.checkpoint.read_bytes()).hexdigest(),
        "models": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        "onnx_version": onnx.__version__,
        "python_onnxruntime_version": ort.__version__,
        "verification_provider": shared.get_providers(),
        "parity_test_input": "fixed-seed random tensor; not an image benchmark",
        "maximum_absolute_parity_error": error,
        "executed_experts_in_parity_check": executed,
        "deployment_stages": ["encoder.onnx", "router.onnx", "two expert_N.onnx sessions"],
        "note": "The merged graph is also exported. Split stages are used in C++ to measure encoder/router separately.",
    }
    (args.output_dir / "onnx_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
