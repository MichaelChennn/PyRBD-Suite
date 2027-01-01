"""
pyrbd_core.io — Topology and result I/O
========================================

Reads topologies from pickle files, and reads and writes
cut sets and path sets as CSV.
"""

import os
import pickle as pkl
from itertools import combinations


# ==============================
# Graph / Topology IO
# ==============================

def read_graph(directory, top, file_path=None):
    """Read pickle file containing graph, positions, and labels.

    Args:
        directory (str): The directory containing the pickle file.
        top (str): The name of the topology.
        file_path (str, optional): The full path to the pickle file.

    Returns:
        tuple: (graph, positions, labels)
    """
    if file_path:
        with open(file_path, "rb") as handle:
            f = pkl.load(handle)
    else:
        with open(os.path.join(directory, "Pickle_" + top + ".pickle"), "rb") as handle:
            f = pkl.load(handle)

    G = f[0]
    pos = f[1]
    label = f[2]
    return G, pos, label


# ==============================
# CSV-based set data IO
# ==============================

def _read_csv_data(directory, top, prefix, column_name, file_path=None):
    """Helper function to read and parse CSV data."""
    import pandas as pd
    import ast

    if file_path:
        df = pd.read_csv(file_path)
    else:
        df = pd.read_csv(os.path.join(directory, f"{prefix}_{top}.csv"))

    df[column_name] = df[column_name].apply(ast.literal_eval)
    return df


def read_mincutsets(directory, top, file_path=None):
    """Read mincutsets from a CSV file.

    Args:
        directory (str): The directory containing the CSV file.
        top (str): The name of the topology.
        file_path (str, optional): Direct path to the CSV file.

    Returns:
        list: A list of mincutsets.
    """
    df = _read_csv_data(directory, top, "Mincutsets", "mincutsets", file_path)
    return df["mincutsets"].values.tolist()


def read_pathsets(directory, top, file_path=None):
    """Read pathsets from a CSV file.

    Args:
        directory (str): The directory containing the CSV file.
        top (str): The name of the topology.
        file_path (str, optional): Direct path to the CSV file.

    Returns:
        list: A list of pathsets.
    """
    df = _read_csv_data(directory, top, "Pathsets", "pathsets", file_path)
    return df["pathsets"].values.tolist()


def _save_set_data(directory, top, set_data, prefix, column_name):
    """Helper function to save set data to a CSV file."""
    import pandas as pd
    from tqdm import tqdm

    G, _, _ = read_graph(directory, top)
    node_pairs = list(combinations(G.nodes(), 2))

    data = []
    for (src, dst), sets in tqdm(
        zip(node_pairs, set_data),
        desc=f"Saving {prefix} for {top}",
        leave=False,
    ):
        if sets:
            data.append({
                "source": src,
                "target": dst,
                column_name: repr(sets),
                "length": len(sets),
            })

    df = pd.DataFrame(data)
    df.to_csv(os.path.join(directory, f"{prefix}_{top}.csv"), index=False)


def save_mincutsets(directory, top, mincutsets):
    """Save mincutsets to a CSV file."""
    _save_set_data(directory, top, mincutsets, "Mincutsets", "mincutsets")


def save_pathsets(directory, top, pathsets):
    """Save pathsets to a CSV file."""
    _save_set_data(directory, top, pathsets, "Pathsets", "pathsets")


__all__ = [
    "read_graph",
    "read_mincutsets",
    "read_pathsets",
    "save_mincutsets",
    "save_pathsets",
]
