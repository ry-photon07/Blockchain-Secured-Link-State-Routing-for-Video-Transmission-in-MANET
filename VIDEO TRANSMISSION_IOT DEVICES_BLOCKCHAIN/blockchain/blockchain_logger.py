import json
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import List


@dataclass
class TrustRecord:
    node_id: int
    trust_score: float
    ipfs_hash: str
    timestamp: str


class BlockchainLogger:
    """
    Lightweight blockchain-inspired ledger for trust records.

    Instead of deploying a full Ethereum / DPoS stack, this project
    appends trust records to a JSON "ledger" file together with the
    IPFS content identifier of the stored CSV. This makes the research
    idea demonstrable and easy to run on a single machine.
    """

    def __init__(self, ledger_path: Path):
        self.ledger_path = ledger_path
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)

    def _load_ledger(self) -> List[dict]:
        if not self.ledger_path.exists():
            return []
        with self.ledger_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _save_ledger(self, entries: List[dict]) -> None:
        with self.ledger_path.open("w", encoding="utf-8") as f:
            json.dump(entries, f, indent=2)

    def append_record(self, record: TrustRecord) -> None:
        entries = self._load_ledger()
        entries.append(asdict(record))
        self._save_ledger(entries)


def log_trust_values_to_ledger(trust_csv: Path, ipfs_hash: str, ledger_path: Path) -> None:
    import pandas as pd

    df = pd.read_csv(trust_csv)
    logger = BlockchainLogger(ledger_path)
    ts = datetime.utcnow().isoformat() + "Z"

    for _, row in df.iterrows():
        record = TrustRecord(
            node_id=int(row["NodeID"]),
            trust_score=float(row["trust_score"]),
            ipfs_hash=ipfs_hash,
            timestamp=ts,
        )
        logger.append_record(record)


def main():
    project_root = Path(__file__).resolve().parents[1]
    trust_csv = project_root / "datasets" / "trust_values.csv"
    ledger_path = project_root / "datasets" / "trust_ledger.json"

    # Uses the most recent IPFS hash produced by `ipfs_store.py`
    # so that the ledger references an actual content-addressed file.
    last_hash_path = project_root / "datasets" / "last_ipfs_hash.txt"
    if not last_hash_path.exists():
        raise FileNotFoundError(
            "IPFS hash not found. Run `python ipfs_store.py` first to "
            "store trust_values.csv in IPFS and create last_ipfs_hash.txt."
        )
    ipfs_hash = last_hash_path.read_text(encoding="utf-8").strip()

    log_trust_values_to_ledger(trust_csv, ipfs_hash, ledger_path)
    print(f"Logged trust values to ledger: {ledger_path}")


if __name__ == "__main__":
    main()

