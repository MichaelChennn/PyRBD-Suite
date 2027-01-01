# Plots

The scripts that drew the figures of the three papers. Each writes to `output/` next to it, and git ignores the figures and the data.

## Fast-MCS

`fast_mcs/plot.py` reads the results of the scripts in [`benchmark/`](../benchmark). Put the path set and cut set runs into one folder:

```bash
python benchmark/pathsets/run_pathsets_benchmark.py --out benchmark/results/mine
python benchmark/mincutsets/run_mincutsets_benchmark.py --out benchmark/results/mine
python plots/fast_mcs/plot.py benchmark/results/mine
```

The topologies are in lists at the end of `plot.py`. Two of the four figures need more than the ten default ones, so run india35, janos-us-ca, pioro40, ta2 and brain too, or shorten the lists. pioro40 takes hours.

## PyRBD++ and PyRBD3

`pyrbd_plusplus/plot.py` and `pyrbd3/plot.py` are here for reference. They read CSV files of older benchmark scripts from `data/`, in a format that the scripts in `benchmark/` do not write, and this repository does not have those files.

Only the paths in them changed. They are later versions than the ones that drew some of the published figures, so colors, labels and the choice of topologies can differ.
