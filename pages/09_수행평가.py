import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import math

st.set_page_config(page_title="한국인 인기 해외여행 10개국 동선 & 예산 플래너", page_icon="✈️", layout="wide")

# ---------------------------------------------------------
# 1. 10개국 종합 여행지 (도시당 관광지 6개, 국가별 기념품 3개)
# ---------------------------------------------------------
TRAVEL_DATA = {
    "1위. 일본 (오사카 · 도쿄)": {
        "summary": "근거리 접근성과 미식·쇼핑·테마파크가 결합된 한국인 선호 1위 국가입니다.",
        "currency_name": "엔 (JPY)",
        "rate": 8.42,
        "recommended_exchange": 50000,
        "est_budget_text": "1인당 약 80만 원 ~ 150만 원 (3박 4일 기준)",
        "cities": {
            "오사카": [
                {"name": "도톤보리 & 글리코상", "lat": 34.6687, "lon": 135.5013, "desc": "오사카 대표 번화가이자 길거리 음식·야경 중심지", "cost": 0, "restaurants": ["이치란 라멘", "치보 오코노미야끼"]},
                {"name": "오사카성 천수각", "lat": 34.6873, "lon": 135.5262, "desc": "일본 3대 명성 중 하나로 공원 산책과 전망이 인기", "cost": 6000, "restaurants": ["도쿠마사 카레우동"]},
                {"name": "유니버설 스튜디오 재팬 (USJ)", "lat": 34.6654, "lon": 135.4323, "desc": "슈퍼 닌텐도 월드·해리포터 테마파크", "cost": 105000, "restaurants": ["키노피오 카페"]},
                {"name": "우메다 공중정원", "lat": 34.7059, "lon": 135.4904, "desc": "360도 파노라마 오사카 도심 야경 명소", "cost": 18000, "restaurants": ["하브스 다이마루점"]},
                {"name": "구로몬 시장", "lat": 34.6655, "lon": 135.5063, "desc": "신선한 해산물과 와규 꼬치를 즐기는 먹거리 시장", "cost": 0, "restaurants": ["마구로야 쿠로긴"]},
                {"name": "츠텐카쿠 & 신세카이", "lat": 34.6525, "lon": 135.5063, "desc": "레트로 감성의 꼬치튀김(쿠시카츠) 골목과 전망탑", "cost": 9000, "restaurants": ["다루마 쿠시카츠 본점"]}
            ],
            "도쿄": [
                {"name": "센소지 (아사쿠사)", "lat": 35.7148, "lon": 139.7967, "desc": "도쿄에서 가장 오래된 사찰과 나카미세 상점가", "cost": 0, "restaurants": ["아사쿠사 규카츠"]},
                {"name": "시부야 스카이 & 스크램블 교차로", "lat": 35.6580, "lon": 139.7016, "desc": "도쿄 전경과 후지산 뷰를 감상하는 루프탑 전망대", "cost": 22000, "restaurants": ["미도리 스시 시부야점"]},
                {"name": "신주쿠 오모이데 요코초", "lat": 35.6938, "lon": 139.7034, "desc": "레트로 꼬치구이 골목과 대형 백화점 쇼핑 구역", "cost": 0, "restaurants": ["후운지 츠케멘"]},
                {"name": "도쿄 타워 & 롯폰기 힐즈", "lat": 35.6586, "lon": 139.7454, "desc": "붉은 철탑 야경과 세련된 미술관·복합몰", "cost": 14000, "restaurants": ["아후리 유자라멘"]},
                {"name": "메이지 신궁 & 하라주쿠 다케시타 거리", "lat": 35.6764, "lon": 139.6993, "desc": "도심 속 울창한 숲길과 개성 넘치는 스트리트 패션 거리", "cost": 0, "restaurants": ["규카츠 모토무라 하라주쿠점"]},
                {"name": "오다이바 해변공원 & 건담 베이스", "lat": 35.6254, "lon": 139.7755, "desc": "레인보우 브리지 야경과 실물 크기 유니콘 건담 명소", "cost": 0, "restaurants": ["쿠아아이나 버거 오다이바점"]}
            ]
        },
        "souvenirs_detail": [
            {"name": "도쿄 바나나", "price_krw": 15000, "desc": "부드러운 바나나 커스터드 크림 케이크", "img": "https://images.unsplash.com/photo-1558961363-fa8fdf82db35?w=400"},
            {"name": "로이스 생초콜릿", "price_krw": 11000, "desc": "입안에서 부드럽게 녹는 홋카이도 생초콜릿", "img": "https://images.unsplash.com/photo-1548907040-4baa42d10919?w=400"},
            {"name": "휴족시간 & 동전파스", "price_krw": 8000, "desc": "여행 피로를 풀어주는 드럭스토어 필수품", "img": "https://images.unsplash.com/photo-1584308666744-24d5c474f2ae?w=400"}
        ]
    },
    "2위. 베트남 (다낭 · 나트랑)": {
        "summary": "가성비 높은 리조트 휴양, 마사지, 한국인 입맛에 맞는 로컬 푸드가 강점입니다.",
        "currency_name": "동 (VND)",
        "rate": 0.052,
        "recommended_exchange": 2000000,
        "est_budget_text": "1인당 약 60만 원 ~ 120만 원 (3박 4일 기준)",
        "cities": {
            "다낭 & 호이안": [
                {"name": "미케 비치", "lat": 16.0544, "lon": 108.2474, "desc": "세계 6대 해변으로 꼽히는 백사장과 비치바 거리", "cost": 0, "restaurants": ["목식당 (해산물)"]},
                {"name": "바나힐 (골든브릿지)", "lat": 15.9977, "lon": 107.9881, "desc": "거대한 손 모양 다리와 프랑스 마을 산상 테마파크", "cost": 45000, "restaurants": ["바나힐 비어 플라자"]},
                {"name": "한시장 & 다낭 대성당", "lat": 16.0680, "lon": 108.2248, "desc": "라탄백·아오자이 쇼핑 및 핑크 성당 인증샷 명소", "cost": 0, "restaurants": ["마담란", "콩카페 1호점"]},
                {"name": "호이안 올드타운", "lat": 15.8774, "lon": 108.3261, "desc": "연등 야경과 투본강 소원배 체험 유네스코 유산", "cost": 6000, "restaurants": ["모닝글로리", "반미 프엉"]},
                {"name": "오행산 (마블 마운틴)", "lat": 16.0036, "lon": 108.2633, "desc": "대리석 동굴 사원과 전망대를 둘러보는 명소", "cost": 3000, "restaurants": ["베만 해산물 식당"]},
                {"name": "용다리 & 선짜 야시장", "lat": 16.0611, "lon": 108.2297, "desc": "주말 밤 불·물쇼와 해산물 길거리 음식 야시장", "cost": 0, "restaurants": ["야시장 랍스터 구이 노점"]}
            ],
            "나트랑": [
                {"name": "빈원더스 나트랑 (혼째섬)", "lat": 12.2215, "lon": 109.2422, "desc": "해상 케이블카를 타고 들어가는 대형 테마파크", "cost": 48000, "restaurants": ["빈펄 하버 식당가"]},
                {"name": "나트랑 대성당", "lat": 12.2468, "lon": 109.1880, "desc": "프랑스 고딕 양식의 웅장한 석조 성당", "cost": 0, "restaurants": ["분짜까 냐짱"]},
                {"name": "롱선사", "lat": 12.2452, "lon": 109.1804, "desc": "거대한 백색 좌불상에서 시내를 조망하는 사찰", "cost": 0, "restaurants": ["CCCP 커피"]},
                {"name": "포나가르 사원", "lat": 12.2654, "lon": 109.1953, "desc": "고대 참파 왕국의 붉은 벽돌 유적지", "cost": 2000, "restaurants": ["갈랑가 (베트남 요리)"]},
                {"name": "아이리조트 머드온천", "lat": 12.2750, "lon": 109.1705, "desc": "천연 머드 스파와 워터파크 힐링 코스", "cost": 25000, "restaurants": ["리조트 내 레스토랑"]},
                {"name": "나트랑 야시장 & 쩐푸 해변", "lat": 12.2388, "lon": 109.1967, "desc": "해변 산책로와 기념품·먹거리 야시장", "cost": 0, "restaurants": ["씀모이가든"]}
            ]
        },
        "souvenirs_detail": [
            {"name": "G7 커피", "price_krw": 5000, "desc": "진하고 달달한 베트남 대표 인스턴트 커피", "img": "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?w=400"},
            {"name": "수공예 라탄백", "price_krw": 12000, "desc": "휴양지 감성을 물씬 풍기는 수공예 가방", "img": "https://images.unsplash.com/photo-1590874103328-eac38a683ce7?w=400"},
            {"name": "체리망고 젤리", "price_krw": 4000, "desc": "마트에서 박스로 사 오는 달콤 쫀득 망고 간식", "img": "https://images.unsplash.com/photo-1610970881699-44a5587cabec?w=400"}
        ]
    },
    "3위. 중국 (상하이 · 칭다오)": {
        "summary": "무비자 정책 시행 이후 주말 단기 여행과 야경·미식 코스로 인기가 급상승했습니다.",
        "currency_name": "위안 (CNY)",
        "rate": 201.4,
        "recommended_exchange": 1500,
        "est_budget_text": "1인당 약 50만 원 ~ 90만 원 (2~3박 기준)",
        "cities": {
            "상하이": [
                {"name": "와이탄 & 동방명주 전망", "lat": 31.2397, "lon": 121.4998, "desc": "유럽풍 건축물과 마천루 야경이 어우러진 대표 명소", "cost": 0, "restaurants": ["와이포지아 (동파육)"]},
                {"name": "예원 (위위안) & 옛거리", "lat": 31.2272, "lon": 121.4921, "desc": "명나라 시대 정원 야경과 샤오롱바오의 본고장", "cost": 8000, "restaurants": ["난샹만두점"]},
                {"name": "상하이 디즈니랜드", "lat": 31.1440, "lon": 121.6570, "desc": "아시아 최대 규모 디즈니 파크와 주토피아 구역", "cost": 85000, "restaurants": ["디즈니타운 치즈케이크 팩토리"]},
                {"name": "신천지 & 임시정부 청사", "lat": 31.2198, "lon": 121.4754, "desc": "역사적 의미가 깊은 청사와 세련된 노천 카페 거리", "cost": 4000, "restaurants": ["딘타이펑 신천지점"]},
                {"name": "난징동루 보행가", "lat": 31.2347, "lon": 121.4748, "desc": "화려한 네온사인과 대형 백화점이 모인 쇼핑 거리", "cost": 0, "restaurants": ["하이디라오 난징동루점"]},
                {"name": "티엔즈팡 예술거리", "lat": 31.2073, "lon": 121.4691, "desc": "아기자기한 공예품 샵과 골목 카페가 모인 예술 단지", "cost": 0, "restaurants": ["점도덕 (딤섬)"]}
            ],
            "칭다오": [
                {"name": "5.4 광장 & 올림픽 요트센터", "lat": 36.0632, "lon": 120.3826, "desc": "붉은 횃불 조형물과 바다 야경 레이저쇼 랜드마크", "cost": 0, "restaurants": ["메이다얼 (가지튀김)"]},
                {"name": "칭다오 맥주 박물관", "lat": 36.0825, "lon": 120.3444, "desc": "갓 생산된 원장 맥주와 꿀땅콩을 즐기는 양조장 투어", "cost": 12000, "restaurants": ["덩저우루 맥주거리 꼬치집"]},
                {"name": "잔교 (Zhanqiao Pier)", "lat": 36.0601, "lon": 120.3193, "desc": "바다 위로 길게 뻗은 칭다오의 상징적인 부두 산책로", "cost": 0, "restaurants": ["춘화루 (탕수육)"]},
                {"name": "신호산 공원", "lat": 36.0664, "lon": 120.3263, "desc": "붉은 지붕의 유럽식 구시가지와 바다를 내려다보는 전망대", "cost": 3000, "restaurants": ["구시가지 로컬 해산물 식당"]},
                {"name": "팔대관 풍경구", "lat": 36.0519, "lon": 120.3475, "desc": "각국 양식의 고풍스러운 별장과 가로수길 산책 코스", "cost": 0, "restaurants": ["팔대관 인근 브런치 카페"]},
                {"name": "타이동 야시장", "lat": 36.0811, "lon": 120.3622, "desc": "다양한 길거리 꼬치와 먹거리가 가득한 현지 최대 야시장", "cost": 0, "restaurants": ["야시장 철판 오징어 노점"]}
            ]
        },
        "souvenirs_detail": [
            {"name": "토끼표 밀크사탕 (따바이투)", "price_krw": 4000, "desc": "고소한 우유 풍미가 가득한 중국 전통 캐러멜", "img": "https://images.unsplash.com/photo-1582058091505-f87a2e55a40f?w=400"},
            {"name": "칭다오 맥주 꿀땅콩", "price_krw": 5000, "desc": "맥주 안주로 제격인 달콤 짭조름한 땅콩 스낵", "img": "https://images.unsplash.com/photo-1563227812-0ea4c22e6cc8?w=400"},
            {"name": "중국 전통 차(茶) 세트", "price_krw": 15000, "desc": "향긋한 우롱차·보이차 선물 세트", "img": "https://images.unsplash.com/photo-1576092768241-dec231879fc3?w=400"}
        ]
    },
    "4위. 미국 (하와이 · 괌)": {
        "summary": "가족 휴양, 신혼여행, 쇼핑, 해양 액티비티의 정석으로 꼽히는 휴양지입니다.",
        "currency_name": "달러 (USD)",
        "rate": 1380.0,
        "recommended_exchange": 500,
        "est_budget_text": "1인당 약 180만 원 ~ 350만 원 이상",
        "cities": {
            "하와이 (오아후)": [
                {"name": "와이키키 해변 & 칼라카우아 거리", "lat": 21.2766, "lon": -157.8278, "desc": "서핑과 일몰 감상, 쇼핑과 레스토랑이 모인 하와이의 심장", "cost": 0, "restaurants": ["듀크스 와이키키"]},
                {"name": "다이아몬드 헤드 분화구", "lat": 21.2620, "lon": -157.8054, "desc": "와이키키 전경과 태평양을 내려다보는 대표 트레킹 명소", "cost": 7000, "restaurants": ["파이어니어 살룬"]},
                {"name": "알라모아나 센터", "lat": 21.2911, "lon": -157.8435, "desc": "세계 최대 규모의 야외 복합 쇼핑몰", "cost": 0, "restaurants": ["치즈케이크 팩토리"]},
                {"name": "하나우마 베이 자연보호구역", "lat": 21.2690, "lon": -157.6938, "desc": "열대어와 함께 스노클링을 즐기는 에메랄드빛 만", "cost": 35000, "restaurants": ["코코 마리나 센터 식당가"]},
                {"name": "쿠알로아 랜치", "lat": 21.5213, "lon": -157.8373, "desc": "영화 쥬라기 공원 촬영지로 유명한 대자연 투어 명소", "cost": 75000, "restaurants": ["쿠알로아 랜치 카페"]},
                {"name": "할레이바 올드타운 (노스쇼어)", "lat": 21.5928, "lon": -158.1034, "desc": "새우 트럭과 쉐이브 아이스로 유명한 서퍼 마을", "cost": 0, "restaurants": ["지오반니 새우트럭"]}
            ],
            "괌": [
                {"name": "투몬 비치 & 플레저 아일랜드", "lat": 13.5135, "lon": 144.8062, "desc": "잔잔한 에메랄드빛 해변과 면세점·레스토랑 중심가", "cost": 0, "restaurants": ["비치인 쉬림프"]},
                {"name": "사랑의 절벽 (Two Lovers Point)", "lat": 13.5345, "lon": 144.8035, "desc": "투몬 만 전체가 한눈에 내려다보이는 절벽 전망대", "cost": 4000, "restaurants": ["테라자 카페"]},
                {"name": "괌 프리미어 아울렛 (GPO)", "lat": 13.4895, "lon": 144.7824, "desc": "가족 단위 쇼핑객 필수 방문 아울렛 몰", "cost": 0, "restaurants": ["시나본", "잇 스트리트 그릴"]},
                {"name": "이파오 해변 공원", "lat": 13.5028, "lon": 144.7876, "desc": "스노클링하기 좋은 맑은 바닷물과 피크닉 공원", "cost": 0, "restaurants": ["프로아 (바비큐)"]},
                {"name": "스페인 광장 & 차모로 야시장", "lat": 13.4754, "lon": 144.7517, "desc": "괌의 역사를 간직한 광장과 수요일 밤 로컬 야시장", "cost": 0, "restaurants": ["차모로 야시장 바비큐 꼬치"]},
                {"name": "에메랄드 밸리 & 피쉬아이 마린파크", "lat": 13.4682, "lon": 144.6968, "desc": "물고기 떼가 보이는 신비로운 수로와 해중 전망대", "cost": 22000, "restaurants": ["피쉬아이 디너쇼 레스토랑"]}
            ]
        },
        "souvenirs_detail": [
            {"name": "마카다미아 너트 초콜릿", "price_krw": 18000, "desc": "하와이·괌 여행 시 빠지지 않는 고소한 초콜릿", "img": "https://images.unsplash.com/photo-1549007994-cb92caebd54b?w=400"},
            {"name": "고디바 프레즐 & 영양제", "price_krw": 15000, "desc": "미국 대형마트(K마트·타겟) 쟁임템 단짠 간식", "img": "https://images.unsplash.com/photo-1599599810694-b5b37242c757?w=400"},
            {"name": "호놀룰루 파인애플 쿠키", "price_krw": 22000, "desc": "파인애플 모양의 고급 버터 쇼트브레드 쿠키", "img": "https://images.unsplash.com/photo-1558961363-fa8fdf82db35?w=400"}
        ]
    },
    "5위. 태국 (방콕 · 치앙마이)": {
        "summary": "화려한 왕궁 사원, 5성급 호캉스, 감성 카페와 야시장 먹거리가 조화로운 나라입니다.",
        "currency_name": "바트 (THB)",
        "rate": 38.5,
        "recommended_exchange": 10000,
        "est_budget_text": "1인당 약 60만 원 ~ 110만 원",
        "cities": {
            "방콕": [
                {"name": "왕궁 & 왓 프라깨우", "lat": 13.7500, "lon": 100.4913, "desc": "태국 왕실의 화려한 황금빛 건축물과 에메랄드 사원", "cost": 19000, "restaurants": ["팁싸마이 (팟타이)"]},
                {"name": "왓 아룬 (새벽사원)", "lat": 13.7437, "lon": 100.4889, "desc": "짜오프라야 강변의 도자기 탑과 야경이 아름다운 대표 사원", "cost": 4000, "restaurants": ["촘 아룬 (왓 아룬 뷰)"]},
                {"name": "아이콘시암 (ICONSIAM)", "lat": 13.7267, "lon": 100.5105, "desc": "실내 수상시장 ‘쑥시암’과 명품관이 결합된 초대형 몰", "cost": 0, "restaurants": ["쑥시암 푸드코트"]},
                {"name": "쩟페어 야시장 (Jodd Fairs)", "lat": 13.7567, "lon": 100.5663, "desc": "랭쎕(등뼈찜)과 생과일 주스 등 젊은 감성의 먹거리 야시장", "cost": 0, "restaurants": ["디아오 마에 클롱 (랭쎕)"]},
                {"name": "카오산 로드", "lat": 13.7589, "lon": 100.4974, "desc": "전 세계 배낭여행자들이 모이는 활기찬 밤문화 거리", "cost": 0, "restaurants": ["나이쏘이 (갈비국수)"]},
                {"name": "아시아티크 더 리버프론트", "lat": 13.7044, "lon": 100.5030, "desc": "대관람차와 강변 야경, 칼립소 쇼를 즐기는 야간 복합몰", "cost": 0, "restaurants": ["반카니타 강변점"]}
            ],
            "치앙마이": [
                {"name": "님만해민 거리 & 원님만", "lat": 18.7997, "lon": 98.9675, "desc": "감각적인 로스터리 카페와 편집샵이 모인 트렌디 구역", "cost": 0, "restaurants": ["카오소이 님만"]},
                {"name": "타패 게이트 & 선데이 마켓", "lat": 18.7877, "lon": 98.9933, "desc": "붉은 벽돌 성벽 포토스팟과 올드타운 주말 야시장", "cost": 0, "restaurants": ["후엔 펜"]},
                {"name": "왓 프라탓 도이수텝", "lat": 18.8049, "lon": 98.9216, "desc": "치앙마이 시내 전경을 내려다보는 산 정상의 황금 사원", "cost": 2000, "restaurants": ["도이수텝 입구 국수집"]},
                {"name": "왓 체디 루앙", "lat": 18.7870, "lon": 98.9866, "desc": "올드타운 중심에 자리한 웅장한 고대 불탑 사원", "cost": 2000, "restaurants": ["블루 누들 (소고기 국수)"]},
                {"name": "반캉왓 예술인 마을", "lat": 18.7758, "lon": 98.9478, "desc": "숲속 공방과 아기자기한 수공예 상점이 모인 감성 마을", "cost": 0, "restaurants": ["반캉왓 내 숲속 카페"]},
                {"name": "나이트 바자 야시장", "lat": 18.7850, "lon": 99.0003, "desc": "매일 밤 열리는 대규모 먹거리·기념품 야시장", "cost": 0, "restaurants": ["플런 루디 푸드파크"]}
            ]
        },
        "souvenirs_detail": [
            {"name": "나라야 리본백", "price_krw": 10000, "desc": "가볍고 실용성이 좋아 선물용으로 인기 만점인 가방", "img": "https://images.unsplash.com/photo-1590874103328-eac38a683ce7?w=400"},
            {"name": "야돔 6개입 세트", "price_krw": 4000, "desc": "코가 뻥 뚫리는 시원한 태국 필수 아로마 스틱", "img": "https://images.unsplash.com/photo-1544787219-7f47ccb76574?w=400"},
            {"name": "쿤나 건망고 & 코코넛칩", "price_krw": 6000, "desc": "고급스러운 패키지의 태국 대표 과일 스낵", "img": "https://images.unsplash.com/photo-1610970881699-44a5587cabec?w=400"}
        ]
    },
    "6위. 필리핀 (세부 · 보홀)": {
        "summary": "호핑 투어와 스노클링, 리조트 휴양을 즐기는 해양 액티비티의 성지입니다.",
        "currency_name": "페소 (PHP)",
        "rate": 24.0,
        "recommended_exchange": 10000,
        "est_budget_text": "1인당 약 60만 원 ~ 100만 원",
        "cities": {
            "세부": [
                {"name": "막탄 뉴타운 & 막탄 슈라인", "lat": 10.3106, "lon": 124.0150, "desc": "리조트 밀집 지역과 인접한 쇼핑·다이닝 및 라푸라푸 공원", "cost": 0, "restaurants": ["마리바고 그릴"]},
                {"name": "아얄라 센터 세부", "lat": 10.3181, "lon": 123.9050, "desc": "세부 시내 최대 규모의 야외 정원형 복합 쇼핑몰", "cost": 0, "restaurants": ["게리스 그릴"]},
                {"name": "산 페드로 요새", "lat": 10.2925, "lon": 123.9056, "desc": "스페인 통치 시대의 역사를 간직한 삼각형 석조 요새", "cost": 1000, "restaurants": ["카사 베르데 (폭립)"]},
                {"name": "마젤란의 십자가 & 산토니뇨 성당", "lat": 10.2936, "lon": 123.9020, "desc": "필리핀 가톨릭의 발상지이자 세부 구시가지 핵심 유적", "cost": 0, "restaurants": ["하우스 오브 레촌"]},
                {"name": "시라오 플라워 가든", "lat": 10.4079, "lon": 123.8672, "desc": "세부 산 정상에서 꽃밭과 손 모양 전망대를 즐기는 포토스팟", "cost": 2500, "restaurants": ["탑스 힐 전망대 식당가"]},
                {"name": "수그보 메르카도 야시장 (IT 파크)", "lat": 10.3304, "lon": 123.9061, "desc": "세부에서 가장 깔끔하고 트렌디한 먹거리 야시장", "cost": 0, "restaurants": ["야시장 망고 쉐이크 & 바비큐"]}
            ],
            "보홀": [
                {"name": "알로나 비치 (팡라오섬)", "lat": 9.5484, "lon": 123.7736, "desc": "발리카삭 호핑 투어 출발지이자 라이브 음악이 흐르는 해변", "cost": 0, "restaurants": ["헤난 리조트 크리스티나스"]},
                {"name": "초콜릿 힐", "lat": 9.7984, "lon": 124.1674, "desc": "1,200여 개의 원뿔형 언덕이 펼쳐지는 신비로운 자연 경관", "cost": 2500, "restaurants": ["초콜릿 힐 전망대 카페"]},
                {"name": "안경원숭이(타르시어) 보호구역", "lat": 9.6908, "lon": 123.9525, "desc": "세계에서 가장 작은 영장류 안경원숭이를 가까이서 관람", "cost": 3500, "restaurants": ["로복강 선상 크루즈 뷔페"]},
                {"name": "로복강 투어", "lat": 9.6385, "lon": 124.0319, "desc": "열대 정글 강을 따라 유람선을 타며 즐기는 선상 식사 코스", "cost": 20000, "restaurants": ["로복 리버 크루즈"]},
                {"name": "히낙다난 동굴", "lat": 9.6253, "lon": 123.7469, "desc": "천장 틈으로 빛이 들어오는 신비로운 지하 석회암 동굴 호수", "cost": 2500, "restaurants": ["보홀 비 팜 (유기농 식당)"]},
                {"name": "버진 아일랜드 (모래톱 섬)", "lat": 9.5205, "lon": 123.7225, "desc": "썰물 때 에메랄드빛 바다 한가운데 드러나는 백사장 산책로", "cost": 0, "restaurants": ["호핑 투어 선상 바비큐"]}
            ]
        },
        "souvenirs_detail": [
            {"name": "7D 건망고 & 바나나칩", "price_krw": 5000, "desc": "필리핀 마트 장바구니 필수 달콤 바삭 간식", "img": "https://images.unsplash.com/photo-1610970881699-44a5587cabec?w=400"},
            {"name": "천연 코코넛 오일", "price_krw": 9000, "desc": "피부·헤어 보습에 탁월한 100% 천연 오일", "img": "https://images.unsplash.com/photo-1584308666744-24d5c474f2ae?w=400"},
            {"name": "진주 액세서리 세트", "price_krw": 15000, "desc": "합리적인 가격으로 구매하는 천연 진주 귀걸이·목걸이", "img": "https://images.unsplash.com/photo-1535632066927-ab7c9ab60908?w=400"}
        ]
    },
    "7위. 대만 (타이베이 · 가오슝)": {
        "summary": "짧은 비행시간, 야시장 미식, 감성적인 근교 풍경이 매력적인 여행지입니다.",
        "currency_name": "대만 달러 (TWD)",
        "rate": 43.0,
        "recommended_exchange": 10000,
        "est_budget_text": "1인당 약 60만 원 ~ 100만 원",
        "cities": {
            "타이베이": [
                {"name": "타이베이 101 전망대", "lat": 25.0339, "lon": 121.5645, "desc": "초고속 엘리베이터 전망대와 세련된 쇼핑몰 랜드마크", "cost": 25000, "restaurants": ["딘타이펑 타이베이 101점"]},
                {"name": "시먼딩 거리", "lat": 25.0422, "lon": 121.5074, "desc": "‘대만의 명동’으로 불리는 젊은 쇼핑과 길거리 음식 중심가", "cost": 0, "restaurants": ["아종면선 (곱창국수)", "삼형매 빙수"]},
                {"name": "스린 야시장", "lat": 25.0881, "lon": 121.5245, "desc": "왕 닭튀김(지파이)과 큐브 스테이크로 유명한 최대 야시장", "cost": 0, "restaurants": ["하오다다 지파이"]},
                {"name": "국립고궁박물원", "lat": 25.1024, "lon": 121.5485, "desc": "취옥백채 등 수천 년 중국 황실 보물을 소장한 세계 4대 박물관", "cost": 15000, "restaurants": ["실크 팰리스 (박물관 내 레스토랑)"]},
                {"name": "중정기념당", "lat": 25.0355, "lon": 121.5202, "desc": "웅장한 백색 기념당과 정각 근위병 교대식이 열리는 광장", "cost": 0, "restaurants": ["융캉 우육면"]},
                {"name": "화산 1914 문화창의산업원구", "lat": 25.0441, "lon": 121.5294, "desc": "옛 양조장을 개조한 감성 전시·소품샵·카페 복합 공간", "cost": 0, "restaurants": ["키키 레스토랑"]}
            ],
            "가오슝": [
                {"name": "보얼 예술특구", "lat": 22.6200, "lon": 120.2816, "desc": "옛 항구 창고를 개조한 감성 예술 단지와 디자인 샵 거리", "cost": 0, "restaurants": ["항원 우육면"]},
                {"name": "리우허 야시장", "lat": 22.6314, "lon": 120.3019, "desc": "해산물 요리와 파파야 우유가 유명한 가오슝 대표 야시장", "cost": 0, "restaurants": ["리우허 야시장 파파야 우유 노점"]},
                {"name": "미려도역 (빛의 돔)", "lat": 22.6313, "lon": 120.3018, "desc": "화려한 스테인드글라스 천장으로 유명한 아름다운 지하철역", "cost": 0, "restaurants": ["흥륭거 (아침 식사 만두)"]},
                {"name": "치진섬 (페리 투어)", "lat": 22.6134, "lon": 120.2662, "desc": "페리를 타고 5분 만에 건너가는 해변과 무지개 교회 포토존", "cost": 2000, "restaurants": ["치진 해산물 거리 식당"]},
                {"name": "불광산 불타기념관", "lat": 22.7573, "lon": 120.4414, "desc": "거대한 황금 좌불상과 8개의 탑이 장관을 이루는 불교 성지", "cost": 0, "restaurants": ["기념관 내 채식 뷔페"]},
                {"name": "연지담 (용호탑)", "lat": 22.6815, "lon": 120.2925, "desc": "호수 위 용과 호랑이 입으로 드나드는 액운 타파 명소", "cost": 0, "restaurants": ["좌영 딤섬 전문점"]}
            ]
        },
        "souvenirs_detail": [
            {"name": "써니힐 파인애플 케이크 (펑리수)", "price_krw": 18000, "desc": "진한 파인애플 과육이 가득한 대만 최고급 펑리수", "img": "https://images.unsplash.com/photo-1606313564200-e75d5e30476c?w=400"},
            {"name": "미미 누가크래커", "price_krw": 14000, "desc": "바삭한 파 크래커와 쫀득한 우유 누가의 단짠 조화", "img": "https://images.unsplash.com/photo-1558961363-fa8fdf82db35?w=400"},
            {"name": "3시 15분 밀크티", "price_krw": 7000, "desc": "티백 형태로 간편하게 우려 마시는 대만 국민 밀크티", "img": "https://images.unsplash.com/photo-1576092768241-dec231879fc3?w=400"}
        ]
    },
    "8위. 싱가포르 (싱가포르)": {
        "summary": "쾌적한 치안, 미래형 정원 야경, 다문화 미식이 조화로운 도심 관광지입니다.",
        "currency_name": "싱가포르 달러 (SGD)",
        "rate": 1030.0,
        "recommended_exchange": 500,
        "est_budget_text": "1인당 약 100만 원 ~ 180만 원",
        "cities": {
            "싱가포르": [
                {"name": "마리나 베이 샌즈 & 스카이파크", "lat": 1.2834, "lon": 103.8607, "desc": "싱가포르 스카이라인을 한눈에 담는 랜드마크 전망대", "cost": 32000, "restaurants": ["딘타이펑 마리나베이점"]},
                {"name": "가든스 바이 더 베이", "lat": 1.2816, "lon": 103.8636, "desc": "슈퍼트리 쇼와 거대 실내 폭포 클라우드 포레스트 온실", "cost": 35000, "restaurants": ["사테 바이 더 베이"]},
                {"name": "머라이언 파크", "lat": 1.2868, "lon": 103.8545, "desc": "싱가포르의 상징 사자 머리 물고기 동상 인증샷 명소", "cost": 0, "restaurants": ["야쿤 카야토스트 본점"]},
                {"name": "클락키 (Clarke Quay)", "lat": 1.2906, "lon": 103.8465, "desc": "강변 리버 크루즈와 칠리 크랩 레스토랑이 모인 야경 명소", "cost": 25000, "restaurants": ["점보 시푸드 (칠리 크랩)", "송파 바쿠테"]},
                {"name": "센토사 섬 (유니버설 스튜디오)", "lat": 1.2540, "lon": 103.8238, "desc": "모노레일로 이동하는 테마파크·스카이라인 루지·해변 휴양 섬", "cost": 82000, "restaurants": ["말레이시안 푸드 스트리트"]},
                {"name": "하지 레인 & 술탄 모스크", "lat": 1.3008, "lon": 103.8590, "desc": "알록달록한 벽화와 힙한 카페·부티크가 모인 아랍 스트리트", "cost": 0, "restaurants": ["잠잠 (무르타박)"]}
            ]
        },
        "souvenirs_detail": [
            {"name": "TWG 명품 홍차 세트", "price_krw": 32000, "desc": "싱가포르를 대표하는 럭셔리 티 브랜드 선물", "img": "https://images.unsplash.com/photo-1576092768241-dec231879fc3?w=400"},
            {"name": "바샤 커피 (Bacha Coffee)", "price_krw": 35000, "desc": "화려한 패키지의 100% 아라비카 드립백 커피", "img": "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?w=400"},
            {"name": "야쿤 카야잼", "price_krw": 7000, "desc": "코코넛과 계란으로 만든 달콤 고소한 싱가포르 국민 잼", "img": "https://images.unsplash.com/photo-1586015518255-cb4b9fc977b1?w=400"}
        ]
    },
    "9위. 인도네시아 (발리)": {
        "summary": "우붓의 정글 힐링과 스미냑의 서핑·비치클럽이 공존하는 휴양지입니다.",
        "currency_name": "루피아 (IDR)",
        "rate": 0.088,
        "recommended_exchange": 2000000,
        "est_budget_text": "1인당 약 80만 원 ~ 150만 원",
        "cities": {
            "발리": [
                {"name": "우붓 왕궁 & 우붓 아트마켓", "lat": -8.5069, "lon": 115.2625, "desc": "발리 전통 예술의 중심지이자 아기자기한 공예품 시장", "cost": 0, "restaurants": ["이부 오카 바비굴링"]},
                {"name": "뜨갈랄랑 계단식 논 & 발리 스윙", "lat": -8.4316, "lon": 115.2793, "desc": "야자수와 계단식 논을 배경으로 대형 그네를 타는 명소", "cost": 25000, "restaurants": ["티스 카페 (논뷰 수영장)"]},
                {"name": "스미냑 비치 & 포테이토 헤드", "lat": -8.6795, "lon": 115.1455, "desc": "인도양의 붉은 선셋과 트렌디한 비치클럽이 모인 해변", "cost": 0, "restaurants": ["노티 누리 와룽 (폭립)"]},
                {"name": "울루와뚜 절벽 사원", "lat": -8.8291, "lon": 115.0849, "desc": "깎아지른 해안 절벽 위 사원과 일몰 시간 께짝 불춤 공연", "cost": 15000, "restaurants": ["짐바란 해변 씨푸드 바비큐"]},
                {"name": "몽키 포레스트 (원숭이 숲)", "lat": -8.5186, "lon": 115.2587, "desc": "우붓 도심 속 울창한 열대 정글과 고대 사원 산책로", "cost": 8000, "restaurants": ["카페 로터스 (연꽃 정원)"]},
                {"name": "따나롯 해상 사원", "lat": -8.6212, "lon": 115.0868, "desc": "밀물 때 바다 위에 떠 있는 듯한 신비로운 일몰 명소 사원", "cost": 6000, "restaurants": ["따나롯 해안 전망 레스토랑"]}
            ]
        },
        "souvenirs_detail": [
            {"name": "발리 루왁 커피 원두", "price_krw": 22000, "desc": "우붓 커피 농장에서 직접 볶은 깊고 부드러운 원두", "img": "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?w=400"},
            {"name": "우붓 수공예 라탄백", "price_krw": 15000, "desc": "장인이 직접 엮어 만든 발리 대표 패션 소품", "img": "https://images.unsplash.com/photo-1590874103328-eac38a683ce7?w=400"},
            {"name": "센사티아 보태니컬 천연 비누", "price_krw": 8000, "desc": "발리 천연 허브와 오일로 만든 프리미엄 스킨케어", "img": "https://images.unsplash.com/photo-1584308666744-24d5c474f2ae?w=400"}
        ]
    },
    "10위. 호주 (시드니 · 멜버른)": {
        "summary": "오페라 하우스 항구 풍경과 블루마운틴 대자연, 커피 문화를 품은 남반구 여행지입니다.",
        "currency_name": "호주 달러 (AUD)",
        "rate": 910.0,
        "recommended_exchange": 500,
        "est_budget_text": "1인당 약 180만 원 ~ 300만 원 이상",
        "cities": {
            "시드니": [
                {"name": "시드니 오페라 하우스", "lat": -33.8568, "lon": 151.2153, "desc": "시드니 항구의 상징적인 조개껍데기 모양 건축물", "cost": 40000, "restaurants": ["오페라 바 (하버 뷰)"]},
                {"name": "하버 브리지 & 더 록스", "lat": -33.8523, "lon": 151.2108, "desc": "웅장한 아치형 철교와 시드니 개척 시대 역사 지구", "cost": 0, "restaurants": ["팬케이크 온 더 록스"]},
                {"name": "본다이 비치 & 아이스버그 수영장", "lat": -33.8915, "lon": 151.2767, "desc": "서퍼들의 성지인 해변과 바다와 맞닿은 절벽 수영장", "cost": 9000, "restaurants": ["빌즈(Bills) 본다이점"]},
                {"name": "퀸 빅토리아 빌딩 (QVB)", "lat": -33.8718, "lon": 151.2067, "desc": "19세기 로마네스크 양식의 고풍스러운 아케이드 쇼핑몰", "cost": 0, "restaurants": ["더 티 룸 QVB"]},
                {"name": "타롱가 동물원 (페리 투어)", "lat": -33.8435, "lon": 151.2413, "desc": "코알라·캥거루와 오페라 하우스 배경을 동시에 보는 동물원", "cost": 45000, "restaurants": ["동물원 내 하버뷰 카페"]},
                {"name": "달링 하버", "lat": -33.8748, "lon": 151.2009, "desc": "화려한 항구 야경과 주말 불꽃놀이, 레스토랑이 모인 명소", "cost": 0, "restaurants": ["허리케인스 그릴 (폭립)"]}
            ],
            "멜버른": [
                {"name": "플린더스 스트리트 역 & 페더레이션 광장", "lat": -37.8183, "lon": 144.9671, "desc": "노란빛 고풍스러운 기차역과 멜버른 문화 예술의 중심 광장", "cost": 0, "restaurants": ["친친 (모던 아시안)"]},
                {"name": "호시어 레인 (미사거리)", "lat": -37.8166, "lon": 144.9691, "desc": "화려한 그래피티 벽화로 유명한 멜버른 감성 골목길", "cost": 0, "restaurants": ["모비다 (스페인 타파스)"]},
                {"name": "퀸 빅토리아 마켓", "lat": -37.8076, "lon": 144.9568, "desc": "남반구 최대 규모의 야외 재래시장과 먹거리 투어", "cost": 0, "restaurants": ["아메리칸 도넛 키친"]},
                {"name": "빅토리아 주립 도서관", "lat": -37.8098, "lon": 144.9652, "desc": "웅장한 팔각형 돔 열람실(라 트로브)이 압권인 무료 명소", "cost": 0, "restaurants": ["브라더 바바 부단 (커피)"]},
                {"name": "브라이튼 비치 배싱 박스", "lat": -37.9175, "lon": 144.9866, "desc": "해변을 따라 늘어선 알록달록한 무지개 오두막 포토스팟", "cost": 0, "restaurants": ["더 배스 레스토랑"]},
                {"name": "세인트 킬다 해변 & 루나 파크", "lat": -37.8679, "lon": 144.9740, "desc": "일몰 시간 야생 펭귄을 만날 수 있는 해변과 빈티지 놀이공원", "cost": 0, "restaurants": ["아클랜드 스트리트 케이크 샵"]}
            ]
        },
        "souvenirs_detail": [
            {"name": "팀탐 초콜릿 비스킷", "price_krw": 6000, "desc": "호주 마트 필수 쇼핑 품목인 진한 초콜릿 과자", "img": "https://images.unsplash.com/photo-1548907040-4baa42d10919?w=400"},
            {"name": "마누카 꿀 (UMF 인증)", "price_krw": 35000, "desc": "면역력과 위 건강에 좋은 호주 대표 프리미엄 꿀", "img": "https://images.unsplash.com/photo-1586015518255-cb4b9fc977b1?w=400"},
            {"name": "루카스 포포 크림", "price_krw": 6000, "desc": "보습과 진정에 뛰어난 호주 국민 멀티 연고", "img": "https://images.unsplash.com/photo-1584308666744-24d5c474f2ae?w=400"}
        ]
    }
}

# ---------------------------------------------------------
# 2. 거리 계산 및 최단 동선 정렬 함수
# ---------------------------------------------------------
def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def optimize_route(selected_places):
    if len(selected_places) <= 1:
        return selected_places, 0.0
    unvisited = selected_places[1:].copy()
    route = [selected_places[0]]
    total_dist = 0.0
    while unvisited:
        current = route[-1]
        nearest = min(unvisited, key=lambda p: haversine(current["lat"], current["lon"], p["lat"], p["lon"]))
        total_dist += haversine(current["lat"], current["lon"], nearest["lat"], nearest["lon"])
        route.append(nearest)
        unvisited.remove(nearest)
    return route, round(total_dist, 2)

# ---------------------------------------------------------
# 3. 화면 UI 구현
# ---------------------------------------------------------
st.title("✈️ 한국인 인기 해외여행 10개국 동선 & 예산 플래너")
st.markdown("국가와 세부 도시를 선택하면 **현재 환율 및 환전 비용**, **도시당 관광지 6곳**, **기념품 3종**, 그리고 **최종 총합산 비용**이 자동으로 계산됩니다.")

# [STEP 1] 상단: 국가 및 세부 도시 선택 + 환율 정보 표시
st.subheader("1️⃣ 방문할 국가 및 세부 도시 선택")
top_col1, top_col2 = st.columns([1, 1])

with top_col1:
    selected_country = st.selectbox("국가 선택 (총 10개국)", list(TRAVEL_DATA.keys()))

country_info = TRAVEL_DATA[selected_country]

with top_col2:
    selected_city = st.selectbox(
        f"세부 도시 선택 ({len(country_info['cities'])}개 도시)",
        list(country_info["cities"].keys())
    )

# 환율 및 환전 비용 안내 배너
rate = country_info["rate"]
rec_amt = country_info["recommended_exchange"]
calc_krw = int(rec_amt * rate)

st.info(
    f"💱 **[현재 환율 정보]** 1 {country_info['currency_name']}당 약 **{rate:,.3f}원**  |  "
    f"💡 **[추천 현지 환전 비용]** {rec_amt:,.0f} {country_info['currency_name']} 환전 시 **약 {calc_krw:,}원** 소요  |  "
    f"💰 **[전체 여행 예상 총예산]** {country_info['est_budget_text']}"
)

st.divider()

# [STEP 2] 레이아웃 분할: 왼쪽(관광지 6개 선택) / 오른쪽(세부 도시 옆 기념품 3개 고르는 창)
main_col1, main_col2 = st.columns([1.35, 1])

with main_col1:
    st.subheader(f"2️⃣ [{selected_city}] 방문할 관광지 선택 (6곳)")
    places = country_info["cities"][selected_city]
    
    selected_places = []
    for idx, place in enumerate(places):
        chk_key = f"chk_{selected_city}_{idx}"
        if chk_key not in st.session_state:
            st.session_state[chk_key] = (idx < 3)  # 기본 3개 선택
            
        with st.container(border=True):
            c_box, c_cost = st.columns([3.2, 1])
            with c_box:
                is_checked = st.checkbox(f"**{place['name']}**", key=chk_key)
                st.caption(place["desc"])
            with c_cost:
                cost_label = "무료" if place["cost"] == 0 else f"{place['cost']:,}원"
                st.markdown(f"입장료: **{cost_label}**")
            
            if is_checked:
                selected_places.append(place)

with main_col2:
    st.subheader(f"🛍️ [{selected_city} 옆] 추천 기념품 (3종)")
    st.caption("체크하면 최종 합산 비용에 자동으로 더해집니다!")
    
    selected_souvenirs = []
    for s_idx, item in enumerate(country_info["souvenirs_detail"]):
        s_key = f"souv_{selected_city}_{s_idx}"
        if s_key not in st.session_state:
            st.session_state[s_key] = (s_idx == 0)  # 기본 1개 선택
        
        with st.container(border=True):
            sc1, sc2 = st.columns([1, 1.6])
            with sc1:
                st.image(item["img"], use_container_width=True)
            with sc2:
                s_checked = st.checkbox(f"**{item['name']}**", key=s_key)
                st.markdown(f"가격: **{item['price_krw']:,}원**")
                st.caption(item["desc"])
                
            if s_checked:
                selected_souvenirs.append(item)

st.divider()

# [STEP 3] 최종 동선 최적화 및 비용 총합 계산
st.subheader("3️⃣ 최종 맞춤 동선 및 💰 총 합산 비용 안내")

if not selected_places:
    st.warning("⚠️ 왼쪽에서 관광지를 최소 1곳 이상 선택해 주세요!")
else:
    optimized_route, total_km = optimize_route(selected_places)
    
    # 비용 합산 계산
    ticket_total = sum(p["cost"] for p in selected_places)
    souvenir_total = sum(s["price_krw"] for s in selected_souvenirs)
    est_food_transport = 250000  # 기본 식비 및 현지 교통비 추정치
    grand_total = ticket_total + souvenir_total + est_food_transport
    
    res_c1, res_c2 = st.columns([1.2, 1])
    
    with res_c1:
        st.markdown("### 🗺️ 최적 추천 동선")
        route_arrow = " ➡️ ".join([f"**{i+1}. {p['name']}**" for i, p in enumerate(optimized_route)])
        st.success(f"{route_arrow}\n\n(총 직선 이동거리 약 {total_km} km)")
        
        for idx, spot in enumerate(optimized_route):
            with st.expander(f"🚩 {idx+1}코스: {spot['name']}", expanded=True):
                st.write(f"**설명:** {spot['desc']}")
                st.markdown(f"**입장료:** {spot['cost']:,}원")
                st.markdown(f"**추천 맛집:** {', '.join(spot['restaurants'])}")
                
    with res_c2:
        st.markdown("### 💳 관광지 돌면 드는 총 비용 합산")
        with st.container(border=True):
            st.markdown(f"- 🎟️ **선택한 관광지 입장료 총합 ({len(selected_places)}곳):** `{ticket_total:,}원`")
            st.markdown(f"- 🛍️ **고른 기념품 구매 총합 ({len(selected_souvenirs)}개):** `{souvenir_total:,}원`")
            st.markdown(f"- 🍜 **예상 식비 및 현지 교통비 (기본 추정):** `{est_food_transport:,}원`")
            st.divider()
            st.markdown("### 🔥 최종 합산 총비용")
            st.title(f"{grand_total:,}원")
        
    # 지도 시각화
    st.markdown("### 📍 동선 지도 미리보기")
    avg_lat = sum(p["lat"] for p in optimized_route) / len(optimized_route)
    avg_lon = sum(p["lon"] for p in optimized_route) / len(optimized_route)
    
    m = folium.Map(location=[avg_lat, avg_lon], zoom_start=12, tiles="OpenStreetMap")
    coords = []
    for idx, spot in enumerate(optimized_route):
        coords.append([spot["lat"], spot["lon"]])
        folium.Marker(
            location=[spot["lat"], spot["lon"]],
            tooltip=f"{idx+1}. {spot['name']}",
            icon=folium.Icon(color="red" if idx == 0 else "blue", icon="info-sign")
        ).add_to(m)
        
    if len(coords) > 1:
        folium.PolyLine(coords, color="#FF4B4B", weight=4, opacity=0.8).add_to(m)
        
    st_folium(m, width=1100, height=450, returned_objects=[])
