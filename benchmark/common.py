"""What the three benchmark scripts share: arguments, topologies, results and the record of the machine."""

import argparse
import json
import os
import platform
import subprocess
import sys
from datetime import datetime
from importlib.metadata import PackageNotFoundError, version
from itertools import combinations
from pathlib import Path

import pandas as pd
from tqdm import tqdm

from pyrbd_utils import read_graph

ROOT = Path(__file__).resolve().parent.parent
TOPOLOGIES_DIR = ROOT / "topologies"

SMALL = ["Abilene", "polska", "HiberniaUk", "Germany_17", "Spain", "Austria_24",
         "Sweden", "USA_26", "Norway", "Nobel_EU"]

PACKAGES = ["pyrbd_plusplus", "pyrbd3", "fast_mcs", "pyrbd_core", "pyrbd_utils",
            "networkx", "numpy", "pandas"]


def parse_args(kind, algorithms, default=None):
    """Reads the command line and creates the folder for the results."""
    available = sorted(p.name for p in TOPOLOGIES_DIR.iterdir() if (p / f"Pickle_{p.name}.pickle").exists())
    parser = argparse.ArgumentParser(description=f"Benchmark of {kind}.")
    parser.add_argument("--topologies", nargs="+", default=SMALL, choices=available, metavar="NAME",
                        help=f"default: {' '.join(SMALL)}; available: {' '.join(available)}")
    parser.add_argument("--algorithms", nargs="+", default=default or algorithms, choices=algorithms, metavar="NAME",
                        help=f"default: {' '.join(default or algorithms)}; available: {' '.join(algorithms)}")
    parser.add_argument("--out", type=Path, default=ROOT / "benchmark" / "results" / f"{datetime.now():%Y-%m-%d_%H%M%S}",
                        help="folder for the results, default: benchmark/results/<date and time>")
    args = parser.parse_args()
    args.out = args.out / kind
    args.out.mkdir(parents=True, exist_ok=True)
    return args


def load_graph(topology):
    graph, _, _ = read_graph(str(TOPOLOGIES_DIR / topology), topology)
    return graph


def csv_path(args, algorithm, topology, label):
    """The file for one result. Stops if it exists, so that no earlier result is lost."""
    path = args.out / algorithm / f"{topology}_{label}_{algorithm}.csv"
    if path.exists():
        sys.exit(f"{path} exists already. Choose another --out.")
    path.parent.mkdir(exist_ok=True)
    return path


def run_set_benchmark(kind, label, algorithms, default=None):
    """Times one call per node pair for each algorithm and topology, and writes one CSV for each."""
    args = parse_args(kind, list(algorithms), default)
    paths = {(a, t): csv_path(args, a, t, label) for a in args.algorithms for t in args.topologies}
    with Environment(args):
        for (algorithm, topology), path in paths.items():
            graph = load_graph(topology)
            rows = []
            for src, dst in tqdm(list(combinations(graph.nodes(), 2)), desc=f"{algorithm} {topology}"):
                sets, seconds = algorithms[algorithm](graph, src, dst)
                rows.append({"source": src, "target": dst,
                             f"{algorithm}_time (second)": f"{seconds:.10f}", "length": len(sets)})
            pd.DataFrame(rows).to_csv(path, index=False)
    print(f"Results: {args.out}")


class Environment:
    """Writes environment_<start>.json next to the results: once at the start and again at the end."""

    def __init__(self, args):
        started = datetime.now().astimezone()
        self.path = args.out / f"environment_{started:%Y-%m-%d_%H%M%S}.json"
        self.record = {
            "started": started.isoformat(timespec="seconds"),
            "finished": None,
            "topologies": args.topologies,
            "algorithms": args.algorithms,
            "hardware": hardware(),
            "system": {
                "os": os_name(),
                "kernel": f"{platform.system()} {platform.release()}",
                "wsl": "microsoft" in platform.release().lower(),
            },
            "python": {"version": platform.python_version(), "built_with": platform.python_compiler()},
            "packages": {name: package_version(name) for name in PACKAGES},
            "cpp_build": {name: cpp_build(name) for name in ("pyrbd_plusplus", "pyrbd3", "pyrbd_core")},
            "threads": {
                "usable_cpus": len(os.sched_getaffinity(0)),
                "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS"),
            },
            "git": git_state(),
        }

    def write(self):
        self.path.write_text(json.dumps(self.record, indent=2) + "\n")

    def __enter__(self):
        self.write()

    def __exit__(self, error, *_):
        self.record["finished"] = datetime.now().astimezone().isoformat(timespec="seconds")
        self.record["completed"] = error is None
        self.write()


def output(*command):
    try:
        return subprocess.run(command, capture_output=True, text=True, check=True, cwd=ROOT).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def hardware():
    lscpu = dict(line.split(":", 1) for line in (output("lscpu") or "").splitlines() if ":" in line)
    lscpu = {key.strip(): value.strip() for key, value in lscpu.items()}
    meminfo = dict(line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines())
    return {
        "cpu": lscpu.get("Model name"),
        "architecture": platform.machine(),
        "sockets": lscpu.get("Socket(s)"),
        "cores_per_socket": lscpu.get("Core(s) per socket"),
        "threads_per_core": lscpu.get("Thread(s) per core"),
        "logical_cpus": os.cpu_count(),
        "max_mhz": lscpu.get("CPU max MHz"),
        "caches": {key: lscpu.get(key) for key in ("L1d cache", "L1i cache", "L2 cache", "L3 cache")},
        "memory_gib": round(int(meminfo["MemTotal"].split()[0]) / 1024**2, 1),
    }


def os_name():
    try:
        return platform.freedesktop_os_release().get("PRETTY_NAME")
    except OSError:
        return None


def package_version(name):
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def cpp_build(package):
    """The compiler and flags that CMake used, from the build folder."""
    build = ROOT / "packages" / package / "build"
    flags = ROOT / "packages" / package / "src" / package / "_core" / "CMakeLists.txt"
    compiler = None
    for file in build.glob("CMakeFiles/*/CMakeCXXCompiler.cmake"):
        values = dict(line[4:-1].split(" ", 1) for line in file.read_text().splitlines()
                      if line.startswith(("set(CMAKE_CXX_COMPILER_ID ", "set(CMAKE_CXX_COMPILER_VERSION ")))
        compiler = " ".join(value.strip('"') for value in values.values())
    options = next((line.strip() for line in flags.read_text().splitlines() if line.strip().startswith("-")), None)
    return {"compiler": compiler, "flags": options}


def git_state():
    return {"commit": output("git", "rev-parse", "HEAD"),
            "uncommitted_changes": bool(output("git", "status", "--porcelain"))}
