import json


class ConsoleOperator:
    def show_reply(self, text):
        print("\nModel response:\n" + text)

    def matches(self, turn):
        execution = turn.get("execution", {})
        comparison = turn.get("comparison")
        if turn.get("repeated_sql"):
            print(f"\nReminder: this SQL is the same as in turn {turn['repeated_sql']['turn']}.")
        if comparison:
            name = comparison.get("expected_file")
            others = len(turn.get("comparisons", [])) - 1
            where = f" {name}" + (f" (closest of {others + 1} gold files)" if others > 0 else "") if name else ""
            print(f"\nResult DOES NOT MATCH the gold file{where}: {comparison['reason']}")
            print(f"Rows: model {comparison['actual_rows']}, gold {comparison['expected_rows']}. "
                  "Column mapping (gold → model): "
                  + json.dumps(comparison["column_mapping"], ensure_ascii=False))
            for label, key in (("Missing (in the gold file)", "missing_rows"), ("Extra (not in the gold file)", "extra_rows")):
                if comparison[key]:
                    print(label + ", examples:")
                    for row in comparison[key]:
                        print("  " + json.dumps(row, ensure_ascii=False))
            print("Accept the result (y) if the difference does not change the meaning of the answer, e.g. different labels.")
        print("\nThe SQL ran successfully. Judge the result against the task / Ground Truth.")
        if execution.get("result_file"):
            print(f"Full result: {execution['result_file']}")
            print(f"Row count: {execution['row_count']}")
            print("Columns: " + json.dumps(execution.get("columns", []), ensure_ascii=False))
            for row in execution.get("preview", []):
                print(json.dumps(row, ensure_ascii=False))
            if execution["row_count"] > len(execution.get("preview", [])):
                print("This is only a preview. The full result is in the file above.")
        return self._yes_no_pause("Is the result correct? [y/n/p=pause]: ")

    def warn_repeated_sql(self, number, repeated):
        same = (f"IDENTICAL to turn {repeated['turn']}" if repeated["kind"] == "exact"
                else f"the same as in turn {repeated['turn']} (differs only in formatting)")
        line = "!" * 72
        print(f"\n{line}\n!!! WARNING: the SQL in turn {number} is {same}.\n"
              f"!!! The model did not change the query despite the feedback.\n{line}")

    def compiled(self, turn):
        print("\nManual mode. Run this SQL in your own database client:\n" + turn["sql"])
        return self._yes_no_pause("Did the SQL run without an engine error? [y/n/p=pause]: ")

    def _yes_no_pause(self, prompt):
        while True:
            value = input(prompt).strip().lower()
            if value in {"t", "tak", "y", "yes"}:
                return True
            if value in {"n", "nie", "no"}:
                return False
            if value in {"p", "pauza", "pause", "q", "quit", "exit"}:
                return None
            print("Choose y, n or p.")

    def feedback(self, kind):
        title = "Paste the engine error message" if kind == "syntactic" else "Type the feedback for the model"
        print(title + ". End with a line containing only a period. /pause pauses the trial.")
        lines = []
        while True:
            line = input()
            if not lines and line.strip() == "/pause":
                return None
            if line == ".":
                if any(s.strip() for s in lines):
                    return "\n".join(lines)
                print("The message cannot be empty.")
                continue
            lines.append(line)

    def retry(self, reason):
        print(reason)
        return input("Retry this stage? [y/N]: ").strip().lower() in {"t", "tak", "y", "yes"}


class PresetFeedbackOperator(ConsoleOperator):
    """Console operator that sends the first feedback from a preset text (without typing)."""

    def __init__(self, feedback):
        self.preset = feedback

    def feedback(self, kind):
        if self.preset is None:
            return super().feedback(kind)
        text, self.preset = self.preset, None
        print("Feedback sent automatically:\n" + text)
        return text
