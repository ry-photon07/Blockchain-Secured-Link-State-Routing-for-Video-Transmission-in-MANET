from pathlib import Path

import pandas as pd


def load_traffic_log(base_dir: Path) -> pd.DataFrame:
    """
    Load per-node traffic statistics exported from NS-3.

    These counters are the input to our simplified black-hole
    detection mechanism that plays the role of the paper's
    deep-learning SA_DCBiGNet model in an interpretable,
    easy-to-run form.
    """
    datasets_dir = base_dir / "datasets"
    csv_path = datasets_dir / "traffic_log.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"traffic_log.csv not found at: {csv_path}")
    df = pd.read_csv(csv_path)
    return df


def detect_blackhole_nodes(df: pd.DataFrame, loss_threshold: int = 20) -> pd.DataFrame:
    """
    Rule-based black-hole detector:
      - packet_loss = PacketsSent - PacketsReceived
      - node marked malicious if packet_loss > loss_threshold

    This mimics the behavior of a learned classifier using a
    clear threshold on excessive packet dropping, which makes
    it straightforward to explain during demonstration.
    """
    df = df.copy()
    df["packet_loss"] = df["PacketsSent"] - df["PacketsReceived"]
    df["malicious"] = df["packet_loss"] > loss_threshold
    return df


def main():
    project_root = Path(__file__).resolve().parents[1]
    df = load_traffic_log(project_root)

    detected = detect_blackhole_nodes(df, loss_threshold=20)

    # Save intermediate detection results
    out_path = project_root / "datasets" / "attack_detection_results.csv"
    detected.to_csv(out_path, index=False)

    print("Black-hole detection completed.")
    print(f"Results saved to: {out_path}")
    print(detected[["NodeID", "packet_loss", "malicious"]])


if __name__ == "__main__":
    main()

