"""
Configuration Generator Module
Renders Junos configuration snippets using Jinja2 templates (with standard string fallback).
"""

import os
from typing import Dict, Any, List
from src.ip_calculator import RouterParameters


class ConfigGenerator:
    """
    Renders Junos configurations for Base Interface, Underlay (IS-IS/SR), and Overlay (EVPN).
    """

    def __init__(self, template_dir: str = "templates"):
        self.template_dir = template_dir
        try:
            from jinja2 import Environment, FileSystemLoader
            self.env = Environment(
                loader=FileSystemLoader(template_dir),
                trim_blocks=True,
                lstrip_blocks=True,
            )
            self._use_jinja = True
        except ImportError:
            self._use_jinja = False

    def render_base_interfaces(
        self,
        router: RouterParameters,
        links: List[Dict[str, Any]],
        autonomous_system: int = 65000,
    ) -> str:
        if self._use_jinja:
            template = self.env.get_template("base_interface.j2")
            return template.render(
                router=router,
                links=links,
                autonomous_system=autonomous_system,
            )

        # Fallback string template if jinja2 is not yet installed
        lines = [
            f"# 1. Router ID & Autonomous System",
            f"set routing-options router-id {router.bgp_router_id}",
            f"set routing-options autonomous-system {autonomous_system}",
            f"",
            f"# 2. Loopback Interface (IPv4 & ISO NET)",
            f"set interfaces lo0 unit 0 family inet address {router.loopback_ip}",
            f"set interfaces lo0 unit 0 family iso address {router.iso_net}",
            f"",
            f"# 3. Data Interfaces",
        ]
        for link in links:
            port = link["local_port"]
            r_name = link["remote_name"]
            r_port = link["remote_port"]
            ip = link["local_ip"]
            lines.append(f'set interfaces {port} description "to {r_name} {r_port}"')
            lines.append(f'set interfaces {port} unit 0 family inet address {ip}')
            lines.append(f'set interfaces {port} unit 0 family iso')
            lines.append(f'set interfaces {port} unit 0 family mpls')

        lines.extend([
            f"",
            f"# 4. MPLS Protocols",
            f"set protocols mpls label-range static-label-range 1000000 1040000",
            f"set protocols mpls interface lo0.0",
        ])
        for link in links:
            lines.append(f"set protocols mpls interface {link['local_port']}.0")

        return "\n".join(lines)

    def render_underlay_isis(
        self,
        router: RouterParameters,
        links: List[Dict[str, Any]],
        srgb_start: int = 580000,
        srgb_range: int = 10000,
    ) -> str:
        if self._use_jinja:
            template = self.env.get_template("underlay_isis_sr.j2")
            return template.render(
                router=router,
                links=links,
                srgb_start=srgb_start,
                srgb_range=srgb_range,
            )

        lines = [
            f"# Underlay: IS-IS Level-2 & Segment Routing",
            f"set protocols isis level 2 wide-metrics-only",
            f"set protocols isis interface lo0.0 passive",
        ]
        for link in links:
            lines.append(f"set protocols isis interface {link['local_port']}.0 point-to-point")
        lines.extend([
            f"set protocols isis source-packet-routing srgb start-label {srgb_start} index-range {srgb_range}",
            f"set protocols isis source-packet-routing node-segment ipv4-index {router.sr_node_index}",
        ])
        return "\n".join(lines)

    def render_overlay_evpn(
        self,
        router: RouterParameters,
        peers: List[RouterParameters],
    ) -> str:
        if self._use_jinja:
            template = self.env.get_template("overlay_evpn.j2")
            return template.render(
                router=router,
                peers=peers,
            )

        lines = [
            f"# Overlay: iBGP Full Mesh with EVPN Signaling",
            f"set protocols bgp group IBGP-EVPN type internal",
            f"set protocols bgp group IBGP-EVPN local-address {router.bgp_router_id}",
            f"set protocols bgp group IBGP-EVPN family evpn signaling",
        ]
        for peer in peers:
            lines.append(f"set protocols bgp group IBGP-EVPN neighbor {peer.bgp_router_id}")
        return "\n".join(lines)

    def generate_full_config(
        self,
        router: RouterParameters,
        links: List[Dict[str, Any]],
        peers: List[RouterParameters],
        autonomous_system: int = 65000,
    ) -> str:
        base = self.render_base_interfaces(router, links, autonomous_system)
        underlay = self.render_underlay_isis(router, links)
        overlay = self.render_overlay_evpn(router, peers)
        return f"{base}\n\n{underlay}\n\n{overlay}\n"
