import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta, timezone
from urllib.parse import unquote

# 페이지 기본 설정
st.set_page_config(page_title="대한민국 동네예보 날씨 앱", page_icon="🌤️", layout="wide")

# 주요 시/도 및 시/군 격자 좌표(NX, NY) 데이터
REGION_GRID = {
    "서울특별시": {"전체": (60, 127)},
    "부산광역시": {"전체": (98, 76)},
    "대구광역시": {"전체": (89, 90)},
    "인천광역시": {"전체": (55, 124)},
    "광주광역시": {"전체": (58, 74)},
    "대전광역시": {"전체": (67, 100)},
    "울산광역시": {"전체": (102, 84)},
    "세종특별자치시": {"전체": (66, 103)},
    "경기도": {
        "수원시": (60, 121), "성남시": (63, 124), "용인시": (64, 119),
        "고양시": (57, 128), "부천시": (56, 125), "안산시": (58, 121),
        "화성시": (57, 119), "평택시": (62, 114), "의정부시": (61, 130),
        "파주시": (56, 131), "김포시": (55, 128), "광주시": (65, 123),
        "이천시": (68, 121), "양평군": (69, 125), "가평군": (69, 133)
    },
    "강원특별자치도": {
        "춘천시": (73, 134), "원주시": (76, 122), "강릉시": (92, 131),
        "속초시": (87, 141), "동해시": (97, 127), "태백시": (95, 119),
        "삼척시": (98, 125), "홍천군": (75, 130), "평창군": (84, 123)
    },
    "충청북도": {
        "청주시": (69, 106), "충주시": (76, 114), "제천시": (81, 118),
        "단양군": (84, 115), "음성군": (72, 113), "진천군": (68, 111)
    },
    "충청남도": {
        "천안시": (63, 110), "아산시": (60, 110), "서산시": (51, 110),
        "당진시": (54, 112), "공주시": (63, 102), "보령시": (54, 100),
        "논산시": (62, 97), "태안군": (48, 109), "부여군": (59, 99)
    },
    "전북특별자치도": {
        "전주시": (63, 89), "익산시": (60, 91), "군산시": (56, 92),
        "정읍시": (58, 83), "남원시": (68, 80), "김제시": (59, 88),
        "무주군": (72, 93)
    },
    "전라남도": {
        "목포시": (50, 67), "여수시": (73, 66), "순천시": (70, 70),
        "나주시": (56, 71), "광양시": (73, 70), "담양군": (61, 78),
        "해남군": (54, 61), "완도군": (57, 56)
    },
    "경상북도": {
        "포항시": (102, 94), "경주시": (100, 91), "구미시": (84, 96),
        "안동시": (91, 106), "김천시": (80, 96), "영주시": (89, 111),
        "상주시": (81, 102), "문경시": (81, 106), "울릉군": (127, 127)
    },
    "경상남도": {
        "창원시": (90, 77), "진주시": (81, 75), "김해시": (95, 77),
        "양산시": (97, 79), "거제시": (90, 69), "통영시": (87, 68),
        "사천시": (80, 71), "밀양시": (92, 83), "남해군": (77, 68)
    },
    "제주특별자치도": {
        "제주시": (53, 38), "서귀포시": (52, 33)
    }
}

# 한국 시간(KST) 기준 가장 최근 기상청 단기예보 발표 시각 계산
def get_base_datetime():
    kst = timezone(timedelta(hours=9))
    now = datetime.now(kst)
    
    # 단기예보 발표 시각 (API 제공 시간 고려하여 15분 여유)
    base_hours = [2, 5, 8, 11, 14, 17, 20, 23]
    current_total_min = now.hour * 60 + now.minute
    
    selected_hour = None
    for h in reversed(base_hours):
        if current_total_min >= (h * 60 + 15):
            selected_hour = h
            break
            
    if selected_hour is None:
        # 자정 ~ 02:14 사이인 경우 전날 23:00 발표 데이터 사용
        target_date = now - timedelta(days=1)
        base_date = target_date.strftime("%Y%m%d")
        base_time = "2300"
    else:
        base_date = now.strftime("%Y%m%d")
        base_time = f"{selected_hour:02d}00"
        
    return base_date, base_time, now

# 날씨 아이콘 및 텍스트 매핑
def get_weather_status(sky, pty):
    # 강수형태(PTY) 우선 확인: 0(없음), 1(비), 2(비/눈), 3(눈), 4(소나기)
    pty_map = {
        "1": ("🌧️", "비"),
        "2": ("🌨️", "비/눈"),
        "3": ("❄️", "눈"),
        "4": ("🌦️", "소나기")
    }
    if pty in pty_map:
        return pty_map[pty]
    
    # 하늘상태(SKY): 1(맑음), 3(구름많음), 4(흐림)
    sky_map = {
        "1": ("☀️", "맑음"),
        "3": ("⛅", "구름많음"),
        "4": ("☁️", "흐림")
    }
    return sky_map.get(sky, ("🌤️", "정보없음"))

# 기상청 API 호출 함수 (캐싱 10분 적용)
@st.cache_data(ttl=600)
def fetch_kma_forecast(nx, ny, base_date, base_time):
    raw_key = st.secrets["kma_api"]
    # 인코딩/디코딩 키 자동 대응 처리
    api_key = unquote(raw_key)
    
    url = "http://apis.data.go.kr/1360000/VilageFcstInfoService_2.0/getVilageFcst"
    params = {
        "serviceKey": api_key,
        "pageNo": "1",
        "numOfRows": "1000",
        "dataType": "JSON",
        "base_date": base_date,
        "base_time": base_time,
        "nx": nx,
        "ny": ny
    }
    
    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    data = response.json()
    
    header = data.get("response", {}).get("header", {})
    if header.get("resultCode") != "00":
        raise ValueError(f"기상청 API 오류: {header.get('resultMsg')} (코드: {header.get('resultCode')})")
        
    items = data["response"]["body"]["items"]["item"]
    return items

# UI 헤더
st.title("🌤️ 대한민국 3일 동네예보")
st.caption("기상청 단기예보 조회서비스 기반 | 아침(09:00) · 정오(12:00) · 저녁(18:00) 예보")

# 사이드바 지역 선택
with st.sidebar:
    st.header("📍 지역 선택")
    selected_sido = st.selectbox("시 / 도 선택", list(REGION_GRID.keys()))
    sigungu_list = list(REGION_GRID[selected_sido].keys())
    selected_sigungu = st.selectbox("시 / 군 선택", sigungu_list)
    
    nx, ny = REGION_GRID[selected_sido][selected_sigungu]
    st.info(f"선택 지역 격자 좌표: **NX={nx}, NY={ny}**")
    
    if st.button("🔄 예보 새로고침", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

# 메인 데이터 로드 및 처리
try:
    if "kma_api" not in st.secrets:
        st.error("Streamlit Secrets에 `kma_api` 키가 설정되어 있지 않습니다.")
        st.stop()

    base_date, base_time, now_kst = get_base_datetime()
    
    with st.spinner(f"{selected_sido} {selected_sigungu} 기상 데이터를 불러오는 중..."):
        items = fetch_kma_forecast(nx, ny, base_date, base_time)
    
    # 데이터 가공: 날짜 및 시간별 그룹화
    df = pd.DataFrame(items)
    
    # 오늘부터 3일치 날짜 계산 (오늘, 내일, 모레)
    target_days = [
        (now_kst + timedelta(days=i)).strftime("%Y%m%d") for i in range(3)
    ]
    day_labels = ["오늘", "내일", "모레"]
    
    # 아침(0900), 정오(1200), 저녁(1800) 시간대 설정
    target_times = {
        "0900": "🌅 아침 (09:00)",
        "1200": "☀️ 정오 (12:00)",
        "1800": "🌇 저녁 (18:00)"
    }
    
    st.subheader(f"📌 {selected_sido} {selected_sigungu} 3일간 날씨 예보")
    st.caption(f"발표 시각: {base_date[:4]}-{base_date[4:6]}-{base_date[6:]} {base_time[:2]}:00 (KST) 기준")
    st.divider()

    # 3일치 예보 출력
    for idx, day_str in enumerate(target_days):
        formatted_date = f"{day_str[:4]}년 {int(day_str[4:6])}월 {int(day_str[6:])}일"
        st.markdown(f"### 📅 {day_labels[idx]} ({formatted_date})")
        
        cols = st.columns(3)
        
        for col_idx, (time_code, time_label) in enumerate(target_times.items()):
            with cols[col_idx]:
                # 해당 날짜와 시간의 데이터 필터링
                subset = df[(df["fcstDate"] == day_str) & (df["fcstTime"] == time_code)]
                
                with st.container(border=True):
                    st.markdown(f"**{time_label}**")
                    
                    if subset.empty:
                        st.warning("지나간 시간대이거나 예보 데이터가 없습니다.")
                    else:
                        # 카테고리별 값 추출
                        val_dict = dict(zip(subset["category"], subset["fcstValue"]))
                        
                        tmp = val_dict.get("TMP", "-")      # 1시간 기온(℃)
                        sky = val_dict.get("SKY", "1")      # 하늘상태
                        pty = val_dict.get("PTY", "0")      # 강수형태
                        pop = val_dict.get("POP", "-")      # 강수확률(%)
                        reh = val_dict.get("REH", "-")      # 습도(%)
                        wsd = val_dict.get("WSD", "-")      # 풍속(m/s)
                        
                        icon, status_text = get_weather_status(sky, pty)
                        
                        st.markdown(f"## {icon} {tmp}°C")
                        st.markdown(f"**날씨:** {status_text}")
                        st.markdown(f"💧 강수확률: **{pop}%** | 💦 습도: **{reh}%**")
                        st.markdown(f"💨 풍속: **{wsd} m/s**")
        st.write("")

except Exception as e:
    st.error("기상청 API 데이터를 불러오는 중 오류가 발생했습니다.")
    st.exception(e)
