"""The packages of the three papers agree with each other on every node pair of Germany_17."""

from itertools import combinations

import fast_mcs
import pyrbd3
import pyrbd_plusplus
import pytest


def as_sets(cuts):
    # combination_matrix returns single nodes as plain integers
    return {frozenset(c) if isinstance(c, (list, tuple)) else frozenset([c]) for c in cuts}


def test_path_sets(germany17_data):
    graph, _ = germany17_data
    for src, dst in combinations(graph.nodes(), 2):
        expected = pyrbd3.minimalpaths(graph, src, dst)
        assert fast_mcs.minimalpaths(graph, src, dst) == expected
        assert pyrbd_plusplus.minimalpaths(graph, src, dst) == expected


@pytest.mark.parametrize("minimalcuts, method", [
    (fast_mcs.minimalcuts, "shannon"),
    (fast_mcs.minimalcuts, "multiplication"),
    (pyrbd_plusplus.minimalcuts, "combination_matrix"),
])
def test_cut_sets(germany17_data, minimalcuts, method):
    graph, _ = germany17_data
    for src, dst in combinations(graph.nodes(), 2):
        expected = as_sets(fast_mcs.minimalcuts(graph, src, dst, method="cnf_tree"))
        assert as_sets(minimalcuts(graph, src, dst, method=method)) == expected, (src, dst)


@pytest.mark.parametrize("parallel", [False, True])
@pytest.mark.parametrize("algorithm", ["mcs", "pathset"])
def test_availability(germany17_data, algorithm, parallel):
    graph, prob = germany17_data
    sdp = pyrbd3.evaluate_availability(graph, prob, "sdp", parallel=parallel)
    other = pyrbd_plusplus.evaluate_availability(graph, prob, algorithm, parallel=parallel)
    assert len(sdp) == len(other)
    for a, b in zip(sdp, other):
        assert a[:2] == b[:2]
        assert a[2] == pytest.approx(b[2], abs=1e-9)
