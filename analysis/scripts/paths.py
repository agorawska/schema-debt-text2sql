"""Repository locations shared by the analysis scripts."""
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HARNESS = os.path.join(REPO, "harness")    # tasks, ground truth, DDL, feedback repository
LOGS = os.path.join(REPO, "logs")          # trial logs
DATA = os.path.join(REPO, "analysis", "data")        # inputs: family mappings, database aggregates
RESULTS = os.path.join(REPO, "analysis", "results")  # outputs of these scripts
