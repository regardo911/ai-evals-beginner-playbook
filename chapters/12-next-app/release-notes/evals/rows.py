"""Which rows can fail a pull request. Every other row is
advisory: it shows on the scorecard and never blocks."""
RUNS = 3

# row name: lowest pass rate allowed. Code checks only.
# Add a row only once main passes it on every run.
MUST_PASS = {}

# case ids that flip between runs: shown, never blocking
QUARANTINE = []
