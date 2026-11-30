# Version History (`Demo-01_SR-MPLS`)

본 문서는 `Demo-01_SR-MPLS` 프로젝트(Streamlit 웹 포털 `Demo-01_SR-MPLS.py`, `Service_Topology_대시보드` HTML, `Network_Topology_Studio` 편집기, `access_device.py` 장비 접속 서버)의 변경 이력을 Semantic Versioning 규칙에 따라 관리합니다.

- **Major 버전 증가 (`v1.0` → `v2.0`)**: 장비 추가/삭제, 토폴로지 구조 변경, 대규모 서비스 개통/변경 등 큰 변경 사항
- **Minor 버전 증가 (`v1.0` → `v1.1`)**: 노드 위치 이동, UI/레이아웃 개선, 파일 정리, 소규모 설정 변경 등 작은 변경 사항

| Timestamp | Target Files | Version | Type | Change Summary |
| :--- | :--- | :---: | :---: | :--- |
| 2026-11-17 11:15:00 | `Demo-01_SR-MPLS.html` *(구 `Service_Topology_v1.0.html`)* | **v1.0** | `MAJOR` | DC-1(PTX1,2) ↔ DC-2(PTX3,4) 마주보는 토폴로지 전환, 마우스 클릭 위치 Show/Config 컨텍스트 메뉴, Live 백엔드(`topology_server.py`) 및 버전 관리 탑재 |
| 2026-11-17 11:15:00 | `Network_Topology_Studio_v1.0.html` | **v1.0** | `MAJOR` | DC-1(PTX1,2) ↔ DC-2(PTX3,4) 마주보는 토폴로지 전환, 이웃 격리 포커스 뷰, 웹 편집기 및 버전 관리 탑재 |
| 2026-11-17 11:27:00 | `Demo-01_SR-MPLS.html` | **v1.0** | `MINOR` | Show/Config 출력 가로 스크롤(`white-space: pre`), 모달 마우스 크기 조절·최대화 버튼 추가, Offline 배너 동기화 수정 |
| 2026-11-30 10:04:00 | `Demo-01_SR-MPLS.py`, `.streamlit/config.toml`, `requirements.txt` | **v1.0** | `MAJOR` | GitHub(`out8484/Demo-01_SR-MPLS`) 저장소 생성, 평문 비밀번호 제거(`.env` 분리), Cloud Demo 모드 내장 Streamlit 웹 포털 배포 (`https://demo-01-sr-mpls.streamlit.app/`) |
| 2026-11-30 10:12:00 | `Demo-01_SR-MPLS.py` | **v1.0** | `MINOR` | 와이드스크린 레이아웃 개선 (사이드바 기본 접힘, 상단 가로 네비게이션, 반응형 헤더/패널 CSS 적용) |
| 2026-11-30 10:14:00 | `Demo-01_SR-MPLS.py`, `Demo-01_SR-MPLS.html`, `topology_server.py` | **v1.0** | `MINOR` | 리포지터리명과 일치하도록 실행 파일명 통일 (`streamlit_app.py` → `Demo-01_SR-MPLS.py`, `Service_Topology_v1.0.html` → `Demo-01_SR-MPLS.html`) 및 Streamlit 엔트리포인트 재연결 |
| 2026-11-30 10:26:00 | `devices.yaml`, `service check/` | **v1.0** | `MINOR` | 중복·구버전 파일 제거 (루트 `devices.yaml` 및 공백 폴더 `service check/` 삭제) |
| 2026-11-30 10:31:00 | `README.md`, `TOPOLOGY.md`, `VERSIONS.md` | **v1.0** | `MINOR` | 최신 리포지터리 구조, Streamlit 공개 URL, Python/HTML 역할 설명 및 마주보는 Mermaid 토폴로지 문서 일괄 업데이트 |
| 2026-11-30 10:39:00 | `Service_Topology_대시보드_v1.0.html`, `access_device.py` | **v1.0** | `MINOR` | 직관적 역할 구분을 위해 파일명 변경 (`Demo-01_SR-MPLS.html` → `Service_Topology_대시보드_v1.0.html`, `topology_server.py` → `access_device.py`) 및 문서·코드 참조 일괄 반영 |
| 2026-11-30 11:13:00 | `Demo-01_SR-MPLS_v1.0.html`, `Demo-01_SR-MPLS.py` | **v1.0** | `MAJOR` | 분리되어 있던 대시보드(`Service_Topology_대시보드_v1.0.html`)와 편집기(`Network_Topology_Studio_v1.0.html`)를 단일 통합 파일 **`Demo-01_SR-MPLS_v1.0.html`**로 병합 (상단 대시보드 ↔ 편집·이웃격리 모드 전환) |
