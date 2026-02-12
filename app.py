import streamlit as st
import requests

# 1. 페이지 설정
st.set_page_config(page_title="글로벌 날씨 비서", page_icon="🌤️")

# 사용자 정의 CSS
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stMetric {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🌤️ 글로벌 실시간 날씨 서비스")

# 2. 사이드바 설정 (이미지 UI 반영)
with st.sidebar:
    st.header("📍 위치 설정")
    
    # API 키 관리
    if "WEATHER_API_KEY" in st.secrets:
        api_key = st.secrets["WEATHER_API_KEY"]
    else:
        api_key = st.text_input("OpenWeatherMap API Key", type="password")
    
    st.divider()

    # 드롭다운 메뉴 구성 (한국 + 해외 주요 도시)
    # 표시될 이름: OpenWeatherMap용 영문 이름
    city_options = {
        "선택하세요": "",
        "--- 대한민국 ---": "",
        "서울": "Seoul", "부산": "Busan", "인천": "Incheon", "대구": "Daegu", 
        "대전": "Daejeon", "광주": "Gwangju", "제주": "Jeju", "울산": "Ulsan",
        "--- 해외 주요 도시 ---": "",
        "도쿄 (일본)": "Tokyo", "오사카 (일본)": "Osaka", "뉴욕 (미국)": "New York", 
        "런던 (영국)": "London", "파리 (프랑스)": "Paris", "베이징 (중국)": "Beijing",
        "방콕 (태국)": "Bangkok", "시드니 (호주)": "Sydney", "두바이 (UAE)": "Dubai"
    }
    
    selected_label = st.selectbox(
        "도시 직접 선택",
        options=list(city_options.keys()),
        index=0
    )
    
    # 선택된 라벨로부터 영문 도시명 추출
    city_name_en = city_options[selected_label]
    
    # 리스트에 없는 도시를 직접 입력하고 싶을 때 사용
    manual_city = st.text_input("도시 영문명 직접 입력", value=city_name_en)
    
    st.divider()

# 3. 날씨 정보 가져오기 및 출력
final_city = manual_city.strip() if manual_city else city_name_en

if st.button("날씨 확인하기", use_container_width=True):
    # 구분선("---")을 선택했을 경우 방지
    if not final_city:
        st.warning("올바른 도시를 선택하거나 영문 이름을 입력해주세요.")
    elif not api_key:
        st.error("API Key를 입력해주세요!")
    else:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={final_city}&appid={api_key.strip()}&units=metric&lang=kr"
        
        try:
            response = requests.get(url)
            data = response.json()
            
            if data.get("cod") == 200:
                temp = data["main"]["temp"]
                feels_like = data["main"]["feels_like"]
                humidity = data["main"]["humidity"]
                desc = data["weather"][0]["description"]
                icon = data["weather"][0]["icon"]
                country = data["sys"]["country"]

                st.divider()
                # 도시 이름과 국가 코드 표시 (예: SEOUL, KR)
                st.subheader(f"📍 {final_city.upper()}, {country}")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.image(f"http://openweathermap.org/img/wn/{icon}@4x.png", width=100)
                    st.write(f"**현재 상태:** {desc}")
                with col2:
                    st.metric("온도", f"{temp}°C")
                    st.metric("체감", f"{feels_like}°C")
                with col3:
                    st.metric("습도", f"{humidity}%")

                # 추천 옷차림 (공통 로직)
                st.markdown("### 👔 추천 옷차림")
                if temp >= 28:
                    st.error("🥵 매우 더워요! 민소매, 반바지, 린넨 소재를 추천합니다.")
                elif 23 <= temp < 28:
                    st.warning("☀️ 반팔, 반바지, 얇은 셔츠가 적당한 날씨예요.")
                elif 17 <= temp < 23:
                    st.success("🌱 가디건, 긴팔 티셔츠, 청바지를 챙기세요.")
                elif 12 <= temp < 17:
                    st.info("🍂 자켓, 셔츠, 가벼운 외투가 필요한 쌀쌀한 날씨입니다.")
                elif 6 <= temp < 12:
                    st.info("🧥 코트나 가죽 자켓, 히트텍을 준비하세요.")
                else:
                    st.snow()
                    st.info("❄️ 매우 추워요! 패딩과 목도리 등 방한용품이 필수입니다.")
            
            else:
                st.error(f"도시를 찾을 수 없습니다: {data.get('message')}")
        except Exception as e:
            st.error(f"오류가 발생했습니다: {e}")

st.divider()
st.caption("© 2026 Global Weather Dashboard.")