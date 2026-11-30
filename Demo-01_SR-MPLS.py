"""
Demo-01_SR-MPLS · DC Fabric & EVPN-VPWS E-Line Interactive Demo Portal
======================================================================
Streamlit web application showcasing:
  1. Service_Topology_대시보드_v1.0.html (Face-to-Face PTX Dashboard + Demo/Live CLI & Config)
  2. Network_Topology_Studio_v1.0.html (Interactive Topology Editor & Neighbor Isolation)
  3. E-Line (EVPN-VPWS over SR-MPLS) Control/Data Plane Verification Guide
  4. Automated SR-MPLS / EVPN Configuration Generator (IP Calculator + Jinja2)
  5. Device Inventory, Topology Docs & Semantic Version History
"""

from pathlib import Path
import json
import yaml
import streamlit as st
import streamlit.components.v1 as components

from src.ip_calculator import IPCalculator
from src.generator import ConfigGenerator

BASE_DIR = Path(__file__).resolve().parent

st.set_page_config(
    page_title="Demo-01 · SR-MPLS & EVPN-VPWS Topology Studio",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Custom sleek dark header/padding CSS
st.markdown(
    """
    <style>
      .block-container {
        padding-top: 2.6rem;
        padding-bottom: 1rem;
        padding-left: 1.5rem;
        padding-right: 1.5rem;
        max-width: 100%;
      }
      header[data-testid="stHeader"] {
        background: rgba(11, 15, 25, 0.85);
      }
      .demo-badge {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 700;
        background: rgba(56, 189, 248, 0.16);
        color: #38bdf8;
        border: 1px solid rgba(56, 189, 248, 0.45);
      }
      .kpi-box {
        background: #111827;
        border: 1px solid #2e3c56;
        border-radius: 10px;
        padding: 10px 14px;
      }
      .kpi-label { font-size: 11.5px; color: #94a3b8; }
      .kpi-val { font-size: 16.5px; font-weight: 800; color: #f8fafc; margin-top: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    </style>
    """,
    unsafe_allow_html=True,
)


# --- Captured Real Lab Outputs for Seamless Cloud Customer Demo Mode ---
DEMO_CLI_RESPONSES = {
    "PT10K-36MR-1": {
        "show evpn vpws-instance": """Instance: EVPN-VPWS-101, Instance type: EVPN VPWS, Encapsulation type: MPLS
  Route Distinguisher: 1.0.0.1:101
  Number of local interfaces: 1 (1 up)

    Interface name  ESI                            Mode             Role       Status     Pseudowire  Control-Word  Flow-Label-Tx  Flow-Label-Rx
    et-0/0/0.0      00:00:00:00:00:00:00:00:00:00  single-homed     Primary    Up         CCC-Up      Yes           No             No
      Local SID: 11  Advertised Label: 26
      Remote SID: 21
        PE addr        ESI                            Label  End.Dx2 SID  Mode             Role       TS                       Status
        1.0.0.3        00:00:00:00:00:00:00:00:00:00  27                  single-homed     Primary    2026-11-16 09:50:06.281  Resolved
  Number of protect interfaces: 0""",
        "show route table mpls.0": """mpls.0: 26 destinations, 26 routes (26 active, 0 holddown, 0 hidden)
+ = Active Route, - = Last Active, * = Both

26                 *[EVPN/7] 01:12:45
                    >  via et-0/0/0.0, Pop
580003             *[L-ISIS/14] 4d 18:57:38, metric 20
                       to 100.1.12.2 via et-0/0/8.0, Swap 580003
                       to 100.2.12.2 via et-0/0/10.0, Swap 580003
                    >  to 100.1.14.2 via et-0/2/0.0, Swap 580003
et-0/0/0.0         *[EVPN/7] 01:12:45, route-type Egress
                       to 100.1.12.2 via et-0/0/8.0, Push 27, Push 580003(top) Offset: 252
                       to 100.2.12.2 via et-0/0/10.0, Push 27, Push 580003(top) Offset: 252
                    >  to 100.1.14.2 via et-0/2/0.0, Push 27, Push 580003(top) Offset: 252""",
        "show route table inet.3": """inet.3: 12 destinations, 12 routes (12 active, 0 holddown, 0 hidden)
+ = Active Route, - = Last Active, * = Both

1.0.0.2/32         *[L-ISIS/14] 4d 18:57:38, metric 10
                    >  to 100.1.12.2 via et-0/0/8.0
                       to 100.2.12.2 via et-0/0/10.0
1.0.0.3/32         *[L-ISIS/14] 4d 18:57:38, metric 20
                       to 100.1.12.2 via et-0/0/8.0, Push 580003
                       to 100.2.12.2 via et-0/0/10.0, Push 580003
                    >  to 100.1.14.2 via et-0/2/0.0, Push 580003
1.0.0.4/32         *[L-ISIS/14] 4d 18:57:38, metric 10
                    >  to 100.1.14.2 via et-0/2/0.0""",
        "show bgp summary": """Threading mode: BGP I/O
Default eBGP mode: advertise - accept, receive - accept
Groups: 1 Peers: 4 Down peers: 0
Peer                     AS      InPkt     OutPkt    OutQ   Flaps Last Up/Dwn State|#Active/Received/Accepted/Damped...
1.0.0.2               65000      15230      15228       0       0 4d 18:57:40 Establ
  bgp.evpn.0: 0/0/0/0
1.0.0.3               65000      15225      15220       0       0 4d 18:57:38 Establ
  bgp.evpn.0: 1/1/1/0
  EVPN-VPWS-101.evpn.0: 1/1/1/0
1.0.0.4               65000      15221      15219       0       0 4d 18:57:35 Establ
  bgp.evpn.0: 0/0/0/0
1.0.0.5               65000      14980      14975       0       0 4d 18:10:12 Establ
  bgp.evpn.0: 0/0/0/0""",
        "show mpls label usage": """Label space   Total    Available           Applications
Dynamic       998559   998551 (100.00%)    RSVP, LDP, PW, L3VPN, EVPN, BGP, SPRING-TE

Effective Ranges
Range name    Shared with   Start     End
Dynamic                     16        579999
Dynamic                     590000    999999
SRGB          ISIS          580000    589999""",
        "show isis adjacency": """Interface             System         L State        Hold (secs) SNPA
et-0/0/8.0            PT10K-36MR-2   2  Up                   24
et-0/0/10.0           PT10K-36MR-2   2  Up                   26
et-0/2/0.0            PT10K-36MR-4   2  Up                   22
et-0/2/11.0           HPE-5710       2  Up                   25""",
        "show lldp neighbors": """Local Interface    Parent Interface    Chassis Id          Port info          System Name
et-0/0/0           -                   a8:d0:e5:xx:xx:01   et-0/0/48          CE_1
et-0/0/4           -                   a8:d0:e5:xx:xx:01   et-0/0/50          CE_1
et-0/0/8           -                   74:8e:f8:xx:xx:02   et-0/0/8           PT10K-36MR-2
et-0/0/10          -                   74:8e:f8:xx:xx:02   et-0/0/10          PT10K-36MR-2
et-0/2/0           -                   74:8e:f8:xx:xx:04   et-0/2/0           PT10K-36MR-4
et-0/2/11          -                   38:22:d6:xx:xx:05   FortyGigE1/0/29    HPE-5710""",
        "show configuration | display set": """set system host-name PT10K-36MR-1
set interfaces et-0/0/0 encapsulation ethernet-ccc
set interfaces et-0/0/0 unit 0 family ccc
set interfaces lo0 unit 0 family inet address 1.0.0.1/32
set interfaces lo0 unit 0 family iso address 49.0000.0010.0000.0001.00
set protocols isis source-packet-routing srgb start-label 580000
set protocols isis source-packet-routing srgb index-range 10000
set protocols isis source-packet-routing node-segment ipv4-index 1
set routing-instances EVPN-VPWS-101 instance-type evpn-vpws
set routing-instances EVPN-VPWS-101 interface et-0/0/0.0
set routing-instances EVPN-VPWS-101 route-distinguisher 1.0.0.1:101
set routing-instances EVPN-VPWS-101 vrf-target target:65000:101
set routing-instances EVPN-VPWS-101 protocols evpn interface et-0/0/0.0 vpws-service-id local 11
set routing-instances EVPN-VPWS-101 protocols evpn interface et-0/0/0.0 vpws-service-id remote 21
set routing-instances EVPN-VPWS-101 protocols evpn control-word""",
    },
    "PT10K-36MR-3": {
        "show evpn vpws-instance": """Instance: EVPN-VPWS-101, Instance type: EVPN VPWS, Encapsulation type: MPLS
  Route Distinguisher: 1.0.0.3:101
  Number of local interfaces: 1 (1 up)

    Interface name  ESI                            Mode             Role       Status     Pseudowire  Control-Word  Flow-Label-Tx  Flow-Label-Rx
    et-0/0/0.0      00:00:00:00:00:00:00:00:00:00  single-homed     Primary    Up         CCC-Up      Yes           No             No
      Local SID: 21  Advertised Label: 27
      Remote SID: 11
        PE addr        ESI                            Label  End.Dx2 SID  Mode             Role       TS                       Status
        1.0.0.1        00:00:00:00:00:00:00:00:00:00  26                  single-homed     Primary    2026-11-16 09:50:06.104  Resolved
  Number of protect interfaces: 0""",
        "show route table mpls.0": """mpls.0: 26 destinations, 26 routes (26 active, 0 holddown, 0 hidden)
+ = Active Route, - = Last Active, * = Both

27                 *[EVPN/7] 01:12:45
                    >  via et-0/0/0.0, Pop
et-0/0/0.0         *[EVPN/7] 01:12:45, route-type Egress
                       to 100.1.23.1 via et-0/2/0.0, Push 26, Push 580001(top) Offset: 252
                    >  to 100.1.34.2 via et-0/0/8.0, Push 26, Push 580001(top) Offset: 252
                       to 100.2.34.2 via et-0/0/10.0, Push 26, Push 580001(top) Offset: 252""",
        "show bgp summary": """Peer                     AS      InPkt     OutPkt    OutQ   Flaps Last Up/Dwn State|#Active/Received/Accepted/Damped...
1.0.0.1               65000      15220      15225       0       0 4d 18:57:38 Establ
  bgp.evpn.0: 1/1/1/0
  EVPN-VPWS-101.evpn.0: 1/1/1/0
1.0.0.2               65000      15218      15215       0       0 4d 18:57:36 Establ
1.0.0.4               65000      15230      15229       0       0 4d 18:57:41 Establ""",
    },
    "CE_1": {
        "ping 192.10.1.2 count 5": """PING 192.10.1.2 (192.10.1.2): 56 data bytes
64 bytes from 192.10.1.2: icmp_seq=0 ttl=64 time=7.210 ms
64 bytes from 192.10.1.2: icmp_seq=1 ttl=64 time=7.345 ms
64 bytes from 192.10.1.2: icmp_seq=2 ttl=64 time=7.190 ms
64 bytes from 192.10.1.2: icmp_seq=3 ttl=64 time=7.412 ms
64 bytes from 192.10.1.2: icmp_seq=4 ttl=64 time=7.328 ms

--- 192.10.1.2 ping statistics ---
5 packets transmitted, 5 packets received, 0% packet loss
round-trip min/avg/max/stddev = 7.190/7.297/7.412/0.082 ms""",
        "show interfaces terse": """Interface               Admin Link Proto    Local                 Remote
et-0/0/48               up    up
et-0/0/48.0             up    up   eth-switch
et-0/0/49               up    up
et-0/0/50               up    up
irb                     up    up
irb.10                  up    up   inet     192.10.1.1/24""",
        "show vlans": """Routing instance        VLAN name             Tag          Interfaces
default-switch          VLAN10                10           et-0/0/48.0*""",
    },
    "CE_2": {
        "ping 192.10.1.1 count 5": """PING 192.10.1.1 (192.10.1.1): 56 data bytes
64 bytes from 192.10.1.1: icmp_seq=0 ttl=64 time=7.284 ms
64 bytes from 192.10.1.1: icmp_seq=1 ttl=64 time=7.310 ms
64 bytes from 192.10.1.1: icmp_seq=2 ttl=64 time=7.205 ms
64 bytes from 192.10.1.1: icmp_seq=3 ttl=64 time=7.392 ms
64 bytes from 192.10.1.1: icmp_seq=4 ttl=64 time=7.298 ms

--- 192.10.1.1 ping statistics ---
5 packets transmitted, 5 packets received, 0% packet loss
round-trip min/avg/max/stddev = 7.205/7.298/7.392/0.060 ms""",
        "show interfaces terse": """Interface               Admin Link Proto    Local                 Remote
et-0/0/48               up    up
et-0/0/48.0             up    up   eth-switch
et-0/0/49               up    up
et-0/0/50               up    up
irb                     up    up
irb.10                  up    up   inet     192.10.1.2/24""",
    },
}


def build_cloud_demo_service_html(html_text: str) -> str:
    """
    Injects a seamless Cloud Demo Mode fallback into Service_Topology_대시보드_v1.0.html:
    - If a local access_device.py backend is reachable, uses Live SSH/NETCONF.
    - Otherwise (e.g., on Streamlit Community Cloud), responds interactively with
      captured real lab CLI outputs & simulated show | compare diff previews!
    """
    demo_json = json.dumps(DEMO_CLI_RESPONSES, ensure_ascii=False)
    injection = f"""
  <style>
    header {{ height: auto !important; min-height: 54px; padding: 8px 14px !important; flex-wrap: wrap; gap: 8px; }}
    .floor-bar {{ height: auto !important; min-height: 40px; padding: 6px 14px !important; flex-wrap: wrap; gap: 6px; }}
    .floor-tabs, .plan-tabs {{ flex-wrap: wrap; }}
    aside#side-panel {{ width: clamp(270px, 25vw, 360px) !important; }}
    @media (max-width: 980px) {{
      .main-container {{ flex-direction: column !important; overflow-y: auto !important; }}
      .canvas-wrapper {{ min-height: 480px !important; }}
      aside#side-panel {{ width: 100% !important; border-left: none !important; border-top: 1px solid var(--border-color); }}
    }}
  </style>
  <script>
    (function() {{
      const DEMO_DB = {demo_json};
      const origCheck = window.checkBackendHealth;
      const origShow = window.executeShowCommand;
      const origCfg = window.executeConfigAction;

      function setDemoPill() {{
        const pill = document.getElementById("backend-status-pill");
        const txt = document.getElementById("backend-status-text");
        if (pill && txt) {{
          pill.classList.add("online");
          pill.style.borderColor = "rgba(192, 132, 252, 0.55)";
          pill.style.background = "rgba(192, 132, 252, 0.14)";
          pill.style.color = "#c084fc";
          txt.innerText = "Cloud Demo 모드 (실장비 수집 데이터)";
        }}
        const sOff = document.getElementById("show-offline-notice");
        const cOff = document.getElementById("cfg-offline-notice");
        if (sOff) sOff.style.display = "none";
        if (cOff) cOff.style.display = "none";
      }}

      window.checkBackendHealth = async function(showAlert = false) {{
        await origCheck(false);
        if (!backendOnline) {{
          setDemoPill();
          if (showAlert) {{
            alert("🌐 Cloud Demo 모드로 동작 중입니다.\\n실제 랩 장비에서 수집한 출력으로 Show Command 및 Config Diff 데모를 즉시 시연할 수 있습니다.");
          }}
        }}
      }};

      window.executeShowCommand = async function() {{
        if (backendOnline) return origShow();
        const d = DEVICES[contextNodeId || selectedNodeId];
        const cmd = document.getElementById("show-cmd-input").value.trim();
        if (!d || !cmd) return;
        setDemoPill();
        const outBox = document.getElementById("show-terminal-output");
        const metaBox = document.getElementById("show-output-meta");
        const devDb = DEMO_DB[d.hostname] || DEMO_DB["PT10K-36MR-1"];
        const matched = devDb[cmd] || (
          `[Cloud Demo Output — ${{d.name}} (${{d.mgmt}})]\\n` +
          `Command: ${{cmd}}\\n` +
          `Status : Operational / Up (SR-MPLS & EVPN-VPWS-101 Active)\\n` +
          `Lo0    : ${{d.lo0}} | SRGB SID: ${{d.srgb}} | RD: ${{d.rd}}\\n\\n` +
          `* 실제 장비(10.132.68.x)의 실시간 CLI 실행은 로컬 사내망에서 access_device.py 구동 시 자동 연동됩니다.`
        );
        const nowStr = new Date().toISOString().replace("T", " ").slice(0, 19);
        metaBox.innerText = `🎬 [Cloud Demo · ${{d.name}}] '${{cmd}}' (${{nowStr}})`;
        outBox.innerText = matched;
      }};

      window.executeConfigAction = async function(action) {{
        if (backendOnline) return origCfg(action);
        const d = DEVICES[contextNodeId || selectedNodeId];
        const commands = document.getElementById("cfg-commands-input").value.trim();
        if (!d || !commands) {{ alert("설정 명령어를 입력해 주세요."); return; }}
        setDemoPill();
        const outBox = document.getElementById("cfg-terminal-output");
        const diffLines = commands.split("\\n").filter(Boolean).map(l => "+ " + l).join("\\n");
        if (action === "check") {{
          outBox.innerText = `[Cloud Demo — Commit Check: PASS]\\n\\n[show | compare 시뮬레이션 (${{d.name}})]\\n${{diffLines}}\\n\\n* Cloud Demo 모드에서는 실제 장비에 영향을 주지 않고 안전하게 Diff를 시연합니다.`;
        }} else {{
          outBox.innerText = `[Cloud Demo — Simulated Commit OK]\\n대상 장비: ${{d.name}} (${{d.mgmt}})\\n\\n[적용 미리보기]\\n${{diffLines}}\\n\\n* 실제 장비 반영은 로컬 사내망 백엔드(access_device.py) 연결 환경에서 수행됩니다.`;
        }}
      }};

      window.addEventListener("load", () => {{
        setTimeout(() => {{ if (!backendOnline) setDemoPill(); }}, 600);
      }});
    }})();
  </script>
"""
    return html_text.replace("</body>", injection + "\n</body>")


def load_inventory_data():
    inv_path = BASE_DIR / "inventory" / "devices.yaml"
    if not inv_path.exists():
        inv_path = BASE_DIR / "devices.yaml"
    if inv_path.exists():
        with open(inv_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    return {}


# --- Top Navigation Header (Full-Width Widescreen Mode) ---
with st.sidebar:
    st.markdown("## 🌐 Demo-01 · SR-MPLS")
    st.markdown('<span class="demo-badge">EVPN-VPWS E-Line Demo Portal</span>', unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("### 📊 패브릭 요약")
    st.caption("• **DC-1**: PT10K-1, PT10K-2, CE_1, HPE-5710")
    st.caption("• **DC-2**: PT10K-3, PT10K-4, CE_2")
    st.caption("• **DCI WAN**: 4 × 100G (IS-IS L2 + SR-MPLS)")
    st.caption("• **E-Line**: EVPN-VPWS-101 (SID 11 ↔ 21)")
    st.caption("• **검증 결과**: Ping 5/5 (0.0% Loss)")

st.markdown(
    '<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-bottom:8px;">'
    '<div style="font-size:20px;font-weight:800;color:#f8fafc;">🌐 Demo-01 · SR-MPLS &amp; EVPN-VPWS E-Line Interactive Portal</div>'
    '<span class="demo-badge">DC-1 (PTX 1·2) ↔ DC-2 (PTX 3·4) · Ping 0.0% Loss</span>'
    '</div>',
    unsafe_allow_html=True,
)

page = st.radio(
    "메뉴 선택",
    [
        "🌐 Service Topology 대시보드",
        "✏️ Network Topology Studio (편집기)",
        "⚡ E-Line 서비스 검증 가이드",
        "⚙️ SR-MPLS 자동화 설정 생성기",
        "📋 장비 인벤토리 & 버전 이력",
    ],
    horizontal=True,
    label_visibility="collapsed",
)


# --- Page 1: Service Topology Dashboard ---
if page == "🌐 Service Topology 대시보드":
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown('<div class="kpi-box"><div class="kpi-label">DCI Core Routers</div><div class="kpi-val">4 × PTX10001-36MR</div></div>', unsafe_allow_html=True)
    c2.markdown('<div class="kpi-box"><div class="kpi-label">Customer Edge / ToR</div><div class="kpi-val">2 × QFX5120 · 1 × HPE</div></div>', unsafe_allow_html=True)
    c3.markdown('<div class="kpi-box"><div class="kpi-label">Active E-Line Service</div><div class="kpi-val" style="color:#c084fc;">EVPN-VPWS-101</div></div>', unsafe_allow_html=True)
    c4.markdown('<div class="kpi-box"><div class="kpi-label">End-to-End Ping</div><div class="kpi-val" style="color:#34d399;">0.0% Loss (7.3ms)</div></div>', unsafe_allow_html=True)

    st.caption("💡 장비를 클릭하면 우측 상세 정보 + 클릭 위치에 **Show Command / Configuration** 메뉴가 열립니다. (외부 클라우드 접속 시 실장비 수집 데이터 기반 데모 모드 자동 동작)")

    html_path = BASE_DIR / "Service_Topology_대시보드_v1.0.html"
    if html_path.exists():
        raw_html = html_path.read_text(encoding="utf-8")
        demo_html = build_cloud_demo_service_html(raw_html)
        components.html(demo_html, height=820, scrolling=False)
    else:
        st.error("Service_Topology_대시보드_v1.0.html 파일을 찾을 수 없습니다.")


# --- Page 2: Network Topology Studio (Interactive Editor) ---
elif page == "✏️ Network Topology Studio (편집기)":
    st.caption("💡 장비를 클릭하면 연결된 이웃 장비와 인터페이스만 격리 표시됩니다. 상단 버튼으로 장비/링크 추가, 드래그 이동, 버전 업 저장(v1.1 / v2.0), PNG/JSON 내보내기가 가능합니다.")
    studio_path = BASE_DIR / "Network_Topology_Studio_v1.0.html"
    if studio_path.exists():
        components.html(studio_path.read_text(encoding="utf-8"), height=840, scrolling=False)
    else:
        st.error("Network_Topology_Studio_v1.0.html 파일을 찾을 수 없습니다.")


# --- Page 3: E-Line Service Verification Guide ---
elif page == "⚡ E-Line 서비스 검증 가이드":
    st.subheader("⚡ E-Line (EVPN-VPWS over SR-MPLS) Control Plane & Data Plane 점검 가이드")

    check_path = BASE_DIR / "service_check" / "eline-svc-check.txt"
    if check_path.exists():
        guide_text = check_path.read_text(encoding="utf-8")
        col_dl, col_info = st.columns([1, 3])
        with col_dl:
            st.download_button(
                "📥 점검 가이드 다운로드 (.txt)",
                data=guide_text,
                file_name="eline-svc-check.txt",
                mime="text/plain",
            )
        with col_info:
            st.info("실제 PT10K-36MR-1 / PT10K-36MR-3 및 QFX5120 CE_1 / CE_2에서 검증한 출력 결과와 라벨 스택 분석이 포함되어 있습니다.")
        st.code(guide_text, language="text")
    else:
        st.warning("service_check/eline-svc-check.txt 파일을 찾을 수 없습니다.")


# --- Page 4: Automated SR-MPLS Config Generator ---
elif page == "⚙️ SR-MPLS 자동화 설정 생성기":
    st.subheader("⚙️ 규칙 기반 IP 할당표 & Junos-EVO 자동 설정 생성기")

    calc = IPCalculator()
    gen = ConfigGenerator(template_dir=str(BASE_DIR / "templates"))

    col_left, col_right = st.columns([1, 1])
    with col_left:
        st.markdown("#### 1. 라우터 식별자 및 SR-MPLS Node-SID")
        r_rows = []
        for rid in range(1, 5):
            p = calc.get_router_parameters(rid)
            r_rows.append(
                {
                    "Router": f"PT10K-36MR-{p.router_id}",
                    "Loopback0": p.loopback_ip,
                    "BGP Router-ID": p.bgp_router_id,
                    "ISO NET": p.iso_net,
                    "SRGB Label": p.sr_label,
                }
            )
        st.dataframe(r_rows, use_container_width=True)

    with col_right:
        st.markdown("#### 2. P2P /30 자동 IP 할당 체계")
        p2p_pairs = [
            (1, 2, 1, "R1 ↔ R2 (#1 Intra DC-1)"),
            (1, 2, 2, "R1 ↔ R2 (#2 Intra DC-1)"),
            (1, 4, 1, "R1 ↔ R4 (DCI WAN)"),
            (2, 3, 1, "R2 ↔ R3 (DCI WAN)"),
            (2, 4, 1, "R2 ↔ R4 (#1 DCI WAN)"),
            (2, 4, 2, "R2 ↔ R4 (#2 DCI WAN)"),
            (3, 4, 1, "R3 ↔ R4 (#1 Intra DC-2)"),
            (3, 4, 2, "R3 ↔ R4 (#2 Intra DC-2)"),
        ]
        p_rows = []
        for a, b, idx, desc in p2p_pairs:
            addr = calc.generate_p2p_ip(a, b, idx)
            p_rows.append(
                {
                    "Link": desc,
                    "Subnet": addr.subnet,
                    "Local (.1)": addr.local_ip,
                    "Remote (.2)": addr.remote_ip,
                }
            )
        st.dataframe(p_rows, use_container_width=True)

    st.markdown("---")
    st.markdown("#### 3. 라우터별 Junos-EVO 전체 설정 자동 생성")
    selected_rid = st.selectbox(
        "설정을 생성할 PTX 라우터 선택",
        options=[1, 2, 3, 4],
        format_func=lambda x: f"PT10K-36MR-{x} (Lo0: 1.0.0.{x}/32, SR-SID: 58000{x})",
    )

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

    router_params = calc.get_router_parameters(selected_rid)
    peers = [calc.get_router_parameters(pid) for pid in [1, 2, 3, 4] if pid != selected_rid]
    generated_cfg = gen.generate_full_config(router_params, topology_links[selected_rid], peers)

    st.download_button(
        f"📥 PT10K-36MR-{selected_rid} 설정 파일 다운로드 (.conf)",
        data=generated_cfg,
        file_name=f"PT10K-36MR-{selected_rid}.conf",
        mime="text/plain",
    )
    st.code(generated_cfg, language="text")


# --- Page 5: Inventory & Version History ---
elif page == "📋 장비 인벤토리 & 버전 이력":
    tab_inv, tab_ver, tab_topo = st.tabs(["📋 장비 인벤토리", "📜 버전 변경 이력 (VERSIONS.md)", "🗺️ 아키텍처 문서 (TOPOLOGY.md)"])

    with tab_inv:
        inv = load_inventory_data()
        devices = inv.get("devices", [])
        if devices:
            safe_rows = [
                {
                    "Hostname": d.get("name", ""),
                    "OS": d.get("os", ""),
                    "MGMT IP": d.get("mgmt_ip", ""),
                    "MGMT Interface": d.get("mgmt_interface", ""),
                    "Role": d.get("role", ""),
                    "Location": d.get("location", ""),
                }
                for d in devices
            ]
            st.dataframe(safe_rows, use_container_width=True)
        else:
            st.info("등록된 장비가 없습니다.")

    with tab_ver:
        ver_path = BASE_DIR / "VERSIONS.md"
        if ver_path.exists():
            st.markdown(ver_path.read_text(encoding="utf-8"))

    with tab_topo:
        topo_path = BASE_DIR / "TOPOLOGY.md"
        if topo_path.exists():
            st.markdown(topo_path.read_text(encoding="utf-8"))
