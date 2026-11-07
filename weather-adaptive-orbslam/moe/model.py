from typing import NamedTuple

import torch
from torch import nn

from .encoder import SharedEncoder
from .experts import ReliabilityExpert
from .router import WeatherRouter

EXPERT_NAMES = ("clean", "rain_snow", "fog_haze", "low_light_noise", "motion_blur_artifacts")


class SparseOutput(NamedTuple):
    reliability: torch.Tensor
    probabilities: torch.Tensor
    selected_ids: torch.Tensor
    selected_weights: torch.Tensor
    expert_logits: torch.Tensor


class WeatherMoE(nn.Module):
    """A learned Top-2 MoE; all heads are used for training, sparse at inference."""

    def __init__(self, channels: int = 32, expert_count: int = 5, top_k: int = 2):
        super().__init__()
        if expert_count != len(EXPERT_NAMES):
            raise ValueError(f"Expected {len(EXPERT_NAMES)} expert classes, got {expert_count}")
        if top_k < 1 or top_k > expert_count:
            raise ValueError("top_k must be between one and the expert count")
        self.encoder = SharedEncoder(channels)
        self.router = WeatherRouter(channels, expert_count)
        self.experts = nn.ModuleList(ReliabilityExpert(channels) for _ in range(expert_count))
        self.top_k = top_k

    def encode_and_route(self, image: torch.Tensor):
        features = self.encoder(image)
        logits = self.router(features)
        return features, logits

    def forward_train(self, image: torch.Tensor):
        """Run all heads only in training, so each expert receives its own supervision."""
        features, router_logits = self.encode_and_route(image)
        expert_logits = torch.stack([expert(features) for expert in self.experts], dim=1)
        probabilities = torch.softmax(router_logits, dim=1)
        selected_values, selected_ids = torch.topk(probabilities, k=self.top_k, dim=1)
        sparse_weights = torch.zeros_like(probabilities).scatter(1, selected_ids, selected_values)
        sparse_weights = sparse_weights / sparse_weights.sum(dim=1, keepdim=True).clamp_min(1e-8)
        # topk values and normalized selected weights retain gradients. Selection is
        # piecewise differentiable; training may execute all heads, inference may not.
        fused = (expert_logits.sigmoid() * sparse_weights[:, :, None, None, None]).sum(dim=1)
        return router_logits, expert_logits, fused

    def forward_sparse(self, image: torch.Tensor) -> SparseOutput:
        """Execute only the selected expert modules for a batch of size one."""
        if image.shape[0] != 1:
            raise ValueError("Sparse ONNX-runtime-compatible inference expects batch size 1")
        features, router_logits = self.encode_and_route(image)
        probabilities = torch.softmax(router_logits, dim=1)
        weights, selected = torch.topk(probabilities, k=self.top_k, dim=1)
        weights = weights / weights.sum(dim=1, keepdim=True).clamp_min(1e-8)
        fused = None
        selected_logits = []
        for rank in range(self.top_k):
            expert_id = int(selected[0, rank].item())
            logits = self.experts[expert_id](features)
            selected_logits.append(logits)
            weighted = torch.sigmoid(logits) * weights[0, rank].view(1, 1, 1, 1)
            fused = weighted if fused is None else fused + weighted
        return SparseOutput(
            reliability=fused,
            probabilities=probabilities,
            selected_ids=selected,
            selected_weights=weights,
            expert_logits=torch.stack(selected_logits, dim=1),
        )

    def expert(self, expert_id: int) -> ReliabilityExpert:
        return self.experts[expert_id]
