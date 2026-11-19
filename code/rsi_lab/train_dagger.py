"""DAgger: 用状态反馈专家给 BC 访问过的状态打标, 聚合重训 (2 轮)."""
import os
import numpy as np
import torch
import torch.nn as nn
from common import make_env, parse_obs, evaluate
from cap_policies import CaPStateFB
from train_bc import BCPolicy

HERE = os.path.dirname(__file__)
expert = CaPStateFB()
X_d, Y_d = [], []


def label(obs_dict, info, step):
    p = parse_obs(obs_dict)
    return expert.act(p, info, step)


def collect_bc_rollouts(net, n_episodes, seed0):
    """BC 回合 + 专家标签."""
    pol = BCPolicy(net)
    got = 0
    for i in range(n_episodes):
        env = make_env(seed=seed0 + i)
        obs, info = env.reset()
        done, step = False, 0
        while not done:
            x = np.concatenate([obs["observation"], obs["desired_goal"]])
            a = pol.act_raw(obs, info, step)
            X_d.append(x)
            Y_d.append(label(obs, info, step))   # 专家标签 (BC 访问态上)
            obs, r, term, trunc, info = env.step(a)
            step += 1
            done = term or trunc
        got += int(info["is_success"])
        env.close()
    return got


def train(X, Y, epochs=400):
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    Xt = torch.tensor(np.array(X), dtype=torch.float32)
    Yt = torch.tensor(np.array(Y), dtype=torch.float32)
    net = nn.Sequential(nn.Linear(Xt.shape[1], 256), nn.ReLU(),
                        nn.Linear(256, 256), nn.ReLU(), nn.Linear(256, 4))
    net.to(dev)
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    n = Xt.shape[0]
    for ep in range(epochs):
        idx = torch.randint(0, n, (256,))
        loss = nn.functional.mse_loss(net(Xt[idx].to(dev)), Yt[idx].to(dev))
        opt.zero_grad(); loss.backward(); opt.step()
    net.cpu()
    return net


if __name__ == "__main__":
    d = np.load(os.path.join(HERE, "demos", "demos.npz"))
    X_d.extend(d["obs"].tolist())
    Y_d.extend(d["act"].tolist())
    net = torch.load(os.path.join(HERE, "results", "bc_net.pt"))
    for it, (n_ep, seed0) in enumerate([(150, 9000), (150, 12000)]):
        got = collect_bc_rollouts(net, n_ep, seed0)
        print(f"dagger iter {it+1}: BC rollouts success {got}/{n_ep}, "
              f"dataset {len(X_d)}", flush=True)
        net = train(X_d, Y_d)
        torch.save(net, os.path.join(HERE, "results", "bc_net_dagger.pt"))
    evaluate(BCPolicy(net), tag="bc_dagger")
