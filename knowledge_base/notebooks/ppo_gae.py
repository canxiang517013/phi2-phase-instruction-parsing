#!/usr/bin/env python3
"""From-scratch PPO + GAE on a tiny corridor MDP (numpy only).

State 0..N-1; action 0=left, 1=right; reward +1 at the right end, -0.01/step.
The policy and value are tabular, so the PPO ratio/clip and GAE math are visible
without a neural-network library. Run: python ppo_gae.py
"""
import numpy as np

N = 5
GAMMA = 0.99
LAMBDA = 0.95
CLIP = 0.2
LR = 0.15
EPOCHS = 6
ROLLOUT_EPISODES = 24


def step(s, a):
    s2 = min(N - 1, max(0, s + (1 if a == 1 else -1)))
    r = 1.0 if s2 == N - 1 else -0.01
    done = s2 == N - 1
    return s2, r, done


def softmax(z):
    z = z - z.max(axis=-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)


def rollout(theta, v, rng, episodes=ROLLOUT_EPISODES):
    states, actions, rewards, dones, logps, values = [], [], [], [], [], []
    for _ in range(episodes):
        s = 0
        for _ in range(20):
            p = softmax(theta[s])
            a = int(rng.choice(2, p=p))
            logp = np.log(p[a] + 1e-12)
            s2, r, d = step(s, a)
            states.append(s); actions.append(a); rewards.append(r)
            dones.append(d); logps.append(logp); values.append(v[s])
            s = s2
            if d:
                break
    return (np.array(states), np.array(actions), np.array(rewards),
            np.array(dones), np.array(logps), np.array(values))


def gae(rewards, values, dones, gamma=GAMMA, lam=LAMBDA):
    adv = np.zeros_like(rewards, dtype=float)
    last = 0.0
    for t in reversed(range(len(rewards))):
        next_v = 0.0 if (t == len(rewards) - 1 or dones[t]) else values[t + 1]
        delta = rewards[t] + gamma * next_v - values[t]
        last = delta + gamma * lam * (0.0 if dones[t] else last)
        adv[t] = last
    ret = adv + values
    return adv, ret


def train(seed=0):
    rng = np.random.default_rng(seed)
    theta = np.zeros((N, 2))
    v = np.zeros(N)
    for it in range(80):
        s, a, r, d, logp_old, v_old = rollout(theta, v, rng)
        adv, ret = gae(r, v_old, d)
        adv = (adv - adv.mean()) / (adv.std() + 1e-8)
        for _ in range(EPOCHS):
            p = softmax(theta[s])
            logp = np.log(p[np.arange(len(a)), a] + 1e-12)
            ratio = np.exp(logp - logp_old)
            clipped = np.clip(ratio, 1 - CLIP, 1 + CLIP)
            # policy gradient of the clipped surrogate (tabular softmax)
            active = ((adv > 0) & (ratio < 1 + CLIP)) | ((adv < 0) & (ratio > 1 - CLIP))
            grad = np.zeros_like(theta)
            onehot = np.eye(2)[a]
            g = (onehot - p) * (adv * ratio * active)[:, None]
            np.add.at(grad, s, -g)
            theta -= LR * grad / len(s)
            # value regression
            v_grad = np.zeros(N)
            np.add.at(v_grad, s, (v[s] - ret))
            v -= 0.1 * v_grad / len(s)
        if it % 20 == 0:
            print("iter %3d  mean return %.3f" % (it, ret.mean()))
    return theta, v


def evaluate(theta, episodes=100, seed=1):
    rng = np.random.default_rng(seed)
    wins = 0
    for _ in range(episodes):
        s = 0
        for _ in range(20):
            a = int(np.argmax(theta[s]))
            s, _, d = step(s, a)
            if d:
                wins += 1
                break
    return wins / episodes


def gae_demo():
    rewards = np.array([0.0, 0.0, 0.0, 1.0])
    values = np.zeros(4)
    for lam in (0.0, 0.95, 1.0):
        adv, _ = gae(rewards, values, np.array([False, False, False, True]), lam=lam)
        print("lambda=%.2f  GAE=%s" % (lam, np.round(adv, 4)))


if __name__ == "__main__":
    gae_demo()
    theta, v = train(seed=0)
    print("greedy success rate: %.2f" % evaluate(theta))
    print("policy (left/right logits per state):")
    print(np.round(theta, 3))
