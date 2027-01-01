"""Times the search for minimal cut sets, one call per node pair."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common import run_set_benchmark
from mincutsets_benchmarks import MincutsetsBenchmarks

ALGORITHMS = {
    "cnf": MincutsetsBenchmarks.fast_mcs_cnf_tree,
    "shannon": MincutsetsBenchmarks.fast_mcs_shannon,
    "multiplication": MincutsetsBenchmarks.fast_mcs_multiplication,
    "combination_matrix": MincutsetsBenchmarks.pyrbdpp_combination_matrix,
    "combination": MincutsetsBenchmarks.pyrbdpp_combination,
}

if __name__ == "__main__":
    run_set_benchmark("mincutsets", "MCS", ALGORITHMS,
                      default=["cnf", "shannon", "multiplication", "combination_matrix"])
