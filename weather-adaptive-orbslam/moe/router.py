from torch import nn


class WeatherRouter(nn.Module):
    """Trainable multi-label router; top-k selection happens in WeatherMoE."""

    def __init__(self, channels: int, expert_count: int = 5):
        super().__init__()
        self.classifier = nn.Sequential(
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
            nn.Linear(channels, channels),
            nn.SiLU(inplace=True),
            nn.Dropout(p=0.1),
            nn.Linear(channels, expert_count),
        )

    def forward(self, features):
        return self.classifier(features)
