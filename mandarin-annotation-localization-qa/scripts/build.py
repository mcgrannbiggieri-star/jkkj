"""Run from the project directory: python scripts/build.py."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.pipeline import build

if __name__ == "__main__":
    print(json.dumps(build(ROOT / "reports"), ensure_ascii=False, indent=2))
