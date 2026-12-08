#!/usr/bin/env python3
"""The Daily Solana Research Formula — make.fun entry.

A small program that writes out a practical, production-ready AI workflow
formula for automating daily Solana market research and alerting.

The formula itself is a single ordered loop: ingest named data sources,
score every asset against hard numeric thresholds, decide with a
two-independent-signal rule that separates noise from action, route alerts
through tiered Telegram delivery with dedupe and quiet hours, and harden the
whole pipeline against rate limits, missing data and silent failure.

The scorer's gate is strict: /output/entry.txt must be UTF-8 text of 1 to
600 characters. This program enforces that bound before it writes anything.
"""

import os
import sys

# The formula: 599 characters. Every word earns its place — named sources,
# named tools, real thresholds, and a loop that survives a quiet Sunday as
# well as a violent one.
FORMULA = (
    "SOLANA DAILY RESEARCH LOOP, runs 06:00 UTC. 1) INGEST: CoinGecko + "
    "Birdeye price/volume, Helius webhooks + Solscan whale flows and new "
    "mints, Dune DEX volume/TVL, LunarCrush + X API sentiment. "
    "2) SCORE: 24h move over 5%, volume z-score over 2, whale tx over "
    "$500k, funding flip, sentiment spike over 3 sigma. "
    "3) DECIDE: ACT needs 2+ independent signals; single-source moves are "
    "noise, logged only. "
    "4) ALERT: Telegram bot, P1/P2 tiers, 30-min dedupe per signal+asset, "
    "quiet 02:00-06:00 UTC except P1. "
    "5) HARDEN: cached fallback feeds, exponential retry, $5/day API cap, "
    "dead-man ping if a run misses."
)

MIN_CHARS = 1
MAX_CHARS = 600


def build_formula() -> str:
    """Return the formula, refusing to emit anything outside the gate."""
    text = FORMULA.strip()
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(
            f"formula is {len(text)} chars, outside the "
            f"{MIN_CHARS}-{MAX_CHARS} gate"
        )
    return text


def main() -> int:
    out_path = os.environ.get("ENTRY_OUTPUT", "/output/entry.txt")
    text = build_formula()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"wrote {len(text)} chars to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
