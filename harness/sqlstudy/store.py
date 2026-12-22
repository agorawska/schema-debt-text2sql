from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import json
import os


def now():
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, folder):
        self.folder = Path(folder).resolve()
        self.folder.mkdir(parents=True, exist_ok=True)
        self.path = self.folder / "state.json"

    def save(self, state):
        state["updated_at"] = now()
        temp = self.path.with_suffix(".tmp")
        with temp.open("w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        temp.replace(self.path)

    def load(self):
        return json.loads(self.path.read_text(encoding="utf-8"))

    def event(self, kind, **payload):
        with (self.folder / "events.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps({"timestamp": now(), "event": kind, **payload}, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())

    def summary(self, state):
        turns = state["turns"]
        first = turns[0] if turns else {}
        last = turns[-1] if turns else {}
        result = {
            "trial_id": state["trial_id"], "model": state["model_name"],
            "task": state["task_name"], "repetition": state["repetition"],
            "status": state["status"], "phase": state["phase"],
            "turn_count": len(turns), "errors": state["errors"],
            "repeated_sql_turns": [t["number"] for t in turns if t.get("repeated_sql")],
            "initial_valid_sql": first.get("compiled") is True,
            "initial_ex": first.get("result_matches") is True,
            "final_ex": last.get("result_matches") is True,
            "initial_compiled": first.get("compiled"),
            "final_compiled": last.get("compiled"),
            "metric_complete": state["status"] in {"success", "failed_budget"},
            "seed": state.get("seed"), "sampling": state.get("sampling"),
            "expected_results": [Path(g["path"]).name for g in state.get("expected_results") or []]
                                or ([Path(state["expected_result"]).name] if state.get("expected_result") else []),
            "final_matched_expected": (last.get("comparison") or {}).get("expected_file")
                                      if (last.get("comparison") or {}).get("match") else None,
            "final_auto_match": (last.get("comparison") or {}).get("match"),
            "final_result_evaluation_source": last.get("result_evaluation_source"),
            "generation_warnings": state.get("generation_warnings", []),
        }
        (self.folder / "summary.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    @contextmanager
    def lock(self):
        # OS lock is released after a crash, unlike a stale PID lock file.
        handle = (self.folder / "run.lock").open("a+b")
        try:
            if os.name == "nt":
                import msvcrt
                handle.write(b"0")
                handle.flush()
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            yield
        finally:
            handle.close()
