import requests
import pandas as pd
import time
from datetime import datetime, timedelta

# ==========================================
# 1. 기본 설정 (API 키 및 다중 관측소 정보)
# ==========================================
api_key = "52832662-D130-4239-9C5F-730AD3BE6BC6"

# 🌟 근서가 수정할 부분: 찾은 코드와 영점표고를 여기에 입력해 줘!
stations = {
    "가평교": {"code": "1013655", "zero_el": 51.86},
    "반곡교": {"code": "1014680", "zero_el": 68.29},
    "청평교": {"code": "1015644", "zero_el": 31.22},
    "강촌교": {"code": "1013645", "zero_el": 52.50},
}

# 조회 기간 설정: 2010년 1월 1일 ~ 2024년 12월 31일
start_date = datetime(2010, 1, 1)
end_date = datetime(2024, 12, 31, 23, 50)

print(f"🚀 총 {len(stations)}개 관측소의 데이터 일괄 수집을 시작합니다. (예상 소요시간: 15~20분)")

# ==========================================
# 2. 각 관측소별 데이터 수집 및 저장 루프
# ==========================================
for station_name, info in stations.items():
    station_code = info["code"]
    zero_elevation = info["zero_el"]
    
    # ⚠️ 코드가 입력 안 된 곳은 건너뛰기
    if station_code == "여기에_입력":
        print(f"\n⏩ [{station_name}]은(는) 관측소 코드가 없어 건너뜁니다.")
        continue
        
    print(f"\n==========================================")
    print(f"🌊 [{station_name}] 데이터 수집 시작 (코드: {station_code})")
    print(f"==========================================")
    
    current_date = start_date
    all_data = []
    
    while current_date <= end_date:
        next_date = current_date + timedelta(days=29, hours=23, minutes=50)
        if next_date > end_date:
            next_date = end_date
            
        str_start = current_date.strftime("%Y%m%d%H%M")
        str_end = next_date.strftime("%Y%m%d%H%M")
        
        url = f"https://api.hrfco.go.kr/{api_key}/waterlevel/list/1H/{station_code}/{str_start}/{str_end}.json"
        
        try:
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                if 'content' in data:
                    all_data.extend(data['content'])
                    print(f"  ✅ {station_name}: {str_start[:8]} ~ {str_end[:8]} 구간 완료")
                else:
                    print(f"  ⚠️ {station_name}: {str_start[:8]} 구간 데이터 없음")
            else:
                print(f"  ❌ {station_name}: {str_start[:8]} 에러 (HTTP {response.status_code})")
        except Exception as e:
            print(f"  ❌ {station_name}: {str_start[:8]} 요청 실패 ({e})")
            
        # 서버 차단 방지를 위해 1초 대기 (5개 연속이므로 필수!)
        time.sleep(1) 
        
        current_date = next_date + timedelta(minutes=10)
        
    # ==========================================
    # 3. 데이터 가공 및 개별 CSV 저장
    # ==========================================
    if all_data:
        df = pd.DataFrame(all_data)
        
        # 유량 누락 대비
        if 'fw' not in df.columns:
            df['fw'] = '-'
            
        df['wl'] = pd.to_numeric(df['wl'], errors='coerce')
        df['해발수위(El.m)'] = df['wl'] + zero_elevation
        
        df['ymdhm'] = df['ymdhm'].astype(str)
        df['시간'] = df['ymdhm'].str.slice(0, 4) + '-' + \
                     df['ymdhm'].str.slice(4, 6) + '-' + \
                     df['ymdhm'].str.slice(6, 8) + ' ' + \
                     df['ymdhm'].str.slice(8, 10)
                     
        df.rename(columns={'wl': '수위(m)', 'fw': '유량(m³/s)'}, inplace=True)
        df = df[['시간', '수위(m)', '유량(m³/s)', '해발수위(El.m)']]
        
        df.sort_values(by='시간', ascending=True, inplace=True)
        
        # 포맷팅
        df['수위(m)'] = df['수위(m)'].apply(lambda x: f"{x:.2f}" if pd.notnull(x) else "-")
        df['해발수위(El.m)'] = df['해발수위(El.m)'].apply(lambda x: f"{x:.2f}" if pd.notnull(x) else "-")
        
        df.reset_index(drop=True, inplace=True)
        
        # 저장
        filename = f"{station_name}_2010_2024_통합자료.csv"
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"🎉 [{station_name}] 완벽 변환 성공! -> {filename} 저장 완료")
    else:
        print(f"😥 [{station_name}] 수집된 데이터가 없습니다.")

print("\n🚀 모든 관측소의 작업이 완료되었습니다!")