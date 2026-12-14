# EV Range Standards Data (CLTC / WLTP / EPA / NEDC)

Open, machine-readable dataset and zero-dependency conversion utilities for translating electric vehicle rated range across **CLTC**, **WLTP**, **EPA**, and **NEDC** test cycles.

Interactive web calculator & dedicated pair reference charts: **[ev-range.org](https://www.ev-range.org)**

## Why Test Cycles Differ

Automakers certify EV range under regional laboratory drive cycles that differ significantly in average speed, top speed, acceleration profile, and climate-control adjustments:

| Standard | Primary Markets | Duration | Distance | Avg Speed | Top Speed | Key Characteristic |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **CLTC** | Mainland China | 30 min | 14.48 km | ~29 km/h | 114 km/h | Urban-biased with ~22% idle time; highest headline numbers |
| **NEDC** | Legacy EU, Thailand, Indonesia, Malaysia | 19.7 min | 11.03 km | ~34 km/h | 120 km/h | 1980s lab profile, gentle acceleration, no HVAC load |
| **WLTP** | Europe, UK, Australia, Global | 30 min | 23.25 km | 46.5 km/h | 131.3 km/h | Modern global baseline; balanced city/highway load |
| **EPA** | United States, Canada | Multi-cycle | — | — | — | City + highway with ~0.7× / 5-cycle adjustment (HVAC, cold, US06); most conservative |

## Conversion Model

All conversions normalize through **WLTP** (`value_wltp = value × factor_to_wltp[source]`, then `target = value_wltp ÷ factor_to_wltp[target]`):

| Standard | Factor to WLTP |
| :--- | :---: |
| **WLTP** | `1.000` |
| **CLTC** | `0.820` |
| **NEDC** | `0.850` |
| **EPA** | `1.168` |

Unit constant: `1 mi = 1.60934 km` (`1 km ≈ 0.621371 mi`).

### 12-Pair Quick Reference Matrix

| Direction | Formula (Same Unit) | Typical Difference | Interactive Calculator |
| :--- | :--- | :---: | :--- |
| **CLTC → WLTP** | `WLTP = CLTC × 0.820` | −18.0% | [ev-range.org/cltc-to-wltp](https://www.ev-range.org/cltc-to-wltp) |
| **CLTC → EPA** | `EPA = CLTC × 0.702` | −29.8% | [ev-range.org/cltc-to-epa](https://www.ev-range.org/cltc-to-epa) |
| **CLTC → NEDC** | `NEDC = CLTC × 0.965` | −3.5% | [ev-range.org/cltc-to-nedc](https://www.ev-range.org/cltc-to-nedc) |
| **WLTP → EPA** | `EPA = WLTP × 0.856` (`÷ 1.168`) | −14.4% | [ev-range.org/wltp-to-epa](https://www.ev-range.org/wltp-to-epa) |
| **WLTP → CLTC** | `CLTC = WLTP × 1.220` (`÷ 0.82`) | +22.0% | [ev-range.org/wltp-to-cltc](https://www.ev-range.org/wltp-to-cltc) |
| **WLTP → NEDC** | `NEDC = WLTP × 1.176` (`÷ 0.85`) | +17.6% | [ev-range.org/wltp-to-nedc](https://www.ev-range.org/wltp-to-nedc) |
| **EPA → WLTP** | `WLTP = EPA × 1.168` | +16.8% | [ev-range.org/epa-to-wltp](https://www.ev-range.org/epa-to-wltp) |
| **EPA → CLTC** | `CLTC = EPA × 1.424` | +42.4% | [ev-range.org/epa-to-cltc](https://www.ev-range.org/epa-to-cltc) |
| **EPA → NEDC** | `NEDC = EPA × 1.374` | +37.4% | [ev-range.org/epa-to-nedc](https://www.ev-range.org/epa-to-nedc) |
| **NEDC → WLTP** | `WLTP = NEDC × 0.850` | −15.0% | [ev-range.org/nedc-to-wltp](https://www.ev-range.org/nedc-to-wltp) |
| **NEDC → EPA** | `EPA = NEDC × 0.728` | −27.2% | [ev-range.org/nedc-to-epa](https://www.ev-range.org/nedc-to-epa) |
| **NEDC → CLTC** | `CLTC = NEDC × 1.037` | +3.7% | [ev-range.org/nedc-to-cltc](https://www.ev-range.org/nedc-to-cltc) |

### Common CLTC Benchmark Lookup (400–800 km)

| CLTC (km) | Est. WLTP (km) | Est. EPA (km) | Est. EPA (mi) | Est. NEDC (km) |
| :---: | :---: | :---: | :---: | :---: |
| 400 | 328 | 281 | 175 | 386 |
| 500 | 410 | 351 | 218 | 482 |
| 600 | 492 | 421 | 262 | 579 |
| 700 | 574 | 491 | 305 | 675 |
| 800 | 656 | 562 | 349 | 772 |

## Repository Contents

- [`standards.json`](./standards.json) — Machine-readable test cycle metadata, WLTP anchor factors, and all 12 directed conversion pairs.
- [`models.csv`](./models.csv) — 26 widely cited EV trims (Tesla Model 3/Y, BYD Seal/Atto 3/Dolphin/Han, Xiaomi SU7, Zeekr 001/X, NIO ET5, XPeng G6, MG4, Volvo EX30, Polestar 2, Hyundai IONIQ 5/6, Kia EV6, BMW i4, VW ID.4, Lucid Air) with published regional cycle ratings (blank cells indicate markets where that trim is not officially homologated).
- [`convert.py`](./convert.py) — Zero-dependency Python 3 CLI and importable module.
- [`convert.mjs`](./convert.mjs) — Zero-dependency ES Module CLI and library for Node.js.
- [`test_convert.py`](./test_convert.py) — Unit tests verifying formula consistency, worked examples, and CSV integrity.

## Quick Usage

### Python

```bash
# Convert a single standard pair
python3 convert.py 600 --from CLTC --to EPA --to-unit mi
# 600 km CLTC ≈ 262 mi EPA (factor ×0.702)

# Compare all four standards at once
python3 convert.py 700 --from CLTC
```

```python
from convert import convert_range, convert_all

epa_miles = round(convert_range(600, "CLTC", "EPA", from_unit="km", to_unit="mi"))
print(epa_miles)  # 262
```

### Node.js

```bash
node convert.mjs 600 CLTC EPA km
# 600 km CLTC ≈ 421 km EPA (factor ×0.702)

node convert.mjs 500 WLTP all km
```

```js
import { convertRange } from "./convert.mjs";

const wltpKm = Math.round(convertRange(700, "CLTC", "WLTP")); // 574
```

### Run Tests

```bash
python3 -m unittest discover -v
```

## Caveats

These coefficients are statistical midpoints derived from dual-homologated vehicles. Individual trims can deviate by several percentage points due to wheel size, aerodynamics, heat pump equipment, or regional battery chemistry differences. Real-world driving range also varies heavily with highway speed, ambient temperature, elevation, and HVAC usage.

## License

MIT — free to use and cite with attribution to [ev-range.org](https://www.ev-range.org).
