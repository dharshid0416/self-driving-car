import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

class Logger:
    def __init__(self):
        self.rewards  = []
        self.episodes = []

    def add(self, episode, total_reward):
        self.episodes.append(episode)
        self.rewards.append(total_reward)
        print(f"  Episode {episode:4d} | Reward: {total_reward:7.1f}")

    def plot(self, save_path="model/training_graph.png"):
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.figure(figsize=(10, 4))
        plt.plot(self.episodes, self.rewards, color="#00ccff", linewidth=1.5)
        plt.title("DQN Training — Reward per Episode", fontsize=14)
        plt.xlabel("Episode")
        plt.ylabel("Total Reward")
        plt.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig(save_path, dpi=120)
        plt.close()
        print(f"[Logger] Graph saved → {save_path}")