"""Times the C++ evaluation of availability. The sets are computed first and are not part of the times."""

import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
from tqdm import tqdm

from availability_benchmarks import AvailabilityBenchmarks as B
from common import Environment, csv_path, load_graph, parse_args
from fast_mcs import minimalcuts
from pyrbd_plusplus import minimalpaths
from pyrbd_utils import relabel_graph_A_dict

# name: (function, the sets it needs). A single_flow function is called once per node pair,
# a whole_topo function once per topology.
ALGORITHMS = {
    "pyrbdpp_mcs_single_flow": (B.pyrbdpp_mcs_single_flow, "mcs"),
    "pyrbdpp_pathset_single_flow": (B.pyrbdpp_pathset_single_flow, "pathset"),
    "pyrbd3_sdp_single_flow": (B.pyrbd3_sdp_single_flow, "pathset"),
    "pyrbd3_sdp_single_flow_parallel": (B.pyrbd3_sdp_single_flow_parallel, "pathset"),
    "pyrbdpp_mcs_whole_topo": (B.pyrbdpp_mcs_whole_topo, "mcs"),
    "pyrbdpp_mcs_whole_topo_parallel": (B.pyrbdpp_mcs_whole_topo_parallel, "mcs"),
    "pyrbdpp_pathset_whole_topo": (B.pyrbdpp_pathset_whole_topo, "pathset"),
    "pyrbdpp_pathset_whole_topo_parallel": (B.pyrbdpp_pathset_whole_topo_parallel, "pathset"),
    "pyrbd3_sdp_whole_topo": (B.pyrbd3_sdp_whole_topo, "pathset"),
    "pyrbd3_sdp_whole_topo_parallel": (B.pyrbd3_sdp_whole_topo_parallel, "pathset"),
}

FIND_SETS = {
    "mcs": lambda graph, src, dst: minimalcuts(graph, src, dst, method="cnf_tree"),
    "pathset": minimalpaths,
}


def main():
    args = parse_args("availability", list(ALGORITHMS))
    paths = {(a, t): csv_path(args, a, t, "Availability") for a in args.algorithms for t in args.topologies}
    with Environment(args):
        for topology in args.topologies:
            graph = load_graph(topology)
            graph, prob, _ = relabel_graph_A_dict(graph, {node: 0.9 for node in graph.nodes()})
            pairs = list(combinations(graph.nodes(), 2))
            needed = {ALGORITHMS[a][1] for a in args.algorithms}
            sets = {kind: [FIND_SETS[kind](graph, src, dst) for src, dst in tqdm(pairs, desc=f"{topology}: finding {kind}")]
                    for kind in sorted(needed)}

            for algorithm in args.algorithms:
                function, kind = ALGORITHMS[algorithm]
                column = f"{algorithm}_time (second)"
                print(f"{topology}: {algorithm}")
                if "single_flow" in algorithm:
                    rows = []
                    for (src, dst), pair_sets in zip(pairs, sets[kind]):
                        _, seconds = function(src, dst, prob, pair_sets)
                        rows.append({"source": src, "target": dst, column: f"{seconds:.10f}"})
                else:
                    _, seconds = function(pairs, prob, sets[kind])
                    rows = [{"topology": topology, "num_pairs": len(pairs), column: f"{seconds:.10f}"}]
                pd.DataFrame(rows).to_csv(paths[algorithm, topology], index=False)
    print(f"Results: {args.out}")


if __name__ == "__main__":
    main()
