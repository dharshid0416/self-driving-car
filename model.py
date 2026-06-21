import torch
import torch.nn as nn

class DQN(nn.Module):
    """
    Input : 7 values  (5 sensor distances + speed + angle_norm)
    Output: 5 Q-values (one per action)
    """
    def __init__(self, input_size=7, hidden=128, output_size=5):
        super(DQN, self).__init__()

        self.net = nn.Sequential(
            nn.Linear(input_size, hidden),
            nn.ReLU(),
            nn.Linear(hidden, hidden),
            nn.ReLU(),
            nn.Linear(hidden, output_size)
        )

    def forward(self, x):
        return self.net(x)