"""Find trial directories below a log directory, however they are grouped.

The published logs are grouped as logs/diagnostic/<model>/<trial> and logs/control/<model>/<trial>; new runs are
written directly to the log directory. Directory names are unique, so trials are ordered by name.
"""
from pathlib import Path

# logs/excluded/ holds the versions of repaired trials from before the repair. It is skipped unless it is given
# as the log directory itself.
EXCLUDED_DIR = "excluded"


def trial_dirs(root):
    """All trial directories below root, sorted by name.

    A directory is a trial if it holds state.json. A directory without state.json and without subdirectories is
    returned as well, so that callers can report the incomplete trial.
    """
    found = []

    def walk(folder):
        for p in folder.iterdir():
            if not p.is_dir() or p.name == EXCLUDED_DIR:
                continue
            if (p / "state.json").is_file() or not any(q.is_dir() for q in p.iterdir()):
                found.append(p)
            else:
                walk(p)

    walk(Path(root))
    return sorted(found, key=lambda p: p.name)
