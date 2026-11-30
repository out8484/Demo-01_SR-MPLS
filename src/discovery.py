"""
Topology and Hardware Discovery Module
Collects LLDP neighbors and optics transceiver data across Junos and Comware devices.
"""

import re
import logging
from typing import List, Dict, Any, Optional
from src.models import DiscoveredNeighbor

logger = logging.getLogger("Configurator.Discovery")


class TopologyDiscovery:
    """
    Parses LLDP neighbors to map physical cabling between routers and switches.
    """

    @staticmethod
    def parse_junos_lldp_text(output: str, local_hostname: str) -> List[DiscoveredNeighbor]:
        """
        Parses `show lldp neighbors` CLI output from Junos OS.
        """
        neighbors = []
        lines = output.strip().splitlines()
        
        # Example format:
        # Local Interface  Parent Interface  Chassis Id         Port info   System Name
        # et-0/0/8         -                 d0:81:c5:4f:2c:0a  et-0/0/8    PT10K-36MR-2
        pattern = re.compile(
            r"^(\S+)\s+(\S+|-)\s+([0-9a-fA-F:]{17})\s+(\S+)\s+(\S+)"
        )
        
        for line in lines:
            line = line.strip()
            match = pattern.match(line)
            if match:
                local_if, _, chassis_id, remote_if, remote_name = match.groups()
                # Exclude management interface neighbors (like TOR switches)
                if not local_if.startswith("re0:mgmt") and not local_if.startswith("em0"):
                    neighbors.append(
                        DiscoveredNeighbor(
                            local_device=local_hostname,
                            local_interface=local_if,
                            remote_device=remote_name,
                            remote_interface=remote_if,
                            remote_chassis_id=chassis_id,
                        )
                    )
        return neighbors

    @staticmethod
    def parse_comware_lldp_text(output: str, local_hostname: str) -> List[DiscoveredNeighbor]:
        """
        Parses `display lldp neighbor-information list` CLI output from Comware.
        """
        neighbors = []
        lines = output.strip().splitlines()
        
        # Example format:
        # Local Interface Chassis ID      Port ID                    System Name          
        # FGE1/0/29       e0f6-2d9b-01b6  et-0/2/11                  PT10K-36MR-1
        pattern = re.compile(
            r"^(\S+)\s+([0-9a-fA-F\-]{14})\s+(\S+)\s+(\S+)"
        )
        
        for line in lines:
            line = line.strip()
            match = pattern.match(line)
            if match:
                local_if, chassis_id, remote_if, remote_name = match.groups()
                if not local_if.startswith("MGE"):
                    neighbors.append(
                        DiscoveredNeighbor(
                            local_device=local_hostname,
                            local_interface=local_if,
                            remote_device=remote_name,
                            remote_interface=remote_if,
                            remote_chassis_id=chassis_id,
                        )
                    )
        return neighbors
