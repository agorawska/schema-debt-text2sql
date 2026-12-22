"""List the 89 results that the evaluator accepted, in random order and without the model.

Usage: uv run python blind_review/accepted_results/list_items.py      (writes items.md; the same seed gives the same order)
"""
import csv
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "analysis" / "scripts"), str(HERE.parent / "contexts")]

from common.names import HARNESS  # noqa: E402
from common.trials import diagnostic  # noqa: E402
from draw_sample import cell  # noqa: E402

SEED = 20261231


def accepted():
    trials = sorted((t for t in diagnostic() if t.solved and t.turns[-1].get("result_evaluation_source") == "operator_after_mismatch"),
                    key=lambda t: t.name)
    random.Random(SEED).shuffle(trials)
    return trials


def table(columns, rows):
    line = lambda row: "| " + " | ".join(cell(v["value"] if isinstance(v, dict) else v) for v in row) + " |"  # noqa: E731
    return "\n".join([line(columns), "|" + "---|" * len(columns)] + [line(r) for r in rows]) + "\n"


def item(number, trial, tasks):
    turn, task = trial.turns[-1], tasks[f"{trial.task}_{trial.variant}"]
    lines = (trial.folder / Path(turn["execution"]["result_file"]).name).read_text(encoding="utf-8").splitlines()
    rows = [json.loads(line) for line in lines[1:]]
    with open(HARNESS / task["expected_result_files"][0], encoding="utf-8", newline="") as fh:
        reference = list(csv.reader(fh))
    query = (HARNESS / "ground_truth" / f"{trial.task}.sql").read_text(encoding="utf-8").strip()
    return "\n".join([f"## Item {number}\n", f"**Task:** {trial.task}, {trial.variant}-context variant\n",
                      f"**Question:** {task['prompt'].strip()}\n",
                      "**Model query:**\n", f"```sql\n{turn['sql'].strip()}\n```\n",
                      f"**Model result** ({len(rows)} rows):\n", table(json.loads(lines[0])["columns"], rows),
                      f"**Reference result** ({len(reference) - 1} rows):\n", table(reference[0], reference[1:]),
                      "**Reference query:**\n", f"```sql\n{query}\n```\n"])


def items():
    tasks = json.loads((HARNESS / "tasks.json").read_text(encoding="utf-8"))
    return "\n".join(item(n, t, tasks) for n, t in enumerate(accepted(), 1))


if __name__ == "__main__":
    (HERE / "items.md").write_text(items(), encoding="utf-8", newline="\n")
    print(f"{len(accepted())} accepted results written to blind_review/accepted_results/items.md")
