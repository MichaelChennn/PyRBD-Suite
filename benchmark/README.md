# Benchmark

Three scripts time the packages on the networks in `topologies/`. Install the packages first, see the [main README](../README.md).

```bash
python benchmark/pathsets/run_pathsets_benchmark.py
python benchmark/mincutsets/run_mincutsets_benchmark.py
python benchmark/availability/run_availability_benchmarks.py
```

All three take the same options:

- `--topologies Abilene Norway` picks the networks. The default is the ten small ones, up to Norway and Nobel_EU.
- `--algorithms cnf shannon` picks the algorithms. `--help` lists them.
- `--out DIR` picks the folder. The default is `benchmark/results/<date and time>`. A script stops before it starts if one of its result files exists there.

Start small. `combination_matrix` takes hours on Norway and Nobel_EU, and `shannon` on pioro40.

## What a run writes

```
<out>/<pathsets, mincutsets or availability>/
├── environment_<start time>.json
└── <algorithm>/<topology>_..._<algorithm>.csv
```

A CSV has one row per node pair with the time in seconds. For the `whole_topo` algorithms it has one row for the whole network.

`environment_*.json` records the CPU, cores, caches, memory, operating system, Python and package versions, compiler and flags, number of threads, git commit, and the start and end of the run. It has no user or host name.

Compare times only between runs with the same environment. Mixing uv and conda changes the Python build, which changes the times of everything written in Python.

Set `OMP_NUM_THREADS` to limit the `parallel` algorithms.

Git ignores `benchmark/results/`.
