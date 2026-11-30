# Topology Version History

본 문서는 `Service_Topology` 및 `Network_Topology_Studio` 구성도의 변경 이력을 Semantic Versioning 규칙에 따라 관리합니다.

- **Major 버전 증가 (`v1.0` → `v2.0`)**: 장비 추가/삭제, 토폴로지 구조 변경, 대규모 서비스 개통/변경 등 큰 변경 사항
- **Minor 버전 증가 (`v1.0` → `v1.1`)**: 노드 위치 이동, 포트/설명 수정, 소규모 설정 변경 등 작은 변경 사항

| Timestamp | File | Version | Type | Change Summary |
| :--- | :--- | :---: | :---: | :--- |
| 2026-11-17 11:15:00 | `Service_Topology_v1.0.html` | **v1.0** | `MAJOR` | DC-1(PTX1,2) ↔ DC-2(PTX3,4) 마주보는 토폴로지 전환, 마우스 클릭 위치 Show/Config 컨텍스트 메뉴 및 버전 관리 탑재 (기존 `DC_Fabric_Topology_v1.0.html` 대체) |
| 2026-11-17 11:15:00 | `Network_Topology_Studio_v1.0.html` | **v1.0** | `MAJOR` | DC-1(PTX1,2) ↔ DC-2(PTX3,4) 마주보는 토폴로지 전환, 이웃 격리 포커스 뷰, 웹 편집기 및 버전 관리 탑재 (기존 `Network_Topology_Studio.html` 대체) |
| 2026-11-30 10:14:00 | `Demo-01_SR-MPLS.py` / `Demo-01_SR-MPLS.html` | **v1.0** | `MINOR` | 리포지터리명과 일치하도록 실행 파일명 통일 (`streamlit_app.py` → `Demo-01_SR-MPLS.py`, `Service_Topology_v1.0.html` → `Demo-01_SR-MPLS.html`) |
