"""
Data Models for Devices, Interfaces, Links, and Topology
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class DeviceConfig(BaseModel):
    name: str
    os: str
    mgmt_ip: str
    mgmt_interface: str
    routing_instance: str
    router_id: int
    username: str = "root"
    password: Optional[str] = None
    role: Optional[str] = "leaf_or_spine"


class InventoryDefaults(BaseModel):
    gateway: str = "10.132.68.1"
    netmask: str = "255.255.255.0"
    credentials: Dict[str, str] = Field(default_factory=dict)


class Inventory(BaseModel):
    defaults: InventoryDefaults
    devices: List[DeviceConfig]


class DiscoveredNeighbor(BaseModel):
    local_device: str
    local_interface: str
    remote_device: str
    remote_interface: str
    remote_chassis_id: Optional[str] = None


class TopologyLink(BaseModel):
    link_id: str
    device_a: str
    port_a: str
    ip_a: str
    device_b: str
    port_b: str
    ip_b: str
    subnet: str
    link_index: int = 1
