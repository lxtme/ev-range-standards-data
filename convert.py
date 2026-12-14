#!/usr/bin/env python3
"""Zero-dependency EV range converter across CLTC, WLTP, EPA, and NEDC.

Normalization model matches https://www.ev-range.org:
  value_in_wltp = value * TO_WLTP_FACTOR[source]
  target_value  = value_in_wltp / TO_WLTP_FACTOR[target]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict

KM_PER_MILE: float = 1.60934
MILES_PER_KM: float = 1.0 / KM_PER_MILE

TO_WLTP_FACTOR: Dict[str, float] = {
    "WLTP": 1.0,
    "CLTC": 0.82,
    "EPA": 1.168,
    "NEDC": 0.85,
}

STANDARDS = tuple(TO_WLTP_FACTOR.keys())
UNITS = ("km", "mi")


def normalize_standard(standard: str) -> str:
    key = standard.strip().upper()
    if key not in TO_WLTP_FACTOR:
        raise ValueError(f"Unsupported standard '{standard}'. Expected one of: {', '.join(STANDARDS)}")
    return key


def normalize_unit(unit: str) -> str:
    key = unit.strip().lower()
    if key not in UNITS:
        raise ValueError(f"Unsupported unit '{unit}'. Expected 'km' or 'mi'.")
    return key


def conversion_factor(source: str, target: str) -> float:
    src = normalize_standard(source)
    dst = normalize_standard(target)
    if src == dst:
        return 1.0
    return TO_WLTP_FACTOR[src] / TO_WLTP_FACTOR[dst]


def convert_unit(value: float, from_unit: str, to_unit: str) -> float:
    src = normalize_unit(from_unit)
    dst = normalize_unit(to_unit)
    if src == dst:
        return float(value)
    return value * KM_PER_MILE if dst == "km" else value * MILES_PER_KM


def convert_range(
    value: float,
    source: str,
    target: str,
    from_unit: str = "km",
    to_unit: str | None = None,
) -> float:
    if value < 0:
        raise ValueError("Range value must be non-negative.")
    src_unit = normalize_unit(from_unit)
    dst_unit = normalize_unit(to_unit or src_unit)
    in_target_standard = float(value) * conversion_factor(source, target)
    return convert_unit(in_target_standard, src_unit, dst_unit)


def convert_all(value: float, source: str, unit: str = "km") -> Dict[str, Dict[str, int]]:
    src = normalize_standard(source)
    src_unit = normalize_unit(unit)
    results: Dict[str, Dict[str, int]] = {}
    for target in STANDARDS:
        km_val = convert_range(value, src, target, from_unit=src_unit, to_unit="km")
        mi_val = convert_range(value, src, target, from_unit=src_unit, to_unit="mi")
        results[target] = {"km": round(km_val), "mi": round(mi_val)}
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Convert EV range across CLTC, WLTP, EPA, and NEDC (https://www.ev-range.org)."
    )
    parser.add_argument("value", type=float, help="Numeric range value (e.g. 600)")
    parser.add_argument("--from", dest="source", required=True, help="Source standard: CLTC, WLTP, EPA, or NEDC")
    parser.add_argument("--to", dest="target", help="Target standard (omit to show all four)")
    parser.add_argument("--unit", default="km", choices=UNITS, help="Input unit (default: km)")
    parser.add_argument("--to-unit", dest="to_unit", choices=UNITS, help="Output unit (default: same as --unit)")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Output JSON")
    args = parser.parse_args(argv)

    try:
        if args.target:
            out_unit = args.to_unit or args.unit
            exact = convert_range(args.value, args.source, args.target, args.unit, out_unit)
            factor = conversion_factor(args.source, args.target)
            if args.as_json:
                print(json.dumps({
                    "input": {"value": args.value, "standard": normalize_standard(args.source), "unit": args.unit},
                    "output": {"value": round(exact), "exact": round(exact, 2), "standard": normalize_standard(args.target), "unit": out_unit},
                    "factor": round(factor, 6),
                }, indent=2))
            else:
                print(
                    f"{args.value:g} {args.unit} {normalize_standard(args.source)} "
                    f"≈ {round(exact)} {out_unit} {normalize_standard(args.target)} "
                    f"(factor ×{factor:.3f})"
                )
        else:
            all_results = convert_all(args.value, args.source, args.unit)
            if args.as_json:
                print(json.dumps(all_results, indent=2))
            else:
                print(f"Input: {args.value:g} {args.unit} {normalize_standard(args.source)}")
                for std, vals in all_results.items():
                    print(f"  {std:<4} : {vals['km']:>4} km  ({vals['mi']:>3} mi)")
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
