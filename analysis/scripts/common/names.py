"""Names of models, model groups and error families, as used in the paper, and repository locations."""
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HARNESS = REPO / "harness"              # tasks, ground truth, DDL, feedback repository
LOGS = REPO / "logs"                    # trial logs
DATA = REPO / "analysis" / "data"       # inputs: error-family mappings, list of repaired trials
RESULTS = REPO / "analysis" / "results"

TASKS = ["E1", "E2", "E3", "E4", "M1", "M2", "M3", "M4", "H1", "H2", "H3", "H4"]
CONTROL_TASKS = ["C1", "C2", "C3", "C4"]
DIFFICULTY = {"E": "easy", "M": "medium", "H": "hard"}
VARIANTS = ("low", "high")

# identifiers used in the logs -> names used in the paper, in the order of the paper's main table
MODELS = {"claude": "Claude Opus 5.5", "gemini-flash": "Gemini 3.8 Flash", "devstral": "Devstral",
          "mistral-large": "Mistral Large", "pllum": "PLLuM", "bielik": "Bielik", "eurollm": "EuroLLM", "alia": "ALIA"}
REFERENCES = ("claude", "gemini-flash")
EUROPEAN = ("mistral-large", "devstral", "pllum", "bielik", "eurollm", "alia")
LARGE, SELF = "large API", "self-deployed"
GROUPS = (LARGE, SELF)
GROUP_OF = {m: LARGE if m in ("claude", "gemini-flash", "devstral", "mistral-large") else SELF for m in MODELS}

# error families of the paper; aggregation errors are kept apart by where they were detected
SCHEMA = "schema grounding"
SYNTAX = "syntax"
GENERATION = "generation"
AGG_ENGINE = "aggregation (engine error)"
TIMEOUT = "time limit"
FILTER = "business filter"
TERM = "business term"
MISLEADING = "misleading element"
PATH = "relational path"
AGG_RESULT = "aggregation (wrong result)"
REPEATED = "repeated query"
UNLABELED = "unlabeled"
NOT_EXECUTABLE = [SCHEMA, SYNTAX, GENERATION, AGG_ENGINE, TIMEOUT]
WRONG_RESULT = [AGG_RESULT, PATH, MISLEADING, FILTER, TERM, REPEATED]
FAMILIES = NOT_EXECUTABLE + WRONG_RESULT
BUSINESS = [FILTER, TERM, MISLEADING]
