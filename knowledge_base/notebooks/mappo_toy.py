#!/usr/bin/env python3
"""A toy MAPPO: shared actor + centralized critic on a 2-agent line task.

Both agents must reach the right end. The actor only sees its own position
(decentralized execution); the critic sees both positions (centralized training).
Tabular parameters keep the CTDE structure visible without torch.
Run: python mappo_toy.py
"""
import numpy as np

N = 5
TARGET = N - 1
GAMMA = 0.99
LAMBDA = 0.95
CLIP = 0.2
LR = 0.12
EPOCHS = 6
ROLLOUT_EPISODES = 24


def softmax(z):
    z = z - z.max(axis=-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)


def reset():
    return np.array([0, 0])


def step(pos, actions):
    pos = np.clip(pos + np.where(actions == 1, 1, -1), 0, N - 1)
    dist = np.abs(pos - TARGET).sum()
    reward = -float(dist)
    if np.all(pos == TARGET):
        reward += 2.0
    done = bool(np.all(pos == TARGET))
    return pos, reward, done


def rollout(theta, v, rng):
    S, A, R, D, LP, V = [], [], [], [], [], []
    for _ in range(ROLLOUT_EPISODES):
        pos = reset()
        for _ in range(15):
            probs = softmax(theta)               # [N, agent, action]
            p = probs[pos, np.arange(2), :]      # [agent, action]
            acts = np.array([rng.choice(2, p=p[i]) for i in range(2)])
            logp = np.log(p[np.arange(2), acts] + 1e-12).sum()
            pos2, r, d = step(pos, acts)
            S.append(pos.copy()); A.append(acts.copy()); R.append(r)
            D.append(d); LP.append(logp); V.append(v[pos[0], pos[1]])
            pos = pos2
            if d:
                break
    return (np.array(S), np.array(A), np.array(R), np.array(D),
            np.array(LP), np.array(V))


def gae(rewards, values, dones):
    adv = np.zeros_like(rewards, dtype=float)
    last = 0.0
    for t in reversed(range(len(rewards))):
        next_v = 0.0 if (t == len(rewards) - 1 or dones[t]) else values[t + 1]
        delta = rewards[t] + GAMMA * next_v - values[t]
        last = delta + GAMMA * LAMBDA * (0.0 if dones[t] else last)
        adv[t] = last
    return adv, adv + values


def train(seed=0):
    rng = np.random.default_rng(seed)
    theta = np.zeros((N, 2, 2))   # [own position, agent, action]
    v = np.zeros((N, N))         # centralized critic
    for it in range(120):
        S, A, R, D, LP_old, V_old = rollout(theta, v, rng)
        adv, ret = gae(R, V_old, D)
        adv = (adv - adv.mean()) / (adv.std() + 1e-8)
        for _ in range(EPOCHS):
            probs = softmax(theta)                      # [N, agent, action]
            p = probs[S, np.arange(2)[None, :], :]      # [T, agent, action]
            logp = np.log(p[np.arange(len(A))[:, None], np.arange(2)[None, :], A] + 1e-12).sum(1)
            ratio = np.exp(logp - LP_old)
            clipped = np.clip(ratio, 1 - CLIP, 1 + CLIP)
            active = ((adv > 0) & (ratio < 1 + CLIP)) | ((adv < 0) & (ratio > 1 - CLIP))
            grad = np.zeros_like(theta)
            onehot = np.eye(2)[A]                        # [T, 2 agents, 2 actions]
            g = (onehot - p) * (adv * ratio * active)[:, None, None]
            for t in range(len(S)):
                for i in range(2):
                    grad[S[t, i], i, :] -= g[t, i]
            theta -= LR * grad / len(S)
            vg = np.zeros_like(v)
            for t in range(len(S)):
                vg[S[t][0], S[t][1]] += v[S[t][0], S[t][1]] - ret[t]
            v -= 0.08 * vg / len(S)
        if it % 30 == 0:
            print("iter %3d  mean return %.3f" % (it, ret.mean()))
    return theta, v


def evaluate(theta, episodes=100, seed=1):
    rng = np.random.default_rng(seed)
    wins = 0
    for _ in range(episodes):
        pos = reset()
        for _ in range(15):
            acts = np.argmax(theta, axis=2)[pos, np.arange(2)]
            pos, _, d = step(pos, acts)
            if d:
                wins += 1
                break
    return wins / episodes


if __name__ == "__main__":
    theta, v = train(seed=0)
    print("greedy success rate: %.2f" % evaluate(theta))
    print("shared policy (agent0/agent1, left/right logits by own position):")
    print(np.round(theta[:, 0, :], 2), "\n", np.round(theta[:, 1, :], 2))
