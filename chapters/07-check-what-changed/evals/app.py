"""The one file that knows about your app. Point these names
at your own agent and everything else in evals/ still runs."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent import MODEL, POLICY, load_system, run_agent  # noqa
from seed_db import build as reset_shop  # noqa: E402
from tools import DB, TOOLS  # noqa: E402
