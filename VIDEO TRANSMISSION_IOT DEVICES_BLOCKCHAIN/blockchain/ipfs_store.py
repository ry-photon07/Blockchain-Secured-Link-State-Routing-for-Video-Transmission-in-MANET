from pathlib import Path

import ipfshttpclient


def store_file_in_ipfs(path: Path) -> str:
    """
    Store a file in IPFS and return its content hash.
    Requires an IPFS daemon running locally (e.g., `ipfs daemon`).
    """
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    client = ipfshttpclient.connect()  # defaults to /dns/localhost/tcp/5001/http
    res = client.add(str(path))
    ipfs_hash = res["Hash"]
    return ipfs_hash


def main():
    project_root = Path(__file__).resolve().parents[1]
    datasets_dir = project_root / "datasets"
    trust_csv = datasets_dir / "trust_values.csv"

    ipfs_hash = store_file_in_ipfs(trust_csv)
    print(f"Stored {trust_csv} in IPFS.")
    print(f"IPFS Hash: {ipfs_hash}")

    # Persists the latest IPFS hash
    last_hash_path = datasets_dir / "last_ipfs_hash.txt"
    last_hash_path.write_text(ipfs_hash, encoding="utf-8")
    print(f"Saved latest IPFS hash to: {last_hash_path}")


if __name__ == "__main__":
    main()

