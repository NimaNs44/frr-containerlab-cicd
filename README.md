# FRR Containerlab Network CI/CD Pipeline

[![Network CI Pipeline](https://github.com/NimaNs44/frr-containerlab-cicd/actions/workflows/network-ci.yml/badge.svg)](https://github.com/NimaNs44/frr-containerlab-cicd/actions/workflows/network-ci.yml)

A lightweight, **Infrastructure as Code (IaC)** and **NetDevOps** lab demonstrating automated network topology deployment and validation using **Containerlab**, **FRRouting (FRR)**, **pytest**, and **GitHub Actions**.

Instead of pushing configuration changes blindly to routers, every change is validated against an ephemeral, containerized topology before merging.

---

## Topology & Architecture

```text
+-----------------------+                +-----------------------+
|          r1           |                |          r2           |
|  FRRouting (Linux)    |                |  FRRouting (Linux)    |
|  lo: 1.1.1.1/32       |                |  lo: 2.2.2.2/32       |
|  eth1: 10.0.0.1/30    +----------------+  eth1: 10.0.0.2/30    |
+-----------------------+   OSPF Area 0  +-----------------------+
```

- **Routers:** `frrouting/frr:latest` (lightweight open-source routing stack)
- **Routing Protocol:** OSPFv2 (Area 0) advertising Loopback interfaces
- **Config Management:** Startup configs (`daemons` & `frr.conf`) bind-mounted into containers

---

## Validation Suite (`pytest`)

The automated test suite (`tests/test_network.py`) queries FRR's native **JSON** output via `vtysh` instead of fragile raw-text parsing:

1. **`test_ospf_neighbor_full`**: Verifies that OSPF adjacency between `r1` and `r2` reaches the `Full` state.
2. **`test_ospf_route_learned`**: Confirms `2.2.2.2/32` is present in `r1`'s routing table and learned via `ospf`.
3. **`test_loopback_ping`**: Validates end-to-end reachability with `0% packet loss`.

---

## Repository Structure

```text
.
├── .github/workflows/
│   └── network-ci.yml      # GitHub Actions CI/CD workflow
├── configs/
│   ├── daemons             # Shared FRR daemon flags (ospfd=yes)
│   ├── r1/frr.conf         # Startup configuration for r1
│   └── r2/frr.conf         # Startup configuration for r2
├── tests/
│   └── test_network.py     # Automated pytest validation tests
├── Makefile                # Shortcuts for local deployment & testing
├── requirements.txt        # Python dependencies
└── topology.clab.yml       # Containerlab topology definition
```

---

## Quick Start (Local Run)

### Prerequisites
- Linux host (or VM) with **Docker** and **Containerlab** installed
- Python 3.10+ and `pytest` (`pip install -r requirements.txt`)

### Usage
```bash
make up     # Deploy the FRR Containerlab topology
make test   # Run pytest network validation suite
make down   # Destroy the Containerlab topology
```

---

## Sample Output

```text
$ make test
pytest -v
tests/test_network.py::test_ospf_neighbor_full PASSED    [ 33%]
tests/test_network.py::test_ospf_route_learned PASSED    [ 66%]
tests/test_network.py::test_loopback_ping PASSED         [100%]

======================== 3 passed in 2.23s ========================
```

---

## Tech Stack

- **Containerlab** (Docker-based network topology orchestration)
- **FRRouting (FRR)** (Open-source IP routing protocol suite)
- **pytest** (Automated network state verification using JSON outputs)
- **GitHub Actions** (CI/CD pipeline definition)
- **GNU Make** (Simplified local developer workflow)