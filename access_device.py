#!/usr/bin/env python3
"""
Local Topology Studio & Live Device Backend Server
===================================================
Provides:
  1. Static HTTP serving for Service_Topology_v*.html & Network_Topology_Studio_v*.html
  2. Live device Show Command execution (/api/show) via Netmiko / PyEZ
  3. Live device Configuration review (show | compare) & Commit (/api/config)
  4. Semantic Versioned File Saving (/api/save-version) into the workspace directory

Usage:
  python3 access_device.py [--port 8080]
"""

import argparse
import json
import mimetypes
import os
import re
import sys
import traceback
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

import yaml

BASE_DIR = Path(__file__).resolve().parent
INVENTORY_PATH = BASE_DIR / "inventory" / "devices.yaml"
VERSIONS_LOG = BASE_DIR / "VERSIONS.md"


def load_inventory():
    """Load device inventory and credentials from inventory/devices.yaml."""
    if not INVENTORY_PATH.exists():
        return {"defaults": {}, "devices": []}
    with open(INVENTORY_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {"defaults": {}, "devices": []}


def _load_env_password() -> str:
    """Read DEVICE_PASSWORD from environment or local .env file."""
    env_pw = os.environ.get("DEVICE_PASSWORD", "").strip()
    if env_pw:
        return env_pw
    env_file = BASE_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("DEVICE_PASSWORD="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def find_device_by_target(device_name: str = "", mgmt_ip: str = ""):
    """Resolve device dictionary from inventory by hostname or management IP."""
    inv = load_inventory()
    defaults = inv.get("defaults", {})
    default_pw = defaults.get("credentials", {}).get("default_password", "") or _load_env_password()
    junos_user = defaults.get("credentials", {}).get("junos_username", "root")
    comware_user = defaults.get("credentials", {}).get("comware_username", "jun")

    for dev in inv.get("devices", []):
        if (mgmt_ip and dev.get("mgmt_ip") == mgmt_ip) or (
            device_name and dev.get("name") == device_name
        ):
            resolved = dict(dev)
            os_type = resolved.get("os", "junos").lower()
            if not resolved.get("username"):
                resolved["username"] = (
                    comware_user if os_type in ("comware", "h3c") else junos_user
                )
            if not resolved.get("password"):
                resolved["password"] = default_pw
            return resolved

    # Fallback if target IP is passed directly for a newly added device
    if mgmt_ip:
        return {
            "name": device_name or mgmt_ip,
            "mgmt_ip": mgmt_ip,
            "os": "junos",
            "username": junos_user,
            "password": default_pw,
        }
    return None


def run_show_command(device_info: dict, command: str) -> dict:
    """Execute operational show/display/ping command on target network device."""
    from src.connector import DeviceConnector

    os_type = device_info.get("os", "").lower()
    cmd = command.strip()
    if not cmd:
        return {"ok": False, "error": "실행할 명령어가 비어 있습니다."}

    # Connect via Netmiko SSH for fast raw CLI output
    conn = None
    try:
        conn = DeviceConnector.get_netmiko_connection(device_info)
        if os_type in ("junos", "junos-evo"):
            # Ensure Junos prompt is in operational CLI mode (not shell)
            output = conn.send_command(cmd, read_timeout=30)
        else:
            # Comware: disable paging if needed
            conn.send_command("screen-length disable", read_timeout=10)
            output = conn.send_command(cmd, read_timeout=30)
        return {
            "ok": True,
            "device": device_info.get("name"),
            "mgmt_ip": device_info.get("mgmt_ip"),
            "command": cmd,
            "output": output,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
    except Exception as exc:
        return {
            "ok": False,
            "device": device_info.get("name"),
            "mgmt_ip": device_info.get("mgmt_ip"),
            "command": cmd,
            "error": str(exc),
            "trace": traceback.format_exc(),
        }
    finally:
        if conn:
            try:
                conn.disconnect()
            except Exception:
                pass


def run_config_commands(device_info: dict, commands_text: str, action: str = "check") -> dict:
    """
    Review or apply configuration changes on target device.
    action:
      - 'check': load set commands, inspect diff (show | compare), run commit check, rollback 0
      - 'commit': load set commands, run show | compare, commit and-quit
    """
    from src.connector import DeviceConnector

    os_type = device_info.get("os", "").lower()
    lines = [
        ln.strip()
        for ln in commands_text.splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    if not lines:
        return {"ok": False, "error": "설정 명령어가 비어 있습니다."}

    # Junos / Junos-EVO via PyEZ Config (preferred for atomic compare/check/commit)
    if os_type in ("junos", "junos-evo"):
        dev = None
        try:
            from jnpr.junos.utils.config import Config

            dev = DeviceConnector.get_junos_pyez_connection(
                host=device_info["mgmt_ip"],
                user=device_info["username"],
                password=device_info["password"],
            )
            with Config(dev, mode="private") as cu:
                cu.load("\n".join(lines), format="set")
                diff_text = cu.diff() or "(변경 사항 없음 / No Diff)"
                if action == "check":
                    check_ok = cu.commit_check()
                    cu.rollback()
                    return {
                        "ok": True,
                        "action": "check",
                        "device": device_info.get("name"),
                        "diff": diff_text,
                        "output": f"[Commit Check: {'PASS' if check_ok else 'FAIL'}]\n\n[show | compare 결과]\n{diff_text}\n\n* check 모드이므로 자동 rollback 되었습니다.",
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    }
                elif action == "commit":
                    cu.commit_check()
                    cu.commit(comment="Applied via Topology Studio Web UI")
                    return {
                        "ok": True,
                        "action": "commit",
                        "device": device_info.get("name"),
                        "diff": diff_text,
                        "output": f"[Commit 성공!]\n\n[적용된 변경 사항 (show | compare)]\n{diff_text}",
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    }
                else:
                    cu.rollback()
                    return {"ok": False, "error": f"지원하지 않는 action: {action}"}
        except Exception as pyez_err:
            # Fallback to Netmiko CLI config mode if NETCONF is unavailable
            conn = None
            try:
                conn = DeviceConnector.get_netmiko_connection(device_info)
                conn.config_mode()
                out_parts = []
                for cmd in lines:
                    out_parts.append(conn.send_command_timing(cmd))
                diff_out = conn.send_command_timing("show | compare")
                if action == "check":
                    chk = conn.send_command_timing("commit check")
                    conn.send_command_timing("rollback 0")
                    conn.exit_config_mode()
                    return {
                        "ok": True,
                        "action": "check",
                        "device": device_info.get("name"),
                        "diff": diff_out,
                        "output": f"[CLI Commit Check]\n{chk}\n\n[show | compare]\n{diff_out}",
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    }
                elif action == "commit":
                    res = conn.commit(and_quit=True)
                    return {
                        "ok": True,
                        "action": "commit",
                        "device": device_info.get("name"),
                        "diff": diff_out,
                        "output": f"[CLI Commit 성공]\n{res}\n\n[적용된 변경 사항]\n{diff_out}",
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    }
            except Exception as cli_err:
                return {
                    "ok": False,
                    "error": f"PyEZ 오류: {pyez_err} / CLI 오류: {cli_err}",
                }
            finally:
                if conn:
                    try:
                        conn.disconnect()
                    except Exception:
                        pass
        finally:
            if dev:
                try:
                    dev.close()
                except Exception:
                    pass

    # Comware (HPE 5710) via Netmiko
    elif os_type in ("comware", "h3c"):
        conn = None
        try:
            conn = DeviceConnector.get_netmiko_connection(device_info)
            if action == "check":
                return {
                    "ok": True,
                    "action": "check",
                    "device": device_info.get("name"),
                    "diff": "\n".join(lines),
                    "output": "[Comware Pre-Check Preview]\nComware 장비는 system-view 진입 시 즉시 반영되므로 적용 전 명령을 검토하세요:\n\n"
                    + "\n".join(lines),
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                }
            elif action == "commit":
                out = conn.send_config_set(lines)
                save_out = conn.save_config()
                return {
                    "ok": True,
                    "action": "commit",
                    "device": device_info.get("name"),
                    "diff": "\n".join(lines),
                    "output": f"[Comware 설정 및 저장 완료]\n{out}\n{save_out}",
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                }
        except Exception as exc:
            return {"ok": False, "error": str(exc)}
        finally:
            if conn:
                try:
                    conn.disconnect()
                except Exception:
                    pass

    return {"ok": False, "error": f"지원하지 않는 OS: {os_type}"}


def append_version_log(filename: str, version: str, bump_type: str, note: str):
    """Append semantic version update entry to VERSIONS.md."""
    header_needed = not VERSIONS_LOG.exists()
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(VERSIONS_LOG, "a", encoding="utf-8") as f:
        if header_needed:
            f.write("# Topology Version History\n\n")
            f.write("| Timestamp | File | Version | Type | Change Summary |\n")
            f.write("| :--- | :--- | :---: | :---: | :--- |\n")
        safe_note = note.replace("\n", " ").replace("|", "/")
        f.write(f"| {ts} | `{filename}` | **{version}** | `{bump_type}` | {safe_note} |\n")


class TopologyRequestHandler(BaseHTTPRequestHandler):
    """HTTP Request Handler for Topology UI + Live Network APIs."""

    def _send_json(self, status: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        req_path = unquote(parsed.path)

        if req_path == "/api/health":
            inv = load_inventory()
            return self._send_json(
                200,
                {
                    "ok": True,
                    "service": "Topology Studio Live Backend",
                    "devices_count": len(inv.get("devices", [])),
                    "workspace": str(BASE_DIR),
                },
            )

        if req_path == "/" or req_path == "":
            req_path = "/Service_Topology_대시보드_v1.0.html"

        # Prevent path traversal outside BASE_DIR
        target = (BASE_DIR / req_path.lstrip("/")).resolve()
        if not str(target).startswith(str(BASE_DIR)) or not target.is_file():
            self.send_error(404, f"File not found: {req_path}")
            return

        mime, _ = mimetypes.guess_type(str(target))
        content = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", f"{mime or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        parsed = urlparse(self.path)
        req_path = parsed.path
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            return self._send_json(400, {"ok": False, "error": "Invalid JSON body"})

        if req_path == "/api/show":
            dev = find_device_by_target(
                device_name=data.get("device", ""), mgmt_ip=data.get("mgmt_ip", "")
            )
            if not dev:
                return self._send_json(404, {"ok": False, "error": "장비 정보를 inventory에서 찾을 수 없습니다."})
            result = run_show_command(dev, data.get("command", ""))
            return self._send_json(200 if result.get("ok") else 500, result)

        elif req_path == "/api/config":
            dev = find_device_by_target(
                device_name=data.get("device", ""), mgmt_ip=data.get("mgmt_ip", "")
            )
            if not dev:
                return self._send_json(404, {"ok": False, "error": "장비 정보를 inventory에서 찾을 수 없습니다."})
            result = run_config_commands(
                dev, data.get("commands", ""), action=data.get("action", "check")
            )
            return self._send_json(200 if result.get("ok") else 500, result)

        elif req_path == "/api/save-version":
            filename = data.get("filename", "")
            html_content = data.get("html", "")
            version = data.get("version", "v1.1")
            bump_type = data.get("bump_type", "MINOR")
            note = data.get("note", "Updated via Web UI")

            # Strict filename sanitization: allow Unicode letters/digits/_/- with _vX.Y.html
            if not re.match(r"^[\w\-]+_v\d+\.\d+\.html$", filename):
                return self._send_json(400, {"ok": False, "error": f"허용되지 않는 파일명 형식: {filename}"})

            out_path = (BASE_DIR / filename).resolve()
            if out_path.parent != BASE_DIR:
                return self._send_json(403, {"ok": False, "error": "Invalid target path"})

            out_path.write_text(html_content, encoding="utf-8")
            append_version_log(filename, version, bump_type, note)
            return self._send_json(
                200,
                {
                    "ok": True,
                    "saved_path": str(out_path),
                    "filename": filename,
                    "version": version,
                },
            )

        return self._send_json(404, {"ok": False, "error": "Unknown API endpoint"})

    def log_message(self, format, *args):
        sys.stderr.write(f"[{datetime.now().strftime('%H:%M:%S')}] {format % args}\n")


def main():
    parser = argparse.ArgumentParser(description="Topology Studio Live Backend Server")
    parser.add_argument("--host", default="127.0.0.1", help="Bind address (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8080, help="HTTP port (default: 8080)")
    args = parser.parse_args()

    # Ensure workspace root is in sys.path for src.connector imports
    if str(BASE_DIR) not in sys.path:
        sys.path.insert(0, str(BASE_DIR))

    server = ThreadingHTTPServer((args.host, args.port), TopologyRequestHandler)
    print("=" * 72)
    print(" 🌐 Network Topology Studio & Service Topology Live Backend")
    print("=" * 72)
    print(f" * 대시보드형 구성도 : http://{args.host}:{args.port}/Service_Topology_대시보드_v1.0.html")
    print(f" * 편집형 스튜디오   : http://{args.host}:{args.port}/Network_Topology_Studio_v1.0.html")
    print(" * Live APIs         : /api/health, /api/show, /api/config, /api/save-version")
    print(" * 종료하려면 Ctrl+C를 누르세요.")
    print("=" * 72)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n서버를 종료합니다.")
        server.shutdown()


if __name__ == "__main__":
    main()
