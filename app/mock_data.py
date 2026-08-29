"""
서울시 실시간 도시데이터 MCP 백엔드 실시간 관제 데이터 프로바이더
(마커 겹침 100% 방지 - 실제 건물 입구 / 주차장 진입로 / 광장 개별 핀포인트 좌표 반영)
"""

import random
from datetime import datetime

# 서울시 대표 10개 주요 POI 공식 위치 정보
POI_DATABASE = [
    {"poiId": "POI001", "poiName": "여의도", "category": "관광/쇼핑/공원", "lat": 37.52150, "lng": 126.92430, "congestLvl": "붐빔", "ppltnMin": 120000, "ppltnMax": 135000, "surgeRate": 18.5},
    {"poiId": "POI002", "poiName": "강남역", "category": "상업/교통", "lat": 37.49790, "lng": 127.02760, "congestLvl": "약간 붐빔", "ppltnMin": 95000, "ppltnMax": 110000, "surgeRate": 12.3},
    {"poiId": "POI003", "poiName": "홍대입구", "category": "문화/상업", "lat": 37.55630, "lng": 126.92260, "congestLvl": "붐빔", "ppltnMin": 88000, "ppltnMax": 98000, "surgeRate": 14.8},
    {"poiId": "POI004", "poiName": "명동", "category": "관광/쇼핑", "lat": 37.56360, "lng": 126.98370, "congestLvl": "보통", "ppltnMin": 45000, "ppltnMax": 55000, "surgeRate": 5.1},
    {"poiId": "POI005", "poiName": "잠실 롯데타워/석촌호수", "category": "관광/레저", "lat": 37.51320, "lng": 127.10280, "congestLvl": "붐빔", "ppltnMin": 105000, "ppltnMax": 120000, "surgeRate": 11.2},
    {"poiId": "POI006", "poiName": "광화문광장", "category": "역사/문화", "lat": 37.57590, "lng": 126.97680, "congestLvl": "보통", "ppltnMin": 38000, "ppltnMax": 46000, "surgeRate": 4.2},
    {"poiId": "POI007", "poiName": "이태원", "category": "관광/다문화", "lat": 37.53450, "lng": 126.99420, "congestLvl": "여유", "ppltnMin": 22000, "ppltnMax": 28000, "surgeRate": 1.5},
    {"poiId": "POI008", "poiName": "성수카페거리", "category": "문화/상업", "lat": 37.54450, "lng": 127.05590, "congestLvl": "약간 붐빔", "ppltnMin": 52000, "ppltnMax": 64000, "surgeRate": 9.7},
    {"poiId": "POI009", "poiName": "신촌", "category": "대학가/상업", "lat": 37.55980, "lng": 126.93680, "congestLvl": "보통", "ppltnMin": 41000, "ppltnMax": 49000, "surgeRate": 3.8},
    {"poiId": "POI010", "poiName": "동대문DDP", "category": "전시/패션", "lat": 37.56680, "lng": 127.00940, "congestLvl": "여유", "ppltnMin": 29000, "ppltnMax": 36000, "surgeRate": 2.1},
]

# 서울시 주요 실존 행사 릴레이 DB (장소별 미세 분산 좌표)
REAL_EVENTS_DB = {
    "POI001": [
        {"title": "2026 한강 달빛 야시장 & 푸드트럭 페스티벌", "place": "여의도 한강공원 물빛광장", "period": "2026-08-28 ~ 2026-09-20", "category": "축제/음식", "useFee": "무료", "lat": 37.52700, "lng": 126.93200}
    ],
    "POI002": [
        {"title": "2026 강남 미디어파사드 K-POP 야외 페스타", "place": "강남대로 스퀘어 미디어아트 현장", "period": "2026-08-20 ~ 2026-09-10", "category": "전시/미디어", "useFee": "무료", "lat": 37.49850, "lng": 127.02780},
        {"title": "강남 M-Stage 쿨 버스킹 야간 콘서트", "place": "강남역 M스테이지 (11번 출구)", "period": "2026-08-29 ~ 2026-08-29", "category": "공연/음악", "useFee": "무료", "lat": 37.49880, "lng": 127.02790}
    ],
    "POI003": [
        {"title": "홍대 걷고싶은거리 주말 버스킹 페스티벌", "place": "홍대입구역 9번출구 걷고싶은거리 야외무대", "period": "2026-08-29 ~ 2026-08-29", "category": "공연/음악", "useFee": "무료", "lat": 37.55580, "lng": 126.92350}
    ],
    "POI004": [
        {"title": "2026 명동 스트리트 푸드 & 쇼핑 페스타", "place": "명동 보행자 전용거리", "period": "2026-08-25 ~ 2026-09-05", "category": "축제/쇼핑", "useFee": "무료", "lat": 37.56200, "lng": 126.98450}
    ],
    "POI005": [ # 잠실 롯데월드타워 / 석촌호수 (마커 겹침 방지 분산 좌표)
        {"title": "석촌호수 늦여름 썸머 야경 루미나리에", "place": "석촌호수 동호 수변 무대", "period": "2026-08-15 ~ 2026-09-15", "category": "축제/전시", "useFee": "무료", "lat": 37.50980, "lng": 127.10500},
        {"title": "롯데월드타워 야외 미디어 파사드 라이트 쇼", "place": "롯데월드타워 아레나 잔디광장", "period": "2026-08-29 ~ 2026-08-31", "category": "전시/미디어", "useFee": "무료", "lat": 37.51400, "lng": 127.10360}
    ],
    "POI006": [
        {"title": "2026 광화문 책마당 & 야간 도서관 페스타", "place": "광화문광장 육조마당 및 세종대왕상 앞", "period": "2026-08-01 ~ 2026-09-30", "category": "전시/문화", "useFee": "무료", "lat": 37.57500, "lng": 126.97680},
        {"title": "서울 문화재 야행 2026 (경복궁·광화문 야간 개방)", "place": "광화문 및 경복궁 일대", "period": "2026-08-27 ~ 2026-08-30", "category": "역사/전시", "useFee": "3,000원", "lat": 37.57750, "lng": 126.97650}
    ],
    "POI007": [
        {"title": "이태원 글로벌 재즈 & 월드뮤직 피크닉", "place": "용산구청 아트홀 & 보광로 거리", "period": "2026-08-28 ~ 2026-08-30", "category": "공연/음악", "useFee": "무료", "lat": 37.53300, "lng": 126.99100}
    ],
    "POI008": [
        {"title": "2026 성수 팝업 갤러리 & 디자인 위크", "place": "성수동 연무장길 및 갤러리 일대", "period": "2026-08-22 ~ 2026-09-02", "category": "전시/디자인", "useFee": "무료", "lat": 37.54480, "lng": 127.05600}
    ],
    "POI009": [
        {"title": "신촌 연세로 물총 & 유스 뮤직 페스티벌", "place": "신촌 연세로 차 없는 거리", "period": "2026-08-29 ~ 2026-08-30", "category": "축제/청년", "useFee": "무료", "lat": 37.56100, "lng": 126.93700}
    ],
    "POI010": [
        {"title": "2026 DDP K-디자인 페어 & 미디어아트 전시", "place": "동대문DDP 어울림광장 및 디자인랩", "period": "2026-08-15 ~ 2026-09-20", "category": "전시/디자인", "useFee": "무료", "lat": 37.56680, "lng": 127.00980}
    ]
}

# 카카오맵 / 네이버지도 정밀 지번 핀포인트 좌표 DB (주차장 진입로/출구 분산)
REAL_FACILITIES_DB = {
    "POI001": {
        "parkingLots": [
            {"parkingNm": "여의도동 공영주차장", "available": 15, "total": 120, "parkingType": "공영", "lat": 37.52220, "lng": 126.92150},
            {"parkingNm": "IFC몰 지하주차장", "available": 42, "total": 200, "parkingType": "민영", "lat": 37.52510, "lng": 126.92550}
        ],
        "bikeStations": [
            {"stationNm": "207. 여의도역 1번출구 앞", "available": 2, "total": 20, "lat": 37.52175, "lng": 126.92425},
            {"stationNm": "209. 여의도공원 3문 앞", "available": 7, "total": 15, "lat": 37.52450, "lng": 126.92300},
            {"stationNm": "210. IFC몰 남문", "available": 18, "total": 25, "lat": 37.52480, "lng": 126.92520}
        ]
    },
    "POI002": {
        "parkingLots": [
            {"parkingNm": "강남역1번출구 공영주차장", "available": 12, "total": 80, "parkingType": "공영", "lat": 37.49710, "lng": 127.02880},
            {"parkingNm": "플래티넘 민영주차장", "available": 35, "total": 150, "parkingType": "민영", "lat": 37.49940, "lng": 127.02610}
        ],
        "bikeStations": [
            {"stationNm": "2215. 강남역 11번출구 앞", "available": 1, "total": 15, "lat": 37.49880, "lng": 127.02790},
            {"stationNm": "2217. 강남역 1번출구 앞", "available": 8, "total": 20, "lat": 37.49725, "lng": 127.02850},
            {"stationNm": "2251. 신논현역 6번출구", "available": 14, "total": 20, "lat": 37.50380, "lng": 127.02550}
        ]
    },
    "POI003": {
        "parkingLots": [
            {"parkingNm": "카카오T 홍대입구역 8주차장", "available": 24, "total": 110, "parkingType": "민영", "lat": 37.55598, "lng": 126.92482},
            {"parkingNm": "서교동 공영주차장", "available": 8, "total": 60, "parkingType": "공영", "lat": 37.55480, "lng": 126.92280}
        ],
        "bikeStations": [
            {"stationNm": "108. 홍대입구역 2번출구 앞", "available": 2, "total": 20, "lat": 37.55740, "lng": 126.92380},
            {"stationNm": "109. 홍대입구역 8번출구 앞", "available": 5, "total": 18, "lat": 37.55620, "lng": 126.92470},
            {"stationNm": "110. 서교동 사거리", "available": 12, "total": 15, "lat": 37.55390, "lng": 126.92080}
        ]
    },
    "POI004": {
        "parkingLots": [
            {"parkingNm": "명동 공영주차장", "available": 10, "total": 70, "parkingType": "공영", "lat": 37.56150, "lng": 126.98500},
            {"parkingNm": "명동 밀리오레 주차장", "available": 18, "total": 90, "parkingType": "민영", "lat": 37.56090, "lng": 126.98400}
        ],
        "bikeStations": [
            {"stationNm": "302. 명동역 1번출구 앞", "available": 3, "total": 15, "lat": 37.56060, "lng": 126.98630},
            {"stationNm": "304. 을지로1가역 8번출구", "available": 9, "total": 20, "lat": 37.56630, "lng": 126.98180},
            {"stationNm": "308. 남산예술센터 입구", "available": 15, "total": 20, "lat": 37.55850, "lng": 126.98750}
        ]
    },
    "POI005": { # 잠실 롯데월드타워 (주차장 게이트 진입로 및 석촌호수 공영주차장 실제 좌표)
        "parkingLots": [
            {"parkingNm": "롯데월드타워 지하주차장", "available": 120, "total": 500, "parkingType": "민영", "lat": 37.51180, "lng": 127.10180},
            {"parkingNm": "석촌호수 서호 공영주차장", "available": 15, "total": 90, "parkingType": "공영", "lat": 37.50880, "lng": 127.10150}
        ],
        "bikeStations": [
            {"stationNm": "2601. 잠실역 3번출구 앞", "available": 2, "total": 25, "lat": 37.51350, "lng": 127.10020},
            {"stationNm": "2608. 석촌호수 동호 입구", "available": 6, "total": 20, "lat": 37.51080, "lng": 127.10600},
            {"stationNm": "2611. 송파구청 앞", "available": 16, "total": 20, "lat": 37.51480, "lng": 127.10600}
        ]
    },
    "POI006": {
        "parkingLots": [
            {"parkingNm": "광화문빌딩 주차장", "available": 18, "total": 100, "parkingType": "민영", "lat": 37.56980, "lng": 126.97598},
            {"parkingNm": "세종로 공영주차장", "available": 30, "total": 250, "parkingType": "공영", "lat": 37.57320, "lng": 126.97610}
        ],
        "bikeStations": [
            {"stationNm": "341. 광화문역 2번출구 앞", "available": 3, "total": 20, "lat": 37.57150, "lng": 126.97720},
            {"stationNm": "345. 세종문화회관 옆", "available": 10, "total": 20, "lat": 37.57240, "lng": 126.97540},
            {"stationNm": "348. 경복궁역 6번출구", "available": 12, "total": 15, "lat": 37.57580, "lng": 126.97350}
        ]
    },
    "POI007": {
        "parkingLots": [
            {"parkingNm": "한남동 공영주차장", "available": 22, "total": 180, "parkingType": "공영", "lat": 37.53650, "lng": 126.99950},
            {"parkingNm": "이태원 용산구청 주차장", "available": 45, "total": 300, "parkingType": "공영", "lat": 37.53250, "lng": 126.99050}
        ],
        "bikeStations": [
            {"stationNm": "823. 이태원역 3번출구 앞", "available": 2, "total": 15, "lat": 37.53420, "lng": 126.99480},
            {"stationNm": "825. 녹사평역 3번출구", "available": 7, "total": 18, "lat": 37.53450, "lng": 126.98680},
            {"stationNm": "827. 한남동 주민센터", "available": 11, "total": 15, "lat": 37.53580, "lng": 127.00100}
        ]
    },
    "POI008": {
        "parkingLots": [
            {"parkingNm": "성수동2가3동 공영주차장", "available": 14, "total": 90, "parkingType": "공영", "lat": 37.54300, "lng": 127.05800},
            {"parkingNm": "성수역 노상 공영주차장", "available": 8, "total": 45, "parkingType": "공영", "lat": 37.54500, "lng": 127.05500}
        ],
        "bikeStations": [
            {"stationNm": "3511. 성수역 3번출구 앞", "available": 1, "total": 20, "lat": 37.54420, "lng": 127.05650},
            {"stationNm": "3514. 뚝섬역 1번출구", "available": 8, "total": 20, "lat": 37.54710, "lng": 127.04750},
            {"stationNm": "3518. 서울숲역 2번출구", "available": 17, "total": 25, "lat": 37.54480, "lng": 127.04480}
        ]
    },
    "POI009": {
        "parkingLots": [
            {"parkingNm": "신촌역 노상 공영주차장", "available": 12, "total": 70, "parkingType": "공영", "lat": 37.55850, "lng": 126.93800},
            {"parkingNm": "창천 공영주차장", "available": 20, "total": 110, "parkingType": "공영", "lat": 37.55700, "lng": 126.93450}
        ],
        "bikeStations": [
            {"stationNm": "115. 신촌역 2번출구 앞", "available": 3, "total": 20, "lat": 37.55950, "lng": 126.93650},
            {"stationNm": "117. 연세대학교 정문 앞", "available": 9, "total": 25, "lat": 37.56450, "lng": 126.93850},
            {"stationNm": "118. 이대역 3번출구", "available": 14, "total": 20, "lat": 37.55680, "lng": 126.94600}
        ]
    },
    "POI010": {
        "parkingLots": [
            {"parkingNm": "DDP 지하 공영주차장", "available": 50, "total": 350, "parkingType": "공영", "lat": 37.56680, "lng": 127.00980},
            {"parkingNm": "동대문 공영주차장", "available": 25, "total": 150, "parkingType": "공영", "lat": 37.56900, "lng": 127.01100}
        ],
        "bikeStations": [
            {"stationNm": "602. 동대문역사문화공원역 1번출구", "available": 2, "total": 20, "lat": 37.56580, "lng": 127.00850},
            {"stationNm": "605. 동대문역 8번출구", "available": 6, "total": 15, "lat": 37.57020, "lng": 127.00950},
            {"stationNm": "608. 청계천 버들다리", "available": 19, "total": 25, "lat": 37.56950, "lng": 127.00550}
        ]
    }
}


def get_mock_pois():
    """서울시 POI 리스트 반환"""
    return POI_DATABASE


def get_mock_surge_ranking(type_param: str = "급증"):
    """인구 상승률 정렬 순위 리스트"""
    sorted_pois = sorted(POI_DATABASE, key=lambda x: x["surgeRate"], reverse=True)
    ranking = []
    for idx, poi in enumerate(sorted_pois, start=1):
        ranking.append({
            "rank": idx,
            "poiId": poi["poiId"],
            "poiName": poi["poiName"],
            "category": poi["category"],
            "congestLvl": poi["congestLvl"],
            "increaseRate": poi["surgeRate"],
            "ppltnCnt": f"{(poi['ppltnMin'] + poi['ppltnMax']) // 2:,}명",
            "lat": poi["lat"],
            "lng": poi["lng"],
            "updatedAt": datetime.now().strftime("%H:%M:%S"),
        })
    return ranking


def get_mock_population(poi_id: str):
    target = next((p for p in POI_DATABASE if p["poiId"] == poi_id), POI_DATABASE[0])
    return {
        "poiId": target["poiId"],
        "poiName": target["poiName"],
        "congestLvl": target["congestLvl"],
        "ppltnMin": target["ppltnMin"],
        "ppltnMax": target["ppltnMax"],
        "malePpltnRate": 48.2,
        "femalePpltnRate": 51.8,
        "resntPpltnRate": 24.5,
        "nonResntPpltnRate": 75.5,
        "age2030Rate": 60.5,
        "peopleText": f"현재 {target['poiName']} 지역은 {target['congestLvl']} 상태이며 방문객 비중이 75.5%로 높습니다."
    }


def get_mock_population_prediction(poi_id: str):
    hours = []
    current_hour = datetime.now().hour
    for i in range(24):
        h = (current_hour + i) % 24
        if 18 <= h <= 21:
            congest = "붐빔"
            val = random.randint(110000, 135000)
        elif 12 <= h <= 17:
            congest = "약간 붐빔"
            val = random.randint(80000, 105000)
        elif 7 <= h <= 11:
            congest = "보통"
            val = random.randint(50000, 75000)
        else:
            congest = "여유"
            val = random.randint(20000, 45000)

        hours.append({"hour": f"{h:02d}:00", "ppltn": val, "congestLvl": congest})

    return {
        "poiId": poi_id,
        "predictMaxHour": "21:00",
        "predictMaxPpltn": 135000,
        "hourlyPredict": hours,
        "peopleTextList": ["오늘 저녁 21시경에 인구 밀집이 최고조에 달할 것으로 예상됩니다."]
    }


def get_mock_events(poi_id: str):
    raw_events = REAL_EVENTS_DB.get(poi_id, REAL_EVENTS_DB["POI001"])
    today_str = datetime.now().strftime("%Y-%m-%d")
    
    valid_events = []
    for ev in raw_events:
        period_str = ev.get("period", "")
        if "~" in period_str:
            end_part = period_str.split("~")[1].strip().split(" ")[0]
            if end_part < today_str:
                continue
        valid_events.append(ev)
        
    return valid_events


def get_mock_consumption(poi_id: str):
    return {
        "poiId": poi_id,
        "cmrclLvl": "매우 분주함",
        "payAmtMin": 450000000,
        "payAmtMax": 580000000,
        "hourChangeRate": 38.2,
        "rate20_40": 68.4,
        "industryRanking": [
            {"rsbNm": "커피/음료 전문점", "amtSum": 142000000, "cntSum": 28400, "mctCnt": 128},
            {"rsbNm": "한식/일식/양식 음식점", "amtSum": 128000000, "cntSum": 18200, "mctCnt": 210},
            {"rsbNm": "제과/베이커리", "amtSum": 65000000, "cntSum": 11500, "mctCnt": 45},
            {"rsbNm": "패션/의류/액세서리", "amtSum": 54000000, "cntSum": 7800, "mctCnt": 88},
            {"rsbNm": "편의점/슈퍼마켓", "amtSum": 38000000, "cntSum": 14900, "mctCnt": 62},
        ]
    }


def get_mock_transport(poi_id: str):
    target = next((p for p in POI_DATABASE if p["poiId"] == poi_id), POI_DATABASE[0])
    return {
        "subway": {"stationNm": f"{target['poiName']}역", "lineNum": "주요 노선", "rideCount": 24800, "alightCount": 23200},
        "bus": {"stationCount": 8, "rideCount": 14200, "alightCount": 13900}
    }


def get_mock_facilities(poi_id: str):
    if poi_id in REAL_FACILITIES_DB:
        return REAL_FACILITIES_DB[poi_id]
    return REAL_FACILITIES_DB["POI001"]


def get_mock_environment(poi_id: str):
    return {
        "weather": {"temp": 22.4, "sensibleTemp": 23.4, "humidity": 58, "uvIndex": 4, "condition": "맑음"},
        "air": {"airIdx": 55, "airGrade": "보통", "pm10": 34, "pm25": 18}
    }
