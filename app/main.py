"""
서울시 실시간 도시데이터 MCP 통합 공간 관제 대시보드 백엔드 메인 (FastAPI)
"""

import asyncio
import os
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.cache import cache_short, cache_medium, cache_long
from app.mcp_client import call_mcp_tool, get_mcp_health_status

app = FastAPI(
    title="Seoul Real-Time Spatial Monitoring Gateway",
    description="서울시 실시간 도시데이터 MCP 연동 및 반응형 관제 대시보드 프록시 백엔드",
    version="1.0.0"
)

# 정적 디렉토리 경로 지정
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")


@app.get("/api/mcp-status")
async def mcp_status():
    """현재 MCP 연결 및 Fallback 작동 상태 확인"""
    return get_mcp_health_status()


@app.get("/api/pois")
async def get_pois():
    """서울시 전체 주요 POI 목록 반환 (24시간 캐싱)"""
    if "pois" not in cache_long:
        pois_data = await call_mcp_tool("list_pois")
        cache_long["pois"] = pois_data
    return cache_long["pois"]


@app.get("/api/surge-ranking")
async def get_surge_ranking():
    """3분 주기 인구 급증 감지 순위 반환 (3분 캐싱)"""
    if "surge" not in cache_short:
        surge_data = await call_mcp_tool("get_population_ranking", {"type": "급증"})
        cache_short["surge"] = surge_data
    return cache_short["surge"]


@app.get("/api/poi-detail/{poi_id}")
async def get_poi_detail(poi_id: str):
    """
    단일 POI에 대한 6개 영역 도구 비동기 병렬 조회 (/api/poi-detail/{poi_id})
    (asyncio.gather 사용, 10분 캐싱)
    """
    cache_key = f"detail_{poi_id}"
    if cache_key in cache_medium:
        return cache_medium[cache_key]

    # 10개 MCP 도구 병렬 비동기 수행
    results = await asyncio.gather(
        call_mcp_tool("get_population", {"poild": poi_id}),
        call_mcp_tool("get_population_prediction", {"poild": poi_id}),
        call_mcp_tool("list_events", {"poild": poi_id}),
        call_mcp_tool("get_consumption", {"poild": poi_id}),
        call_mcp_tool("get_industry_ranking", {"poild": poi_id}),
        call_mcp_tool("get_bus_usage", {"poild": poi_id}),
        call_mcp_tool("get_subway_usage", {"poild": poi_id}),
        call_mcp_tool("list_parking_lots", {"poild": poi_id}),
        call_mcp_tool("list_bike_stations", {"poild": poi_id}),
        call_mcp_tool("get_weather", {"poild": poi_id}),
        call_mcp_tool("get_air_quality", {"poild": poi_id}),
        return_exceptions=True
    )

    (
        pop, pop_pred, events, cons, ind_rank,
        bus_stat, sub_stat, parking, bikes, weather, air
    ) = results

    # 예외 발생 시 안전 처리 (Empty fallback)
    detail_data = {
        "poiId": poi_id,
        "population": pop if not isinstance(pop, Exception) else None,
        "prediction": pop_pred if not isinstance(pop_pred, Exception) else None,
        "events": events if isinstance(events, list) else [],
        "consumption": {
            "summary": cons if not isinstance(cons, Exception) else None,
            "industryRanking": ind_rank if isinstance(ind_rank, list) else []
        },
        "transport": {
            "bus": bus_stat if not isinstance(bus_stat, Exception) else None,
            "subway": sub_stat if not isinstance(sub_stat, Exception) else None
        },
        "facilities": {
            "parkingLots": parking if isinstance(parking, list) else [],
            "bikeStations": bikes if isinstance(bikes, list) else []
        },
        "environment": {
            "weather": weather if not isinstance(weather, Exception) else None,
            "air": air if not isinstance(air, Exception) else None
        }
    }

    cache_medium[cache_key] = detail_data
    return detail_data


# 정적 파일 서빙 연결
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.get("/")
    async def serve_index():
        return FileResponse(os.path.join(STATIC_DIR, "index.html"))
