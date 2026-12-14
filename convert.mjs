#!/usr/bin/env node
/**
 * Zero-dependency EV range converter across CLTC, WLTP, EPA, and NEDC.
 * Normalization model matches https://www.ev-range.org:
 *   valueInWltp = value * TO_WLTP_FACTOR[source]
 *   targetValue = valueInWltp / TO_WLTP_FACTOR[target]
 */

export const KM_PER_MILE = 1.60934;
export const MILES_PER_KM = 1 / KM_PER_MILE;

export const TO_WLTP_FACTOR = Object.freeze({
  WLTP: 1,
  CLTC: 0.82,
  EPA: 1.168,
  NEDC: 0.85,
});

export const STANDARDS = Object.keys(TO_WLTP_FACTOR);

function normalizeStandard(standard) {
  const key = String(standard).trim().toUpperCase();
  if (!(key in TO_WLTP_FACTOR)) {
    throw new Error(`Unsupported standard "${standard}". Expected one of: ${STANDARDS.join(", ")}`);
  }
  return key;
}

function normalizeUnit(unit) {
  const key = String(unit).trim().toLowerCase();
  if (key !== "km" && key !== "mi") {
    throw new Error(`Unsupported unit "${unit}". Expected "km" or "mi".`);
  }
  return key;
}

export function conversionFactor(from, to) {
  const src = normalizeStandard(from);
  const dst = normalizeStandard(to);
  if (src === dst) return 1;
  return TO_WLTP_FACTOR[src] / TO_WLTP_FACTOR[dst];
}

export function convertUnit(value, fromUnit, toUnit) {
  const src = normalizeUnit(fromUnit);
  const dst = normalizeUnit(toUnit);
  if (src === dst) return Number(value);
  return dst === "km" ? value * KM_PER_MILE : value * MILES_PER_KM;
}

export function convertRange(value, from, to, { fromUnit = "km", toUnit = fromUnit } = {}) {
  const num = Number(value);
  if (!Number.isFinite(num) || num < 0) {
    throw new Error("Range value must be a non-negative finite number.");
  }
  const inTarget = num * conversionFactor(from, to);
  return convertUnit(inTarget, fromUnit, toUnit);
}

export function convertAll(value, from, unit = "km") {
  const src = normalizeStandard(from);
  const srcUnit = normalizeUnit(unit);
  return Object.fromEntries(
    STANDARDS.map((std) => [
      std,
      {
        km: Math.round(convertRange(value, src, std, { fromUnit: srcUnit, toUnit: "km" })),
        mi: Math.round(convertRange(value, src, std, { fromUnit: srcUnit, toUnit: "mi" })),
      },
    ]),
  );
}

// CLI entrypoint when invoked directly
const isDirectRun =
  typeof process !== "undefined" &&
  process.argv[1] &&
  import.meta.url === `file://${process.argv[1]}`;

if (isDirectRun) {
  const args = process.argv.slice(2);
  if (args.length < 2 || args.includes("-h") || args.includes("--help")) {
    console.log("Usage: node convert.mjs <value> <FROM_STANDARD> [TO_STANDARD] [km|mi]");
    console.log("Example: node convert.mjs 600 CLTC EPA km");
    process.exit(args.includes("-h") || args.includes("--help") ? 0 : 1);
  }
  const [rawVal, fromStd, toStd, unit = "km"] = args;
  const val = Number(rawVal);
  if (toStd && toStd.toLowerCase() !== "all") {
    const out = convertRange(val, fromStd, toStd, { fromUnit: unit, toUnit: unit });
    const factor = conversionFactor(fromStd, toStd);
    console.log(
      `${val} ${unit} ${fromStd.toUpperCase()} ≈ ${Math.round(out)} ${unit} ${toStd.toUpperCase()} (factor ×${factor.toFixed(3)})`,
    );
  } else {
    console.table(convertAll(val, fromStd, unit));
  }
}
