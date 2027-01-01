"""Generate a PNG image of a topology from its pickle.

Reads a pickle produced by `convert_sndlib.py` containing (G, pos, label)
and draws the graph with node positions and labels.

Usage:
    python plot_topo.py path/to/Pickle_<name>.pickle [path/to/output.png]

If the output path is omitted, it is written next to the input as
<name>.png (e.g. Pickle_ta2.pickle -> Pickle_ta2.png).

Options:
    --flip-y   Invert the y-axis. Useful for pixel-coordinate topologies
               (SNDlib pixel origin is top-left, matplotlib is bottom-left).
    --labels {id,name,none}
               Draw integer node ids (default), original node names, or no labels.
"""

import argparse
import os
import pickle

import matplotlib
matplotlib.use('Agg')  # headless backend, no display needed
import matplotlib.pyplot as plt
import networkx as nx


def plot(pickle_path, png_path=None, flip_y=False, labels='id'):
    if not os.path.exists(pickle_path):
        raise FileNotFoundError(f"{pickle_path} not found.")

    if png_path is None:
        base = os.path.splitext(os.path.basename(pickle_path))[0]
        png_path = os.path.join(os.path.dirname(os.path.abspath(pickle_path)), f'{base}.png')

    with open(pickle_path, 'rb') as handle:
        G, pos, label = pickle.load(handle)

    if flip_y:
        pos = {n: (x, -y) for n, (x, y) in pos.items()}

    if labels == 'id':
        label_dict = {n: str(n) for n in G.nodes}
    elif labels == 'name':
        label_dict = label
    else:
        label_dict = None

    n = G.number_of_nodes()
    plt.figure(figsize=(12, 9))

    # Match the default networkx look used by the existing topology previews.
    nx.draw(G, pos, with_labels=label_dict is not None, labels=label_dict,
            node_size=300, font_size=10)

    plt.axis('off')
    plt.savefig(png_path, bbox_inches='tight')
    plt.close()

    print(f"Saved {png_path}  (nodes: {n}, edges: {G.number_of_edges()})")
    return png_path


def main():
    parser = argparse.ArgumentParser(description="Plot a topology pickle to a PNG image.")
    parser.add_argument('pickle_path', help="Path to a Pickle_<name>.pickle file.")
    parser.add_argument('png_path', nargs='?', default=None,
                        help="Output PNG path (default: <name>.png next to the input).")
    parser.add_argument('--flip-y', action='store_true',
                        help="Invert the y-axis (recommended for pixel-coordinate topologies).")
    parser.add_argument('--labels', choices=['id', 'name', 'none'], default='id',
                        help="Which node labels to draw (default: id).")
    args = parser.parse_args()
    plot(args.pickle_path, args.png_path, flip_y=args.flip_y, labels=args.labels)


if __name__ == '__main__':
    main()
