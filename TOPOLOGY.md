# Network Topology & Addressing Architecture

이 문서는 **주니퍼 PTX10001-36MR 라우터 패브릭(4대)**, **HPE FlexFabric 5710 스위치**, 그리고 **QFX5120 CE 스위치(2대)**로 구성된 2개 데이터 센터(DC-1, DC-2) 전체 네트워크의 물리적/논리적 토폴로지, 인터페이스 포트명, IP 주소 및 EVPN-VPWS E-Line 서비스 설계를 정리한 문서입니다.

---

## 1. Network Topology Diagram (DC-1 & DC-2 Fabric with CE & E-Line)

```mermaid
flowchart TD
    %% Styling Classes
    classDef juniper fill:#e8f4fd,stroke:#0b66c3,stroke-width:2px,color:#0b3c6d,font-weight:bold;
    classDef hpe fill:#fdf0e6,stroke:#e65c00,stroke-width:2px,color:#803300,font-weight:bold;
    classDef ce fill:#e6fffa,stroke:#319795,stroke-width:2px,color:#234e52,font-weight:bold;

    %% Data Center 1 Box
    subgraph DC1 ["🏢 Data Center 1 (DC-1)"]
        direction TB

        subgraph DC1_CE ["DC-1 Customer Edge (CE) Layer"]
            CE1["CE_1 (QFX5120)<br/>Mgmt: 10.132.68.176<br/>irb.10: 192.10.1.1/24 (VLAN 10)"]:::ce
        end

        subgraph DC1_Access ["DC-1 ToR / Leaf Switch Layer"]
            SW["HPE 5710 Switch (SW)<br/>Mgmt: 10.132.68.181<br/>Lo0: 1.0.0.5/32<br/>NET: ...0005.00<br/>BGP: 1.0.0.5"]:::hpe
        end

        subgraph DC1_Spine ["DC-1 Spine / Core Layer"]
            direction LR
            R1["PT10K-36MR-1 (R1)<br/>Mgmt: 10.132.68.171<br/>Lo0: 1.0.0.1/32<br/>RD: 1.0.0.1:101<br/>NET: ...0001.00<br/>SRGB: 580001"]:::juniper
            R2["PT10K-36MR-2 (R2)<br/>Mgmt: 10.132.68.172<br/>Lo0: 1.0.0.2/32<br/>NET: ...0002.00<br/>SRGB: 580002"]:::juniper
        end

        %% CE_1 to PT10K-1 / PT10K-2 Links
        CE1 ===|"et-0/0/48 (Access vlan10) === [E-Line VPWS 100G] === et-0/0/0 (family ccc)"| R1
        CE1 -.->|"et-0/0/50 === 100G === et-0/0/4"| R1
        CE1 -.->|"et-0/0/49 === 100G === et-0/0/0"| R2

        %% Comware to PTX1 / PTX2 (40G DAC Uplinks)
        SW <--->|"FGE1/0/29 (.2) === 100.1.15.0/30 (40G DAC) === et-0/2/11 (.1)"| R1
        SW <--->|"FGE1/0/30 (.2) === 100.1.25.0/30 (40G DAC) === et-0/2/11 (.1)"| R2

        %% Intra-DC1 Links (100G)
        R1 <--->|"et-0/0/8 (.1) === 100.1.12.0/30 (100G) === et-0/0/8 (.2)"| R2
        R1 <--->|"et-0/0/10 (.1) === 100.2.12.0/30 (100G) === et-0/0/10 (.2)"| R2
    end

    %% Data Center 2 Box
    subgraph DC2 ["🏢 Data Center 2 (DC-2)"]
        direction TB

        subgraph DC2_Spine ["DC-2 Spine / Core Layer"]
            direction LR
            R3["PT10K-36MR-3 (R3)<br/>Mgmt: 10.132.68.173<br/>Lo0: 1.0.0.3/32<br/>RD: 1.0.0.3:101<br/>NET: ...0003.00<br/>SRGB: 580003"]:::juniper
            R4["PT10K-36MR-4 (R4)<br/>Mgmt: 10.132.68.174<br/>Lo0: 1.0.0.4/32<br/>NET: ...0004.00<br/>SRGB: 580004"]:::juniper
        end

        subgraph DC2_CE ["DC-2 Customer Edge (CE) Layer"]
            CE2["CE_2 (QFX5120)<br/>Mgmt: 10.132.68.175<br/>irb.10: 192.10.1.2/24 (VLAN 10)"]:::ce
        end

        %% CE_2 to PT10K-3 / PT10K-4 Links
        R3 ===|"et-0/0/0 (family ccc) === [E-Line VPWS 100G] === et-0/0/48 (Access vlan10)"| CE2
        R3 -.->|"et-0/0/4 === 100G === et-0/0/50"| CE2
        R4 -.->|"et-0/0/0 === 100G === et-0/0/49"| CE2

        %% Intra-DC2 Links (100G)
        R3 <--->|"et-0/0/8 (.1) === 100.1.34.0/30 (100G) === et-0/0/8 (.2)"| R4
        R3 <--->|"et-0/0/10 (.1) === 100.2.34.0/30 (100G) === et-0/0/10 (.2)"| R4
    end

    %% Inter-DC (DCI / WAN Backbone) Links (100G)
    R1 <===>|"et-0/2/0 (.1) === 100.1.14.0/30 (100G DCI) === et-0/2/0 (.2)"| R4
    R2 <===>|"et-0/2/0 (.1) === 100.1.23.0/30 (100G DCI) === et-0/2/0 (.2)"| R3
    R2 <===>|"et-0/1/8 (.1) === 100.1.24.0/30 (100G DCI) === et-0/1/8 (.2)"| R4
    R2 <===>|"et-0/1/10 (.1) === 100.2.24.0/30 (100G DCI) === et-0/1/10 (.2)"| R4
```

---

## 2. 전체 장비 식별자 및 파라미터 매핑표

| 장비명 (Hostname) | 소속 DC 및 역할 | 기종 / OS | 관리 IP (MGMT) | Loopback0 / Test IP | BGP Router-ID | ISO NET / ASN | 라우팅 / 서비스 식별자 |
|:---|:---|:---|:---:|:---:|:---:|:---|:---:|
| **PT10K-36MR-1** | **DC-1** Spine / DCI | PTX10001-36MR (Junos-EVO) | `10.132.68.171` | `1.0.0.1/32` | `1.0.0.1` | `49.0000.0010.0000.0001.00` | AS 65000, SRGB `580001`, RD `1.0.0.1:101` |
| **PT10K-36MR-2** | **DC-1** Spine / DCI | PTX10001-36MR (Junos-EVO) | `10.132.68.172` | `1.0.0.2/32` | `1.0.0.2` | `49.0000.0010.0000.0002.00` | AS 65000, SRGB `580002` |
| **HPE-5710** | **DC-1** ToR Switch | FlexFabric 5710 (Comware 7) | `10.132.68.181` | `1.0.0.5/32` | `1.0.0.5` | `49.0000.0010.0000.0005.00` | AS 65000, EVPN ToR |
| **CE_1** | **DC-1** Customer Edge | QFX5120-48Y-8C (Junos) | `10.132.68.176` | `irb.10`: `192.10.1.1/24` | - | VLAN 10 (Access) | E-Line End-1 |
| **PT10K-36MR-3** | **DC-2** Spine / DCI | PTX10001-36MR (Junos-EVO) | `10.132.68.173` | `1.0.0.3/32` | `1.0.0.3` | `49.0000.0010.0000.0003.00` | AS 65000, SRGB `580003`, RD `1.0.0.3:101` |
| **PT10K-36MR-4** | **DC-2** Spine / DCI | PTX10001-36MR (Junos-EVO) | `10.132.68.174` | `1.0.0.4/32` | `1.0.0.4` | `49.0000.0010.0000.0004.00` | AS 65000, SRGB `580004` |
| **CE_2** | **DC-2** Customer Edge | QFX5120-48Y-8C (Junos) | `10.132.68.175` | `irb.10`: `192.10.1.2/24` | - | VLAN 10 (Access) | E-Line End-2 |

---

## 3. 전체 물리 링크 연결 및 인터페이스 IP 상세표

| No | 링크 분류 | 로컬 장비 및 포트 | IP / 설정 | 대향 장비 및 포트 | IP / 설정 | 속도 | 비고 |
|:---:|:---:|:---|:---:|:---|:---:|:---:|:---|
| **1** | **E-Line Service** | **PT10K-1** `et-0/0/0` | `family ccc` (unit 0) | **CE_1** `et-0/0/48` | `Access vlan10` | **100G** | **EVPN-VPWS 활성화** |
| **2** | **DC-1 CE Link** | **PT10K-1** `et-0/0/4` | 100G Physical | **CE_1** `et-0/0/50` | 100G Physical | 100G | CE_1 이중화 링크 |
| **3** | **DC-1 CE Link** | **PT10K-2** `et-0/0/0` | 100G Physical | **CE_1** `et-0/0/49` | 100G Physical | 100G | CE_1 이중화 링크 |
| **4** | **E-Line Service** | **PT10K-3** `et-0/0/0` | `family ccc` (unit 0) | **CE_2** `et-0/0/48` | `Access vlan10` | **100G** | **EVPN-VPWS 활성화** |
| **5** | **DC-2 CE Link** | **PT10K-3** `et-0/0/4` | 100G Physical | **CE_2** `et-0/0/50` | 100G Physical | 100G | CE_2 이중화 링크 |
| **6** | **DC-2 CE Link** | **PT10K-4** `et-0/0/0` | 100G Physical | **CE_2** `et-0/0/49` | 100G Physical | 100G | CE_2 이중화 링크 |
| **7** | **DC-1 Access** | **PT10K-1** `et-0/2/11`| `100.1.15.1/30` | **HPE-5710** `FGE1/0/29`| `100.1.15.2/30` | **40G** | IS-IS, BGP EVPN |
| **8** | **DC-1 Access** | **PT10K-2** `et-0/2/11`| `100.1.25.1/30` | **HPE-5710** `FGE1/0/30`| `100.1.25.2/30` | **40G** | IS-IS, BGP EVPN |
| **9** | **Intra DC-1** | **PT10K-1** `et-0/0/8` | `100.1.12.1/30` | **PT10K-2** `et-0/0/8` | `100.1.12.2/30` | 100G | IS-IS, MPLS |
| **10**| **Intra DC-1** | **PT10K-1** `et-0/0/10`| `100.2.12.1/30` | **PT10K-2** `et-0/0/10`| `100.2.12.2/30` | 100G | IS-IS, MPLS |
| **11**| **Intra DC-2** | **PT10K-3** `et-0/0/8` | `100.1.34.1/30` | **PT10K-4** `et-0/0/8` | `100.1.34.2/30` | 100G | IS-IS, MPLS |
| **12**| **Intra DC-2** | **PT10K-3** `et-0/0/10`| `100.2.34.1/30` | **PT10K-4** `et-0/0/10`| `100.2.34.2/30` | 100G | IS-IS, MPLS |
| **13**| **DCI (WAN)** | **PT10K-1** `et-0/2/0` | `100.1.14.1/30` | **PT10K-4** `et-0/2/0` | `100.1.14.2/30` | 100G | IS-IS, MPLS |
| **14**| **DCI (WAN)** | **PT10K-2** `et-0/2/0` | `100.1.23.1/30` | **PT10K-3** `et-0/2/0` | `100.1.23.2/30` | 100G | IS-IS, MPLS |
| **15**| **DCI (WAN)** | **PT10K-2** `et-0/1/8` | `100.1.24.1/30` | **PT10K-4** `et-0/1/8` | `100.1.24.2/30` | 100G | IS-IS, MPLS |
| **16**| **DCI (WAN)** | **PT10K-2** `et-0/1/10`| `100.2.24.1/30` | **PT10K-4** `et-0/1/10`| `100.2.24.2/30` | 100G | IS-IS, MPLS |

---

## 4. E-Line (EVPN-VPWS over SR-MPLS) 서비스 상세 파라미터

* **인스턴스명**: `EVPN-VPWS-101`
* **인스턴스 타입**: `evpn-vpws`
* **Encapsulation**: `ethernet-ccc` (Port-mode) / `family ccc`
* **VRF Target**: `target:65000:101` (Both Ends)
* **Local / Remote 매핑**:
  - **PT10K-1 (DC-1)**: RD `1.0.0.1:101` (lo0 기반), Local SID `11`, Remote SID `21`
  - **PT10K-3 (DC-2)**: RD `1.0.0.3:101` (lo0 기반), Local SID `21`, Remote SID `11`
* **테스트 서브넷 (CE irb.10)**:
  - **CE_1 (DC-1, 10.132.68.176)**: `192.10.1.1/24` (irb.10, VLAN 10 Access on `et-0/0/48`)
  - **CE_2 (DC-2, 10.132.68.175)**: `192.10.1.2/24` (irb.10, VLAN 10 Access on `et-0/0/48`)
* **종단 간 Ping 검증 결과**: **5/5 수신 (Packet Loss 0.0%, RTT avg 7.3ms)**
