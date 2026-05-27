import os
import requests
import pandas as pd
from datetime import datetime, timedelta
import time

# ==========================================
# 1. 관측소 정보 세팅 (주소까지 꼼꼼히 채워줘!)
# ==========================================
api_key = "52832662-D130-4239-9C5F-730AD3BE6BC6"

# 🌟 근서가 수정할 부분: 코드, 영점표고, 그리고 엑셀 상단에 적힐 주소를 입력해!
stations = {
    "가평교": {"code": "1013655", "zero_el": 51.86, "addr": "경기도 가평군 가평읍 읍내리 가평교"},
    "반곡교": {"code": "1014680", "zero_el": 68.29, "addr": "강원특별자치도 홍천군 서면 반곡리 반곡교"},
    "청평교": {"code": "1015644", "zero_el": 31.22, "addr": "경기도 가평군 청평면 청평리 청평교"},
    "강촌교": {"code": "1013645", "zero_el": 52.50, "addr": "강원도 춘천시 남산면 강촌리 강촌교"},
}

start_date = datetime(2010, 1, 1)
end_date = datetime(2024, 12, 31, 23, 50)

print("🚀 '수제 다운로드 위장용' 엑셀 자동 생성 매크로를 시작합니다...")

# ==========================================
# 2. 다리별로 폴더 생성 및 30일 단위 수집
# ==========================================
for station_name, info in stations.items():
    station_code = info["code"]
    zero_elevation = info["zero_el"]
    address = info["addr"]
    
    if station_code == "여기에_입력":
        continue
        
    # 바탕화면이 더러워지지 않게 다리별 폴더 생성
    folder_name = f"{station_name}_수동다운로드_위장"
    os.makedirs(folder_name, exist_ok=True)
    
    print(f"\n🌊 [{station_name}] 데이터 수집 및 엑셀 생성 시작...")
    
    current_date = start_date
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
                    df = pd.DataFrame(data['content'])
                    
                    # 데이터 가공
                    if 'fw' not in df.columns: df['fw'] = '-'
                    df['wl'] = pd.to_numeric(df['wl'], errors='coerce')
                    df['해발수위(El.m)'] = df['wl'] + zero_elevation
                    
                    df['ymdhm'] = df['ymdhm'].astype(str)
                    df['시간'] = df['ymdhm'].str.slice(0, 4) + '-' + \
                                 df['ymdhm'].str.slice(4, 6) + '-' + \
                                 df['ymdhm'].str.slice(6, 8) + ' ' + \
                                 df['ymdhm'].str.slice(8, 10)
                                 
                    df.rename(columns={'wl': '수위(m)', 'fw': '유량(m³/s)'}, inplace=True)
                    df = df[['시간', '수위(m)', '유량(m³/s)', '해발수위(El.m)']]
                    df.sort_values(by='시간', ascending=False, inplace=True) # 원본 엑셀은 최신 날짜가 위로 옴
                    
                    df['수위(m)'] = df['수위(m)'].apply(lambda x: f"{x:.2f}" if pd.notnull(x) else "-")
                    df['해발수위(El.m)'] = df['해발수위(El.m)'].apply(lambda x: f"{x:.2f}" if pd.notnull(x) else "-")
                    
                    # ==========================================
                    # 3. 완벽한 엑셀 위장 생성 (xlsxwriter 활용)
                    # ==========================================
                    # 그럴싸한 타임스탬프 생성 (현재 시간 기준)
                    fake_timestamp = datetime.now().strftime("%Y-%m-%dT%H%M%S.%f")[:-3]
                    filename = f"{folder_name}/{station_name} 수위 자료 - {fake_timestamp}.xlsx"
                    
                    writer = pd.ExcelWriter(filename, engine='xlsxwriter')
                    workbook = writer.book
                    worksheet = workbook.add_worksheet('수위')
                    
                    # 1~3행 안내 문구 작성
                    worksheet.write('A1', f'관측소명 : {station_name}')
                    worksheet.write('A2', f'주소 : {address}')
                    
                    # 날짜 형식 (2010-01-01 00:00~2010-01-30 23:50)
                    period_str = f"{current_date.strftime('%Y-%m-%d %H:%M')}~{next_date.strftime('%Y-%m-%d %H:%M')}"
                    worksheet.write('A3', f'기간 : {period_str}')
                    
                    # 5~6행 컬럼 헤더 작성
                    headers1 = ['시간', '수위', '유량', '해발수위']
                    headers2 = ['', '(m)', '(m³/s)', '(El.m)']
                    for col_num, data in enumerate(headers1):
                        worksheet.write(4, col_num, data)
                    for col_num, data in enumerate(headers2):
                        worksheet.write(5, col_num, data)
                        
                    # 7행부터 데이터 입력 (index=False, header=False)
                    df.to_excel(writer, sheet_name='수위', startrow=6, index=False, header=False)
                    
                    # 🌟 4. 우측에 엑셀 그래프(차트) 그리기 (오리지널 디자인 적용) 🌟
                    num_rows = len(df)
                    if num_rows > 1:
                        chart = workbook.add_chart({'type': 'line'})
                        
                        # 차트 데이터 연결 및 선 스타일(파란색) 지정
                        chart.add_series({
                            'name':       ['수위', 4, 1], # 범례 이름 ('수위')
                            'categories': ['수위', 6, 0, 6 + num_rows - 1, 0], # x축 (시간)
                            'values':     ['수위', 6, 1, 6 + num_rows - 1, 1], # y축 (수위 데이터)
                            'line':       {'color': '#4F81BD', 'width': 2.25}, # 통제소 엑셀 특유의 파란색 굵은 선
                        })
                        
                        # 차트 제목 및 축 디자인 설정
                        chart.set_title({'name': f'{station_name} 수위 변화', 'name_font': {'size': 11, 'bold': True}})
                        chart.set_x_axis({'name': '시간', 'major_gridlines': {'visible': False}}) 
                        chart.set_y_axis({
                            'name': '수위(m)', 
                            'major_gridlines': {'visible': True, 'line': {'color': '#D9D9D9'}} # 회색 가로 눈금선
                        })
                        
                        # 범례를 차트 아래쪽으로 이동 (오리지널 스타일)
                        chart.set_legend({'position': 'bottom'})
                        
                        # 차트 전체 크기 조정
                        chart.set_size({'width': 500, 'height': 300}) 
                        
                        # F2 셀 위치에 차트 삽입
                        worksheet.insert_chart('F2', chart)
                        
                    writer.close()
                    print(f"  ✅ {str_start[:8]}~{str_end[:8]} 엑셀 위장 생성 완료")
                else:
                    print(f"  ⚠️ {str_start[:8]} 구간 데이터 없음 (스킵)")
                    
        except Exception as e:
            print(f"  ❌ {str_start[:8]} 요청 실패 ({e})")
            
        time.sleep(1) 
        current_date = next_date + timedelta(minutes=10)

print("\n🎉 모든 관측소의 엑셀 수제 다운로드 위장 작업이 끝났습니다! 폴더를 확인해보세요!")