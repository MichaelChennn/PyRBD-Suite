"""Generic converter for SNDlib native-format XML topologies -> pickle.

Reads an SNDlib network XML file and writes a pickle containing
(G, pos, label) where:
  - G     : networkx.Graph with integer node ids, node attrs `label`/`pos`,
            and edge attr `weight` (link length).
  - pos   : {int_id: (x, y)}
  - label : {int_id: original_node_id}

Edge weights are computed from node coordinates:
  - coordinatesType="geographical" -> Haversine great-circle distance (km),
    coordinates interpreted as (longitude, latitude).
  - coordinatesType="pixel" (or anything else) -> plain Euclidean distance.

Usage:
    python convert_sndlib.py path/to/topo.xml [path/to/output.pickle]

If the output path is omitted, it is written next to the input file as
`Pickle_<name>.pickle` (e.g. ta2.xml -> Pickle_ta2.pickle).
"""

import argparse
import math
import os
import pickle
import xml.etree.ElementTree as ET

import networkx as nx

SNDLIB_NS = {'ns': 'http://sndlib.zib.de/network'}


def haversine(lon1, lat1, lon2, lat2):
    """Great-circle distance between two (lon, lat) points, in km."""
    R = 6371.0  # Earth radius in km
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def euclidean(x1, y1, x2, y2):
    """Plain 2D Euclidean distance."""
    return math.hypot(x2 - x1, y2 - y1)


def convert(xml_path, pickle_path=None):
    if not os.path.exists(xml_path):
        raise FileNotFoundError(f"{xml_path} not found.")

    if pickle_path is None:
        base = os.path.splitext(os.path.basename(xml_path))[0]
        pickle_path = os.path.join(os.path.dirname(os.path.abspath(xml_path)),
                                   f'Pickle_{base}.pickle')

    print(f"Parsing XML file: {xml_path}")
    tree = ET.parse(xml_path)
    root = tree.getroot()

    # Determine coordinate type to pick the right distance metric.
    nodes_elem = root.find('.//ns:nodes', SNDLIB_NS)
    coord_type = nodes_elem.attrib.get('coordinatesType', 'geographical') if nodes_elem is not None else 'geographical'
    if coord_type == 'geographical':
        distance = haversine
        print("Coordinate type: geographical -> using Haversine distance (km).")
    else:
        distance = euclidean
        print(f"Coordinate type: {coord_type} -> using Euclidean distance.")

    # 1. Parse nodes
    nodes_data = {}
    for node_elem in root.findall('.//ns:node', SNDLIB_NS):
        node_id = node_elem.attrib['id']
        x_elem = node_elem.find('.//ns:x', SNDLIB_NS)
        y_elem = node_elem.find('.//ns:y', SNDLIB_NS)
        if x_elem is not None and y_elem is not None:
            nodes_data[node_id] = (float(x_elem.text), float(y_elem.text))
        else:
            print(f"Warning: Node {node_id} is missing coordinates. Using default (0, 0)")
            nodes_data[node_id] = (0.0, 0.0)

    # Sort nodes to ensure a deterministic integer mapping.
    sorted_node_ids = sorted(nodes_data.keys())
    node_to_int = {node_id: i for i, node_id in enumerate(sorted_node_ids)}

    # 2. Parse links (edges)
    edges = []
    for link_elem in root.findall('.//ns:link', SNDLIB_NS):
        src_elem = link_elem.find('ns:source', SNDLIB_NS)
        dst_elem = link_elem.find('ns:target', SNDLIB_NS)
        if src_elem is not None and dst_elem is not None:
            edges.append((src_elem.text, dst_elem.text))
        else:
            link_id = link_elem.attrib.get('id', 'unknown')
            print(f"Warning: Link {link_id} is missing source or target element.")

    # 3. Build the graph
    G = nx.Graph()
    for node_id in sorted_node_ids:
        x, y = nodes_data[node_id]
        G.add_node(node_to_int[node_id], label=node_id, pos=(x, y))

    for src, dst in edges:
        if src not in node_to_int or dst not in node_to_int:
            print(f"Warning: edge {src} -> {dst} refers to undefined node(s)")
            continue
        x1, y1 = nodes_data[src]
        x2, y2 = nodes_data[dst]
        G.add_edge(node_to_int[src], node_to_int[dst], weight=distance(x1, y1, x2, y2))

    # 4. pos and label dicts
    pos = {node_to_int[node_id]: nodes_data[node_id] for node_id in sorted_node_ids}
    label = {node_to_int[node_id]: node_id for node_id in sorted_node_ids}

    print(f"Saving pickle file to {pickle_path}...")
    with open(pickle_path, 'wb') as handle:
        pickle.dump((G, pos, label), handle)

    print(f"Successfully converted {os.path.basename(xml_path)} -> {os.path.basename(pickle_path)}!")
    print(f"Nodes: {len(G.nodes)}, Edges: {len(G.edges)}")
    return G, pos, label


def main():
    parser = argparse.ArgumentParser(description="Convert an SNDlib XML topology to a pickle file.")
    parser.add_argument('xml_path', help="Path to the SNDlib .xml topology file.")
    parser.add_argument('pickle_path', nargs='?', default=None,
                        help="Output pickle path (default: Pickle_<name>.pickle next to the input).")
    args = parser.parse_args()
    convert(args.xml_path, args.pickle_path)


if __name__ == '__main__':
    main()
