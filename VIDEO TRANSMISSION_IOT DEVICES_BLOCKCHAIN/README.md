## MANET Research Project: NND Sem VI

This project is an implementation inspired by the paper  
“An Optimized Link State Routing Protocol with a Blockchain Framework for Efficient Video-Packet Transmission and Security over Mobile Ad-Hoc Networks” (JSAN 2024).  
It demonstrates the **full research pipeline** with:

- NS-3 MANET simulation (video-like UDP traffic over OLSR)
- Black-hole attack detection
- Mobility- and energy-aware trust routing
- Blockchain-style storage using IPFS content hashes
- Performance visualization comparing baseline OLSR vs trust-enhanced routing

### 1. Folder Structure

- **ns3**: NS-3 C++ simulation sources  
  - `ns3core.cc`: main MANET simulation + traffic and run-level metrics export  
  - `mobility_module.cc`: reusable helper for alternative mobility experiments  
  - `trust_module.cc`: simple packet-based trust helper (mirrors Python trust idea)
- **python**: analytics, trust computation, and visualization  
  - `attack_detection.py`: rule-based black-hole detector (plays role of SA_DCBiGNet)  
  - `mobility_analysis.py`: computes mobility stability feature per node  
  - `trust_calculation.py`: combines packet behavior, mobility, and energy into trust  
  - `aggregate_metrics.py`: builds OLSR vs MobilityTrust-style metrics table  
  - `graph_results.py`: generates comparison graphs as PNGs  
  - `requirements.txt`
- **blockchain**: IPFS + ledger-style logging utilities  
  - `ipfs_store.py`: stores `trust_values.csv` in IPFS and records latest hash  
  - `blockchain_logger.py`: writes a JSON trust ledger with real IPFS hash
- **datasets**: CSV inputs/outputs and generated plots  
  - `traffic_log.csv` – per-node stats exported by NS-3  
  - `run_metrics.csv` – per-run PDR/throughput/delay/loss from NS-3  
  - `mobility_trust_input.csv` – mobility stability + detection output  
  - `trust_values.csv` / `trusted_nodes.csv` – trust scores and selected relays  
  - `simulation_results.csv` – OLSR vs MobilityTrust-style metrics table  
  - `*.png` – generated performance graphs

### 2. How This Maps to the Research Paper

- **Black-hole detection**:  
  - Paper: deep-learning SA_DCBiGNet model.  
  - This project: an interpretable **rule-based detector** (`attack_detection.py`) that
    flags nodes with excessive packet loss using NS-3 counters.

- **Trust-based optimized routing**:  
  - Paper: EO_OLSRP with EOOA optimizing node/link stability and energy.  
  - This project: a **scalar trust score** (`trust_calculation.py`) combining:
    packet delivery ratio, mobility stability, and a synthetic energy level.

- **Blockchain + IPFS + DPoS**:  
  - Paper: full blockchain framework with DPoS consensus and IPFS storage.  
  - This project: a **blockchain-inspired ledger** (`blockchain_logger.py`) that
    appends trust records into a JSON file and links them to an actual IPFS
    content hash written by `ipfs_store.py`.

The result is a pipeline that is faithful to the **ideas and metrics** in the paper,
while being compact, reproducible, and easy to run on a single machine for demos.

### 3. High-Level Pipeline

Video/Data Traffic  
↓  
NS-3 MANET Simulation (`ns3/ns3core.cc`)  
↓  
Traffic + Run Metrics Export (`datasets/traffic_log.csv`, `datasets/run_metrics.csv`)  
↓  
Black-Hole Detection (`python/attack_detection.py`)  
↓  
Mobility-Aware Trust Computation (`python/mobility_analysis.py`, `python/trust_calculation.py`)  
↓  
Blockchain-Style Storage via IPFS (`blockchain/ipfs_store.py`, `blockchain/blockchain_logger.py`)  
↓  
Performance Graphs (`python/graph_results.py`)

### 4. Quick Start (Running the Full Pipeline)

1. **Install NS-3**  
   Recommended on Linux (or WSL/VM for Windows). Add `ns3core.cc`, `mobility_module.cc`,
   and `trust_module.cc` into an NS-3 project or as a new example and build with `waf`.

2. **Run the NS-3 simulation**  
   From your NS-3 build directory, run the example including `ns3core.cc`.  
   This will create/append:
   - `datasets/traffic_log.csv` – per-node counters  
   - `datasets/run_metrics.csv` – run-level PDR/throughput/delay/loss

3. **Install Python dependencies**

   ```bash
   cd python
   pip install -r requirements.txt
   ```

4. **Run the analytics + trust + metrics pipeline** (from the `python` folder):

   ```bash
   python attack_detection.py
   python mobility_analysis.py
   python trust_calculation.py
   python aggregate_metrics.py
   python graph_results.py
   ```

   After this, you will have:
   - `datasets/attack_detection_results.csv`
   - `datasets/mobility_trust_input.csv`
   - `datasets/trust_values.csv`, `datasets/trusted_nodes.csv`
   - `datasets/simulation_results.csv`
   - Graph PNGs: `pdr_vs_nodes.png`, `throughput_vs_nodes.png`,
     `delay_vs_nodes.png`, `packetloss_vs_nodes.png`

5. **Store trust results in IPFS and log to the ledger**

   From the `blockchain` folder, with an IPFS daemon running (`ipfs daemon`):

   ```bash
   python ipfs_store.py
   python blockchain_logger.py
   ```

   - `ipfs_store.py` writes the latest IPFS hash to `datasets/last_ipfs_hash.txt`.  
   - `blockchain_logger.py` reads that hash and appends trust records to
     `datasets/trust_ledger.json`.