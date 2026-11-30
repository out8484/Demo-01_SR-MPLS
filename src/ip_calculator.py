"""
IP Calculator Module

Implements the deterministic rule-based IP addressing and routing parameter scheme:
  - Format: 100.<Link_Index>.<Router_Pair>.<Host_ID>/30
  - Loopback IPv4: 1.0.0.<Router_ID>/32
  - BGP Router-ID: 1.0.0.<Router_ID>
  - ISO NET (IS-IS): 49.0000.0010.0000.000<Router_ID>.00
  - SRGB Start: 580000, Node Index: <Router_ID> -> SR Label: 580000 + Node_Index
"""

from dataclasses import dataclass
from typing import Dict, Tuple, Optional


@dataclass
class LinkAddressing:
    local_id: int
    remote_id: int
    link_index: int
    subnet: str
    local_ip: str
    remote_ip: str
    pair: str


@dataclass
class RouterParameters:
    router_id: int
    loopback_ip: str
    bgp_router_id: str
    iso_net: str
    sr_node_index: int
    sr_label: int


class IPCalculator:
    """
    Deterministically computes P2P /30 subnets and routing identifiers based on Router IDs.
    """

    def __init__(self, fabric_prefix: int = 100, srgb_start: int = 580000):
        self.fabric_prefix = fabric_prefix
        self.srgb_start = srgb_start

    def generate_p2p_ip(
        self, local_id: int, remote_id: int, link_index: int = 1
    ) -> LinkAddressing:
        """
        Calculates P2P /30 subnet and IP addresses between two routers.

        Formula:
          Pair = min(R1, R2) * 10 + max(R1, R2)
          Subnet = 100.<link_index>.<pair>.0/30
          Smaller ID gets .1, Larger ID gets .2
        """
        if local_id == remote_id:
            raise ValueError(f"Local and Remote Router ID cannot be identical ({local_id})")

        min_id = min(local_id, remote_id)
        max_id = max(local_id, remote_id)
        pair = f"{min_id}{max_id}"

        local_host = 1 if local_id < remote_id else 2
        remote_host = 2 if local_id < remote_id else 1

        subnet = f"{self.fabric_prefix}.{link_index}.{pair}.0/30"
        local_ip = f"{self.fabric_prefix}.{link_index}.{pair}.{local_host}/30"
        remote_ip = f"{self.fabric_prefix}.{link_index}.{pair}.{remote_host}/30"

        return LinkAddressing(
            local_id=local_id,
            remote_id=remote_id,
            link_index=link_index,
            subnet=subnet,
            local_ip=local_ip,
            remote_ip=remote_ip,
            pair=pair,
        )

    def get_router_parameters(self, router_id: int) -> RouterParameters:
        """
        Derives Loopback IPv4, BGP Router-ID, ISO NET, and Segment Routing label for a router.
        """
        loopback_ip = f"1.0.0.{router_id}/32"
        bgp_router_id = f"1.0.0.{router_id}"
        # Format 4-digit ID: e.g. 1 -> 0001
        formatted_id = f"{router_id:04d}"
        iso_net = f"49.0000.0010.0000.{formatted_id}.00"
        sr_node_index = router_id
        sr_label = self.srgb_start + router_id

        return RouterParameters(
            router_id=router_id,
            loopback_ip=loopback_ip,
            bgp_router_id=bgp_router_id,
            iso_net=iso_net,
            sr_node_index=sr_node_index,
            sr_label=sr_label,
        )


# Convenience top-level functions
def generate_p2p_ip(local_id: int, remote_id: int, link_index: int = 1) -> Tuple[str, str]:
    """Helper returning (local_ip, remote_ip)"""
    calc = IPCalculator()
    res = calc.generate_p2p_ip(local_id, remote_id, link_index)
    return res.local_ip, res.remote_ip


def get_router_params(router_id: int) -> RouterParameters:
    """Helper returning RouterParameters"""
    calc = IPCalculator()
    return calc.get_router_parameters(router_id)
