"""
Device Connector Module

Provides unified connection handling across heterogeneous Network Operating Systems:
  - Junos / Junos-EVO (NETCONF via PyEZ, or CLI via Netmiko)
  - HPE / H3C Comware 7 (SSH CLI via Netmiko)
"""

import sys
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger("Configurator.Connector")


class DeviceConnector:
    """
    Factory for managing device connections based on OS type and protocol.
    """

    @staticmethod
    def get_junos_pyez_connection(host: str, user: str, password: str, port: int = 830):
        """
        Connects via NETCONF (PyEZ) for Junos / Junos Evolved devices.
        """
        try:
            from jnpr.junos import Device
        except ImportError:
            raise ImportError(
                "junos-eznc package is required for PyEZ connections. "
                "Run `pip install junos-eznc`"
            )

        dev = Device(host=host, user=user, passwd=password, port=port)
        dev.open()
        return dev

    @staticmethod
    def get_netmiko_connection(
        device_info: Dict[str, Any], password: Optional[str] = None
    ):
        """
        Connects via Netmiko SSH for CLI interactions (Comware or Junos fallback).
        """
        try:
            from netmiko import ConnectHandler
        except ImportError:
            raise ImportError(
                "netmiko package is required for SSH connections. "
                "Run `pip install netmiko`"
            )

        os_type = device_info.get("os", "").lower()
        host = device_info.get("mgmt_ip")
        user = device_info.get("username")
        pwd = password or device_info.get("password")

        device_type_map = {
            "junos": "juniper_junos",
            "junos-evo": "juniper_junos",
            "comware": "hp_comware",
            "h3c": "hp_comware",
        }

        netmiko_type = device_type_map.get(os_type)
        if not netmiko_type:
            raise ValueError(f"Unsupported OS type for Netmiko: {os_type}")

        params = {
            "device_type": netmiko_type,
            "host": host,
            "username": user,
            "password": pwd,
            "fast_cli": False,
        }

        conn = ConnectHandler(**params)
        return conn

    @classmethod
    def connect(cls, device_info: Dict[str, Any], password: Optional[str] = None, use_netconf: bool = True):
        """
        Smart dispatcher: Selects PyEZ for Junos if use_netconf is True, otherwise Netmiko.
        Always uses Netmiko for Comware.
        """
        os_type = device_info.get("os", "").lower()
        host = device_info.get("mgmt_ip")
        user = device_info.get("username", "root" if "junos" in os_type else "jun")
        pwd = password or device_info.get("password")

        if os_type in ["junos", "junos-evo"]:
            if use_netconf:
                try:
                    logger.info(f"Connecting to {host} ({os_type}) via NETCONF (PyEZ)...")
                    return cls.get_junos_pyez_connection(host=host, user=user, password=pwd)
                except Exception as e:
                    logger.warning(f"NETCONF connection failed to {host} ({e}). Falling back to Netmiko SSH...")

            return cls.get_netmiko_connection(device_info, pwd)

        elif os_type in ["comware", "h3c"]:
            logger.info(f"Connecting to {host} ({os_type}) via Netmiko SSH...")
            return cls.get_netmiko_connection(device_info, pwd)

        else:
            raise ValueError(f"Unsupported OS type: {os_type}")
