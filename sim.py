import numpy as np


REGIMES = {
    "calm": {"sigma": 0.05, "toxic_prob": 0.15, "jump": 0.08, "arrival": 0.6},
    "volatile": {"sigma": 0.18, "toxic_prob": 0.25, "jump": 0.20, "arrival": 0.75},
    "toxic": {"sigma": 0.10, "toxic_prob": 0.55, "jump": 0.25, "arrival": 0.8},
}


def run_episode(policy, regime, steps=4000, seed=0):
    rng = np.random.default_rng(seed)
    cfg = REGIMES[regime]

    mid = 100.0
    inv = 0
    cash = 0.0
    half_spread = 0.10
    adv_cost = 0.0
    fills = 0
    peak_pnl = 0.0
    max_dd = 0.0
    pnl_hist = np.empty(steps)

    for t in range(steps):
        obi = np.clip(rng.normal(0.0, 0.5), -1.0, 1.0)
        is_toxic = rng.random() < cfg["toxic_prob"]

        if is_toxic:
            direction = 1.0 if obi >= 0 else -1.0
            next_move = direction * cfg["jump"] + rng.normal(0.0, cfg["sigma"])
        else:
            next_move = rng.normal(0.0, cfg["sigma"])

        if policy == "symmetric":
            skew = 0.0
        elif policy == "inventory":
            skew = -0.008 * inv
        else:
            skew = -0.008 * inv + 0.06 * obi

        bid = mid - half_spread + skew
        ask = mid + half_spread + skew

        if rng.random() < cfg["arrival"]:
            if is_toxic:
                if obi >= 0:
                    fill_side = "sell"
                else:
                    fill_side = "buy"
            else:
                fill_side = "buy" if rng.random() < 0.5 else "sell"

            next_mid = mid + next_move
            if fill_side == "buy" and abs(inv) < 50:
                inv += 1
                cash -= bid
                adv_cost += bid - next_mid
                fills += 1
            elif fill_side == "sell" and abs(inv) < 50:
                inv -= 1
                cash += ask
                adv_cost += next_mid - ask
                fills += 1

        mid += next_move
        pnl = cash + inv * mid
        pnl_hist[t] = pnl
        if pnl > peak_pnl:
            peak_pnl = pnl
        dd = peak_pnl - pnl
        if dd > max_dd:
            max_dd = dd

    rets = np.diff(pnl_hist)
    sharpe = (rets.mean() / rets.std() * np.sqrt(steps)) if rets.std() > 1e-12 else 0.0
    avg_adv = adv_cost / fills if fills > 0 else 0.0
    return pnl_hist[-1], sharpe, max_dd, avg_adv


def benchmark(n_seeds=50):
    policies = ["symmetric", "inventory", "inv_obi"]
    print(f"{'Regime':<10} | {'Policy':<10} | {'PnL (mean ± std)':<20} | {'Sharpe':<7} | {'MaxDD':<7} | {'AdvCost':<7}")
    print("-" * 74)
    for regime in REGIMES:
        for policy in policies:
            res = np.array([run_episode(policy, regime, seed=s) for s in range(n_seeds)])
            pnl_m, pnl_s = res[:, 0].mean(), res[:, 0].std()
            sh_m = res[:, 1].mean()
            dd_m = res[:, 2].mean()
            av_m = res[:, 3].mean()
            print(f"{regime:<10} | {policy:<10} | {pnl_m:7.1f} ± {pnl_s:<10.1f} | {sh_m:7.2f} | {dd_m:7.1f} | {av_m:7.4f}")


if __name__ == "__main__":
    benchmark()
