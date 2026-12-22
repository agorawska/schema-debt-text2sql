import argparse
from datetime import datetime, timezone
import importlib.metadata
import os
from pathlib import Path
import re
import sys
import uuid

from dotenv import load_dotenv

from .config import (DEFAULT_SAMPLING, SEED_LIMIT, load_json, load_task, resolve_generation,
                     validate_model, validate_sampling)
from .database import DatabaseRunner
from .feedback_ctx import check_ready, compose, load_repository
from .operator import ConsoleOperator, PresetFeedbackOperator
from .providers import build_adapter
from .runner import TrialRunner, initial_state
from .store import Store


ROOT = Path(__file__).resolve().parent.parent  # harness/
REPO = ROOT.parent


class LazyAdapter:
    def __init__(self, config):
        self.config, self.adapter = config, None

    def generate(self, system, messages):
        if self.adapter is None:
            self.adapter = build_adapter(self.config)
        return self.adapter.generate(system, messages)


def package_versions():
    versions = {}
    for name in ["sqlglot", "PyMySQL", "openai", "anthropic", "google-genai", "mistralai"]:
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            pass
    return versions


def safe_name(name):
    return re.sub(r"[^\w-]+", "_", name).strip("_") or "run"


def run_state(state, store, feedback_ctx=None, feedback_repo=None):
    if state.get("demo"):
        from .demo import DemoAdapter, DemoDatabase
        adapter, database = DemoAdapter(), DemoDatabase()
    else:
        adapter = LazyAdapter(state["model_config"])
        database = DatabaseRunner(state["database_config"])
    with store.lock():
        # Read after acquiring the lock to avoid stale state on simultaneous resumes.
        if store.path.exists():
            state = store.load()
        else:
            store.save(state)
            store.event("trial_started", trial_id=state["trial_id"], model=state["model_name"],
                        task=state["task_name"], repetition=state["repetition"],
                        seed=state.get("seed"), sampling=state.get("sampling"))
            if state.get("generation_warnings"):
                store.event("generation_warnings", warnings=state["generation_warnings"])
        print(f"\nModel: {state['model_name']} | task: {state['task_name']} | repetition: {state['repetition']}")
        print(f"Trial directory: {store.folder}")
        if "seed" in state:
            sampling = state.get("sampling") or {}
            print(f"Seed: {state['seed']} | temperature: {sampling.get('temperature')} | top_p: {sampling.get('top_p')}")
        for warning in state.get("generation_warnings", []):
            print(f"WARNING: {warning}")
        operator = ConsoleOperator()
        if feedback_ctx:
            check_ready(state)
            text, chosen = compose(state, feedback_ctx, load_repository(feedback_repo))
            print("Contexts: " + ", ".join(f"{cid} (variant {v})" for cid, v in chosen))
            operator = PresetFeedbackOperator(text)
        result = TrialRunner(state, store, adapter, database, operator).run()
        print(f"Status: {result['status']} | phase: {result['phase']}")
        if result["status"] == "running":
            print(f'Resume: python harness/main.py --resume "{store.folder}"')
            return 2
        return 0


def parser():
    p = argparse.ArgumentParser(description="SQL study: automatic validation and execution, manual result review.")
    p.add_argument("--task", help="Task name from tasks.json")
    p.add_argument("--models", help="Comma-separated names from models.json, or all")
    p.add_argument("--tasks-file", type=Path, default=ROOT / "tasks.json")
    p.add_argument("--models-file", type=Path, default=ROOT / "models.json")
    p.add_argument("--db-config", type=Path, default=ROOT / "database.mysql.json")
    p.add_argument("--logs-dir", type=Path, default=REPO / "logs")
    p.add_argument("--study", default="badanie")
    p.add_argument("--repetition", type=int, default=1)
    p.add_argument("--repetitions", type=int, default=1, help="Number of independent trials per model")
    p.add_argument("--max-corrections", type=int, default=3)
    p.add_argument("--temperature", type=float, default=DEFAULT_SAMPLING["temperature"],
                   help="Shared temperature for all models")
    p.add_argument("--top-p", type=float, default=DEFAULT_SAMPLING["top_p"],
                   help="Shared top_p for all models")
    p.add_argument("--seed", type=int, help="Fixed seed (by default drawn separately for each trial)")
    p.add_argument("--env-file", type=Path, default=REPO / ".env", help="File with environment variables")
    p.add_argument("--manual-db", action="store_true", help="The operator runs the SQL outside the script and marks compiled")
    p.add_argument("--resume", type=Path, help="Directory of one saved trial")
    p.add_argument("--feedback-ctx", help="With --resume: contexts of the first feedback, e.g. CTX-001,CTX-056; "
                                          "the text is composed from the repository by variant rotation")
    p.add_argument("--feedback-repo", type=Path, default=ROOT / "feedback_repository.json")
    p.add_argument("--list", action="store_true", help="List tasks and models; no connections")
    p.add_argument("--demo", action="store_true", help="Offline demo on SQLite with recorded responses")
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    os.umask(0o077)
    if args.env_file.is_file():
        # Variables already set in the shell take precedence over the file.
        load_dotenv(args.env_file, override=False)
    try:
        if args.resume:
            if not (args.resume / "state.json").is_file():
                raise ValueError("No state.json in the given directory.")
            store = Store(args.resume)
            ctx = [c.strip() for c in args.feedback_ctx.split(",") if c.strip()] if args.feedback_ctx else None
            return run_state(store.load(), store, ctx, args.feedback_repo)
        if args.feedback_ctx:
            raise ValueError("--feedback-ctx works only with --resume.")
        if args.repetition < 1 or args.repetitions < 1 or args.max_corrections < 0:
            raise ValueError("Repetition numbers/counts must be positive and the budget non-negative.")
        sampling = {"temperature": args.temperature, "top_p": args.top_p}
        validate_sampling(sampling)
        if args.seed is not None and not 0 <= args.seed < SEED_LIMIT:
            raise ValueError(f"Seed must be in the range 0–{SEED_LIMIT - 1}.")
        tasks, models = load_json(args.tasks_file), load_json(args.models_file)
        if args.list:
            print("Tasks: " + ", ".join(tasks))
            for name, model in models.items():
                print(f"{name}: {model['provider']} / {model['model_id']}")
                for warning in resolve_generation(model, sampling, 0)[1]:
                    print(f"    WARNING: {warning}")
                try:
                    validate_model(model)
                except ValueError as exc:
                    print(f"    WILL NOT RUN: {exc}")
            return 0
        if args.demo:
            task = {"prompt": "How many active projects are there?", "dialect": "mysql",
                    "system_prompt": "Write one SELECT query. Schema: projects(id INTEGER, active INTEGER)."}
            state = initial_state("demo", {}, "demo_active_count", task, {}, args.repetition)
            state["demo"] = True
            print("Offline DEMO. Ground Truth: number of active projects = 2.\nThe first SQL has a column error; the second returns 3 (answer n); the third returns 2 (answer y).")
            folder = args.logs_dir / ("demo_" + uuid.uuid4().hex[:10])
            return run_state(state, Store(folder))
        task_name = args.task or input("Task name [" + ", ".join(tasks) + "]: ").strip()
        task = load_task(args.tasks_file, task_name)
        selection = args.models or input("Models (comma-separated or all) [" + ", ".join(models) + "]: ").strip()
        names = list(models) if selection.lower() == "all" else list(dict.fromkeys(x.strip() for x in selection.split(",") if x.strip()))
        if not names or any(n not in models for n in names):
            raise ValueError("Choose existing model names from --list.")
        db = load_json(args.db_config)
        if db.get("dialect") != task["dialect"]:
            raise ValueError("The task dialect and the database configuration must match.")
        if not args.manual_db:
            required = ["MYSQL_USER", "MYSQL_PASSWORD", "MYSQL_DATABASE"]
            missing = [k for k in required if not os.environ.get(k)]
            if missing:
                raise ValueError("Set the connection variables: " + ", ".join(missing))
        for name in names:
            validate_model(models[name])
        # All repetitions of one model before the next model (AAABBB, not ABABAB).
        for name in names:
            for repetition in range(args.repetition, args.repetition + args.repetitions):
                stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
                folder = args.logs_dir / f"{safe_name(args.study)}_{safe_name(task_name)}_{safe_name(name)}_r{repetition}_{stamp}_{uuid.uuid4().hex[:8]}"
                state = initial_state(name, models[name], task_name, task, db, repetition,
                                      args.manual_db, args.max_corrections, sampling, args.seed)
                state["package_versions"] = package_versions()
                state["study"] = args.study
                code = run_state(state, Store(folder))
                if code:
                    # Explicit pause stops the batch too. Unstarted trials have no metrics.
                    print("The remaining trials of this command were not started.")
                    return code
        return 0
    except (ValueError, KeyError, OSError) as exc:
        print(f"Configuration/file error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
