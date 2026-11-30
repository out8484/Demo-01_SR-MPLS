#!/usr/bin/env python3
"""
Configurator CLI - Automated Network Configuration Engine

Usage:
  python3 main.py ip-scheme          Display the calculated IP and routing parameters
  python3 main.py inventory          List configured inventory devices
  python3 main.py generate <R_ID>    Generate complete Junos configuration for Router ID
"""

import sys
import os
import re
from pathlib import Path
from src.ip_calculator import IPCalculator
from src.generator import ConfigGenerator


def load_inventory(inventory_path: str = "inventory/devices.yaml"):
    path = Path(inventory_path)
    if not path.exists():
        path = Path("devices.yaml")

    try:
        import yaml
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except ImportError:
        # Simple parser fallback if PyYAML is not yet installed
        devices = []
        current = {}
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("- name:"):
                    if current:
                        devices.append(current)
                        current = {}
                    val = line.split(":", 1)[1].strip().strip('"')
                    current["name"] = val
                elif ":" in line and current:
                    k, v = line.split(":", 1)
                    k = k.strip()
                    v = v.strip().strip('"').split("#")[0].strip()
                    if v.isdigit():
                        v = int(v)
                    current[k] = v
            if current:
                devices.append(current)
        return {"devices": devices}


def print_ip_scheme():
    calc = IPCalculator()
    print("\n" + "=" * 80)
    print(" 🚀 AUTOMATED IP & ROUTING PARAMETERS SCHEME (PTX10001-36MR Fabric)")
    print("=" * 80)

    # 1. Router ID Parameters
    print("\n[1] Router Loopback, NET, and SRGB Allocation:")
    print(f"{'Router ID':<12} {'Loopback IPv4':<16} {'BGP Router-ID':<15} {'ISO NET':<32} {'SR Label'}")
    print("-" * 88)
    for r_id in range(1, 5):
        p = calc.get_router_parameters(r_id)
        print(f"Router {p.router_id:<5} {p.loopback_ip:<16} {p.bgp_router_id:<15} {p.iso_net:<32} {p.sr_label}")

    # 2. P2P Links
    links_sample = [
        (1, 2, 1, "R1 ↔ R2 (1st link)"),
        (1, 2, 2, "R1 ↔ R2 (2nd link)"),
        (1, 4, 1, "R1 ↔ R4 (1st link)"),
        (2, 3, 1, "R2 ↔ R3 (1st link)"),
        (2, 4, 1, "R2 ↔ R4 (1st link)"),
        (2, 4, 2, "R2 ↔ R4 (2nd link)"),
        (3, 4, 1, "R3 ↔ R4 (1st link)"),
        (3, 4, 2, "R3 ↔ R4 (2nd link)"),
    ]

    print("\n[2] Point-to-Point /30 Subnet Allocation:")
    print(f"{'Link Description':<25} {'Subnet (/30)':<18} {'Local Host (.1)':<20} {'Remote Host (.2)'}")
    print("-" * 88)
    for r1, r2, idx, desc in links_sample:
        p2p = calc.generate_p2p_ip(r1, r2, idx)
        print(f"{desc:<25} {p2p.subnet:<18} {p2p.local_ip:<20} {p2p.remote_ip}")
    print("=" * 80 + "\n")


def print_inventory():
    inv = load_inventory()
    print("\n" + "=" * 80)
    print(" 📋 INVENTORY DEVICES")
    print("=" * 80)
    print(f"{'Hostname':<18} {'OS':<12} {'Management IP':<18} {'Interface':<24} {'Router ID'}")
    print("-" * 88)
    for dev in inv.get("devices", []):
        name = dev.get("name", "")
        os_type = dev.get("os", "")
        ip = dev.get("mgmt_ip", "")
        iface = dev.get("mgmt_interface", "")
        r_id = dev.get("router_id", "")
        print(f"{name:<18} {os_type:<12} {ip:<18} {iface:<24} {r_id}")
    print("=" * 80 + "\n")


def generate_router_config(router_id: int):
    calc = IPCalculator()
    gen = ConfigGenerator()

    # Pre-defined topology mapping matching lab
    topology_links = {
        1: [
            {"local_port": "et-0/0/8", "local_ip": calc.generate_p2p_ip(1, 2, 1).local_ip, "remote_name": "PT10K-36MR-2", "remote_port": "et-0/0/8"},
            {"local_port": "et-0/0/10", "local_ip": calc.generate_p2p_ip(1, 2, 2).local_ip, "remote_name": "PT10K-36MR-2", "remote_port": "et-0/0/10"},
            {"local_port": "et-0/2/0", "local_ip": calc.generate_p2p_ip(1, 4, 1).local_ip, "remote_name": "PT10K-36MR-4", "remote_port": "et-0/2/0"},
        ],
        2: [
            {"local_port": "et-0/0/8", "local_ip": calc.generate_p2p_ip(1, 2, 1).remote_ip, "remote_name": "PT10K-36MR-1", "remote_port": "et-0/0/8"},
            {"local_port": "et-0/0/10", "local_ip": calc.generate_p2p_ip(1, 2, 2).remote_ip, "remote_name": "PT10K-36MR-1", "remote_port": "et-0/0/10"},
            {"local_port": "et-0/2/0", "local_ip": calc.generate_p2p_ip(2, 3, 1).local_ip, "remote_name": "PT10K-36MR-3", "remote_port": "et-0/2/0"},
            {"local_port": "et-0/1/8", "local_ip": calc.generate_p2p_ip(2, 4, 1).local_ip, "remote_name": "PT10K-36MR-4", "remote_port": "et-0/1/8"},
            {"local_port": "et-0/1/10", "local_ip": calc.generate_p2p_ip(2, 4, 2).local_ip, "remote_name": "PT10K-36MR-4", "remote_port": "et-0/1/10"},
        ],
        3: [
            {"local_port": "et-0/2/0", "local_ip": calc.generate_p2p_ip(2, 3, 1).remote_ip, "remote_name": "PT10K-36MR-2", "remote_port": "et-0/2/0"},
            {"local_port": "et-0/0/8", "local_ip": calc.generate_p2p_ip(3, 4, 1).local_ip, "remote_name": "PT10K-36MR-4", "remote_port": "et-0/0/8"},
            {"local_port": "et-0/0/10", "local_ip": calc.generate_p2p_ip(3, 4, 2).local_ip, "remote_name": "PT10K-36MR-4", "remote_port": "et-0/0/10"},
        ],
        4: [
            {"local_port": "et-0/2/0", "local_ip": calc.generate_p2p_ip(1, 4, 1).remote_ip, "remote_name": "PT10K-36MR-1", "remote_port": "et-0/2/0"},
            {"local_port": "et-0/1/8", "local_ip": calc.generate_p2p_ip(2, 4, 1).remote_ip, "remote_name": "PT10K-36MR-2", "remote_port": "et-0/1/8"},
            {"local_port": "et-0/1/10", "local_ip": calc.generate_p2p_ip(2, 4, 2).remote_ip, "remote_name": "PT10K-36MR-2", "remote_port": "et-0/1/10"},
            {"local_port": "et-0/0/8", "local_ip": calc.generate_p2p_ip(3, 4, 1).remote_ip, "remote_name": "PT10K-36MR-3", "remote_port": "et-0/0/8"},
            {"local_port": "et-0/0/10", "local_ip": calc.generate_p2p_ip(3, 4, 2).remote_ip, "remote_name": "PT10K-36MR-3", "remote_port": "et-0/0/10"},
        ],
    }

    router_params = calc.get_router_parameters(router_id)
    peer_ids = [i for i in [1, 2, 3, 4] if i != router_id]
    peers = [calc.get_router_parameters(pid) for pid in peer_ids]
    links = topology_links.get(router_id, [])

    full_cfg = gen.generate_full_config(router_params, links, peers)
    print("\n" + "=" * 80)
    print(f" ⚙️ GENERATED JUNOS CONFIGURATION FOR ROUTER {router_id}")
    print("=" * 80)
    print(full_cfg)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print_ip_scheme()
        print_inventory()
        print("💡 Hint: Run `python3 main.py generate 1` to preview Junos configuration for Router 1.")
    elif sys.argv[1] == "ip-scheme":
        print_ip_scheme()
    elif sys.argv[1] == "inventory":
        print_inventory()
    elif sys.argv[1] == "generate":
        rid = int(sys.argv[2]) if len(sys.argv) > 2 else 1
        generate_router_config(rid)
    else:
        print(f"Unknown command: {sys.argv[1]}")
