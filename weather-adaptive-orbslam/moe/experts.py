from torch import nn


class ReliabilityExpert(nn.Module):
    """An independently parameterized spatial feature-reliability head."""

    def __init__(self, channels: int = 32):
        super().__init__()
        hidden = max(16, channels // 2)
        self.network = nn.Sequential(
            nn.Conv2d(channels, hidden, 3, padding=1),
            nn.SiLU(inplace=True),
            nn.Conv2d(hidden, hidden, 3, padding=1),
            nn.SiLU(inplace=True),
            nn.Conv2d(hidden, 1, 1),
        )

    def forward(self, features):
        return self.network(features)
