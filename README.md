# adverse-selection-lab

Controlled discrete-tick market-making ablation testing whether Order Book Imbalance (OBI) skewing reduces adverse selection cost and drawdown compared to naive symmetric quoting and pure inventory skewing across calm, volatile, and toxic-flow regimes.

## Hypothesis
Adding an OBI-based quote skew ($\alpha \cdot \text{OBI}$) on top of inventory skewing should shift resting quotes away from informed order flow, reducing adverse selection cost per fill and improving risk-adjusted PnL—with the largest gain appearing under toxic-flow regimes.

## Experimental Setup
- **Horizon:** 4,000 ticks per episode, 50 deterministic seeds (`0..49`) per regime–policy pair.
- **Policies:**
  - `symmetric`: Fixed half-spread (`0.10`), zero skew.
  - `inventory`: Linear inventory skew (`-0.008 * inv`).
  - `inv_obi`: Combined inventory + OBI skew (`-0.008 * inv + 0.06 * obi`).
- **Regimes:**
  - `calm`: $\sigma = 0.05$, toxic arrival prob $= 0.15$, jump $= 0.08$, arrival $= 0.60$.
  - `volatile`: $\sigma = 0.18$, toxic arrival prob $= 0.25$, jump $= 0.20$, arrival $= 0.75$.
  - `toxic`: $\sigma = 0.10$, toxic arrival prob $= 0.55$, jump $= 0.25$, arrival $= 0.80$.

## Results (50 Seeds)

![Regime Comparison](results.png)

| Regime | Policy | PnL (mean ± std) | Sharpe | MaxDD | AdvCost |
| :--- | :--- | ---: | ---: | ---: | ---: |
| Calm | `symmetric` | 172.8 ± 100.5 | 2.20 | 96.7 | -0.0882 |
| Calm | `inventory` | 172.4 ± 98.6 | 2.19 | 95.5 | -0.0899 |
| Calm | `inv_obi` | 178.5 ± 99.3 | 2.27 | 95.0 | -0.0934 |
| Volatile | `symmetric` | 88.6 ± 449.7 | 0.41 | 496.8 | -0.0489 |
| Volatile | `inventory` | 88.4 ± 447.2 | 0.40 | 495.7 | -0.0507 |
| Volatile | `inv_obi` | 99.2 ± 448.9 | 0.44 | 493.8 | -0.0563 |
| Toxic | `symmetric` | -76.1 ± 450.4 | -0.16 | 532.3 | 0.0385 |
| Toxic | `inventory` | -75.6 ± 449.9 | -0.17 | 530.1 | 0.0355 |
| Toxic | `inv_obi` | -51.5 ± 450.6 | -0.09 | 522.4 | 0.0225 |

### Key Findings
- **Consistent Alpha Across Regimes:** `inv_obi` improves mean PnL, Sharpe, and MaxDD over both baselines in every regime.
- **Largest Gain Under Toxic Flow:** In the toxic regime, `inv_obi` reduces mean loss by **32%** (`-76.1` → `-51.5`) and lowers per-fill adverse selection cost by **42%** (`0.0385` → `0.0225`).
- **Inventory Skew Alone Is Not Enough:** Pure inventory skewing slightly trims drawdown but leaves adverse selection largely unchanged when order flow is informed.

## Limitations & Next Steps
- **Fixed Half-Spread & Static Skew Weights:** Real market makers adapt both spread width and skew sensitivity dynamically based on realized volatility and fill rates.
- **Simulated Order Flow:** OBI is modeled as a direct noisy signal of toxic direction; next steps include validating on real L2/L3 tick data (ITCH/LOBSTER) and integrating the policy into the C++17 `lob-bench-cpp` engine.

## Reproduce
```bash
pip install numpy matplotlib
python sim.py
python plot_results.py