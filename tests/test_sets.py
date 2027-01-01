import pytest
import pyrbd_core

def canonicalize(sets):
    """Sort individual sets and the list of sets to ensure order independence."""
    if not sets:
        return []
    sorted_sets = [sorted(list(s)) for s in sets]
    sorted_sets.sort(key=lambda s: (len(s), s))
    return sorted_sets

def test_minimal_paths(germany17_data):
    """Test DFS pathset generation matches pyrbd_plusplus for all node pairs."""
    from itertools import combinations
    G, _ = germany17_data
    
    from pyrbd_plusplus.algorithms.sets import pathsets as legacy_pathsets
    
    for src, dst in combinations(G.nodes(), 2):
        new_paths = pyrbd_core.minimalpaths(G, src, dst)
        old_paths = legacy_pathsets.minimalpaths(G, src, dst)
        assert canonicalize(new_paths) == canonicalize(old_paths), f"Minimal paths mismatch for {src}->{dst}!"


@pytest.mark.parametrize("method", ["cnf_tree", "shannon", "multiplication"])
def test_minimal_cuts(germany17_data, method):
    """Test cut set generation against the Python versions in fast_mcs for all pairs."""
    from itertools import combinations
    import fast_mcs
    G, _ = germany17_data

    for src, dst in combinations(G.nodes(), 2):
        new_cuts = pyrbd_core.minimalcuts(G, src, dst, method=method)
        old_cuts = fast_mcs.minimalcuts(G, src, dst, method=method)
        assert canonicalize(new_cuts) == canonicalize(old_cuts), f"Minimal cuts mismatch for {method} at {src}->{dst}!"


@pytest.mark.parametrize("method", ["combination", "combination_matrix"])
def test_minimal_cuts_combination(germany17_data, method):
    """These two are compared with cnf_tree, because the Python `combination` is known to miss some cut sets."""
    from itertools import combinations
    G, _ = germany17_data

    for src, dst in combinations(G.nodes(), 2):
        new_cuts = pyrbd_core.minimalcuts(G, src, dst, method=method)
        expected = pyrbd_core.minimalcuts(G, src, dst, method="cnf_tree")
        assert canonicalize(new_cuts) == canonicalize(expected), f"{method} does not match cnf_tree at {src}->{dst}!"
