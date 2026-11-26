#!/usr/bin/env python3
"""A minimal MADDPG sanity check on a 2-agent continuous quadratic game.

Each actor sees only its own identity feature; each critic sees both agents'
states and actions. The optimum is a1=+0.5, a2=-0.5, so convergence is easy to
verify. This isolates the MADDPG mechanics (centralized critic, target networks,
soft updates) from environment complexity.
Run: python maddpg_toy.py
"""
import random
from collections import deque

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

N_AGENTS = 2
TARGET = torch.tensor([0.5, -0.5])
GAMMA = 0.95
TAU = 0.02
LR = 1e-3
BATCH = 64
EPISODES = 1200


class Actor(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(2, 32), nn.ReLU(), nn.Linear(32, 1), nn.Tanh())

    def forward(self, x):
        return self.net(x)


class Critic(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(6, 64), nn.ReLU(), nn.Linear(64, 1))

    def forward(self, s, a):
        return self.net(torch.cat([s, a], dim=-1))


def state(i):
    return torch.tensor([1.0, float(i)])


def reward(actions):
    return float(2.0 - ((actions - TARGET) ** 2).sum())


def main():
    random.seed(0)
    np.random.seed(0)
    torch.manual_seed(0)
    actors = [Actor() for _ in range(N_AGENTS)]
    critics = [Critic() for _ in range(N_AGENTS)]
    actors_t = [Actor() for _ in range(N_AGENTS)]
    critics_t = [Critic() for _ in range(N_AGENTS)]
    for i in range(N_AGENTS):
        actors_t[i].load_state_dict(actors[i].state_dict())
        critics_t[i].load_state_dict(critics[i].state_dict())
    opt_a = [torch.optim.Adam(actors[i].parameters(), lr=LR) for i in range(N_AGENTS)]
    opt_c = [torch.optim.Adam(critics[i].parameters(), lr=LR) for i in range(N_AGENTS)]
    buf = deque(maxlen=50000)
    rng = np.random.default_rng(0)

    for ep in range(EPISODES):
        s = [state(i) for i in range(N_AGENTS)]
        acts = []
        for i in range(N_AGENTS):
            with torch.no_grad():
                a = actors[i](s[i]).item()
            acts.append(float(np.clip(a + rng.normal(0, 0.25), -1, 1)))
        r = reward(torch.tensor(acts))
        buf.append((s, acts, r))
        if len(buf) < BATCH:
            continue
        batch = random.sample(buf, BATCH)
        s_all = torch.cat([torch.stack([b[0][j] for b in batch]) for j in range(N_AGENTS)], dim=1)
        a_all = torch.tensor([b[1] for b in batch], dtype=torch.float32)
        r_all = torch.tensor([[b[2]] for b in batch], dtype=torch.float32)
        for i in range(N_AGENTS):
            # centralized critic: one-step target (episode has one step)
            with torch.no_grad():
                y = r_all
            q = critics[i](s_all, a_all)
            loss_c = F.mse_loss(q, y)
            opt_c[i].zero_grad(); loss_c.backward(); opt_c[i].step()
            # actor maximizes its own centralized critic
            a_cur = actors[i](torch.stack([b[0][i] for b in batch]))
            a_full = a_all.clone()
            a_full[:, i:i + 1] = a_cur
            loss_a = -critics[i](s_all, a_full).mean()
            opt_a[i].zero_grad(); loss_a.backward(); opt_a[i].step()
            for p, pt in zip(actors[i].parameters(), actors_t[i].parameters()):
                pt.data.copy_(TAU * p.data + (1 - TAU) * pt.data)
            for p, pt in zip(critics[i].parameters(), critics_t[i].parameters()):
                pt.data.copy_(TAU * p.data + (1 - TAU) * pt.data)
        if ep % 200 == 0:
            print("ep %4d  reward %.3f" % (ep, r))

    with torch.no_grad():
        learned = torch.tensor([actors[i](state(i)).item() for i in range(N_AGENTS)])
    print("learned actions:", np.round(learned.numpy(), 3), "target:", TARGET.numpy())
    print("greedy success:", bool(torch.all(torch.abs(learned - TARGET) < 0.1)))


if __name__ == "__main__":
    main()
