"""Draw the 100 first corrections that the first author judged again, and write them without the model and the evaluator's choice.

Usage: uv run python blind_review/contexts/draw_sample.py      (writes items.md; the same seed gives the same items)

Population: the first turn of every diagnostic trial that was answered with feedback contexts.
"""
import csv
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "analysis" / "scripts"))

from common.names import HARNESS  # noqa: E402
from common.trials import diagnostic  # noqa: E402

SIZE, SEED, MAXROWS = 100, 20261230, 12


def population():
    """(trial, index of the turn) of every first correction, ordered by the name of the trial."""
    first = [(t, next((i for i, c in enumerate(t.contexts) if c), None)) for t in diagnostic()]
    return sorted(((t, i) for t, i in first if i is not None), key=lambda x: x[0].name)


def sample():
    items = population()
    random.Random(SEED).shuffle(items)
    return items[:SIZE]


def cell(value):
    return "NULL" if value is None else str(value).replace("|", "\\|").replace("\n", " ")


def table(columns, rows):
    if not rows:
        return "(no rows)\n"
    line = lambda row: "| " + " | ".join(map(cell, row)) + " |"  # noqa: E731
    return "\n".join([line(columns), "|" + "---|" * len(columns)] + [line(r) for r in rows[:MAXROWS]]) + "\n"


def item(number, trial, index, tasks):
    turn, task = trial.turns[index], tasks[f"{trial.task}_{trial.variant}"]
    execution = turn["execution"]
    with open(HARNESS / task["expected_result_files"][0], encoding="utf-8", newline="") as fh:
        reference = list(csv.reader(fh))
    parts = [f"## Item {number}\n", f"**Task:** {trial.task}, {trial.variant}-context variant\n",
             f"**Question:** {task['prompt'].strip()}\n",
             "**Model query:**\n", f"```sql\n{(turn.get('sql') or '').strip()}\n```\n",
             f"**Model result** (rows: {execution.get('row_count')}, at most {MAXROWS} shown):\n",
             table(execution.get("columns"), execution.get("preview")),
             f"**Reference result** (rows: {len(reference) - 1}, at most {MAXROWS} shown):\n",
             table(reference[0], reference[1:])]
    if reason := (turn.get("comparison") or {}).get("reason"):
        parts.append(f"**Automatic comparison:** {reason}\n")
    query = (HARNESS / "ground_truth" / f"{trial.task}.sql").read_text(encoding="utf-8").strip()
    return "\n".join(parts + ["**Reference query:**\n", f"```sql\n{query}\n```\n"])


def items():
    tasks = json.loads((HARNESS / "tasks.json").read_text(encoding="utf-8"))
    return "\n".join(item(n, t, i, tasks) for n, (t, i) in enumerate(sample(), 1))


if __name__ == "__main__":
    (HERE / "items.md").write_text(items(), encoding="utf-8", newline="\n")
    print(f"{SIZE} of {len(population())} first corrections written to blind_review/contexts/items.md")
