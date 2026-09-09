"""Run only trusted candidate code; this does not provide a security sandbox."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluator import load_tasks, run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tasks', type=Path, default=ROOT / 'data/tasks.json')
    parser.add_argument('--output', type=Path, default=ROOT / 'results')
    parser.add_argument('--timeout', type=float, default=2.0, help='Seconds per candidate-case process')
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error('--timeout must be positive')
    metrics = run(load_tasks(args.tasks), args.output, args.timeout)
    manifest = {'dataset_sha256': hashlib.sha256(args.tasks.read_bytes()).hexdigest(),
                'python': platform.python_version(), 'platform': platform.system(), 'timeout_seconds': args.timeout,
                'provenance': 'New AI-assisted portfolio; constructed candidates; no real model outputs or client work',
                'schema_version': 1}
    (args.output / 'run_manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: metrics[k] for k in ('task_count', 'candidate_count', 'evaluation_count', 'passed', 'failed', 'pass_rate')}, indent=2))


if __name__ == '__main__':
    main()
