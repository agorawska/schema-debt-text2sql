"""Rename task identifiers in study logs from T01-T12 to the article identifiers E1-E4, M1-M4, H1-H4.

Usage:
    python tools/logs/maintenance/logs_rename_tasks.py                          # preview for logs/
    python tools/logs/maintenance/logs_rename_tasks.py --apply                  # archive the folders, then rename
    python tools/logs/maintenance/logs_rename_tasks.py logs --apply --no-archive

Mapping: sqlstudy/task_ids.py (T01-T04 -> E1-E4, T09-T12 -> M1-M4, T05-T08 -> H1-H4).

What changes in each trial folder:
  - the folder name: badanie_T10_high_pllum_r2_... -> badanie_M2_high_pllum_r2_... (a suffix such as __kopia2 stays);
  - in state.json, summary.json, events.jsonl: the task identifier ("task_name"/"task" values such as
    "T10_high") and trial folder names inside paths (e.g. result_file).
Only these JSON string values change; the text is edited in place, so formatting is kept, and file modification
times are restored. After editing, every file is parsed again and compared with the original with the same mapping
applied to all strings: any other difference stops the script. Expected-result files (tasks_results/N.csv) keep
their numbers, so the paths and checksums stored in the logs stay valid.

Folders that already use the new identifiers are skipped, so the script can be run again. A trial that is running
(its run.lock is held) stops the script before anything is changed.
"""
import argparse
import fcntl
import json
import os
import re
import sys
import tarfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "harness"))

ROOT = Path(__file__).resolve().parents[3]  # repository root
from sqlstudy.task_ids import OLD_TO_NEW  # noqa: E402
from sqlstudy.trial_dirs import trial_dirs  # noqa: E402

OLD = r"T(?:0[1-9]|1[0-2])"
FOLDER = re.compile(rf"^(?P<prefix>.+?)_(?P<old>{OLD})_(?P<variant>low|high)_(?P<rest>.+)$")
TASK_LITERAL = re.compile(rf'"(?P<old>{OLD})_(?P<variant>low|high)"')
PATH_PART = re.compile(rf"(?<=[/\\])(?P<prefix>[^/\\\"]+?)_(?P<old>{OLD})_(?P<variant>low|high)_")
EDITED = ("state.json", "summary.json", "events.jsonl")


class RenameError(Exception):
    pass


def new_folder_name(name):
    m = FOLDER.match(name)
    return f"{m['prefix']}_{OLD_TO_NEW[m['old']]}_{m['variant']}_{m['rest']}" if m else None


def rename_text(text):
    text = TASK_LITERAL.sub(lambda m: f'"{OLD_TO_NEW[m["old"]]}_{m["variant"]}"', text)
    return PATH_PART.sub(lambda m: f"{m['prefix']}_{OLD_TO_NEW[m['old']]}_{m['variant']}_", text)


def rename_string(value):
    """The same mapping applied to one decoded string (used to check the edited file)."""
    return rename_text(json.dumps(value, ensure_ascii=False))


def map_strings(obj):
    if isinstance(obj, dict):
        return {k: map_strings(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [map_strings(v) for v in obj]
    if isinstance(obj, str):
        return json.loads(rename_string(obj))
    return obj


def parse_json_stream(text):
    """JSON documents of a file: one (state/summary) or many (events.jsonl, also pretty-printed)."""
    decoder, pos, out = json.JSONDecoder(), 0, []
    while True:
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos >= len(text):
            return out
        obj, pos = decoder.raw_decode(text, pos)
        out.append(obj)


def is_running(folder):
    lock = folder / "run.lock"
    if not lock.exists():
        return False
    with lock.open("a+b") as handle:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return True
        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
    return False


def plan(dirs):
    """(folder, new folder, {file: new text}) for every trial that still uses old identifiers."""
    todo = []
    for base in dirs:
        for folder in trial_dirs(base):
            target = new_folder_name(folder.name)
            if target is None:
                continue
            if is_running(folder):
                raise RenameError(f"{folder} is running (run.lock is held); finish or pause it first.")
            if (folder.parent / target).exists():
                raise RenameError(f"{folder.parent / target} already exists.")
            edits = {}
            for name in EDITED:
                path = folder / name
                if not path.is_file():
                    continue
                text = path.read_text(encoding="utf-8")
                new = rename_text(text)
                if new != text:
                    check(path, text, new)
                    edits[name] = new
            todo.append((folder, folder.parent / target, edits))
    return todo


def check(path, old, new):
    before, after = parse_json_stream(old), parse_json_stream(new)
    if [map_strings(o) for o in before] != after:
        raise RenameError(f"{path}: the edit would change more than task identifiers.")
    left = re.findall(rf'"{OLD}_(?:low|high)"|[/\\][^/\\"]+_{OLD}_(?:low|high)_', new)
    if left:
        raise RenameError(f"{path}: old identifiers left after the edit: {left[:3]}")


def archive(dirs):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    target = ROOT / f"logs_task_ids_backup_{stamp}.tar.gz"
    with tarfile.open(target, "w:gz") as tar:
        for base in dirs:
            tar.add(base, arcname=Path(base).name)
    return target


def apply(todo):
    for folder, target, edits in todo:
        for name, text in edits.items():
            path = folder / name
            st = path.stat()
            temp = path.with_name(path.name + ".rename-tmp")
            temp.write_text(text, encoding="utf-8")
            os.replace(temp, path)
            os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))
        st = folder.stat()
        folder.rename(target)
        os.utime(target, ns=(st.st_atime_ns, st.st_mtime_ns))


def main(argv=None):
    p = argparse.ArgumentParser(description="Rename task identifiers T01-T12 to E1-E4, M1-M4, H1-H4 in study logs.")
    p.add_argument("dirs", nargs="*", type=Path,
                   default=[ROOT / "logs"])
    p.add_argument("--apply", action="store_true", help="Rename (otherwise preview only)")
    p.add_argument("--no-archive", action="store_true", help="Do not archive the folders before renaming")
    args = p.parse_args(argv)
    dirs = [d for d in args.dirs if d.is_dir()]
    try:
        todo = plan(dirs)
    except RenameError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    files = sum(len(e) for _, _, e in todo)
    for folder, target, edits in todo[:5]:
        print(f"{folder.parent.name}/{folder.name} -> {target.name} ({', '.join(edits) or 'name only'})")
    if len(todo) > 5:
        print(f"... and {len(todo) - 5} more")
    print(f"Trials to rename: {len(todo)}; files edited: {files}; folders: {', '.join(str(d) for d in dirs)}")
    if not args.apply:
        print("Preview mode: nothing changed. Add --apply to rename.")
        return 0
    if todo and not args.no_archive:
        print(f"Archive: {archive(dirs)}")
    apply(todo)
    print("Done. Check with: python tools/logs/logs_verify.py logs --revalidate")
    return 0


if __name__ == "__main__":
    sys.exit(main())
