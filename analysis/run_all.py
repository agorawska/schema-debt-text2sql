"""Recompute every file in analysis/results/ (and the column usage in schema_debt/) from the logs.

Usage: uv run python analysis/run_all.py [theme or topic ...]      e.g. performance, correction_uptake
"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
THEMES = ("performance", "errors", "feedback", "robustness")


def run(script):
    return script, subprocess.run([sys.executable, str(script)], capture_output=True, text=True)


def main():
    scripts = [p for theme in THEMES for p in sorted((HERE / "scripts" / theme).glob("*.py"))]
    scripts.append(HERE.parent / "schema_debt" / "inventory" / "column_usage.py")
    if wanted := set(sys.argv[1:]):
        scripts = [p for p in scripts if wanted & {p.stem, p.parent.name}]
    failed = 0
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for script, done in pool.map(run, scripts):
            print(done.stdout.strip() or f"{script.stem}: no output")
            if done.returncode:
                failed += 1
                print(f"FAILED {script.stem}\n{done.stderr}", file=sys.stderr)
    print(f"{len(scripts) - failed} of {len(scripts)} scripts succeeded")
    return 1 if failed or not scripts else 0


if __name__ == "__main__":
    sys.exit(main())
