# Configurator: Network Automation & IP Scheme Engine

[한국어 (Korean)](#한국어-korean) | [English](#english)

---

## 한국어 (Korean)

### 1. 개요 (Overview)
**Configurator**는 주니퍼 PTX10001-36MR(Junos Evolved) 라우터 패브릭 및 HPE Comware 7 스위치 등 이종 네트워크 장비 환경에서 **토폴로지 자동 감지(LLDP) → 규칙 기반 인터페이스 IP 자동 계산 → Underlay(IS-IS, SR-MPLS) & Overlay(EVPN-iBGP) 라우팅 설정 자동 생성 및 배포**를 수행하는 네트워크 자동화 프레임워크입니다.

### 2. 자동화 파이프라인 워크플로우

```mermaid
flowchart TD
    Step1["1. Hardware Discovery<br/>(트랜시버 40G/100G 및 케이블 감지)"] --> Step2["2. Topology Discovery<br/>(LLDP Neighbors 수집 및 포트 매핑)"]
    Step2 --> Step3["3. Interface IP Scheme 생성<br/>(규칙 기반 P2P /30 Subnet 자동 계산)"]
    Step3 --> Step4["4. Base Interface 배포<br/>(IP, Description, family iso/mpls)"]
    Step4 --> Step5["5. Underlay 구축<br/>(IS-IS Level 2 wide-metrics & SR-MPLS)"]
    Step5 --> Step6["6. Overlay 구축<br/>(iBGP Full Mesh with EVPN Signaling)"]
    Step6 --> Step7["7. End-to-End 검증<br/>(Ping, IS-IS Adjacency, BGP EVPN, SR Label)"]
```

---

### 3. 인터페이스 IP Addressing Scheme (명명 알고리즘)

IP 주소만 보고도 **[양단 장비 번호], [병렬 링크 순번], [로컬 포트]**를 즉시 직관적으로 식별할 수 있는 규칙입니다.

#### 📌 서브넷 형식: `100.<Link_Index>.<Router_Pair>.<Host_ID> /30`

$$\text{IP Format: } 100 \,.\, \mathbf{Link\_Index} \,.\, \mathbf{Router\_Pair} \,.\, \mathbf{Host\_ID} \;/\; 30$$

| 옥텟 (Octet) | 의미 | 규칙 및 산출 공식 | 예시 |
|:---|:---|:---|:---|
| **1st Octet** | **Fabric Prefix** | 패브릭 내부 P2P 고정 대역 | `100` |
| **2nd Octet** | **Link Index** | 동일 장비 간 병렬 링크 순번 (`1`, `2`, `3`...) | 1번 링크: `1`, 2번 링크: `2` |
| **3rd Octet** | **Router Pair** | 두 라우터 ID의 조합 (`min(R1, R2) * 10 + max(R1, R2)`) | R1-R2: `12`, R1-R4: `14`, R2-R4: `24` |
| **4th Octet** | **Host ID** | `/30` 서브넷 내 호스트 할당 (작은 ID: `.1`, 큰 ID: `.2`) | R1 측: `.1`, R2 측: `.2` |

---

### 4. 루프백 및 라우팅 파라미터 체계

| 파라미터 | 명명 규칙 (Scheme) | Router 1 | Router 2 | Router 3 | Router 4 |
|:---|:---|:---:|:---:|:---:|:---:|
| **Loopback IPv4** | `1.0.0.<RouterID>/32` | `1.0.0.1/32` | `1.0.0.2/32` | `1.0.0.3/32` | `1.0.0.4/32` |
| **BGP Router-ID** | Loopback IPv4와 동일 | `1.0.0.1` | `1.0.0.2` | `1.0.0.3` | `1.0.0.4` |
| **ISO NET (IS-IS)**| `49.0000.0010.0000.000<ID>.00` | `...0001.00` | `...0002.00` | `...0003.00` | `...0004.00` |
| **SRGB Base / Range**| `start-label 580000`, `range 10000` | 동일 | 동일 | 동일 | 동일 |
| **Node Segment Index**| `<RouterID>` | **1** | **2** | **3** | **4** |
| **실제 SR MPLS Label**| `580000 + NodeIndex` | **`580001`** | **`580002`** | **`580003`** | **`580004`** |

---

### 5. 프로젝트 디렉터리 구조

```text
Configurator/
├── README.md                   # 프로젝트 문서 (한글/영문)
├── TOPOLOGY.md                 # 네트워크 다이어그램 및 IP/포트 상세 토폴로지
├── requirements.txt            # 파이썬 의존성 패키지 목록
├── main.py                     # CLI 엔트리포인트
├── inventory/
│   └── devices.yaml            # 장비 접속 프로파일 및 인벤토리
├── templates/                  # Jinja2 Junos 설정 템플릿
│   ├── base_interface.j2       # P2P IP, ISO, MPLS
│   ├── underlay_isis_sr.j2     # IS-IS Level-2 & SR-MPLS
│   └── overlay_evpn.j2         # iBGP Full Mesh with EVPN
└── src/
    ├── models.py               # Pydantic 데이터 모델
    ├── ip_calculator.py        # IP Scheme 및 식별자 자동 계산기
    ├── connector.py            # PyEZ / Netmiko 멀티 OS 접속 모듈
    ├── discovery.py            # LLDP 토폴로지 파서
    └── generator.py            # Jinja2 설정 생성 엔진
```

> 🌐 **전체 네트워크 다이어그램 및 포트/IP 매핑 상세는 [TOPOLOGY.md](file:///Users/shkim/Library/CloudStorage/GoogleDrive-out8484@gmail.com/내%20드라이브/31.%20AutoBot/Configurator/TOPOLOGY.md)를 참조하세요.**

---

### 6. 설치 및 사용 방법

#### 1) 의존성 설치
```bash
pip install -r requirements.txt
```

#### 2) CLI 명령어
```bash
# IP Scheme 및 라우팅 파라미터 매핑 출력
python3 main.py ip-scheme

# 인벤토리 장비 목록 확인
python3 main.py inventory

# 특정 라우터(예: Router 1)의 전체 Junos 설정 자동 생성 및 출력
python3 main.py generate 1
```

---
---

## English

### 1. Overview
**Configurator** is a network automation framework designed for heterogeneous network infrastructures featuring Juniper PTX10001-36MR (Junos OS Evolved) routers and HPE Comware 7 switches. It automates the end-to-end workflow: **LLDP Topology Discovery → Algorithmic P2P IP Scheme Calculation → Underlay (IS-IS & SR-MPLS) and Overlay (EVPN-iBGP) Configuration Generation and Deployment**.

### 2. Automation Pipeline

```mermaid
flowchart TD
    Step1["1. Hardware Discovery<br/>(Transceivers 40G/100G & Cable Verification)"] --> Step2["2. Topology Discovery<br/>(LLDP Neighbors Gathering & Port Mapping)"]
    Step2 --> Step3["3. Interface IP Scheme Calculation<br/>(Deterministic Rule-based P2P /30 Subnets)"]
    Step3 --> Step4["4. Base Interface Deployment<br/>(IP, Description, family iso/mpls)"]
    Step4 --> Step5["5. Underlay Deployment<br/>(IS-IS Level 2 wide-metrics & SR-MPLS)"]
    Step5 --> Step6["6. Overlay Deployment<br/>(iBGP Full Mesh with EVPN Signaling)"]
    Step6 --> Step7["7. End-to-End Verification<br/>(Ping, IS-IS Adjacency, BGP EVPN, SR Labels)"]
```

---

### 3. Deterministic Interface IP Addressing Scheme

A rule-based P2P addressing scheme that enables network engineers to instantly identify **[Router Pair], [Parallel Link Index], and [Port Direction]** directly from any interface IP address.

#### 📌 Subnet Format: `100.<Link_Index>.<Router_Pair>.<Host_ID> /30`

$$\text{IP Format: } 100 \,.\, \mathbf{Link\_Index} \,.\, \mathbf{Router\_Pair} \,.\, \mathbf{Host\_ID} \;/\; 30$$

| Octet | Significance | Formula / Rule | Example |
|:---|:---|:---|:---|
| **1st Octet** | **Fabric Prefix** | Fixed fabric internal P2P prefix | `100` |
| **2nd Octet** | **Link Index** | Parallel link sequence between two devices (`1`, `2`...) | Link 1: `1`, Link 2: `2` |
| **3rd Octet** | **Router Pair** | Combined router IDs: `min(R1, R2) * 10 + max(R1, R2)` | R1-R2: `12`, R1-R4: `14`, R2-R4: `24` |
| **4th Octet** | **Host ID** | Host allocation in `/30` (Lower ID: `.1`, Higher ID: `.2`) | R1 port: `.1`, R2 port: `.2` |

---

### 4. Loopback and Routing Identifiers Scheme

| Identifier | Naming Scheme | Router 1 | Router 2 | Router 3 | Router 4 |
|:---|:---|:---:|:---:|:---:|:---:|
| **Loopback IPv4** | `1.0.0.<RouterID>/32` | `1.0.0.1/32` | `1.0.0.2/32` | `1.0.0.3/32` | `1.0.0.4/32` |
| **BGP Router-ID** | Identical to Loopback IPv4 | `1.0.0.1` | `1.0.0.2` | `1.0.0.3` | `1.0.0.4` |
| **ISO NET (IS-IS)**| `49.0000.0010.0000.000<ID>.00` | `...0001.00` | `...0002.00` | `...0003.00` | `...0004.00` |
| **SRGB Base / Range**| `start-label 580000`, `range 10000` | Same | Same | Same | Same |
| **Node Segment Index**| `<RouterID>` | **1** | **2** | **3** | **4** |
| **Effective SR Label**| `580000 + NodeIndex` | **`580001`** | **`580002`** | **`580003`** | **`580004`** |

---

### 5. Project Directory Structure

```text
Configurator/
├── README.md                   # Project Documentation (Bilingual)
├── TOPOLOGY.md                 # Network Diagram, Port Names & IP Addressing Topology
├── requirements.txt            # Python Dependencies
├── main.py                     # CLI Entry Point
├── inventory/
│   └── devices.yaml            # Device Profiles & Management Credentials
├── templates/                  # Jinja2 Configuration Templates
│   ├── base_interface.j2       # P2P IPs, Descriptions, ISO, MPLS
│   ├── underlay_isis_sr.j2     # IS-IS Level-2 & SR-MPLS (SRGB/Node-SID)
│   └── overlay_evpn.j2         # iBGP Full Mesh with EVPN Signaling
└── src/
    ├── models.py               # Pydantic Schemas
    ├── ip_calculator.py        # IP Scheme & Identifier Engine
    ├── connector.py            # Multi-NOS Connector (PyEZ NETCONF / Netmiko SSH)
    ├── discovery.py            # LLDP Topology Parser
    └── generator.py            # Jinja2 Configuration Generator
```

> 🌐 **For full network diagrams and detailed port/IP mappings, see [TOPOLOGY.md](file:///Users/shkim/Library/CloudStorage/GoogleDrive-out8484@gmail.com/내%20드라이브/31.%20AutoBot/Configurator/TOPOLOGY.md).**

---

### 6. Installation & Usage

#### 1) Install Dependencies
```bash
pip install -r requirements.txt
```

#### 2) CLI Commands
```bash
# Display calculated IP Scheme and routing parameters table
python3 main.py ip-scheme

# List inventory devices
python3 main.py inventory

# Generate full Junos configuration for a specific router (e.g. Router 1)
python3 main.py generate 1
```
