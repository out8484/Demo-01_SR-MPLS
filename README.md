# Demo-01_SR-MPLS · DC Fabric Automation & Interactive Topology Demo

> 🌐 **Live Streamlit Customer Demo**: https://demo-01-sr-mpls.streamlit.app/  
> 📦 **GitHub Repository**: https://github.com/out8484/Demo-01_SR-MPLS

[한국어 (Korean)](#한국어-korean) | [English](#english)

---

## 한국어 (Korean)

### 1. 개요 (Overview)
**Demo-01_SR-MPLS**는 주니퍼 **PTX10001-36MR (Junos OS Evolved)** 4대, **QFX5120 CE 스위치** 2대, **HPE FlexFabric 5710** 1대로 구성된 2개 데이터 센터(DC-1 ↔ DC-2) **SR-MPLS Underlay + EVPN-VPWS E-Line** 패브릭의 **자동화 설정 생성·검증 및 고객 시연용 웹 대시보드** 프로젝트입니다.

* **웹 포털 (Streamlit Cloud)**: 외부 인터넷에서 URL만으로 접속해 고객에게 인터랙티브 토폴로지, Show Command 데모, Config Diff 검토, 자동 설정 생성기, 검증 가이드를 즉시 시연
* **로컬 실장비 연동 (Live SSH / NETCONF)**: 사내 랩 환경에서 `access_device.py`를 통해 실제 장비(`10.132.68.171~181`)에 직접 `show` 및 `show | compare` / `commit` 수행

---

### 2. 핵심 실행 파일 구조 (Python vs HTML 역할)

| 파일명 | 역할 | 용도 |
| :--- | :--- | :--- |
| **`Demo-01_SR-MPLS.py`** | **Streamlit 웹 앱 실행 엔진 (메인 포털)** | Streamlit Cloud가 실행하는 본체. 5개 메뉴 포털을 구성하고 아래 HTML 2종을 임베드하며, Cloud Demo 모드 주입·자동 설정 생성기(`src/`)·검증 가이드 연동을 담당 |
| **`Service_Topology_대시보드_v1.0.html`** | **서비스 토폴로지 대시보드 (화면/UI)** | DC-1(PTX1·2) ↔ DC-2(PTX3·4) 마주보는 SVG 구성도, Underlay/Overlay/E-Line 뷰 전환, 장비 클릭 시 Show/Config 메뉴, 옵틱 BOM, PNG 저장 |
| **`Network_Topology_Studio_v1.0.html`** | **토폴로지 편집기 & 이웃 격리 뷰 (화면/UI)** | `Demo-01_SR-MPLS.py`의 2번 메뉴에서 사용. 장비 클릭 시 연결된 이웃 장비와 포트만 단독 표시, 웹에서 장비/링크 추가·드래그 편집, 버전 업(`v1.1`/`v2.0`) 저장 |
| **`access_device.py`** | **로컬 실장비 브리지 서버 (Python)** | 사내 랩 환경에서 브라우저의 `Show Command` / `Configuration` 요청을 실제 장비(PyEZ NETCONF / Netmiko SSH)로 중계 |
| **`main.py`** | **CLI 자동화 도구 (Python)** | 터미널에서 IP Scheme 조회, 인벤토리 확인, 라우터별 Junos-EVO 전체 설정 출력 |

---

### 3. 인터페이스 IP Addressing Scheme (규칙 기반 자동 할당)

IP 주소만 보고도 **[양단 장비 번호], [병렬 링크 순번], [로컬 방향]**을 즉시 식별할 수 있는 알고리즘입니다.

* **서브넷 형식**: `100.<Link_Index>.<Router_Pair>.<Host_ID>/30`

| 옥텟 (Octet) | 의미 | 규칙 및 산출 공식 | 예시 |
| :--- | :--- | :--- | :--- |
| **1st Octet** | **Fabric Prefix** | 패브릭 내부 P2P 고정 대역 | `100` |
| **2nd Octet** | **Link Index** | 동일 장비 간 병렬 링크 순번 (`1`, `2`, ...) | 1번 링크: `1`, 2번 링크: `2` |
| **3rd Octet** | **Router Pair** | `min(R1, R2) * 10 + max(R1, R2)` | R1-R2: `12`, R1-R4: `14`, R2-R4: `24` |
| **4th Octet** | **Host ID** | 작은 Router ID: `.1`, 큰 Router ID: `.2` | R1 측: `.1`, R2 측: `.2` |

### 4. 루프백 및 SR-MPLS 라우팅 파라미터

| 파라미터 | 명명 규칙 | PT10K-1 | PT10K-2 | PT10K-3 | PT10K-4 |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Loopback0 / BGP RID** | `1.0.0.<ID>/32` | `1.0.0.1/32` | `1.0.0.2/32` | `1.0.0.3/32` | `1.0.0.4/32` |
| **ISO NET (IS-IS)** | `49.0000.0010.0000.000<ID>.00` | `...0001.00` | `...0002.00` | `...0003.00` | `...0004.00` |
| **SRGB Base / Range** | `580000` / `10000` | 동일 | 동일 | 동일 | 동일 |
| **SR-MPLS Node Label** | `580000 + <ID>` | **`580001`** | **`580002`** | **`580003`** | **`580004`** |
| **EVPN-VPWS RD (101)** | `1.0.0.<ID>:101` | `1.0.0.1:101` | - | `1.0.0.3:101` | - |

> 🗺️ **전체 마주보는 토폴로지 다이어그램, 16개 물리 링크 포트/IP 매핑표 및 E-Line 검증 상세는 [TOPOLOGY.md](./TOPOLOGY.md)를 참조하세요.**  
> 📜 **버전 변경 이력은 [VERSIONS.md](./VERSIONS.md)를 참조하세요.**

---

### 5. 프로젝트 디렉터리 구조

```text
Demo-01_SR-MPLS/
├── Demo-01_SR-MPLS.py                 # Streamlit 웹 포털 메인 엔트리포인트
├── Service_Topology_대시보드_v1.0.html               # 마주보는 PTX 서비스 토폴로지 대시보드 (Show/Config UI)
├── Network_Topology_Studio_v1.0.html  # 웹 기반 토폴로지 편집기 & 이웃 격리 뷰
├── access_device.py                 # 로컬 실장비 SSH/NETCONF 실시간 중계 서버
├── main.py                            # CLI 설정 생성 및 IP Scheme 출력 도구
├── README.md                          # 프로젝트 가이드 문서
├── TOPOLOGY.md                        # 물리/논리 토폴로지 & 포트/IP/E-Line 상세표
├── VERSIONS.md                        # Semantic Versioning 변경 이력
├── requirements.txt                   # Streamlit Community Cloud 런타임 패키지
├── requirements-lab.txt               # 로컬 실장비 SSH/NETCONF 자동화 전체 패키지
├── .env.example                       # 로컬 장비 비밀번호 환경변수 예시 (.env는 Git 제외)
├── .streamlit/
│   └── config.toml                    # Streamlit 다크 테마 설정
├── inventory/
│   └── devices.yaml                   # 7대 장비 인벤토리 (비밀번호 미포함)
├── service_check/
│   └── eline-svc-check.txt            # E-Line Control/Data Plane 단계별 점검 가이드
├── templates/                         # Jinja2 Junos-EVO 설정 템플릿
│   ├── base_interface.j2
│   ├── underlay_isis_sr.j2
│   └── overlay_evpn.j2
└── src/
    ├── ip_calculator.py               # 규칙 기반 IP/SR-MPLS 파라미터 계산기
    ├── generator.py                   # Jinja2 설정 생성 엔진
    ├── connector.py                   # PyEZ NETCONF / Netmiko SSH 멀티 OS 커넥터
    ├── discovery.py                   # LLDP 토폴로지 파서
    └── models.py                      # Pydantic 데이터 모델
```

---

### 6. 실행 방법

#### A. 외부 데모 접속 (설치 불필요)
* 브라우저에서 바로 접속: https://demo-01-sr-mpls.streamlit.app/

#### B. 로컬 Streamlit 실행
```bash
pip install -r requirements.txt
streamlit run Demo-01_SR-MPLS.py
```

#### C. 로컬 실장비 Live SSH / NETCONF 연동
```bash
pip install -r requirements-lab.txt
cp .env.example .env   # .env 파일에 DEVICE_PASSWORD 설정 (Git에 올라가지 않음)
python3 access_device.py
# 브라우저 접속: http://127.0.0.1:8080/Service_Topology_대시보드_v1.0.html
```

#### D. CLI 설정 생성
```bash
python3 main.py ip-scheme
python3 main.py inventory
python3 main.py generate 1
```

---

## English

### Overview
**Demo-01_SR-MPLS** is an interactive network topology demo portal and automation toolkit for a dual-DC (**DC-1 ↔ DC-2**) **SR-MPLS Underlay + EVPN-VPWS E-Line** fabric built on 4 × Juniper PTX10001-36MR routers, 2 × QFX5120 CE switches, and 1 × HPE FlexFabric 5710 switch.

* **Live Demo Portal**: https://demo-01-sr-mpls.streamlit.app/
* **Entry Point (`Demo-01_SR-MPLS.py`)**: Streamlit web application embedding `Service_Topology_대시보드_v1.0.html` (with built-in Cloud Demo CLI/Diff responses), `Network_Topology_Studio_v1.0.html` (visual editor & neighbor isolation), E-Line verification guide, and live Jinja2 config generator.
* **Local Live Lab Mode (`access_device.py`)**: Bridges browser `Show Command` and `Configuration` (`show | compare` / `commit`) requests directly to lab devices over NETCONF (PyEZ) / SSH (Netmiko) using `DEVICE_PASSWORD` from a gitignored `.env` file.
* See [TOPOLOGY.md](./TOPOLOGY.md) for the full face-to-face topology and addressing tables, and [VERSIONS.md](./VERSIONS.md) for revision history.
