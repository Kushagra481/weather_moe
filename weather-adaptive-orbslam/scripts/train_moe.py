#!/usr/bin/env python3
"""Train the sparse weather router and five feature-repeatability experts."""
import argparse
import csv
import hashlib
import json
import random
from pathlib import Path

import numpy as np
import torch
import yaml
from torch.utils.data import DataLoader

from moe.augmentations import CONDITION_TO_EXPERT
from moe.dataset import WeatherPairDataset
from moe.losses import reliability_loss, router_bce_loss
from moe.model import WeatherMoE


def seed_everything(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def run_epoch(model, loader, optimizer, device, training: bool):
    model.train(training)
    totals = {"loss": 0.0, "router_loss": 0.0, "expert_loss": 0.0, "fused_loss": 0.0}
    top2_hits = 0
    label_count = 0
    batch_count = 0
    context = torch.enable_grad() if training else torch.no_grad()
    with context:
        for batch in loader:
            images = batch["image"].to(device)
            targets = batch["target"].to(device)
            labels = batch["labels"].to(device)
            router_logits, expert_logits, fused = model.forward_train(images)
            gate_loss = router_bce_loss(router_logits, labels)
            expert_loss = torch.zeros((), device=device)
            active_count = 0
            for expert_id in range(len(model.experts)):
                active = labels[:, expert_id] > 0.5
                if active.any():
                    loss = reliability_loss(
                        expert_logits[active, expert_id], targets[active]
                    )
                    expert_loss = expert_loss + loss
                    active_count += 1
            expert_loss = expert_loss / max(active_count, 1)
            fused_loss = torch.nn.functional.binary_cross_entropy(fused.clamp(1e-6, 1 - 1e-6), targets)
            total_loss = gate_loss + expert_loss + 0.5 * fused_loss

            if training:
                optimizer.zero_grad(set_to_none=True)
                total_loss.backward()
                optimizer.step()

            with torch.no_grad():
                predicted = torch.topk(router_logits, k=2, dim=1).indices
                for row in range(labels.shape[0]):
                    expected = torch.nonzero(labels[row] > 0.5).flatten()
                    if expected.numel():
                        hit = torch.isin(expected, predicted[row]).float().mean().item()
                        top2_hits += hit
                        label_count += 1
            totals["loss"] += total_loss.item()
            totals["router_loss"] += gate_loss.item()
            totals["expert_loss"] += expert_loss.item()
            totals["fused_loss"] += fused_loss.item()
            batch_count += 1
    denominator = max(batch_count, 1)
    return {
        **{name: value / denominator for name, value in totals.items()},
        "router_top2_label_recall": top2_hits / max(label_count, 1),
    }


def sha256(path: Path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("configs/experiment.yaml"))
    parser.add_argument("--sequence-root", type=Path)
    parser.add_argument("--epochs", type=int)
    parser.add_argument("--max-frames", type=int)
    parser.add_argument("--output", type=Path, default=Path("models/weather_moe.pt"))
    args = parser.parse_args()
    config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    seed = int(config["project"]["seed"])
    seed_everything(seed)
    dataset_config = config["dataset"]
    sequence_root = args.sequence_root or Path(dataset_config["root"])
    model_config = config["model"]
    training_config = config["training"]
    size = (int(model_config["input_height"]), int(model_config["input_width"]))
    train_conditions = list(CONDITION_TO_EXPERT)
    max_frames = args.max_frames if args.max_frames is not None else int(training_config["max_frames"])
    train_data = WeatherPairDataset(
        sequence_root, "train", train_conditions, size, seed, max_frames,
        float(dataset_config["split"]["train_end"]),
        float(dataset_config["split"]["validation_end"]),
        config["augmentation"],
    )
    validation_data = WeatherPairDataset(
        sequence_root, "validation", train_conditions, size, seed, max_frames,
        float(dataset_config["split"]["train_end"]),
        float(dataset_config["split"]["validation_end"]),
        config["augmentation"],
    )
    if not len(train_data) or not len(validation_data):
        raise RuntimeError("Chronological train/validation split is empty; sequence needs more frames")
    batch_size = int(training_config["batch_size"])
    train_loader = DataLoader(train_data, batch_size=batch_size, shuffle=True, num_workers=0)
    validation_loader = DataLoader(
        validation_data, batch_size=batch_size, shuffle=False, num_workers=0
    )
    requested_device = training_config["device"]
    device = (
        torch.device("cuda" if torch.cuda.is_available() else "cpu")
        if requested_device == "auto"
        else torch.device(requested_device)
    )
    model = WeatherMoE(
        int(model_config["encoder_channels"]),
        int(model_config["experts"]),
        int(model_config["top_k"]),
    ).to(device)
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=float(training_config["learning_rate"]),
        weight_decay=float(training_config["weight_decay"]),
    )
    epochs = args.epochs if args.epochs is not None else int(training_config["epochs"])
    history = []
    for epoch in range(epochs):
        train_metrics = run_epoch(model, train_loader, optimizer, device, True)
        validation_metrics = run_epoch(model, validation_loader, None, device, False)
        row = {"epoch": epoch + 1}
        row.update({f"train_{key}": value for key, value in train_metrics.items()})
        row.update({f"validation_{key}": value for key, value in validation_metrics.items()})
        history.append(row)
        print(json.dumps(row, sort_keys=True), flush=True)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "state_dict": model.cpu().state_dict(),
            "model": {
                "channels": int(model_config["encoder_channels"]),
                "expert_count": int(model_config["experts"]),
                "top_k": int(model_config["top_k"]),
            },
            "training": {
                "seed": seed,
                "epochs": epochs,
                "device": str(device),
                "sequence_root": str(sequence_root),
                "train_frame_count": len(train_data) // len(train_conditions),
                "validation_frame_count": len(validation_data) // len(train_conditions),
            },
        },
        args.output,
    )
    history_path = args.output.with_name("training_history.json")
    history_path.write_text(json.dumps(history, indent=2) + "\n", encoding="utf-8")
    csv_path = args.output.with_name("training_history.csv")
    with csv_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(history[0]))
        writer.writeheader()
        writer.writerows(history)
    config_path = args.output.with_name("training_config.yaml")
    config["training"]["epochs"] = epochs
    config["training"]["max_frames"] = max_frames
    config["training"]["device"] = str(device)
    config["dataset"]["root"] = str(sequence_root)
    config_path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    print(f"checkpoint={args.output.resolve()}")
    print(f"checkpoint_sha256={sha256(args.output)}")
    print(f"history={history_path.resolve()}")
    print(f"device={device}; cuda_available={torch.cuda.is_available()}")


if __name__ == "__main__":
    main()
