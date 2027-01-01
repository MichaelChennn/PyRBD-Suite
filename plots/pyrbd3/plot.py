"""Figures of the PyRBD3 paper. See plots/README.md for the data this needs."""

import os
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import ast
import math
import numpy as np
import matplotlib.patches as mpatches

# The paths below are relative to plots/pyrbd3/data
HERE = Path(__file__).resolve().parent
(HERE / "output").mkdir(exist_ok=True)
os.chdir(HERE / "data")

# define some constants
FIG_SIZE = (8, 6)
FONT_SIZE = 15
LABEL_SIZE = 15
ROTATION = 30


def plot_1(plot_name, topologies=None):

    # Read the data
    df = pd.read_csv("benchmark/results/Summary_Series.csv", index_col="Topology")

    # Sort the topologies based on the number of nodes df["Nodes"]
    topologies = sorted(topologies, key=lambda x: df.loc[x, "Nodes"])

    # Topos in second y-axis
    # topos_second_scale = ["Spain", "Austria_24", "Nobel_EU"]
    topos_second_scale = ["Austria_24", "Nobel_EU"]

    # Topos in first y-axis
    topos_first_scale = [topo for topo in topologies if topo not in topos_second_scale]

    # Define colors for the bars
    colors = {
        "Finding MCSs (old)": "#1f77b4",
        "Finding MCSs (optimized)": "#2ca02c",
        "Finding MPSs": "#9467bd",
        "PyRBD": "#ff7f0e",
        "PyRBD++": "#d62728",
        "PyRBD3": "#8c564b",
    }

    # Read the time for each topology in first y-axis
    time_pyrbd3_first = []
    time_pyrbdpp_first = []
    time_pyrbd_first = []
    time_pathset_first = []
    time_mincutset_first = []
    time_mincutset_opti_first = []

    for topo in topos_first_scale:
        time_pyrbd3_first.append(df.loc[topo, f"PYRBD++ SDP Time (Second)"])
        time_pyrbdpp_first.append(df.loc[topo, f"PYRBD++ MCS Time (Second)"])
        time_pyrbd_first.append(df.loc[topo, f"PYRBD Time (Second)"])
        time_pathset_first.append(df.loc[topo, f"Pathset Time (Second)"])
        time_mincutset_first.append(df.loc[topo, f"Original MCS Time (Second)"])
        time_mincutset_opti_first.append(df.loc[topo, f"Optimized MCS Time (Second)"])

    # Read the time for each topology in second y-axis
    time_pyrbd3_second = []
    time_pyrbdpp_second = []
    time_pathset_second = []
    time_mincutset_opti_second = []

    for topo in topos_second_scale:
        time_pyrbd3_second.append(df.loc[topo, f"PYRBD++ SDP Time (Second)"])
        time_pyrbdpp_second.append(df.loc[topo, f"PYRBD++ MCS Time (Second)"])
        time_pathset_second.append(df.loc[topo, f"Pathset Time (Second)"])
        time_mincutset_opti_second.append(df.loc[topo, f"Optimized MCS Time (Second)"])

    # Plot the first scale part
    fig, ax1 = plt.subplots(figsize=(10, 6))
    x = np.arange(len(topologies))
    width = 0.3  # Bar width

    # Draw the bars of the first part topos in the first scale
    for i in range(len(topos_first_scale)):
        # decide how many bars to draw for this topologies
        has_pyrbd = False
        has_pyrbdpp = False
        has_pyrbd3 = False
        if time_mincutset_first[i] != 0.0 and time_pyrbd_first[i] != 0.0:
            has_pyrbd = True
        if time_mincutset_opti_first[i] != 0.0 and time_pyrbdpp_first[i] != 0.0:
            has_pyrbdpp = True
        if time_pathset_first[i] != 0.0 and time_pyrbd3_first[i] != 0.0:
            has_pyrbd3 = True

        # Plot 3 bars for each topology
        if has_pyrbd and has_pyrbdpp and has_pyrbd3:
            # PyRBD bar
            ax1.bar(
                i - width,
                time_mincutset_first[i],
                width,
                label="Finding MCSs (old)" if i == 0 else "",
                color=colors["Finding MCSs (old)"],
            )
            ax1.bar(
                i - width,
                time_pyrbd_first[i],
                width,
                label="PyRBD" if i == 0 else "",
                bottom=time_mincutset_first[i],
                color=colors["PyRBD"],
            )

            # PyRBD++ bar
            ax1.bar(
                i,
                time_mincutset_opti_first[i],
                width,
                label="Finding MCSs (optimized)" if i == 0 else "",
                color=colors["Finding MCSs (optimized)"],
            )
            ax1.bar(
                i,
                time_pyrbdpp_first[i],
                width,
                label="PyRBD++" if i == 0 else "",
                bottom=time_mincutset_opti_first[i],
                color=colors["PyRBD++"],
            )

            # PyRBD3 bar
            ax1.bar(
                i + width,
                time_pathset_first[i],
                width,
                label="Finding MPSs" if i == 0 else "",
                color=colors["Finding MPSs"],
            )
            ax1.bar(
                i + width,
                time_pyrbd3_first[i],
                width,
                label="PyRBD3" if i == 0 else "",
                bottom=time_pathset_first[i],
                color=colors["PyRBD3"],
            )

        elif has_pyrbdpp and has_pyrbd3:
            # Only PyRBD++ and Finding MCSs (optimized)
            ax1.bar(
                i - width / 2,
                time_mincutset_opti_first[i],
                width,
                label="Finding MCSs (optimized)" if i == 0 else "",
                color=colors["Finding MCSs (optimized)"],
            )
            ax1.bar(
                i - width / 2,
                time_pyrbdpp_first[i],
                width,
                label="PyRBD++" if i == 0 else "",
                bottom=time_mincutset_opti_first[i],
                color=colors["PyRBD++"],
            )

            # PyRBD3 bar
            ax1.bar(
                i + width / 2,
                time_pathset_first[i],
                width,
                label="Finding MPSs" if i == 0 else "",
                color=colors["Finding MPSs"],
            )
            ax1.bar(
                i + width / 2,
                time_pyrbd3_first[i],
                width,
                label="PyRBD3" if i == 0 else "",
                bottom=time_pathset_first[i],
                color=colors["PyRBD3"],
            )

        elif has_pyrbd3:
            # Only Finding MPSs and PyRBD3
            ax1.bar(
                i,
                time_pathset_first[i],
                width * 1.5,
                label="Finding MPSs" if i == 0 else "",
                color=colors["Finding MPSs"],
            )
            ax1.bar(
                i,
                time_pyrbd3_first[i],
                width * 1.5,
                label="PyRBD3" if i == 0 else "",
                bottom=time_pathset_first[i],
                color=colors["PyRBD3"],
            )

    # Draw the bars of the second topos in the first scale
    nobel_idx = len(topos_first_scale)
    for i, topo in enumerate(topos_second_scale):
        x_center = nobel_idx + i
        ax1.bar(
            x_center + width / 2,
            time_pathset_second[i],
            width,
            color=colors["Finding MPSs"],
        )
        ax1.bar(
            x_center + width / 2,
            time_pyrbd3_second[i],
            width,
            bottom=time_pathset_second[i],
            color=colors["PyRBD3"],
        )

    # Set the x-ticks and labels for the first scale
    ax1.set_xticks(x)
    ax1.set_xticklabels(topologies, fontsize=FONT_SIZE, rotation=ROTATION)
    ax1.tick_params(axis="y", labelsize=LABEL_SIZE)
    ax1.set_ylabel("Simulation time (seconds)", fontsize=FONT_SIZE + 2)
    ax1.set_yscale("log")

    # Draw the bars in the second scale
    ax2 = ax1.twinx()
    for i, topo in enumerate(topos_second_scale):
        x_center = nobel_idx + i
        ax2.bar(
            x_center - width / 2,
            time_mincutset_opti_second[i],
            width,
            label="Finding MCSs (optimized)",
            bottom=0,
            color=colors["Finding MCSs (optimized)"],
        )

        ax2.bar(
            x_center - width / 2,
            time_pyrbdpp_second[i],
            width,
            label="PyRBD++",
            bottom=time_mincutset_opti_second[i],
            color=colors["PyRBD++"],
        )

    # Add a second y-axis for Nobel_EU
    ax2.set_yscale("log")
    ax2.set_ylim(10**2, 10**5)
    ax2.set_ylabel("Simulation time for Nobel_EU  \n and Austria_24 (seconds)", fontsize=FONT_SIZE)
    ax2.tick_params(axis="y", colors="blue", labelsize=LABEL_SIZE)
    ax2.tick_params(axis="y", colors="blue", which="minor")
    ax2.yaxis.label.set_color("blue")

    # Draw blue box for all the bars in second scale
    y_lower, y_upper = ax2.get_ylim()
    for i in range(len(topos_second_scale)):
        x_center = nobel_idx + i
        total_width = width

        rect_nobel = plt.Rectangle(
            (x_center - total_width, y_lower),
            total_width,
            y_upper - y_lower,
            linewidth=1.5,
            edgecolor="blue",
            linestyle="--",
            facecolor="none",
            zorder=10,
            clip_on=False,
        )
        ax2.add_patch(rect_nobel)

    # Set the legend
    handles1, labels1 = ax1.get_legend_handles_labels()
    desired_order = [
        "PyRBD",
        "Finding MCSs (old)",
        "PyRBD++",
        "Finding MCSs (optimized)",
        "PyRBD3",
        "Finding MPSs",
    ]
    ordered_handles = []
    ordered_labels = []
    for label in desired_order:
        if label in labels1:
            idx = labels1.index(label)
            ordered_handles.append(handles1[idx])
            ordered_labels.append(labels1[idx])

    ax1.legend(
        ordered_handles,
        ordered_labels,
        ncol=3,
        loc="upper left",
        bbox_to_anchor=(0, 0.98, 1, 0.2),
        mode="expand",
        borderaxespad=0,
        handletextpad=0.5,
        fontsize=15,
    )

    # Save the plot
    plt.tight_layout()
    plt.savefig(f"../output/{plot_name}.png", dpi=300, bbox_inches="tight")


def plot_2(plot_name, topologies=None):
    # Read the CSV file
    df = pd.read_csv("benchmark/results/Summary_Series.csv", index_col="Topology")

    # Sort the topos with the number of nodes
    topologies = sorted(topologies, key=lambda x: df.loc[x, "Nodes"])

    # Define colors for the different algorithms
    colors = {
        "Finding MCSs (old)": "#1f77b4",
        "Finding MCSs (optimized)": "#2ca02c",
        "Finding MPSs": "#9467bd",
        "PyRBD": "#ff7f0e",
        "PyRBD++": "#d62728",
        "PyRBD3": "#8c564b",
    }

    # Read the time for each topology
    time_pyrbd3 = []
    time_pathset = []
    for topo in topologies:
        time_pyrbd3.append(df.loc[topo, f"PYRBD++ SDP Time (Second)"])
        time_pathset.append(df.loc[topo, f"Pathset Time (Second)"])

    # Draw the plot
    fig, ax1 = plt.subplots(figsize=FIG_SIZE)
    x = np.arange(len(topologies))
    width = 0.4  # Bar width

    # Draw the bars
    for i, topo in enumerate(topologies):
        ax1.bar(
            x[i],
            time_pathset[i],
            width,
            label="Finding MPSs" if i == 0 else None,
            color=colors["Finding MPSs"],
        )
        ax1.bar(
            x[i],
            time_pyrbd3[i],
            width,
            label="PYRBD3" if i == 0 else None,
            bottom=time_pathset[i],
            color=colors["PyRBD3"],
        )

    # Set the x-ticks and labels
    ax1.set_xticks(x)
    ax1.set_xticklabels(topologies, fontsize=FONT_SIZE, rotation=ROTATION)
    ax1.tick_params(axis="y", labelsize=LABEL_SIZE)
    ax1.set_ylabel("Simulation time (seconds)", fontsize=FONT_SIZE + 3)
    ax1.set_ylim(10 ** (-1), 10**4)
    ax1.set_yscale("log")
    plt.yticks(fontsize=FONT_SIZE)

    # Merge legends
    handles, labels = ax1.get_legend_handles_labels()

    ax1.legend(
        handles,
        labels,
        loc="upper left",
        fontsize=15,
    )

    # Save the plot
    plt.tight_layout()
    plt.savefig(f"../output/{plot_name}.png", dpi=300, bbox_inches="tight")


def plot_3(plot_name, topologies=None):
    df_single_core = pd.read_csv(
        "benchmark/results/Summary_Series.csv", index_col="Topology"
    ).loc[topologies]
    df_multi_core = pd.read_csv(
        "benchmark/results/Summary_Parallel.csv", index_col="Topology"
    ).loc[topologies]

    # Sort with respect to the number of nodes
    topologies = sorted(topologies, key=lambda x: df_single_core.loc[x, "Nodes"])
    df_single_core = df_single_core.sort_values(by="Nodes")
    df_multi_core = df_multi_core.sort_values(by="Nodes")

    # only take the result for the topologies
    time_pyrbd_single = df_single_core["PYRBD Time (Second)"].tolist()
    time_pyrbdpp_single = df_single_core["PYRBD++ MCS Time (Second)"].tolist()
    time_pyrbd3_single = df_single_core["PYRBD++ SDP Time (Second)"].tolist()
    time_pyrbd_multi = df_multi_core["PYRBD Parallel Time (Second)"].tolist()
    time_pyrbdpp_multi = df_multi_core["PYRBD++ MCS Parallel Time (Second)"].tolist()
    time_pyrbd3_multi = df_multi_core["PYRBD++ SDP Parallel Time (Second)"].tolist()

    x = np.arange(len(topologies))
    
    fig, ax = plt.subplots(figsize=(10, 6))
    l1, = ax.plot(x, time_pyrbd_single,   marker="*", ms=11, ls="none", label="PyRBD Single-Core")
    l2, = ax.plot(x, time_pyrbd_multi,    marker="d",  ms=9,  ls="none", label="PyRBD Multi-Core")
    l3, = ax.plot(x, time_pyrbdpp_single, marker="s",  ms=9,  ls="none", label="PyRBD++ Single-Core")
    l4, = ax.plot(x, time_pyrbdpp_multi,  marker="^",  ms=9,  ls="none", label="PyRBD++ Multi-Core")
    l5, = ax.plot(x, time_pyrbd3_single,  marker="o",  ms=9,  ls="none", label="PyRBD3 Single-Core")
    l6, = ax.plot(x, time_pyrbd3_multi,   marker="x",  ms=9,  ls="none", label="PyRBD3 Multi-Core")

    # Set y ticks and labels
    ax.set_ylabel(
        "Simulation time for flow availability \n evaluation for topology (seconds)",
        fontsize=FONT_SIZE
    )
    ax.set_yscale("log")
    ax.tick_params(axis="y", labelsize=FONT_SIZE)

    # Set x ticks and labels
    ax.set_xticks(x)
    ax.set_xticklabels(topologies, rotation=45, ha="right", rotation_mode="anchor")
    ax.tick_params(axis="x", labelsize=FONT_SIZE)

    # Give some space at both ends to avoid crowding
    ax.margins(x=0.02)

    # Keep the legend layout
    handles = [l1, l2, l3, l4, l5, l6]
    labels = [h.get_label() for h in handles]
    ax.legend(
        handles, labels,
        ncol=3, loc="upper center",
        bbox_to_anchor=(0, 0.99, 1, 0.2),
        mode="expand", borderaxespad=0,
        handletextpad=0.5, fontsize=14
    )

    plt.tight_layout()
    fig.savefig(f"../output/{plot_name}.png", dpi=300, bbox_inches="tight")


def plot_4(plot_name, topologies=None):

    # Read number of boolean expression from two algos
    num_bool_expr_pyrbdpp = {}
    num_bool_expr_pyrbd3 = {}
    for topo in topologies:
        df_pp = pd.read_csv(f"topologies/{topo}/BoolExprMCS_{topo}.csv")
        df_3 = pd.read_csv(f"topologies/{topo}/BoolExprSDP_{topo}.csv")
        num_bool_expr_pyrbdpp[topo] = df_pp["length"].tolist()
        num_bool_expr_pyrbd3[topo] = df_3["length"].tolist()

    # Plot double box plot number of bool expr of pyrbd vs pyrbd++
    fig, ax = plt.subplots(figsize=FIG_SIZE)
    boxprops = dict(facecolor="white", color="black")

    left_color = "lightblue"
    right_color = "lightgreen"

    positions = range(len(num_bool_expr_pyrbdpp))
    medianprops = dict(color="black")
    meanprops = dict(
        marker="*", markersize=12, markerfacecolor="gold", markeredgecolor="black"
    )

    bpl = ax.boxplot(
        num_bool_expr_pyrbdpp.values(),
        positions=[i - 0.2 for i in positions],
        tick_labels=num_bool_expr_pyrbdpp.keys(),
        widths=0.35,
        patch_artist=True,
        boxprops=boxprops,
        medianprops=medianprops,
        showmeans=True,
        meanprops=meanprops,
    )
    for patch in bpl["boxes"]:
        patch.set_facecolor(left_color)

    bpr = ax.boxplot(
        num_bool_expr_pyrbd3.values(),
        positions=[i + 0.2 for i in positions],
        widths=0.35,
        patch_artist=True,
        boxprops=boxprops,
        medianprops=medianprops,
        showmeans=True,
        meanprops=meanprops,
    )
    for patch in bpr["boxes"]:
        patch.set_facecolor(right_color)

    ax.set_ylabel(f"Number of boolean terms", fontsize=FONT_SIZE + 2)
    ax.set_yscale("log")
    ax.set_xticks(positions)
    ax.set_xticklabels(
        num_bool_expr_pyrbdpp.keys(), fontsize=FONT_SIZE, rotation=ROTATION
    )
    plt.yticks(fontsize=FONT_SIZE)

    legend_left = mpatches.Patch(
        facecolor=left_color, edgecolor="black", label="PyRBD++"
    )
    legend_right = mpatches.Patch(
        facecolor=right_color, edgecolor="black", label="PyRBD3"
    )
    ax.legend(handles=[legend_left, legend_right], fontsize=FONT_SIZE)
    plt.xticks(fontsize=FONT_SIZE, rotation=ROTATION)
    plt.yticks(fontsize=FONT_SIZE)
    plt.tight_layout()
    plt.savefig(f"../output/{plot_name}.png", dpi=300, bbox_inches="tight")


def plot_5(plot_name, topologies=None):

    # Read number of boolean expression from two algos
    num_mcs = {}
    num_mps = {}

    for topo in topologies:
        df = pd.read_csv(f"benchmark/results/MCS_Pathset_Per_Flow_{topo}.csv")
        num_mcs[topo] = df["MCS Length"].tolist()
        num_mps[topo] = df["Pathset Length"].tolist()

    # Plot double box plot number of bool expr of pyrbd vs pyrbd++
    fig, ax = plt.subplots(figsize=FIG_SIZE)
    boxprops = dict(facecolor="white", color="black")

    left_color = "lightblue"
    right_color = "lightgreen"

    positions = range(len(num_mcs))
    medianprops = dict(color="black")
    meanprops = dict(
        marker="*", markersize=12, markerfacecolor="gold", markeredgecolor="black"
    )

    bpl = ax.boxplot(
        num_mcs.values(),
        positions=[i - 0.2 for i in positions],
        tick_labels=num_mcs.keys(),
        widths=0.35,
        patch_artist=True,
        boxprops=boxprops,
        medianprops=medianprops,
        showmeans=True,
        meanprops=meanprops,
    )
    for patch in bpl["boxes"]:
        patch.set_facecolor(left_color)

    bpr = ax.boxplot(
        num_mps.values(),
        positions=[i + 0.2 for i in positions],
        widths=0.35,
        patch_artist=True,
        boxprops=boxprops,
        medianprops=medianprops,
        showmeans=True,
        meanprops=meanprops,
    )
    for patch in bpr["boxes"]:
        patch.set_facecolor(right_color)

    ax.set_ylabel(f"Number of MCSs vs MPSs", fontsize=FONT_SIZE + 2)
    ax.set_yscale("log")
    ax.set_xticks(positions)
    ax.set_xticklabels(num_mcs.keys(), fontsize=FONT_SIZE, rotation=ROTATION)
    plt.yticks(fontsize=FONT_SIZE)

    legend_left = mpatches.Patch(
        facecolor=left_color, edgecolor="black", label="PyRBD++"
    )
    legend_right = mpatches.Patch(
        facecolor=right_color, edgecolor="black", label="PyRBD3"
    )
    ax.legend(handles=[legend_left, legend_right], fontsize=FONT_SIZE)
    plt.xticks(fontsize=FONT_SIZE, rotation=ROTATION)
    plt.yticks(fontsize=FONT_SIZE)
    plt.tight_layout()
    plt.savefig(f"../output/{plot_name}.png", dpi=300, bbox_inches="tight")


def plot_6(plot_name, topologies=None):
    # Read the data
    df = pd.read_csv("benchmark/results/Summary_Series.csv", index_col="Topology").loc[
        topologies
    ]

    # Sort the topologies by the number of nodes
    topologies = sorted(topologies, key=lambda x: df.loc[x, "Nodes"])

    # Create a list to save the list of number of minimal paths for each topology
    num_minimal_paths = {}
    for topo in topologies:
        # Read the number of minimal paths from the file
        df = pd.read_csv(f"benchmark/results/MCS_Pathset_Per_Flow_{topo}.csv")
        num_minimal_paths[topo] = df["Pathset Length"].to_list()

    fig, ax = plt.subplots(figsize=(10, 6))
    boxprops = dict(facecolor="white", color="black")
    medianprops = dict(color="black")
    meanprops = dict(
        marker="*", markersize=12, markerfacecolor="gold", markeredgecolor="black"
    )
    ax.boxplot(
        num_minimal_paths.values(),
        positions=range(len(num_minimal_paths)),
        tick_labels=num_minimal_paths.keys(),
        widths=0.6,
        patch_artist=True,
        boxprops=boxprops,
        medianprops=medianprops,
        showmeans=True,
        meanprops=meanprops,
    )
    ax.set_ylabel("Number of minimal paths", fontsize=FONT_SIZE + 2)
    ax.set_yscale("log")
    plt.xticks(fontsize=FONT_SIZE, rotation=45)
    plt.yticks(fontsize=FONT_SIZE)
    plt.tight_layout()
    plt.savefig(f"../output/{plot_name}.png", dpi=300, bbox_inches="tight")


def plot_availability_box(plot_name, avail=0.9, topologies=None):
    availability_data = {}

    for topo in topologies:
        df = pd.read_csv(f"topologies/{topo}/Availability_{topo}.csv")
        availability_data[topo] = df[f"{avail} Availability"].tolist()

    fig, ax = plt.subplots(figsize=FIG_SIZE)
    boxprops = dict(facecolor="white", color="black")
    medianprops = dict(color="black")
    meanprops = dict(
        marker="*", markersize=12, markerfacecolor="gold", markeredgecolor="black"
    )
    ax.boxplot(
        availability_data.values(),
        positions=range(len(availability_data)),
        tick_labels=availability_data.keys(),
        widths=0.5,
        patch_artist=True,
        boxprops=boxprops,
        medianprops=medianprops,
        showmeans=True,
        meanprops=meanprops,
    )
    
    ax.set_ylabel("Availability", fontsize=FONT_SIZE + 2)
    ax.set_yscale("linear")
    plt.xticks(fontsize=FONT_SIZE, rotation=ROTATION)
    plt.yticks(fontsize=FONT_SIZE)
    plt.tight_layout()
    plt.savefig(f"../output/{plot_name}.png", dpi=300)


if __name__ == "__main__":

    topos_old = [
        "Abilene",
        "polska",
        "Germany_17",
        "HiberniaUk",
        "Nobel_EU",
    ]
    topos_new = [
        "Germany_50",
        "Austria_24",
        "Norway",
        "Spain",
        "Sweden",
        "USA_26",
        "india35",
        "jonas-us-ca",
        "pioro40",
        "zib54",
    ]
    topos_all = [
        "Abilene",
        "polska",
        "Germany_17",
        "HiberniaUk",
        "Germany_50",
        "Austria_24",
        "Norway",
        "Spain",
        "Sweden",
        "USA_26",
        "india35",
        "jonas-us-ca",
        "pioro40",
        "zib54",
        "Nobel_EU",
    ]

    topos_plot1 = [
        "Abilene",
        "polska",
        "Germany_17",
        "HiberniaUk",
        "Nobel_EU",
        "Austria_24",
        "Spain",
    ]

    topos_plot2 = [
        "Germany_50",
        "Norway",
        "Sweden",
        "USA_26",
        "india35",
        "jonas-us-ca",
        "pioro40",
        "zib54",
    ]

    topos_avail = [
        "Abilene",
        "polska",
        "Germany_17",
        "HiberniaUk",
        "Nobel_EU",
    ]
    
    """ Three bar stacked charts,
        include:
        "Abilene",
        "polska",
        "Germany_17",
        "HiberniaUk",
        "Nobel_EU",
        "Austria_24",
        "Spain",
        
        with the pyrbd++ bar of 
        "Nobel_EU",
        "Austria_24",
        "Spain", 
        in a second y-axis
    """
    plot_1("1", topologies=topos_plot1)

    """ Three bar stacked charts,
        include:
        "Abilene",
        "polska",
        "Germany_17",
        "HiberniaUk",
        "Nobel_EU",
        "Austria_24",
        "Spain",
        
        with the pyrbd++ bar of 
        "Nobel_EU",
        "Austria_24",
        "Spain", 
        in a second y-axis
    """
    plot_2("2", topologies=topos_plot2)

    """ scatter plot,
        single-core vs multi-core simulation time,
        include all topologies
    """
    plot_3("3", topologies=topos_all)

    """ two boxes plot, 
        number of boolean expression from pyrbd vs pyrbd++ per flow,
        include:
        "Abilene",
        "polska",
        "Germany_17",
        "HiberniaUk",
        "Nobel_EU",
    """
    plot_4("4", topologies=topos_old)

    """ two boxes plot, 
        number of minimal cut sets vs minimal path sets per flow,
        include:
        "Abilene",
        "polska",
        "Germany_17",
        "HiberniaUk",
        "Nobel_EU",
    """
    plot_5("5", topologies=topos_old)

    """ one box plot,
        number of minimal path sets per flow,
        include:
        "Abilene",
        "polska",
        "Germany_17",
        "HiberniaUk",
        "Nobel_EU",
    """
    plot_6("6", topologies=topos_all)

    
    plot_availability_box("7", avail=0.99, topologies=topos_avail)
