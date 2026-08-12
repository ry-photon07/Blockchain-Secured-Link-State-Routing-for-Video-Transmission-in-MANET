from pathlib import Path

import numpy as np
import pandas as pd

from nnd_model import optimize_trust_with_nnd


def load_mobility_input(base_dir: Path) -> pd.DataFrame:
    # Loads the features needed for trust computation.
    datasets_dir = base_dir / "datasets"
    mobility_input = datasets_dir / "mobility_trust_input.csv"
    if mobility_input.exists():
        return pd.read_csv(mobility_input)

    # Fallback if mobility_analysis has not been run yet
    traffic_path = datasets_dir / "traffic_log.csv"
    if traffic_path.exists():
        return pd.read_csv(traffic_path)

    raise FileNotFoundError("No input CSV found for trust calculation.")


def ensure_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Ensures all columns required by our trust model exist.

    This corresponds to the paper's use of packet behavior,
    node stability, and residual energy as key trust factors,
    but implemented here with simple, fully specified formulas.
    """
    df = df.copy()
    # Compute packet_loss and malicious if missing
    if "packet_loss" not in df.columns and {"PacketsSent", "PacketsReceived"}.issubset(df.columns):
        df["packet_loss"] = df["PacketsSent"] - df["PacketsReceived"]
    if "malicious" not in df.columns and "packet_loss" in df.columns:
        df["malicious"] = df["packet_loss"] > 20
    # Compute mobility_stability if missing
    if "mobility_stability" not in df.columns and "Speed" in df.columns:
        df["mobility_stability"] = 1.0 / (1.0 + df["Speed"])
    # Synthetic energy level in [0.4, 1.0] if missing
    if "energy" not in df.columns:
        rng = np.random.default_rng(seed=42)
        df["energy"] = rng.uniform(0.4, 1.0, size=len(df))
    return df


def compute_trust_scores(
    df: pd.DataFrame,
    lambda1: float = 0.5,
    lambda2: float = 0.3,
    lambda3: float = 0.2,
    epsilon: float = 0.5,
) -> pd.DataFrame:
    """
    Compute scalar trust scores per node using formulas from the research paper
    intertwined with our Deep Learning NND Model.
    """
    df = ensure_columns(df)
    
    # 1. Process data through NND Model first to get deep learning inferences
    df = optimize_trust_with_nnd(df)

    # Avoid division by zero
    df["packet_trust"] = 0.0
    mask_sent = df["PacketsSent"] > 0
    
    # Implementing Ty(n) calculation (Eq 11)
    pc = df.loc[mask_sent, "PacketsReceived"]  # Confirmed valid messages
    pt = df.loc[mask_sent, "PacketsSent"]      # Total attempts transmission
    ps = df.loc[mask_sent, "PacketsReceived"]  # Accurate transmissions
    pa = df.loc[mask_sent, "PacketsSent"]      # Attempts transmission

    df.loc[mask_sent, "packet_trust"] = (pc + epsilon * ps) / (pt + epsilon * pa)

    # Implementing Cij calculation (Eq 14)
    # We heavily penalize the trust score if the Deep Learning network flags the node.
    base_trust = (
        lambda1 * df["packet_trust"]
        + lambda2 * df["energy"]
        + lambda3 * df["mobility_stability"]
    )
    
    # NND Optimization: Deep learning penalization factor
    df["trust_score"] = base_trust * (1.0 - (df["nnd_anomaly_prob"] * 0.9))

    return df


def select_trusted_nodes(df: pd.DataFrame, threshold: float = 0.6) -> pd.DataFrame:
    """
    Filters nodes that exceed the trust threshold.

    In the original paper this would influence route selection;
    here it also provides a clear list of "good" relays you can
    show in the demo.
    """
    return df[df["trust_score"] > threshold].copy()


def main():
    project_root = Path(__file__).resolve().parents[1]
    df = load_mobility_input(project_root)
    df_trust = compute_trust_scores(df)
    trusted = select_trusted_nodes(df_trust, threshold=0.6)

    datasets_dir = project_root / "datasets"
    trust_out = datasets_dir / "trust_values.csv"
    trusted_out = datasets_dir / "trusted_nodes.csv"

    df_trust.to_csv(trust_out, index=False)
    trusted.to_csv(trusted_out, index=False)

    print("Trust calculation completed.")
    print(f"All trust scores saved to: {trust_out}")
    print(f"Trusted nodes saved to: {trusted_out}")
    print(trusted[["NodeID", "trust_score"]])


if __name__ == "__main__":
    main()

