import random
import os
import torch
import torch.nn as nn
import torch.optim as optim
from model import DQN

BATCH_SIZE   = 64
MEMORY_LIMIT = 50_000
GAMMA        = 0.95
LR           = 0.001
TARGET_UPDATE = 50   # steps between target-network syncs

class Agent:
    def __init__(self):
        self.model        = DQN()
        self.target_model = DQN()
        self.target_model.load_state_dict(self.model.state_dict())
        self.target_model.eval()

        self.memory  = []
        self.epsilon = 1.0
        self.epsilon_min   = 0.05
        self.epsilon_decay = 0.995

        self.optimizer = optim.Adam(self.model.parameters(), lr=LR)
        self.loss_fn   = nn.MSELoss()
        self.step      = 0

    # ------------------------------------------------------------------ #
    def act(self, state):
        """Epsilon-greedy action selection."""
        if random.random() < self.epsilon:
            return random.randint(0, 4)
        with torch.no_grad():
            q = self.model(torch.FloatTensor(state))
        return torch.argmax(q).item()

    # ------------------------------------------------------------------ #
    def remember(self, s, a, r, s2, done):
        self.memory.append((s, a, r, s2, done))
        if len(self.memory) > MEMORY_LIMIT:
            self.memory.pop(0)

    # ------------------------------------------------------------------ #
    def train(self):
        """One gradient-descent step on a random mini-batch."""
        if len(self.memory) < BATCH_SIZE:
            return

        batch = random.sample(self.memory, BATCH_SIZE)
        states, actions, rewards, next_states, dones = zip(*batch)

        states      = torch.FloatTensor(states)
        actions     = torch.LongTensor(actions)
        rewards     = torch.FloatTensor(rewards)
        next_states = torch.FloatTensor(next_states)
        dones       = torch.FloatTensor(dones)

        # Current Q-values for chosen actions
        q_values = self.model(states).gather(1, actions.unsqueeze(1)).squeeze()

        # Target Q-values (Bellman equation)
        with torch.no_grad():
            next_q  = self.target_model(next_states).max(1)[0]
            target_q = rewards + (1 - dones) * GAMMA * next_q

        loss = self.loss_fn(q_values, target_q)
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()

        # Decay exploration
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

        # Sync target network
        self.step += 1
        if self.step % TARGET_UPDATE == 0:
            self.target_model.load_state_dict(self.model.state_dict())

    # ------------------------------------------------------------------ #
    def save(self, path="model/dqn.pth"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        torch.save(self.model.state_dict(), path)
        print(f"[Agent] Model saved → {path}")

    def load(self, path="model/dqn.pth"):
        if os.path.exists(path):
            self.model.load_state_dict(torch.load(path))
            self.target_model.load_state_dict(self.model.state_dict())
            self.epsilon = self.epsilon_min   # exploit the loaded model
            print(f"[Agent] Model loaded ← {path}")
        else:
            print(f"[Agent] No saved model at {path}, starting fresh.")