#!/usr/bin/env python3
"""Daily Solana research loop — make.fun entry, rewritten session.

Turns a morning of manual Solana market checking into one deterministic
routine: pull the named feeds, rank every asset against fixed numeric
cut-offs, act only when two independent signals agree, push tiered
Telegram alerts with dedupe and quiet hours, and keep the pipeline alive
through cached fallbacks, backoff retries, a daily spend cap, and a
dead-man ping when a scheduled run never shows up.

Output contract: a single UTF-8 text file holding the formula, 1-600
characters long. Nothing is written if the text falls outside that gate.
"""

import os
import sys

# The five loop stages, keyed by step number so each one can be read and
# edited on its own. Joined in order they form the published formula:
# 599 characters, every word carrying a source, a tool, or a threshold.
STAGES = {
    0: (
        "SOLANA DAILY RESEARCH LOOP, runs 06:00 UTC. "
        "1) INGEST: CoinGecko + Birdeye price/volume, Helius webhooks + "
        "Solscan whale flows and new mints, Dune DEX volume/TVL, "
        "LunarCrush + X API sentiment. "
    ),
    1: (
        "2) SCORE: 24h move over 5%, volume z-score over 2, whale tx "
        "over $500k, funding flip, sentiment spike over 3 sigma. "
    ),
    2: (
        "3) DECIDE: ACT needs 2+ independent signals; single-source "
        "moves are noise, logged only. "
    ),
    3: (
        "4) ALERT: Telegram bot, P1/P2 tiers, 30-min dedupe per "
        "signal+asset, quiet 02:00-06:00 UTC except P1. "
    ),
    4: (
        "5) HARDEN: cached fallback feeds, exponential retry, $5/day "
        "API cap, dead-man ping if a run misses."
    ),
}

LOWER_BOUND = 1
UPPER_BOUND = 600
ENTRY_FILENAME = "entry.txt"


def assemble() -> str:
    """Join the stages in step order and enforce the length gate."""
    rendered = "".join(STAGES[key] for key in sorted(STAGES)).strip()
    size = len(rendered)
    if size < LOWER_BOUND or size > UPPER_BOUND:
        raise ValueError(
            "formula length %d outside allowed range %d-%d"
            % (size, LOWER_BOUND, UPPER_BOUND)
        )
    return rendered


def resolve_destination() -> str:
    """Pick where the entry file goes.

    A direct file override wins; otherwise look for the harness output
    directory, then the generic one, and fall back to /output.
    """
    direct = os.environ.get("ENTRY_OUTPUT")
    if direct:
        return direct
    for key in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        base = os.environ.get(key)
        if base:
            return os.path.join(base, ENTRY_FILENAME)
    return os.path.join("/output", ENTRY_FILENAME)


def run() -> int:
    destination = resolve_destination()
    payload = assemble()
    parent = os.path.dirname(destination)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(destination, "w", encoding="utf-8") as handle:
        handle.write(payload)
    print("wrote %d chars to %s" % (len(payload), destination))
    return 0


if __name__ == "__main__":
    sys.exit(run())
