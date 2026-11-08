"""Command-line entry points for the LLM testing workflow."""
from pathlib import Path
import sys

CAPTURE_AGENT_ROOT = Path(__file__).resolve().parents[1] / "capture-agent"
if str(CAPTURE_AGENT_ROOT) not in sys.path:
    sys.path.insert(0, str(CAPTURE_AGENT_ROOT))
