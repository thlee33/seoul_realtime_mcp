"""
인메모리 캐시 관리 모듈 (cachetools TTLCache 기반)
"""

from cachetools import TTLCache

# 목적별 인메모리 캐시 인스턴스 (TTL 분리)
cache_short = TTLCache(maxsize=1000, ttl=180)   # 3분 (급증 랭킹, 잔여량 현황)
cache_medium = TTLCache(maxsize=1000, ttl=600)  # 10분 (인구, 소비, 날씨, 상세 종합)
cache_long = TTLCache(maxsize=100, ttl=86400)   # 24시간 (POI 기본 목록)


def clear_all_caches():
    """모든 캐시 초기화 함수"""
    cache_short.clear()
    cache_medium.clear()
    cache_long.clear()
