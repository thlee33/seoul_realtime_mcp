/**
 * MapLibre GL JS 기반 래스터 타일 레이어 전환 및 GIS 맵 관리 모듈
 * (우측 대시보드 820px 패널 가림 방지 동쪽 중심점 한번 더 이동: 127.0110)
 */

let map = null;
let poiMarkers = [];
let eventMarkers = [];
let bikeMarkers = [];
let parkingMarkers = [];

// 레이어 가시성 상태 관리
const layerVisibility = {
  population: true,
  events: true,
  bikes: true,
  parking: true
};

// 혼잡도 색상 맵
const CONGESTION_COLORS = {
  "여유": "#22c55e",
  "보통": "#3b82f6",
  "약간 붐빔": "#f59e0b",
  "붐빔": "#ef4444"
};

// 100% 무료/공개 래스터 타일 레이어 정의 테이블
const BASEMAP_LAYERS = [
  {
    id: 'vworld-base',
    url: 'https://xdworld.vworld.kr/2d/Base/service/{z}/{x}/{y}.png',
    attribution: '&copy; VWorld 2D Base Map (국토교통부)'
  },
  {
    id: 'vworld-sat',
    url: 'https://xdworld.vworld.kr/2d/Satellite/service/{z}/{x}/{y}.jpeg',
    attribution: '&copy; VWorld Satellite Map'
  },
  {
    id: 'vworld-white',
    url: 'https://xdworld.vworld.kr/2d/white/service/{z}/{x}/{y}.png',
    attribution: '&copy; VWorld White Map'
  },
  {
    id: 'vworld-night',
    url: 'https://xdworld.vworld.kr/2d/midnight/service/{z}/{x}/{y}.png',
    attribution: '&copy; VWorld Midnight Map'
  },
  {
    id: 'osm-standard',
    url: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
    attribution: '&copy; OpenStreetMap contributors'
  },
  {
    id: 'esri-sat',
    url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    attribution: '&copy; Esri World Imagery'
  },
  {
    id: 'esri-topo',
    url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}',
    attribution: '&copy; Esri World Topo Map'
  }
];

let activeBasemapId = 'vworld-base';

// 우측 관제 패널 가림 방지 정밀 동쪽 이동 중심점 (경도 127.0110, 줌 11.2)
const DEFAULT_SEOUL_CENTER = [127.0110, 37.5450];
const DEFAULT_SEOUL_ZOOM = 11.2;

/**
 * MapLibre GIS 맵 초기화
 */
function initMap(onPoiSelectCallback) {
  const sourcesObj = {};
  const layersArr = [];

  BASEMAP_LAYERS.forEach(bm => {
    const srcId = `src-${bm.id}`;
    sourcesObj[srcId] = {
      type: 'raster',
      tiles: [bm.url],
      tileSize: 256,
      attribution: bm.attribution
    };

    layersArr.push({
      id: `layer-${bm.id}`,
      type: 'raster',
      source: srcId,
      minzoom: 0,
      maxzoom: 19,
      layout: {
        visibility: (bm.id === activeBasemapId) ? 'visible' : 'none'
      }
    });
  });

  map = new maplibregl.Map({
    container: 'map',
    style: {
      version: 8,
      sources: sourcesObj,
      layers: layersArr
    },
    center: DEFAULT_SEOUL_CENTER,
    zoom: DEFAULT_SEOUL_ZOOM,
    pitch: 0,
    pitchWithRotate: false
  });

  map.addControl(new maplibregl.NavigationControl(), 'bottom-right');

  window.mapInstance = map;
  window.onPoiSelectCallback = onPoiSelectCallback;
}

/**
 * 배경지도 레이어 즉시 전환 함수
 */
function switchBasemap(targetBasemapId) {
  if (!map) return;
  
  BASEMAP_LAYERS.forEach(bm => {
    const layerId = `layer-${bm.id}`;
    if (map.getLayer(layerId)) {
      const visibility = (bm.id === targetBasemapId) ? 'visible' : 'none';
      map.setLayoutProperty(layerId, 'visibility', visibility);
    }
  });

  activeBasemapId = targetBasemapId;
}

/**
 * 초기 서울시 전역 뷰로 홈 복귀
 */
function resetToHomeView() {
  if (!map) return;
  
  eventMarkers.forEach(m => m.remove());
  bikeMarkers.forEach(m => m.remove());
  parkingMarkers.forEach(m => m.remove());
  eventMarkers = [];
  bikeMarkers = [];
  parkingMarkers = [];

  map.flyTo({
    center: DEFAULT_SEOUL_CENTER,
    zoom: DEFAULT_SEOUL_ZOOM,
    speed: 1.2,
    curve: 1.4,
    essential: true
  });
}

/**
 * POI 혼잡도 마커 렌더링
 */
function renderPoiMarkers(pois) {
  poiMarkers.forEach(m => m.remove());
  poiMarkers = [];

  if (!pois || !map) return;

  pois.forEach(poi => {
    const container = document.createElement('div');
    container.className = 'poi-marker-container';

    const color = CONGESTION_COLORS[poi.congestLvl] || "#3b82f6";

    const bubble = document.createElement('div');
    bubble.className = 'poi-marker-bubble';
    bubble.style.backgroundColor = color;
    bubble.innerHTML = `👥`;

    const label = document.createElement('div');
    label.className = 'poi-marker-label';
    label.textContent = poi.poiName;

    container.appendChild(bubble);
    container.appendChild(label);

    const popup = new maplibregl.Popup({ offset: 20, anchor: 'bottom' }).setHTML(`
      <div style="font-size:12px;">
        <strong style="color:#38bdf8; font-size:14px;">👥 ${poi.poiName}</strong>
        <div style="margin-top:4px;">혼잡도: <span style="color:${color}; font-weight:bold;">${poi.congestLvl}</span></div>
        <div style="color:#94a3b8; font-size:11px; margin-top:2px;">클릭 시 2열 관제 패널 전환</div>
      </div>
    `);

    const marker = new maplibregl.Marker({ element: container, anchor: 'left' })
      .setLngLat([poi.lng, poi.lat])
      .setPopup(popup)
      .addTo(map);

    container.addEventListener('click', () => {
      if (window.onPoiSelectCallback) {
        window.onPoiSelectCallback(poi.poiId);
      }
      flyToLocation(poi.lat, poi.lng, 14.8);
    });

    poiMarkers.push(marker);
  });

  updateLayerVisibility();
}

/**
 * 인접 마커 겹침 감지 및 360° 오프셋 좌표 보정 (Jittering Spread)
 */
function getAdjustedCoordinates(lng, lat, existingList, minDistance = 0.0003) {
  let adjLng = lng;
  let adjLat = lat;

  const countNear = existingList.filter(item => {
    const dLat = Math.abs(item.lat - lat);
    const dLng = Math.abs(item.lng - lng);
    return dLat < minDistance && dLng < minDistance;
  }).length;

  if (countNear > 0) {
    const angle = (countNear * 1.05) * Math.PI;
    const radius = 0.00045 * (1 + Math.floor(countNear / 3) * 0.4);
    adjLng += radius * Math.cos(angle);
    adjLat += radius * Math.sin(angle);
  }

  return { lng: adjLng, lat: adjLat };
}

/**
 * POI 연관 시설물(따릉이/주차장/문화행사) 마커 렌더링
 */
function renderFacilityMarkers(detailData) {
  eventMarkers.forEach(m => m.remove());
  bikeMarkers.forEach(m => m.remove());
  parkingMarkers.forEach(m => m.remove());
  eventMarkers = [];
  bikeMarkers = [];
  parkingMarkers = [];

  if (!detailData || !map) return;

  const placedCoords = [];

  // [1] 문화 행사 마커
  if (detailData.events && Array.isArray(detailData.events)) {
    detailData.events.forEach(ev => {
      if (!ev.lat || !ev.lng) return;
      const adj = getAdjustedCoordinates(ev.lng, ev.lat, placedCoords);
      placedCoords.push(adj);

      const el = document.createElement('div');
      el.className = 'facility-marker';
      el.style.backgroundColor = '#10b981';
      el.innerHTML = `🎭 ${ev.title.substring(0, 10)}...`;

      const popup = new maplibregl.Popup({ offset: 15, anchor: 'center' }).setHTML(`
        <div style="font-size:12px;">
          <strong style="color:#34d399;">${ev.title}</strong>
          <div>장소: ${ev.place}</div>
          <div>이용료: ${ev.useFee}</div>
        </div>
      `);

      const marker = new maplibregl.Marker({ element: el, anchor: 'center' })
        .setLngLat([adj.lng, adj.lat])
        .setPopup(popup)
        .addTo(map);
      eventMarkers.push(marker);
    });
  }

  // [2] 주차장 마커
  if (detailData.facilities?.parkingLots) {
    detailData.facilities.parkingLots.forEach(pk => {
      if (!pk.lat || !pk.lng) return;
      const adj = getAdjustedCoordinates(pk.lng, pk.lat, placedCoords);
      placedCoords.push(adj);

      const el = document.createElement('div');
      el.className = 'facility-marker';
      el.style.backgroundColor = '#3b82f6';
      el.innerHTML = `🅿️ ${pk.available}면`;

      const popup = new maplibregl.Popup({ offset: 15, anchor: 'center' }).setHTML(`
        <div style="font-size:12px;">
          <strong>${pk.parkingNm} (${pk.parkingType})</strong>
          <div>잔여 면수: <b style="color:#60a5fa;">${pk.available}면</b> / 총 ${pk.total}면</div>
        </div>
      `);

      const marker = new maplibregl.Marker({ element: el, anchor: 'center' })
        .setLngLat([adj.lng, adj.lat])
        .setPopup(popup)
        .addTo(map);
      parkingMarkers.push(marker);
    });
  }

  // [3] 따릉이 대여소 마커
  if (detailData.facilities?.bikeStations) {
    detailData.facilities.bikeStations.forEach(st => {
      if (!st.lat || !st.lng) return;
      const adj = getAdjustedCoordinates(st.lng, st.lat, placedCoords);
      placedCoords.push(adj);

      const el = document.createElement('div');
      el.className = 'facility-marker';

      let bg = "#10b981";
      if (st.available <= 3) bg = "#ef4444";
      else if (st.available <= 10) bg = "#f59e0b";

      el.style.backgroundColor = bg;
      el.innerHTML = `🚲 ${st.available}대`;

      const popup = new maplibregl.Popup({ offset: 15, anchor: 'center' }).setHTML(`
        <div style="font-size:12px;">
          <strong>${st.stationNm}</strong>
          <div>잔여: <b style="color:${bg};">${st.available}대</b> / 총 ${st.total}대</div>
        </div>
      `);

      const marker = new maplibregl.Marker({ element: el, anchor: 'center' })
        .setLngLat([adj.lng, adj.lat])
        .setPopup(popup)
        .addTo(map);
      bikeMarkers.push(marker);
    });
  }

  updateLayerVisibility();
}

/**
 * 지도를 특정 위치로 Fly-To 이동
 */
function flyToLocation(lat, lng, zoom = 14.8) {
  if (!map) return;
  map.flyTo({
    center: [lng, lat],
    zoom: zoom,
    speed: 1.2,
    curve: 1.4,
    essential: true
  });
}

/**
 * 레이어 토글 및 가시성 적용
 */
function toggleLayerVisibility(layerName) {
  if (layerName in layerVisibility) {
    layerVisibility[layerName] = !layerVisibility[layerName];
    updateLayerVisibility();
  }
}

function updateLayerVisibility() {
  poiMarkers.forEach(m => m.getElement().style.display = layerVisibility.population ? 'flex' : 'none');
  eventMarkers.forEach(m => m.getElement().style.display = layerVisibility.events ? 'flex' : 'none');
  bikeMarkers.forEach(m => m.getElement().style.display = layerVisibility.bikes ? 'flex' : 'none');
  parkingMarkers.forEach(m => m.getElement().style.display = layerVisibility.parking ? 'flex' : 'none');
}
