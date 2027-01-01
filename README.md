# PyRBD-Suite

Python packages that find the minimal path sets and cut sets of a network and compute its availability.
They are the versions that came before [netavail](https://github.com/MichaelChennn/netavail), which is where new work happens.
This repository keeps them together, so that you can install all of them in one environment and compare them.

| Package | Paper | What it has | Written in |
|---|---|---|---|
| [`pyrbd_plusplus`](packages/pyrbd_plusplus) | PyRBD++, RNDM 2025 | cut sets: `combination`, `combination_matrix`; availability: `mcs`, `pathset` | Python, availability in C++ |
| [`pyrbd3`](packages/pyrbd3) | [PyRBD3](https://ieeexplore.ieee.org/document/11317672), FNWF 2025 | availability: `sdp` | Python, availability in C++ |
| [`fast_mcs`](packages/fast_mcs) | [Fast-MCS](https://arxiv.org/abs/2602.16686), 2026 | cut sets: `cnf_tree`, `shannon`, `multiplication` | Python |
| [`pyrbd_core`](packages/pyrbd_core) | none | all of the above | C++ |
| [`pyrbd_utils`](packages/pyrbd_utils) | none | helpers that `pyrbd_plusplus` and `pyrbd3` share | Python |

Each package except `pyrbd_utils` also has the path search, `minimalpaths`.

`pyrbd_core` is a later rewrite. The path and cut set searches moved from Python to C++, and the C++ availability code of `pyrbd_plusplus` and `pyrbd3` went into one module with the same algorithms.

The Python version of `combination` leaves out the cut sets `{source}` and `{target}`. The one in `pyrbd_core` returns them.

## Install

You need Linux, Python 3.10 or higher, CMake, and a C++20 compiler with OpenMP. We use GCC 11.

With uv and the GCC of the system (on Ubuntu 22.04, `sudo apt install g++-11 cmake`):

```bash
uv venv --python 3.10
source .venv/bin/activate
uv pip install -r requirements.txt
CC=gcc-11 CXX=g++-11 ./build.sh
```

With conda, which brings its own GCC:

```bash
conda create -n pyrbd_suite python=3.10
conda activate pyrbd_suite
conda install -c conda-forge cmake gcc_linux-64=11 gxx_linux-64=11
pip install -r requirements.txt
./build.sh
```

`python -m pytest tests` checks that the packages agree with each other. It takes about a minute.

## Use

```python
import fast_mcs, pyrbd3, pyrbd_core, pyrbd_plusplus

G, _, _ = pyrbd3.read_graph("topologies/Germany_17", "Germany_17")
prob = {node: 0.9 for node in G.nodes()}

paths = pyrbd3.minimalpaths(G, 0, 1)
cuts = fast_mcs.minimalcuts(G, 0, 1, method="cnf_tree")

pyrbd3.evaluate_availability(G, prob, "sdp", src=0, dst=1)
pyrbd_plusplus.evaluate_availability(G, prob, "mcs", src=0, dst=1)
pyrbd_core.evaluate_availability(G, prob, "sdp", parallel=True)  # all node pairs
```

## Other folders

- [`benchmark/`](benchmark) times the packages. It writes the results to your machine, and this repository has none of ours.
- [`plots/`](plots) has the scripts for the figures of the three papers.
- [`topologies/`](topologies) has the networks.

## Published versions

The papers link to [PyRBD_plusplus](https://github.com/shakthij98/PyRBD_plusplus), [PyRBD3](https://github.com/shakthij98/PyRBD3) and [Fast-MCS](https://github.com/shakthij98/Fast-MCS). They differ a little from the packages here:

- PyRBD_plusplus has only `combination_matrix` and `mcs`, and runs in parallel with `std::async` or processes instead of OpenMP.
- PyRBD3 is also on PyPI, as `pyrbd3` 0.1.3.

## License

MIT, see [`LICENSE`](LICENSE) and, for Fast-MCS, [`packages/fast_mcs/LICENSE`](packages/fast_mcs/LICENSE).
