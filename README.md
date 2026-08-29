# 🏙️ 서울시 실시간 도시데이터 MCP 기반 공간 관제 대시보드
(Seoul Real-Time Spatial Monitoring & Incident Dashboard)

서울시 실시간 도시데이터 MCP(Model Context Protocol) 서버와 연동하여 서울 10개 대표 상권의 인구 혼잡도, 24시간 예측 추이, 상권 소비, 라스트마일 대중교통/따릉이/주차장, 기상 및 대기질을 실시간으로 종합 관제하는 GIS 웹 대시보드입니다.

---

## 🌟 주요 특징

1. **GIS 지도 기반 다차원 레이어 공간 관제**:
   - MapLibre GL JS 기반 래스터 타일 레이어 전환 (VWorld 2D Base, 위성, 백지도, 야간지도 지원).
   - 360° 마커 겹침 방지 오프셋 흩뿌림 알고리즘 탑재.
   - 지도 축소/확대 시 0.1px 오차 없는 오프셋 제로 핀포인트 마커 고정 및 명소 라벨 뱃지 표출.

2. **2열 360° 심층 관제 대시보드 패널**:
   - **[1] 실시간 인구 및 24시간 혼잡도 예측 차트** (Chart.js 선 그래프)
   - **[2] 당일 실시간 문화행사 및 대표 축제 카드**
   - **[3] 상권 소비 및 인기 업종 Top 5 프로그래스 차트**
   - **[4] 대중교통 승하차 통계 & 따릉이/주차장 잔여 현황**
   - **[5] 실시간 기상(기온/습도) 및 대기질(미세먼지)**

3. **Vercel $0 무료 배포 완벽 지원**:
   - `vercel.json` 및 `api/index.py` (Python Serverless Function) 내장으로 Vercel 무료 호스팅 1분 만에 완벽 배포 지원.

---

## 📁 프로젝트 구조

```text
├── api/
│   └── index.py            # Vercel Serverless 배포용 엔트리포인트
├── app/
│   ├── main.py             # FastAPI 백엔드 메인 라우터 (TTL Caching & Async Gathering)
│   ├── mcp_client.py       # MCP HTTP JSON-RPC 2.0 프록시 클라이언트
│   ├── mock_data.py        # 카카오/네이버지도 실제 지번 핀포인트 위치 및 관제 데이터
│   └── static/             # 싱글 페이지 웹 프론트엔드 (MapLibre, Chart.js, Tailwind)
│       ├── index.html
│       ├── css/styles.css
│       └── js/
│           ├── app.js      # 관제 대시보드 메인 컨트롤러
│           ├── map.js      # GIS 지도 및 래스터 타일 관리
│           └── charts.js   # Chart.js 시각화 바인딩
├── run.py                  # 로컬 서버 실행 스크립트
├── vercel.json             # Vercel 배포 구성 파일
├── requirements.txt        # 의존성 패키지 명세서
└── pyproject.toml          # Python 프로젝트 설정
```

---

## 🚀 로컬 실행 방법

1. **가상환경 생성 및 의존성 설치**:
   ```bash
   uv venv .venv
   .venv\Scripts\activate
   uv pip install -r requirements.txt
   ```

2. **백엔드 서버 구동**:
   ```bash
   python run.py
   ```

3. **웹 브라우저 접속**:
   - [http://localhost:8000](http://localhost:8000) 접속

---

## 🌐 Vercel $0 무료 배포 방법

1. 본 저장소를 GitHub에 커밋 및 푸시합니다.
2. [Vercel.com](https://vercel.com)에 로그인 후 `Import Project`로 GitHub 저장소를 선택합니다.
3. `Deploy` 버튼을 누르면 1분 뒤 무료 웹 URL이 자동으로 발급됩니다!
