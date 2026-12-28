# adverse-selection-lab

Market-making simulation testing whether skewing quotes by order book imbalance (OBI) cuts down adverse selection compared to symmetric quoting and plain inventory skewing.

## Setup
Each run simulates 4,000 ticks across 50 fixed seeds (`0..49`). Every tick generates an OBI value and randomly decides if the next order is toxic (jumps in the direction of OBI) or noise.

Three policies share the same 0.10 half-spread:
- `symmetric`: no skew at all.
- `inventory`: skews quotes by `-0.008 * inv`.
- `inv_obi`: skews quotes by `-0.008 * inv + 0.06 * obi`.

Regime parameters:
- `calm`: sigma `0.05`, toxic prob `0.15`, jump `0.08`, arrival `0.60`
- `volatile`: sigma `0.18`, toxic prob `0.25`, jump `0.20`, arrival `0.75`
- `toxic`: sigma `0.10`, toxic prob `0.55`, jump `0.25`, arrival `0.80`

## Results (50 seeds)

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

`inv_obi` did better than both baselines in all three regimes, mostly when toxic flow was high. In the toxic regime it cut average loss from `-76.1` to `-51.5` and dropped per-fill adverse selection cost from `0.0385` to `0.0225`. Plain inventory skewing barely moved PnL or adverse selection compared to symmetric quoting when orders were informed.

The variance is huge in the volatile and toxic regimes (std around 450), so 50 seeds still leaves a lot of noise in the PnL numbers.

## Limitations
The spread and skew weights are hardcoded instead of adjusting to volatility or fill rate. OBI is also a synthetic signal in this script rather than real order book data, so the gain here is an upper bound.

## Run
```bash
pip install numpy matplotlib
python sim.py
python plot_results.py
