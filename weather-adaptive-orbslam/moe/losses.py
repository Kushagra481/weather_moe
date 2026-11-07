import torch
from torch import nn


def router_bce_loss(router_logits: torch.Tensor, multi_hot: torch.Tensor) -> torch.Tensor:
    return nn.functional.binary_cross_entropy_with_logits(router_logits, multi_hot)


def reliability_loss(expert_logits: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    """Class-balanced binary loss for sparse ORB repeatability supervision."""
    positive = target.sum().clamp_min(1.0)
    negative = target.numel() - positive
    pos_weight = (negative / positive).clamp(1.0, 40.0)
    return nn.functional.binary_cross_entropy_with_logits(
        expert_logits, target, pos_weight=pos_weight
    )
