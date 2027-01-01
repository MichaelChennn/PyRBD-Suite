"""Figures of the PyRBD++ paper. See plots/README.md for the data this needs."""

import os
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import ast
import math
import numpy as np
import matplotlib.patches as mpatches
from pyrbd_utils import read_graph

# The paths below are relative to plots/pyrbd_plusplus/data
HERE = Path(__file__).resolve().parent
for name in ("availability", "boolean_expression", "mincutsets", "mincutsets_time_per_flow",
             "mincutsets_vs_simulation_time_bar_plot", "simulation_time", "simulation_time_per_flow"):
    (HERE / "output" / name).mkdir(parents=True, exist_ok=True)
os.chdir(HERE / "data")

def plot_simulation_time(multithreading=False, multiprocessing=False):
    if multithreading and multiprocessing:
        print ("Please select only one option between multithreading and multiprocessing")
        return
    elif multithreading:
        df = pd.read_csv('results/summary_multithreading.csv')
    elif multiprocessing:
        df = pd.read_csv('results/summary_multiprocessing.csv')
    else:
        df = pd.read_csv('results/summary.csv')

    topologies = df["Topology"]
    time_cpp = df["PYRBD++ Time (Second)"]
    time_python = df["PYRBD Time (Second)"]
    
    if "Nobel_EU" in topologies.values:
        order = {"Abilene": 0, "polska": 1, "Germany_17": 2, "HiberniaUk": 3, "dfn-bwin": 4, "Nobel_EU": 5}
    else:
        order = {"Abilene": 0, "polska": 1, "Germany_17": 2, "HiberniaUk": 3, "dfn-bwin": 4}

    indices = sorted(range(len(topologies)), key=lambda k: order[topologies[k]])
    topologies = [topologies[i] for i in indices]
    time_cpp = [time_cpp[i] for i in indices]
    time_python = [time_python[i] for i in indices]
    
    if multithreading:
        label_cpp = 'PyRBD++ Multithreading'
        label_python = 'PyRBD Multithreading'
    elif multiprocessing:
        label_cpp = 'PyRBD++ Multiprocessing'
        label_python = 'PyRBD Multiprocessing'
    else:
        label_cpp = 'PyRBD++ Single Core'
        label_python = 'PyRBD Single Core'

    plt.figure(figsize=(8, 6))
    line1 = plt.plot(topologies, time_cpp, marker='*', markersize=12, linestyle='none', label=label_cpp)[0]
    line2 = plt.plot(topologies, time_python, marker='s', markersize=8, linestyle='none', label=label_python)[0]
    
    plt.xlabel('Topology', fontsize=14)
    plt.ylabel('Simulation time (seconds)', fontsize=14)
    plt.xticks(fontsize=13)
    plt.yticks(fontsize=14)
    plt.yscale('log')
    plt.tight_layout()
    plt.legend(fontsize=13, loc='lower left')
    
    
    if multithreading:
        handles = [line1, line2]
        labels = [handle.get_label() for handle in handles]
        plt.legend(handles, labels, ncol=2,
                loc='upper center',
                bbox_to_anchor=(0, 0.925, 1, 0.15),
                mode='expand', borderaxespad=0,
                fontsize=14)
        plt.savefig('../output/simulation_time/pyrbd++_vs_pyrbd_multithreading.png', dpi=300, bbox_inches='tight')
    elif multiprocessing:
        plt.savefig('../output/simulation_time/pyrbd++_vs_pyrbd_multiprocessing.png', dpi=300)
    else:
        plt.savefig('../output/simulation_time/pyrbd++_vs_pyrbd_single_core.png', dpi=300)

def plot_simulation_time_summary():
    df_single_core = pd.read_csv('results/summary.csv')
    df_multithreading = pd.read_csv('results/summary_multithreading.csv')
    df_multiprocessing = pd.read_csv('results/summary_multiprocessing.csv')

    topologies = df_single_core["Topology"]
    time_cpp_single_core = df_single_core["PYRBD++ Time (Second)"]
    time_cpp_multithreading = df_multithreading["PYRBD++ Time (Second)"]
    time_cpp_multiprocessing = df_multiprocessing["PYRBD++ Time (Second)"]
    time_python_multiprocessing = df_multiprocessing["PYRBD Time (Second)"]

    order = {"Abilene": 0, "polska": 1, "Germany_17": 2, "HiberniaUk": 3, "dfn-bwin": 4 , "Nobel_EU": 5}
    indices = sorted(range(len(topologies)), key=lambda k: order[topologies[k]])
    topologies = [topologies[i] for i in indices]
    time_cpp_single_core = [time_cpp_single_core[i] for i in indices]
    time_cpp_multithreading = [time_cpp_multithreading[i] for i in indices]
    time_cpp_multiprocessing = [time_cpp_multiprocessing[i] for i in indices]
    time_python_multiprocessing = [time_python_multiprocessing[i] for i in indices]

    plt.figure(figsize=(8, 6))
    line1 = plt.plot(topologies, time_cpp_single_core, marker='*', markersize=11, linestyle='none', label='PyRBD++ Single Core')[0]
    line2 = plt.plot(topologies, time_cpp_multithreading, marker='s', markersize=9, linestyle='none', label='PyRBD++ Multithreading')[0]
    line3 = plt.plot(topologies, time_cpp_multiprocessing, marker='o', markersize=9, linestyle='none', label='PyRBD++ Multiprocessing')[0]
    line4 = plt.plot(topologies, time_python_multiprocessing, marker='x', markersize=9, linestyle='none', label='PyRBD Multiprocessing')[0]

    plt.xlabel('Topology', fontsize=16)
    plt.ylabel('Simulation time for flow availability \n evaluation for topology (seconds)', fontsize=16)
    plt.xticks(fontsize=13)
    plt.yticks(fontsize=14)
    plt.yscale('log')

    handles = [line1, line2, line3, line4]
    labels = [handle.get_label() for handle in handles]
    plt.legend(handles, labels, ncol=2,
               loc='upper center',
               bbox_to_anchor=(0, 0.985, 1, 0.15),
               mode='expand', borderaxespad=0,
               fontsize=15)
    
    plt.savefig('../output/simulation_time/pyrbd++_vs_pyrbd_summary.png', dpi=300, bbox_inches='tight')

def plot_simulation_time_per_flow():
    topologies_cpp = ["Abilene", "polska", "Germany_17", "HiberniaUk", "dfn-bwin", "Nobel_EU"]
    topologies_python = ["Abilene", "polska", "Germany_17", "HiberniaUk", "dfn-bwin"]
 
    time_python_per_topology = {}
    time_cpp_per_topology = {}

    for topo in topologies_cpp:
        df = pd.read_csv(f'results/{topo}_benchmark.csv')
        time_cpp_per_topology[topo] = df["PYRBD++ Time (Second)"].tolist()
    
    for topo in topologies_python:
        df = pd.read_csv(f'results/{topo}_benchmark.csv')
        time_python_per_topology[topo] = df["PYRBD Time (Second)"].tolist()
    
    # plot pyrbd box plot
    fig, ax = plt.subplots(figsize=(8, 6))
    boxprops = dict(facecolor='white', color='black')
    medianprops = dict(color='black')
    meanprops = dict(marker='*', markersize=12, markerfacecolor='gold', markeredgecolor='black')
    ax.boxplot(time_python_per_topology.values(), positions=range(len(time_python_per_topology)), labels=time_python_per_topology.keys(), widths=0.5, patch_artist=True, boxprops=boxprops, medianprops=medianprops, showmeans=True, meanprops=meanprops)
    ax.set_xlabel('Topology', fontsize=16)
    ax.set_ylabel(f'Simulation time per flow PyRBD (seconds)', fontsize=16)
    ax.set_yscale('log')
    plt.tight_layout()
    plt.xticks(fontsize=14)
    plt.yticks(fontsize=14)
    plt.savefig(f'../output/simulation_time_per_flow/pyrbd.png', dpi=300)

    # plot pyrbd++ box plot
    fig, ax = plt.subplots(figsize=(8, 6))
    boxprops = dict(facecolor='white', color='black')
    ax.boxplot(time_cpp_per_topology.values(), positions=range(len(time_cpp_per_topology)), labels=time_cpp_per_topology.keys(), widths=0.5, patch_artist=True, boxprops=boxprops, medianprops=medianprops, showmeans=True, meanprops=meanprops)
    ax.set_xlabel('Topology', fontsize=16)
    ax.set_ylabel(f'Simulation time per flow PyRBD++ (seconds)', fontsize=16)
    ax.set_yscale('log')
    plt.tight_layout()
    plt.xticks(fontsize=14)
    plt.yticks(fontsize=14)
    plt.savefig(f'../output/simulation_time_per_flow/pyrbd++.png', dpi=300)
 
    # plot double box plot pyrbd vs pyrbd
    fig, ax = plt.subplots(figsize=(8, 6))
    boxprops = dict(facecolor='white', color='black')

    left_color = 'lightblue'  
    right_color = 'lightgreen' 

    positions = range(len(time_cpp_per_topology))
    
    time_python_per_topology["Nobel_EU"] = [0]
    
    bpl = ax.boxplot(time_python_per_topology.values(), positions=[i-0.25 for i in positions], labels=time_python_per_topology.keys(), widths=0.4, patch_artist=True, boxprops=boxprops, medianprops=medianprops, showmeans=True, meanprops=meanprops)
    for patch in bpl["boxes"]:
        patch.set_facecolor(left_color)
    
    bpr = ax.boxplot(time_cpp_per_topology.values(), positions=[i+0.25 if i < 5 else i for i in positions], widths=0.4, patch_artist=True, boxprops=boxprops, medianprops=medianprops, showmeans=True, meanprops=meanprops)
    for patch in bpr["boxes"]:
        patch.set_facecolor(right_color)

    ax.set_xticks(positions)
    ax.set_xticklabels(time_cpp_per_topology.keys())
    ax.set_xlabel('Topology', fontsize=15)
    ax.set_ylabel(f'Flow availability simulation time \n per flow (seconds)', fontsize=15)
    ax.set_yscale('log')
    plt.tight_layout()
    plt.xticks(fontsize=15, rotation=30)
    plt.yticks(fontsize=15)

    legend_left = mpatches.Patch(facecolor=left_color, edgecolor='black', label='PyRBD')
    legend_right = mpatches.Patch(facecolor=right_color, edgecolor='black', label='PyRBD++')
    ax.legend(handles=[legend_left, legend_right], fontsize=15)
              
    plt.savefig(f'../output/simulation_time_per_flow/pyrbd++_vs_pyrbd.png', dpi=300, bbox_inches='tight')

def plot_boolean_expression_num_per_flow():
    topologies = ["Abilene", "polska", "Germany_17", "HiberniaUk", "dfn-bwin", "Nobel_EU"]
    max_expr_count = []
    for topo in topologies:
        if topo == "Nobel_EU":
            max_expr_count.append(None)
            continue
        G,_,_ = read_graph(f"topologies/{topo}", topo)
        max_expr_count.append(2**len(G.nodes))

    expr_count_per_topo = {}
    for topo in topologies:
        df = pd.read_csv(f'results/{topo}_benchmark.csv')
        expr_count_per_topo[topo] = df["Number of Boolean Expressions"].tolist()
    
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(topologies, max_expr_count, marker='o', markersize=10, color='darkblue', label='Theoretical upper bound for the number of boolean expressions', linestyle= 'None')
    boxprops = dict(facecolor='white', color='black')
    medianprops = dict(color='black')
    meanprops = dict(marker='*', markersize=12, markerfacecolor='gold', markeredgecolor='black')
    ax.boxplot(expr_count_per_topo.values(), positions=range(len(expr_count_per_topo)), labels=expr_count_per_topo.keys(), widths=0.5, patch_artist=True, boxprops=boxprops, medianprops=medianprops, showmeans=True, meanprops=meanprops)
    ax.set_xlabel('Topology', fontsize=15)
    ax.set_ylabel('Number of boolean expressions', fontsize=15)
    ax.set_yscale('log')
    plt.xticks(fontsize=15, rotation=30)
    plt.yticks(fontsize=15)
    plt.tight_layout()
    plt.legend(loc='upper left', fontsize=12, bbox_to_anchor=(-0.01, 1.08))
    plt.savefig('../output/boolean_expression/number_per_flow.png', dpi=300, bbox_inches='tight')

def plot_avability_topology(avail):
    topologies = ["Abilene", "polska", "Germany_17", "HiberniaUk", "dfn-bwin", "Nobel_EU"]
    availability_data = {}

    for topo in topologies:
        df = pd.read_csv(f"topologies/{topo}/{topo}_availability_pyrbd++.csv")
        availability_data[topo] = df[f"{avail} Availability"].tolist()
    
    fig, ax = plt.subplots(figsize=(8, 6))
    boxprops = dict(facecolor='white', color='black')
    medianprops = dict(color='black')
    
    ax.boxplot(availability_data.values(), positions=range(len(availability_data)), labels=availability_data.keys(), widths=0.5, patch_artist=True, boxprops=boxprops, medianprops=medianprops)
    ax.set_xlabel('Topology', fontsize=15)
    ax.set_ylabel('Availability', fontsize=15)
    ax.set_yscale('linear')
    plt.xticks(fontsize=15, rotation=30)
    plt.yticks(fontsize=15)
    plt.tight_layout()
    plt.savefig('../output/availability/09_distribution.png', dpi=300)

def plot_mincutsets_num_per_flow():
    topologies = ["Abilene", "polska", "Germany_17", "HiberniaUk", "dfn-bwin", "Nobel_EU"]

    max_mincutsets = []
    for topo in topologies:
        G,_,_ = read_graph(f"topologies/{topo}", topo)
        max_mincutsets.append(math.comb(len(G.nodes), 2))

    mincutsets_data = {}
    for topo in topologies:
        df = pd.read_csv(f'results/{topo}_benchmark.csv')
        mincutsets_data[topo] = df["Number of Mincutsets"].tolist()

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(topologies, max_mincutsets, marker='o', markersize=10, color='darkblue', label='Theoretical upper bound for the number of MCSs', linestyle= 'None')
    boxprops = dict(facecolor='white', color='black')
    medianprops = dict(color='black')
    meanprops = dict(marker='*', markersize=11, markerfacecolor='gold', markeredgecolor='black')
    ax.boxplot(mincutsets_data.values(), positions=range(len(mincutsets_data)), labels=mincutsets_data.keys(), widths=0.5, patch_artist=True, boxprops=boxprops, medianprops=medianprops, showmeans=True, meanprops=meanprops)
    ax.set_xlabel('Topology', fontsize=16)
    ax.set_ylabel('Number of minimal cut sets', fontsize=16)
    ax.set_yscale('log')
    plt.legend(loc='upper left', fontsize=12, bbox_to_anchor=(-0.01, 1.08))
    plt.xticks(fontsize=13)
    plt.yticks(fontsize=14)
    plt.tight_layout()
    plt.savefig('../output/mincutsets/number_per_flow.png', dpi=300, bbox_inches='tight')

def plot_unique_mincutsets():
    topologies = ["Abilene", "polska", "Germany_17", "HiberniaUk", "dfn-bwin", "Nobel_EU"]
    unique_mincutsets_data = {}

    for topo in topologies:
        df = pd.read_csv(f"topologies/{topo}/{topo}_mincutsets_boolean_expression.csv")
        df['Mincutsets'] = df['Mincutsets'].apply(ast.literal_eval)
        mincutsets = df['Mincutsets'].tolist()
        unique_mincutsets = extract_unique_mincutsets(mincutsets)
        unique_mincutsets_data[topo] = [len(mincutset) for mincutset in unique_mincutsets]

    fig, ax = plt.subplots(figsize=(8, 6))
    boxprops = dict(facecolor='white', color='black')
    medianprops = dict(color='black')
    meanprops = dict(marker='*', markersize=11, markerfacecolor='gold')
    ax.boxplot(unique_mincutsets_data.values(), positions=range(len(unique_mincutsets_data)), labels=unique_mincutsets_data.keys(), widths=0.5, patch_artist=True, boxprops=boxprops, medianprops=medianprops, showmeans=True, meanprops=meanprops)
    ax.set_xlabel('Topology', fontsize=14)
    ax.set_ylabel('Number of Unique Minimal Cutsets', fontsize=14)
    ax.set_yscale('linear')
    plt.xticks(fontsize=12)
    plt.yticks(fontsize=12)
    plt.tight_layout()
    plt.savefig('../output/mincutsets/distinct_count.png', dpi=300)

def extract_unique_mincutsets(mincutsets_topology):
    unique_mincutset = set()
    for mincutsets in mincutsets_topology:
        for mincutset in mincutsets:
            unique_mincutset.add(tuple(mincutset))
    return unique_mincutset

def plot_mincutsets_time_stacked_bar(multithreading=False, multiprocessing=False):
    if multithreading and multiprocessing:
        print ("Please select only one option between multithreading and multiprocessing")
        return
    elif multithreading:
        df = pd.read_csv('results/summary_multithreading.csv')
    elif multiprocessing:
        df = pd.read_csv('results/summary_multiprocessing.csv')
    else:
        df = pd.read_csv('results/summary.csv')

    topologies = df["Topology"]
    time_cpp = df["PYRBD++ Time (Second)"]
    time_python = df["PYRBD Time (Second)"]
    time_mincutset = df["Mincutset Time (Second)"]
    time_mincutset_new = df["Mincutset++ Time (Second)"]

    order = {"Abilene": 0, "polska": 1, "Germany_17": 2, "HiberniaUk": 3, "dfn-bwin": 4, "Nobel_EU": 5}
    indices = sorted(range(len(topologies)), key=lambda k: order[topologies[k]])
    topologies = np.array([topologies[i] for i in indices])
    time_cpp = np.array([time_cpp[i] for i in indices])
    time_python = np.array([time_python[i] for i in indices])
    time_mincutset = np.array([time_mincutset[i] for i in indices])
    time_mincutset_new = np.array([time_mincutset_new[i] for i in indices])
    
    # Identify the "Nobel_EU" index
    nobel_index = 5

    # Separate Nobel_EU from the rest
    topologies_normal = topologies[:nobel_index]  # Exclude Nobel_EU
    time_cpp_normal = time_cpp[:nobel_index]
    time_python_normal = time_python[:nobel_index]
    time_mincutset_normal = time_mincutset[:nobel_index]
    time_mincutset_new_normal = time_mincutset_new[:nobel_index]

    # Nobel_EU specific data
    topologies_nobel = [topologies[nobel_index]]
    time_cpp_nobel = [time_cpp[nobel_index]]
    time_python_nobel = [time_python[nobel_index]]
    time_mincutset_nobel = [time_mincutset[nobel_index]]
    time_mincutset_new_nobel = [time_mincutset_new[nobel_index]]
    
    fig, ax1 = plt.subplots(figsize=(8, 6))

    x = np.arange(len(topologies_normal))
    width = 0.35  # Bar width

    # Stack bars for normal topologies
    bottom_py = np.zeros(len(topologies_normal))
    bottom_cpp = np.zeros(len(topologies_normal))
    
    # Python-based bars
    ax1.bar(x - width/2, time_mincutset_normal, width, label='MCSs', bottom=bottom_py)
    bottom_py += np.array(time_mincutset_normal)
    ax1.bar(x - width/2, time_python_normal, width, label='PYRBD', bottom=bottom_py)

    # CPP-based bars
    ax1.bar(x + width/2, time_mincutset_new_normal, width, label='MCSs++', bottom=bottom_cpp)
    bottom_cpp += np.array(time_mincutset_new_normal)
    ax1.bar(x + width/2, time_cpp_normal, width, label='PYRBD++', bottom=bottom_cpp)

    ax1.set_xticks(x)
    ax1.set_xticklabels(topologies_normal)
    ax1.set_xlabel('Topology', fontsize=16)
    ax1.set_ylabel('Simulation time (seconds)', fontsize=14)
    ax1.set_yscale('log')

    # Create a second y-axis for Nobel_EU
    ax2 = ax1.twinx()
    x_nobel = np.array([len(topologies_normal)])  # Nobel_EU's x position

    # Nobel_EU bars
    bottom_cpp_nobel = np.zeros(1)
    
    ax2.bar(x_nobel - width/2, time_mincutset_new_nobel, width, color = "green", label='MCSs++')
    ax2.bar(x_nobel + width/2, time_cpp_nobel, width, color = "red", label='PYRBD++')

    ax2.set_yscale('log')
    ax2.set_ylabel('Simulation time for Nobel_EU (seconds)', fontsize=13)

    # Merge legends
    handles1, labels1 = ax1.get_legend_handles_labels()
    # handles2, labels2 = ax2.get_legend_handles_labels()
    # ax1.legend(handles1 + handles2, labels1 + labels2, ncol=2, loc='upper center', bbox_to_anchor=(0, 0.995, 1, 0.2), mode='expand', fontsize=12)
    ax1.legend(handles1, labels1, ncol=2, loc='upper left', bbox_to_anchor=(-0.01, 1.15), fontsize=13)

    plt.xticks(list(x) + list(x_nobel), topologies, fontsize=13)
    plt.yticks(fontsize=14)
    plt.tight_layout()
    
    if multithreading:
        plt.savefig('../output/mincutsets_vs_simulation_time_bar_plot/pyrbd++_vs_pyrbd_multithreading.png', dpi=300)
    elif multiprocessing:
        plt.savefig('../output/mincutsets_vs_simulation_time_bar_plot/pyrbd++_vs_pyrbd_multiprocessing.png', dpi=300)
    else:
        plt.savefig('../output/mincutsets_vs_simulation_time_bar_plot/pyrbd++_vs_pyrbd_single_core.png', dpi=300)

def plot_mincutset_time_per_flow():
    topologies_old = ["Abilene", "polska", "Germany_17", "HiberniaUk", "dfn-bwin"]
    topologies_new = ["Abilene", "polska", "Germany_17", "HiberniaUk", "dfn-bwin", "Nobel_EU"]
    time_old_per_topology = {}
    time_new_per_topology = {}
    time_new_without_nobel = {}

    for topo in topologies_old:
        df = pd.read_csv(f'results/{topo}_benchmark.csv')
        time_old_per_topology[topo] = df["Mincutset Time (Second)"].tolist()
    
    for topo in topologies_new:
        df = pd.read_csv(f'results/{topo}_benchmark.csv')
        time_new_per_topology[topo] = df["Mincutset++ Time (Second)"].tolist()   
        if topo != "Nobel_EU":
            time_new_without_nobel[topo] = df["Mincutset++ Time (Second)"].tolist()
             
    # plot old mincutset box plot
    fig, ax = plt.subplots(figsize=(8, 6))
    boxprops = dict(facecolor='white', color='black')
    medianprops = dict(color='black')
    meanprops = dict(marker='*', markersize=12, markerfacecolor='gold', markeredgecolor='black')
    ax.boxplot(time_old_per_topology.values(), positions=range(len(time_old_per_topology)), labels=time_old_per_topology.keys(), widths=0.5, patch_artist=True, boxprops=boxprops, medianprops=medianprops, showmeans=True, meanprops=meanprops)
    ax.set_xlabel('Topology', fontsize=14)
    ax.set_ylabel(f'Simulation Time for MCSs per Flow PyRBD (Second)', fontsize=12)
    ax.set_yscale('log')
    plt.tight_layout()
    plt.xticks(fontsize=12)
    plt.yticks(fontsize=12)
    plt.savefig(f'../output/mincutsets_time_per_flow/old_mincutset_time.png', dpi=300)

    # plot new mincutset box plot
    fig, ax = plt.subplots(figsize=(8, 6))
    boxprops = dict(facecolor='white', color='black')
    ax.boxplot(time_new_per_topology.values(), positions=range(len(time_new_per_topology)), labels=time_new_per_topology.keys(), widths=0.5, patch_artist=True, boxprops=boxprops, medianprops=medianprops, showmeans=True, meanprops=meanprops)
    ax.set_xlabel('Topology', fontsize=14)
    ax.set_ylabel(f'Simulation Time for MCSs per Flow PyRBD++ (Second)', fontsize=12)
    ax.set_yscale('log')
    plt.tight_layout()
    plt.xticks(fontsize=12)
    plt.yticks(fontsize=12)
    plt.savefig(f'../output/mincutsets_time_per_flow/new_mincutset_time.png', dpi=300)

    # plot double box plot pyrbd vs pyrbd
    fig, ax = plt.subplots(figsize=(8, 6))
    boxprops = dict(facecolor='white', color='black')

    left_color = 'lightblue'
    right_color = 'lightgreen'

    positions = range(len(time_old_per_topology))
    medianprops = dict(color='black')
    meanprops = dict(marker='*', markersize=12, markerfacecolor='gold', markeredgecolor='black')
    
    bpl = ax.boxplot(time_old_per_topology.values(), positions=[i-0.25 for i in positions], labels=time_old_per_topology.keys(), widths=0.4, patch_artist=True, boxprops=boxprops, medianprops=medianprops, showmeans=True, meanprops=meanprops)
    for patch in bpl["boxes"]:
        patch.set_facecolor(left_color)
    bpr = ax.boxplot(time_new_without_nobel.values(), positions=[i+0.25 for i in positions], labels=time_new_without_nobel.keys(), widths=0.4, patch_artist=True, boxprops=boxprops, medianprops=medianprops, showmeans=True, meanprops=meanprops)
    for patch in bpr["boxes"]:
        patch.set_facecolor(right_color)

    ax.set_xlabel('Topology', fontsize=15)
    ax.set_ylabel(f'Simulation time for finding MCSs \n per flow (seconds)', fontsize=15)
    ax.set_yscale('log')
    plt.yticks(fontsize=15)
    
    legend_left = mpatches.Patch(facecolor=left_color, edgecolor='black', label='PyRBD')
    legend_right = mpatches.Patch(facecolor=right_color, edgecolor='black', label='PyRBD++')
    ax.legend(handles=[legend_left, legend_right], fontsize=15)
    
    # plot Nobel_EU
    ax2 = ax.twinx()
    x_nobel = np.array([5])
    
    bp_nobel = ax2.boxplot(time_new_per_topology["Nobel_EU"],
                           positions=x_nobel,
                           widths=0.4, patch_artist=True,
                           label="Nobel_EU",
                           boxprops=boxprops, medianprops=medianprops,
                           showmeans=True, meanprops=meanprops)

    for patch in bp_nobel["boxes"]:
        patch.set_facecolor(right_color)

    y_data = time_new_per_topology["Nobel_EU"]
    y_lower = np.min(y_data) * 0.8  
    y_upper = np.max(y_data) * 1.2  

    rect = plt.Rectangle((x_nobel[0]-0.4, y_lower),
                        0.8, y_upper - y_lower,
                        linewidth=1.5, edgecolor='blue',
                        linestyle='--', facecolor='none',
                        zorder=10, clip_on=False)
    ax2.add_patch(rect)

        
    ax2.set_ylabel('Simulation time for finding MCSs \n per flow for Nobel_EU (seconds)', fontsize=14)
    ax2.set_yscale('log')
    
    # y tick blue
    ax2.yaxis.label.set_color('blue')
    ax2.tick_params(axis='y', colors='blue')
    
    ax.set_xticks(range(len(time_new_per_topology)))
    ax.set_xticklabels(time_new_per_topology.keys(), rotation=30, fontsize=15)
   

    legend_left = mpatches.Patch(facecolor=left_color, edgecolor='black', label='PyRBD')
    legend_right = mpatches.Patch(facecolor=right_color, edgecolor='black', label='PyRBD++')
    ax.legend(handles=[legend_left, legend_right], fontsize=15, loc='upper left')
    plt.xticks(fontsize=15)
    plt.yticks(fontsize=15)
    plt.tight_layout()

    plt.savefig(f'../output/mincutsets_time_per_flow/old_vs_new_mincutset_time.png', dpi=300)

if __name__ == '__main__':
    # plot_simulation_time()
    # plot_simulation_time(multithreading=True)
    # plot_simulation_time(multiprocessing=True)
    # plot_simulation_time_summary()
    # plot_simulation_time_per_flow()
    # plot_avability_topology(0.99)
    # plot_boolean_expression_num_per_flow()
    # plot_mincutsets_num_per_flow()
    # plot_unique_mincutsets()
    # plot_mincutsets_time_stacked_bar()
    # plot_mincutset_time_per_flow()
    
    # # # 4
    plot_simulation_time_summary()
    # # # 2
    plot_simulation_time_per_flow()
    # # # 5
    plot_boolean_expression_num_per_flow()
    # # 3
    plot_mincutsets_time_stacked_bar()
    # 1
    plot_mincutset_time_per_flow()
    # 6
    plot_avability_topology(0.99)

    
    
    # df = pd.read_csv('results/summary.csv')

    # topologies = df["Topology"]
    # time_python = df["PYRBD Time (Second)"]
    # time_mincutset = df["Mincutset Time (Second)"]
    # # delete Nobel_EU
    # topologies = topologies.drop(5)
    # order = {"Abilene": 0, "polska": 1, "Germany_17": 2, "HiberniaUk": 3, "dfn-bwin": 4}
    # indices = sorted(range(len(topologies)), key=lambda k: order[topologies[k]])
    # topologies = np.array([topologies[i] for i in indices])
    # time_python = np.array([time_python[i] for i in indices])
    # time_mincutset = np.array([time_mincutset[i] for i in indices])
    

    # weight_counts_python = {
    #     'Simulation Time MCSs': time_mincutset,
    #     'Simulation Time PYRBD': time_python
    # }

    # x = np.arange(len(topologies))
    # width = 0.35 
    # fig, ax = plt.subplots(figsize=(8, 6))

    # bottom_py = np.zeros(len(topologies))
    # for label, weights in weight_counts_python.items():
    #     ax.bar(x, weights, width, label=label, bottom=bottom_py)
    #     bottom_py += np.array(weights)

        
    # ax.set_xticks(x)
    # ax.set_xticklabels(topologies)
    # ax.set_xlabel('Topology', fontsize=14)
    # ax.set_ylabel('Simulation Time (Second)', fontsize=14)
    # ax.set_yscale('log')
    # ax.legend(fontsize=12, loc='upper left')
    # plt.xticks(fontsize=12)
    # plt.yticks(fontsize=12)
    # plt.tight_layout()
    
    # plt.savefig('../output/mincutsets_vs_simulation_time_bar_plot/pyrbd_single_core.png', dpi=300)


   