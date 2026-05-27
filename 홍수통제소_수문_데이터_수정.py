import pandas as pd
import numpy as np

# 1. 수정할 원본 통합 파일 불러오기
file_name = "가평교_2010_2024_통합자료.csv"
df = pd.read_csv(file_name)

print("🚀 가평교 영점표고 단차(-0.03m) 보정 작업을 시작합니다...")

# 2. '시간' 열을 실제 날짜(datetime) 형식으로 변환하여 계산하기 쉽게 만들기
df['datetime'] = pd.to_datetime(df['시간'], format='%Y-%m-%d %H')

# 3. 해발수위 열을 숫자로 변환 (결측치는 NaN 처리)
df['해발수위(El.m)'] = pd.to_numeric(df['해발수위(El.m)'], errors='coerce')

# 🌟 4. 핵심 로직: 2017년 1월 1일 이전 데이터만 찾아서 0.03 빼주기
# (2016년 12월 31일 23시까지 적용됨)
mask = df['datetime'] < pd.to_datetime('2017-01-01 00:00:00')

# 조건에 맞는 행의 해발수위 값에서 0.03 빼기
df.loc[mask, '해발수위(El.m)'] = df.loc[mask, '해발수위(El.m)'] - 0.03

# 5. 다시 예쁘게 소수점 둘째 자리까지 문자열로 포맷팅 (결측치는 '-')
df['해발수위(El.m)'] = df['해발수위(El.m)'].apply(
    lambda x: f"{x:.2f}" if pd.notna(x) else "-"
)

# 6. 임시로 만들었던 datetime 열은 삭제하고 필요한 열만 남기기
df = df[['시간', '수위(m)', '유량(m³/s)', '해발수위(El.m)']]

# 7. 보정된 데이터를 새로운 파일로 저장
output_filename = "가평교_2010_2024_통합자료_보정완료.csv"
df.to_csv(output_filename, index=False, encoding='utf-8-sig')

# 보정된 건수 확인
corrected_count = mask.sum()
print(f"✅ 2016년 이전 데이터 총 {corrected_count}건에 대해 해발수위 -0.03m 보정 완료!")
print(f"🎉 파일 저장 성공: [{output_filename}]")