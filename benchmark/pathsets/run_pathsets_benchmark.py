"""Times the search for minimal paths, one call per node pair."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common import run_set_benchmark
from pathsets_benchmarks import PathsetsBenchmarks

ALGORITHMS = {"minimalpaths": PathsetsBenchmarks.pyrbdpp_minimalpaths}

if __name__ == "__main__":
    run_set_benchmark("pathsets", "Pathsets", ALGORITHMS)
