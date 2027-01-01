import pickle
from pathlib import Path

import pytest

TOPOLOGIES = Path(__file__).resolve().parent.parent / "topologies"


def load(topology):
    """Returns the graph and the node probabilities, 0.9 for every node."""
    with open(TOPOLOGIES / topology / f"Pickle_{topology}.pickle", "rb") as file:
        graph = pickle.load(file)[0]
    return graph, {node: 0.9 for node in graph.nodes()}


@pytest.fixture(scope="session")
def germany17_data():
    return load("Germany_17")


@pytest.fixture(scope="session")
def usa26_data():
    return load("USA_26")
