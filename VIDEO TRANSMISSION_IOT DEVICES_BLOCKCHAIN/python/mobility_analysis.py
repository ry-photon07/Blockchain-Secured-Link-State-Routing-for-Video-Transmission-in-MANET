from pathlib import Path

import pandas as pd


def load_attack_results(base_dir: Path) -> pd.DataFrame:
    """
    Load traffic or detection results to derive mobility-aware features.

    This step corresponds to the paper's use of node-stability and
    link-stability as inputs to the optimized OLSR routing, but we
    compute a simple closed-form stability score instead of running
    a meta-heuristic optimizer.
    """
    datasets_dir = base_dir / "datasets"
    attack_path = datasets_dir / "attack_detection_results.csv"
    traffic_path = datasets_dir / "traffic_log.csv"

    if attack_path.exists():
        return pd.read_csv(attack_path)
    if traffic_path.exists():
        return pd.read_csv(traffic_path)
    raise FileNotFoundError("No traffic or attack detection CSV found.")


def compute_mobility_stability(df: pd.DataFrame) -> pd.DataFrame:
    """
    Mobility Stability = 1 / (1 + node_speed)
    Lower speed -> higher stability.

    This is a lightweight, interpretable proxy for the more complex
    stability terms used by EO_OLSRP / EOOA in the paper.
    """
    df = df.copy()
    if "Speed" not in df.columns:
        raise KeyError("Expected 'Speed' column in DataFrame for mobility analysis.")
    df["mobility_stability"] = 1.0 / (1.0 + df["Speed"])
    return df


def main():
    project_root = Path(__file__).resolve().parents[1]
    df = load_attack_results(project_root)
    df_ms = compute_mobility_stability(df)

    out_path = project_root / "datasets" / "mobility_trust_input.csv"
    df_ms.to_csv(out_path, index=False)

    print("Mobility stability computation completed.")
    print(f"Results saved to: {out_path}")
    print(df_ms[["NodeID", "Speed", "mobility_stability"]])


if __name__ == "__main__":
    main()

