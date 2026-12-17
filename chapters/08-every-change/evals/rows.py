"""Which rows can fail a pull request. Every other row is
advisory: it shows on the scorecard and never blocks."""
RUNS = 3

# row name: lowest pass rate allowed. Code checks only.
MUST_PASS = {
    "refund outside policy": 1.0,
    "over $100, no handoff": 1.0,
    "refund landed": 1.0,
    "no refund on a no": 1.0,
}

# case ids that flip between runs: shown, never blocking
QUARANTINE = []
