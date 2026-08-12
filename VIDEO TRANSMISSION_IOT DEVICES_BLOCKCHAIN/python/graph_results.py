from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def load_simulation_results(base_dir: Path) -> pd.DataFrame:
    """
    Expected CSV columns (example):
      Nodes,
      PDR_OLSR,PDR_MobilityTrust,
      Throughput_OLSR,Throughput_MobilityTrust,
      Delay_OLSR,Delay_MobilityTrust,
      PacketLoss_OLSR,PacketLoss_MobilityTrust
    """
    sim_path = base_dir / "datasets" / "simulation_results.csv"
    if not sim_path.exists():
        raise FileNotFoundError(f"simulation_results.csv not found at: {sim_path}")
    return pd.read_csv(sim_path)


def plot_metric(df, x_col, y_cols, title, ylabel, filename: str | None = None):
    plt.figure()
    for col in y_cols:
        plt.plot(df[x_col], df[col], marker="o", label=col)
    plt.xlabel(x_col)
    plt.ylabel(ylabel)
    plt.title(title)
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.5)
    if filename:
        plt.savefig(filename, bbox_inches="tight", dpi=200)
    else:
        plt.show()
    plt.close()


def main():
    project_root = Path(__file__).resolve().parents[1]
    df = load_simulation_results(project_root)
    out_dir = project_root / "datasets"

    # PDR vs nodes
    plot_metric(
        df,
        x_col="Nodes",
        y_cols=["PDR_OLSR", "PDR_MobilityTrust"],
        title="Packet Delivery Ratio vs Number of Nodes",
        ylabel="PDR",
        filename=out_dir / "pdr_vs_nodes.png",
    )

    # Throughput vs nodes
    plot_metric(
        df,
        x_col="Nodes",
        y_cols=["Throughput_OLSR", "Throughput_MobilityTrust"],
        title="Throughput vs Number of Nodes",
        ylabel="Throughput (kbps or Mbps)",
        filename=out_dir / "throughput_vs_nodes.png",
    )

    # Delay vs nodes
    plot_metric(
        df,
        x_col="Nodes",
        y_cols=["Delay_OLSR", "Delay_MobilityTrust"],
        title="End-to-End Delay vs Number of Nodes",
        ylabel="Delay (ms)",
        filename=out_dir / "delay_vs_nodes.png",
    )

    # Packet loss vs nodes
    plot_metric(
        df,
        x_col="Nodes",
        y_cols=["PacketLoss_OLSR", "PacketLoss_MobilityTrust"],
        title="Packet Loss vs Number of Nodes",
        ylabel="Packet Loss",
        filename=out_dir / "packetloss_vs_nodes.png",
    )

    print("Graphs generated in datasets/ as PNG files.")


if __name__ == "__main__":
    main()

