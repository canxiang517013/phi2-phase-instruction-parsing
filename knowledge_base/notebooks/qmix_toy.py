#!/usr/bin/env python3
"""A tabular QMIX-style monotonic mixing toy.

Two agents each choose 0/1; reward is 1 only when both choose 1. Individual
Q_i(a_i) are mixed with non-negative weights into Q_tot, so the joint argmax is
the product of individual argmaxes. This is a minimal illustration of the QMIX
monotonicity constraint, not the full neural QMIX.
Run: python qmix_toy.py
"""
import numpy as np

N_AGENTS = 2
N_ACTIONS = 2
GAMMA = 0.95
LR = 0.15
EPS = 0.2
EPISODES = 3000


def reward(a):
    return 1.0 if np.all(a == 1) else 0.0


def softplus(x):
    return np.log1p(np.exp(x))


def main():
    rng = np.random.default_rng(0)
    q = np.zeros((N_AGENTS, N_ACTIONS))   # individual Q_i
    w_raw = np.zeros(N_AGENTS)            # softplus -> non-negative mixing weights
    bias = 0.0

    def q_tot(actions):
        w = softplus(w_raw)
        return float((w * q[np.arange(N_AGENTS), actions]).sum() + bias)

    for ep in range(EPISODES):
        # epsilon-greedy joint action
        if rng.random() < EPS:
            a = rng.integers(0, N_ACTIONS, size=N_AGENTS)
        else:
            a = q.argmax(axis=1)
        r = reward(a)
        # one-step target: no next state, so target = r
        target = r
        pred = q_tot(a)
        err = target - pred
        # gradients through monotonic mixing
        w = softplus(w_raw)
        for i in range(N_AGENTS):
            q[i, a[i]] += LR * err * w[i]
        w_raw += LR * 0.1 * err * q[np.arange(N_AGENTS), a]
        bias += LR * 0.1 * err
        if ep % 500 == 0:
            print("ep %4d  Q_tot(1,1)=%.3f  Q_tot(0,0)=%.3f  w=%s" % (
                ep, q_tot(np.array([1, 1])), q_tot(np.array([0, 0])), np.round(softplus(w_raw), 3)))

    print("greedy joint action:", q.argmax(axis=1), "Q_tot=", q_tot(q.argmax(axis=1)))
    print("individual Q:\n", np.round(q, 3))


if __name__ == "__main__":
    main()
