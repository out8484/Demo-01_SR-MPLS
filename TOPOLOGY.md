# Network Topology & Addressing Architecture (`Demo-01_SR-MPLS`)

> 🌐 **Live Interactive Demo**: https://demo-01-sr-mpls.streamlit.app/  
> 🖥️ **Dashboard UI**: [Service_Topology_대시보드_v1.0.html](./Service_Topology_%EB%8C%80%EC%8B%9C%EB%B3%B4%EB%93%9C_v1.0.html) | **Visual Editor**: [Network_Topology_Studio_v1.0.html](./Network_Topology_Studio_v1.0.html) | **Device Access Server**: [access_device.py](./access_device.py) | **Verification Guide**: [service_check/eline-svc-check.txt](./service_check/eline-svc-check.txt)

이 문서는 **주니퍼 PTX10001-36MR 라우터 패브릭(4대)**, **HPE FlexFabric 5710 스위치(1대)**, 그리고 **QFX5120 CE 스위치(2대)**로 구성된 2개 데이터 센터(DC-1, DC-2)의 **PTX 1·2 ↔ PTX 3·4 마주보는 물리/논리 토폴로지**, 인터페이스 포트명, IP 주소 체계 및 **EVPN-VPWS E-Line** 서비스 설계를 정리한 문서입니다.

---

## 1. Face-to-Face Network Topology Diagram (PTX 1·2 ↔ PTX 3·4)

```mermaid
flowchart LR
    classDef juniper fill:#e8f4fd,stroke:#0b66c3,stroke-width:2px,color:#0b3c6d,font-weight:bold;
    classDef hpe fill:#fdf0e6,stroke:#e65c00,stroke-width:2px,color:#803300,font-weight:bold;
    classDef ce fill:#e6fffa,stroke:#319795,stroke-width:2px,color:#234e52,font-weight:bold;

    subgraph DC1 ["🏢 Data Center 1 (DC-1)"]
        direction LR
        subgraph DC1_EDGE ["Edge / Access"]
            CE1["CE_1 (QFX5120)<br/>Mgmt: 10.132.68.176<br/>irb.10: 192.10.1.1/24"]:::ce
            SW["HPE-5710 (SW)<br/>Mgmt: 10.132.68.181<br/>Lo0: 1.0.0.5/32"]:::hpe
        end

        subgraph DC1_CORE ["DC-1 Spine / DCI"]
            R1["PT10K-36MR-1 (R1)<br/>Mgmt: 10.132.68.171<br/>Lo0: 1.0.0.1/32 | SID: 580001<br/>RD: 1.0.0.1:101"]:::juniper
            R2["PT10K-36MR-2 (R2)<br/>Mgmt: 10.132.68.172<br/>Lo0: 1.0.0.2/32 | SID: 580002"]:::juniper
        end

        CE1 ===|"et-0/0/48 ↔ et-0/0/0 (E-Line 100G)"| R1
        CE1 -.->|"et-0/0/50 ↔ et-0/0/4 (100G)"| R1
        CE1 -.->|"et-0/0/49 ↔ et-0/0/0 (100G)"| R2

        SW <--->|"FGE1/0/29 ↔ et-0/2/11 (40G / 100.1.15.0/30)"| R1
        SW <--->|"FGE1/0/30 ↔ et-0/2/11 (40G / 100.1.25.0/30)"| R2

        R1 <--->|"et-0/0/8 (100.1.12.0/30)<br/>et-0/0/10 (100.2.12.0/30)"| R2
    end

    subgraph DC2 ["🏢 Data Center 2 (DC-2)"]
        direction LR
        subgraph DC2_CORE ["DC-2 Spine / DCI"]
            R3["PT10K-36MR-3 (R3)<br/>Mgmt: 10.132.68.173<br/>Lo0: 1.0.0.3/32 | SID: 580003<br/>RD: 1.0.0.3:101"]:::juniper
            R4["PT10K-36MR-4 (R4)<br/>Mgmt: 10.132.68.174<br/>Lo0: 1.0.0.4/32 | SID: 580004"]:::juniper
        end

        subgraph DC2_EDGE ["Edge"]
            CE2["CE_2 (QFX5120)<br/>Mgmt: 10.132.68.175<br/>irb.10: 192.10.1.2/24"]:::ce
        end

        R3 <--->|"et-0/0/8 (100.1.34.0/30)<br/>et-0/0/10 (100.2.34.0/30)"| R4

        R3 ===|"et-0/0/0 ↔ et-0/0/48 (E-Line 100G)"| CE2
        R3 -.->|"et-0/0/4 ↔ et-0/0/50 (100G)"| CE2
        R4 -.->|"et-0/0/0 ↔ et-0/0/49 (100G)"| CE2
    end

    %% Inter-DC (DCI / WAN Backbone) Face-to-Face Links (4x 100G)
    R1 <===>|"et-0/2/0 (100.1.14.0/30 DCI)"| R4
    R2 <===>|"et-0/2/0 (100.1.23.0/30 DCI)"| R3
    R2 <===>|"et-0/1/8 (100.1.24.0/30 DCI)"| R4
    R2 <===>|"et-0/1/10 (100.2.24.0/30 DCI)"| R4
```

---

## 2. 전체 장비 식별자 및 파라미터 매핑표

| 장비명 (Hostname) | 소속 DC 및 역할 | 기종 / OS | 관리 IP (MGMT) | Loopback0 / Test IP | BGP Router-ID | ISO NET / ASN | 라우팅 / 서비스 식별자 |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| **PT10K-36MR-1** | **DC-1** Spine / DCI | PTX10001-36MR (Junos-EVO) | `10.132.68.171` | `1.0.0.1/32` | `1.0.0.1` | `49.0000.0010.0000.0001.00` | AS 65000, SRGB `580001`, RD `1.0.0.1:101` |
| **PT10K-36MR-2** | **DC-1** Spine / DCI | PTX10001-36MR (Junos-EVO) | `10.132.68.172` | `1.0.0.2/32` | `1.0.0.2` | `49.0000.0010.0000.0002.00` | AS 65000, SRGB `580002` |
| **HPE-5710** | **DC-1** ToR Switch | FlexFabric 5710 (Comware 7) | `10.132.68.181` | `1.0.0.5/32` | `1.0.0.5` | `49.0000.0010.0000.0005.00` | AS 65000, EVPN ToR |
| **CE_1** | **DC-1** Customer Edge | QFX5120-48Y-8C (Junos) | `10.132.68.176` | `irb.10`: `192.10.1.1/24` | - | VLAN 10 (Access) | E-Line End-1 |
| **PT10K-36MR-3** | **DC-2** Spine / DCI | PTX10001-36MR (Junos-EVO) | `10.132.68.173` | `1.0.0.3/32` | `1.0.0.3` | `49.0000.0010.0000.0003.00` | AS 65000, SRGB `580003`, RD `1.0.0.3:101` |
| **PT10K-36MR-4** | **DC-2** Spine / DCI | PTX10001-36MR (Junos-EVO) | `10.132.68.174` | `1.0.0.4/32` | `1.0.0.4` | `49.0000.0010.0000.0004.00` | AS 65000, SRGB `580004` |
| **CE_2** | **DC-2** Customer Edge | QFX5120-48Y-8C (Junos) | `10.132.68.175` | `irb.10`: `192.10.1.2/24` | - | VLAN 10 (Access) | E-Line End-2 |

---

## 3. 전체 물리 링크 연결 및 인터페이스 IP 상세표 (16 Links)

| No | 링크 분류 | 로컬 장비 및 포트 | IP / 설정 | 대향 장비 및 포트 | IP / 설정 | 속도 | 비고 |
| :---: | :---: | :--- | :---: | :--- | :---: | :---: | :--- |
| **1** | **E-Line Service** | **PT10K-1** `et-0/0/0` | `family ccc` (unit 0) | **CE_1** `et-0/0/48` | `Access vlan10` | **100G** | **EVPN-VPWS 활성화** |
| **2** | **DC-1 CE Link** | **PT10K-1** `et-0/0/4` | 100G Physical | **CE_1** `et-0/0/50` | 100G Physical | 100G | CE_1 이중화 링크 |
| **3** | **DC-1 CE Link** | **PT10K-2** `et-0/0/0` | 100G Physical | **CE_1** `et-0/0/49` | 100G Physical | 100G | CE_1 이중화 링크 |
| **4** | **E-Line Service** | **PT10K-3** `et-0/0/0` | `family ccc` (unit 0) | **CE_2** `et-0/0/48` | `Access vlan10` | **100G** | **EVPN-VPWS 활성화** |
| **5** | **DC-2 CE Link** | **PT10K-3** `et-0/0/4` | 100G Physical | **CE_2** `et-0/0/50` | 100G Physical | 100G | CE_2 이중화 링크 |
| **6** | **DC-2 CE Link** | **PT10K-4** `et-0/0/0` | 100G Physical | **CE_2** `et-0/0/49` | 100G Physical | 100G | CE_2 이중화 링크 |
| **7** | **DC-1 Access** | **PT10K-1** `et-0/2/11` | `100.1.15.1/30` | **HPE-5710** `FGE1/0/29` | `100.1.15.2/30` | **40G** | IS-IS, BGP EVPN |
| **8** | **DC-1 Access** | **PT10K-2** `et-0/2/11` | `100.1.25.1/30` | **HPE-5710** `FGE1/0/30` | `100.1.25.2/30` | **40G** | IS-IS, BGP EVPN |
| **9** | **Intra DC-1** | **PT10K-1** `et-0/0/8` | `100.1.12.1/30` | **PT10K-2** `et-0/0/8` | `100.1.12.2/30` | 100G | IS-IS, MPLS |
| **10** | **Intra DC-1** | **PT10K-1** `et-0/0/10` | `100.2.12.1/30` | **PT10K-2** `et-0/0/10` | `100.2.12.2/30` | 100G | IS-IS, MPLS |
| **11** | **Intra DC-2** | **PT10K-3** `et-0/0/8` | `100.1.34.1/30` | **PT10K-4** `et-0/0/8` | `100.1.34.2/30` | 100G | IS-IS, MPLS |
| **12** | **Intra DC-2** | **PT10K-3** `et-0/0/10` | `100.2.34.1/30` | **PT10K-4** `et-0/0/10` | `100.2.34.2/30` | 100G | IS-IS, MPLS |
| **13** | **DCI (WAN)** | **PT10K-1** `et-0/2/0` | `100.1.14.1/30` | **PT10K-4** `et-0/2/0` | `100.1.14.2/30` | 100G | IS-IS, MPLS |
| **14** | **DCI (WAN)** | **PT10K-2** `et-0/2/0` | `100.1.23.1/30` | **PT10K-3** `et-0/2/0` | `100.1.23.2/30` | 100G | IS-IS, MPLS |
| **15** | **DCI (WAN)** | **PT10K-2** `et-0/1/8` | `100.1.24.1/30` | **PT10K-4** `et-0/1/8` | `100.1.24.2/30` | 100G | IS-IS, MPLS |
| **16** | **DCI (WAN)** | **PT10K-2** `et-0/1/10` | `100.2.24.1/30` | **PT10K-4** `et-0/1/10` | `100.2.24.2/30` | 100G | IS-IS, MPLS |

---

## 4. E-Line (EVPN-VPWS over SR-MPLS) 서비스 상세 파라미터

* **인스턴스명**: `EVPN-VPWS-101` (`instance-type evpn-vpws`, `control-word` 활성화)
* **Encapsulation**: `ethernet-ccc` (Port-mode) / `family ccc`
* **VRF Target**: `target:65000:101` (양단 동일)
* **Local / Remote 매핑 및 라벨 스택**:
  * **PT10K-1 (DC-1)**: RD `1.0.0.1:101`, Local SID `11`, Remote SID `21`, Advertised Label `26` → 송신 시 `Push 27 (Service), Push 580003 (Top Transport)` + 3-Way ECMP (`et-0/0/8`, `et-0/0/10`, `et-0/2/0`)
  * **PT10K-3 (DC-2)**: RD `1.0.0.3:101`, Local SID `21`, Remote SID `11`, Advertised Label `27` → 송신 시 `Push 26 (Service), Push 580001 (Top Transport)` + 3-Way ECMP (`et-0/2/0`, `et-0/0/8`, `et-0/0/10`)
* **테스트 서브넷 (CE `irb.10`)**:
  * **CE_1 (DC-1)**: `192.10.1.1/24` (VLAN 10 Access on `et-0/0/48`)
  * **CE_2 (DC-2)**: `192.10.1.2/24` (VLAN 10 Access on `et-0/0/48`)
* **종단 간 Ping 검증 결과**: **5/5 수신 (Packet Loss 0.0%, RTT avg 7.3ms)**
