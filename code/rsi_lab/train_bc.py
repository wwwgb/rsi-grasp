"""M3: 行为克隆 (vanilla BC, MLP 256-256, MSE) + 统一协议评测."""
import os
import numpy as np
import torch
import torch.nn as nn
from common import evaluate


class BCPolicy:
    def __init__(self, net):
        self.net = net.eval()

    def act_raw(self, obs, info, step):
        x = torch.tensor(np.concatenate([obs["observation"], obs["desired_goal"]]),
                         dtype=torch.float32).unsqueeze(0)
        with torch.no_grad():
            a = self.net(x).squeeze(0).numpy()
        return np.clip(a, -1, 1)


def main():
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    d = np.load(os.path.join(os.path.dirname(__file__), "demos", "demos.npz"))
    X = torch.tensor(d["obs"], dtype=torch.float32)
    Y = torch.tensor(d["act"], dtype=torch.float32)
    net = nn.Sequential(nn.Linear(X.shape[1], 256), nn.ReLU(),
                        nn.Linear(256, 256), nn.ReLU(), nn.Linear(256, 4))
    net.to(dev)
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    n = X.shape[0]
    bs = 256
    for ep in range(400):
        idx = torch.randint(0, n, (bs,))
        xb, yb = X[idx].to(dev), Y[idx].to(dev)
        loss = nn.functional.mse_loss(net(xb), yb)
        opt.zero_grad(); loss.backward(); opt.step()
        if (ep + 1) % 100 == 0:
            print(f"epoch {ep+1} mse {loss.item():.5f}")
    net.cpu()
    torch.save(net, os.path.join(os.path.dirname(__file__), "results", "bc_net.pt"))
    evaluate(BCPolicy(net), tag="bc_200demos")


if __name__ == "__main__":
    main()
