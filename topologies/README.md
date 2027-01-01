# Topologies

Each subfolder holds one network topology as `Pickle_<name>.pickle`. Some also have a PNG preview,
and `brain` and `ta2` have the native XML of [SNDlib](http://sndlib.zib.de/).
Git ignores CSV files here.

The pickle stores a tuple `(G, pos, label)`:

- `G` — a `networkx.Graph` with integer node ids, node attrs `label` / `pos`, and edge attr `weight` (link length)
- `pos` — `{int_id: (x, y)}`
- `label` — `{int_id: original_node_id}`

## Scripts

### `convert_sndlib.py` — XML → pickle

Converts an SNDlib native-format XML topology into a pickle. Edge weights come
from node coordinates: Haversine great-circle distance (km) for
`coordinatesType="geographical"`, Euclidean distance for `pixel`.

```bash
python convert_sndlib.py <topo.xml> [output.pickle]
```

Output defaults to `Pickle_<name>.pickle` next to the input.

### `plot_topo.py` — pickle → PNG

Draws a topology pickle to a PNG image.

```bash
python plot_topo.py <Pickle_name.pickle> [output.png] [--flip-y] [--labels id|name|none]
```

Output defaults to `<name>.png` next to the input. `--flip-y` inverts the
y-axis (optional; only needed if a topology's coordinates render upside-down).

## Example

Convert and plot the `ta2` topology:

```bash
python convert_sndlib.py ta2/ta2.xml
python plot_topo.py ta2/Pickle_ta2.pickle
```

## Requirements

`networkx`, `matplotlib`
