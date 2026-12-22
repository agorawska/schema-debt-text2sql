from dataclasses import asdict
import hashlib
from pathlib import Path
import secrets
import time
import uuid

from .compare import compare, file_sha256
from .config import DEFAULT_SAMPLING, SEED_LIMIT, resolve_generation
from .sqlgate import find_repeated_sql, validate
from .store import now


def initial_state(model_name, model, task_name, task, database, repetition=1, manual_db=False,
                  max_corrections=3, sampling=None, seed=None):
    # Seed and sampling are fixed here and stored in state.json, so --resume reuses them.
    seed = secrets.randbelow(SEED_LIMIT) if seed is None else seed
    sampling = dict(sampling or DEFAULT_SAMPLING)
    warnings = []
    if model:
        model, warnings = resolve_generation(model, sampling, seed)
    return {
        "format_version": 1, "trial_id": str(uuid.uuid4()), "created_at": now(),
        "model_name": model_name, "model_config": model,
        "seed": seed, "sampling": sampling, "generation_warnings": warnings,
        "task_name": task_name, "repetition": repetition,
        "system_prompt": task["system_prompt"], "dialect": task["dialect"],
        "task_hash": hashlib.sha256((task["system_prompt"] + "\n" + task["prompt"]).encode()).hexdigest(),
        "expected_results": task.get("expected_results", []),
        "database_config": database, "manual_db": manual_db,
        "messages": [{"role": "user", "content": task["prompt"]}],
        "errors": {"syntactic": 0, "semantic": 0}, "max_corrections": max_corrections,
        "phase": "GENERATE", "status": "running", "turns": [],
    }


class TrialRunner:
    def __init__(self, state, store, adapter, database, operator):
        self.state, self.store = state, store
        self.adapter, self.database, self.operator = adapter, database, operator

    def save(self):
        self.store.save(self.state)
        self.store.summary(self.state)

    def expected_results(self):
        s = self.state
        if s.get("expected_results"):
            return s["expected_results"]
        if s.get("expected_result"):  # trials started before alternative gold files existed
            return [{"path": s["expected_result"], "sha256": s["expected_result_sha256"]}]
        return []

    def compare_with_expected(self, turn):
        """Compare the full result with the gold files once per turn; None if there are none.

        Any matching gold file counts as a match. Otherwise the closest one (fewest
        missing + extra rows) is kept for the operator."""
        golds = self.expected_results()
        result_file = turn.get("execution", {}).get("result_file")
        if not golds or not result_file:
            return None
        if "comparison" not in turn:
            for gold in golds:
                if file_sha256(gold["path"]) != gold["sha256"]:
                    raise ValueError("The gold result file changed during the trial: "
                                     f"{gold['path']}. Restore it or start a new trial.")
            results = []
            for gold in golds:
                c = compare(result_file, gold["path"]).to_dict()
                c["expected_file"] = Path(gold["path"]).name
                results.append(c)
                if c["match"]:
                    break
            chosen = next((c for c in results if c["match"]), None) or min(
                results, key=lambda c: (c["missing_count"] + c["extra_count"],
                                        abs(c["actual_rows"] - c["expected_rows"])))
            turn["comparison"] = chosen
            turn["comparisons"] = [{"expected_file": c["expected_file"], "match": c["match"],
                                    "reason": c["reason"]} for c in results]
            self.save()
            c = chosen
            self.store.event("result_comparison", turn=turn["number"], match=c["match"], reason=c["reason"],
                             expected_file=c["expected_file"], expected_files_checked=len(results),
                             expected_rows=c["expected_rows"], actual_rows=c["actual_rows"],
                             column_mapping=c["column_mapping"])
            if c["match"]:
                print(f"Result MATCHES the gold file {c['expected_file']}.")
            else:
                print(f"Result matches NONE of the gold files ({len(results)}). "
                      f"Closest: {c['expected_file']} – {c['reason']}")
        return turn["comparison"]

    def run(self):
        try:
            self._run()
        except (KeyboardInterrupt, EOFError):
            print("\nInterrupted. State saved; resume with --resume.")
            self.save()
        finally:
            self.store.summary(self.state)
        return self.state

    def _run(self):
        s = self.state
        while s["status"] == "running":
            phase = s["phase"]
            turn = s["turns"][-1] if s["turns"] else None
            if phase in {"REQUESTING", "API_PAUSED"}:
                if not self.operator.retry(
                        "The API call was not completed or not saved. Retrying may generate a different response and incur the cost again."):
                    return
                s["phase"] = "GENERATE"
                self.save()
            elif phase == "GENERATE":
                s["phase"] = "REQUESTING"
                self.save()
                start = time.monotonic()
                try:
                    reply = self.adapter.generate(s["system_prompt"], s["messages"])
                except Exception as exc:
                    # Provider exceptions can contain request/credential details.
                    s["phase"] = "API_PAUSED"
                    s["last_infrastructure_error"] = {
                        "component": "api", "type": type(exc).__name__,
                        "status_code": getattr(exc, "status_code", None),
                    }
                    self.save()
                    print("API error. Trial paused without using the budget; type/status details are in state.json.")
                    return
                turn = {
                    "number": len(s["turns"]) + 1, "response": reply.text,
                    "response_id": reply.response_id, "stop_reason": reply.stop_reason,
                    "usage": reply.usage, "generation_seconds": round(time.monotonic() - start, 3),
                    "sql": None, "executed": False, "compiled": None,
                    "result_matches": None, "error_type": None, "counted": False,
                }
                s["turns"].append(turn)
                message = {"role": "assistant", "content": reply.text}
                if reply.native is not None:
                    message["native"] = reply.native
                s["messages"].append(message)
                s["phase"] = "VALIDATE"
                self.save()
                self.store.event("response", turn=turn["number"], response=reply.text, usage=reply.usage)
                self.operator.show_reply(reply.text)
            elif phase == "VALIDATE":
                gate = validate(turn["response"], s["dialect"])
                turn["validation"] = asdict(gate)
                turn["sql"] = gate.sql
                repeated = find_repeated_sql(gate.sql, s["turns"][:-1], s["dialect"])
                if repeated:
                    turn["repeated_sql"] = repeated
                    self.store.event("sql_repeated", turn=turn["number"], same_as_turn=repeated["turn"],
                                     repeat_kind=repeated["kind"])
                    warn = getattr(self.operator, "warn_repeated_sql", None)
                    if warn:
                        warn(turn["number"], repeated)
                if gate.ok:
                    s["phase"] = "MANUAL_EXECUTION" if s["manual_db"] else "EXECUTE"
                else:
                    turn.update(error_type="syntactic", evaluation_source="validator", pending_feedback=gate.feedback)
                    s["phase"] = "DECIDE"
                self.save()
                self.store.event("sql_validation",
                                 turn=turn["number"],
                                 validation_code=gate.code, accepted=gate.ok,
                                 sql=gate.sql,
                                 sql_sha256=hashlib.sha256(
                                     gate.sql.encode("utf-8")).hexdigest() if gate.sql is not None else None)
            elif phase == "DB_PAUSED":
                print(s.get("last_infrastructure_error", {}))
                if not self.operator.retry(
                        "The previous execution did not produce a complete result. Once the cause is fixed, the same SELECT can be retried."):
                    return
                s["phase"] = "EXECUTE"
                self.save()
            elif phase == "EXECUTE":
                # Log the exact string passed to the database adapter, including
                # on retries. This event records intent, not completed execution.
                sql_hash = hashlib.sha256(turn["sql"].encode("utf-8")).hexdigest()
                self.store.event("sql_execution_started", turn=turn["number"], sql=turn["sql"], sql_sha256=sql_hash)
                result = self.database.execute(turn["sql"], self.store.folder / f"result-{turn['number']:02}.jsonl")
                turn["execution"] = asdict(result)
                self.store.event("sql_execution_finished", turn=turn["number"],
                                 sql_sha256=sql_hash, execution_status=result.status,
                                 error_code=result.error_code, error=result.error,
                                 row_count=result.row_count, result_file=result.result_file)
                if result.status in {"infra_error", "resource_limit"}:
                    s["phase"] = "DB_PAUSED"
                    s["last_infrastructure_error"] = {"component": "database", "error": result.error}
                    self.save()
                    print(result.error)
                    return
                turn.update(executed=True, compiled=result.status == "ok", evaluation_source="database")
                if result.status == "ok":
                    s["phase"] = "REVIEW"
                else:
                    turn.update(error_type="syntactic", pending_feedback=result.error)
                    s["phase"] = "DECIDE"
                self.save()
            elif phase == "MANUAL_EXECUTION":
                answer = self.operator.compiled(turn)
                if answer is None:
                    return
                turn.update(compiled=answer, evaluation_source="operator")
                if answer:
                    s["phase"] = "REVIEW"
                else:
                    turn["error_type"] = "syntactic"
                    s["phase"] = "DECIDE"
                self.save()
            elif phase == "REVIEW":
                comparison = self.compare_with_expected(turn)
                if comparison is not None and comparison["match"]:
                    answer, source = True, "expected_result"
                else:
                    answer = self.operator.matches(turn)
                    if answer is None:
                        return
                    source = "operator_after_mismatch" if comparison is not None else "operator"
                turn["result_matches"] = answer
                turn["result_evaluation_source"] = source
                turn["error_type"] = None if answer else "semantic"
                s["phase"] = "DECIDE"
                self.save()
            elif phase == "DECIDE":
                if not turn["counted"]:
                    if turn["error_type"]:
                        s["errors"][turn["error_type"]] += 1
                    turn["counted"] = True
                if turn["result_matches"] is True:
                    s.update(status="success", phase="FINISHED")
                elif s["errors"][turn["error_type"]] > s["max_corrections"]:
                    s.update(status="failed_budget", phase="FINISHED")
                else:
                    s["phase"] = "FEEDBACK"
                self.save()
                self.store.event("evaluation", turn=turn["number"], compiled=turn["compiled"],
                                 result_matches=turn["result_matches"], error_type=turn["error_type"],
                                 errors=s["errors"].copy(), status=s["status"])
                print(
                    f"Budget: syntactic={s['errors']['syntactic']}, semantic={s['errors']['semantic']}; status={s['status']}")
            elif phase == "FEEDBACK":
                feedback = turn.get("pending_feedback")
                if feedback is None:
                    feedback = self.operator.feedback(turn["error_type"])
                if feedback is None:
                    return
                if not feedback.strip():
                    raise ValueError("Empty feedback cannot start another turn.")
                turn["feedback"] = feedback
                turn["feedback_source"] = turn["evaluation_source"] if "pending_feedback" in turn else "operator"
                s["messages"].append({"role": "user", "content": feedback})
                s["phase"] = "GENERATE"
                self.save()
                self.store.event("feedback", turn=turn["number"], content=feedback, source=turn["feedback_source"])
            else:
                raise ValueError(f"Unknown phase: {phase}")
