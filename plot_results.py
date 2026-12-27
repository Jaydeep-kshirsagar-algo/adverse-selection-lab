import matplotlib.pyplot as plt
import numpy as np
from sim import REGIMES, run_episode


def make_plot(n_seeds=50):
    policies = ["symmetric", "inventory", "inv_obi"]
    labels = ["Symmetric", "Inv Skew", "Inv + OBI"]
    regimes = list(REGIMES.keys())

    pnl_means = np.zeros((len(regimes), len(policies)))
    dd_means = np.zeros((len(regimes), len(policies)))

    for i, r in enumerate(regimes):
        for j, p in enumerate(policies):
            res = np.array([run_episode(p, r, seed=s) for s in range(n_seeds)])
            pnl_means[i, j] = res[:, 0].mean()
            dd_means[i, j] = res[:, 2].mean()

    x = np.arange(len(regimes))
    w = 0.25

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for j, lbl in enumerate(labels):
        axes[0].bar(x + (j - 1) * w, pnl_means[:, j], w, label=lbl)
        axes[1].bar(x + (j - 1) * w, dd_means[:, j], w, label=lbl)

    axes[0].set_title("Mean PnL by Regime")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels([r.capitalize() for r in regimes])
    axes[0].set_ylabel("PnL")
    axes[0].axhline(0, color="black", linewidth=0.8)
    axes[0].legend()

    axes[1].set_title("Mean Max Drawdown by Regime")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels([r.capitalize() for r in regimes])
    axes[1].set_ylabel("Max Drawdown")

    plt.tight_layout()
    plt.savefig("results.png", dpi=150)


if __name__ == "__main__":
    make_plot()
