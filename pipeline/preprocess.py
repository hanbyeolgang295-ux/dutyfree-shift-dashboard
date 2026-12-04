"""
전처리: 원자료(raw/) → 대시보드용 표(../data/)
주장: 외국인 관광 소비의 중심이 '사는 것'에서 '경험하는 것'으로 옮겨갔다

입력 (raw/)
  raw_목적별_국적별_입국_201501_202610.xls            법무부 출입국 통계(관광지식정보시스템), 월별 국적·목적별 입국자
  raw_면세점협회_연도별_2009_2025.csv                 한국면세점협회, 연도별 외국인 매출
  raw_데이터랩_외국인카드_업종별_연간_2018_2025.csv    한국관광데이터랩, 외국인 카드 관광소비(업종별, 천원)
  raw_데이터랩_외국인카드_지역별_연간.csv              한국관광데이터랩, 외국인 카드 관광소비(17개 시도, 천원)
  datalab_2023_2025/시도_업종별_관광소비_월별_2023-2025.csv   한국관광데이터랩, 5개 시도 × 업종
  datalab_2023_2025/국가_업종별_신용카드비율_대만.csv         한국관광데이터랩, 대만 신용카드 업종 비율
  datalab_2023_2025/국가_업종별_간편결제_홍콩.csv             한국관광데이터랩, 홍콩 간편결제 업종 금액
  datalab_2023_2025/외래관광객조사_참여활동_STBL-1027623.xlsx 한국문화관광연구원 외래관광객조사(문화셈터)

출력 (../data/)
  visitors_nat.csv          국적별 연간 입국자 (전체 목적 / 관광 목적)
  yearly.csv                연도별 방한객·면세점 매출·카드 지출 합계
  card_industry.csv         업종 묶음별 카드 지출
  region_card.csv           17개 시도 카드 지출 (서울 비중 계산용)
  region_industry_2325.csv  5개 시도 × 업종 (2023–2025)
  nation_industry.csv       대만·홍콩 업종 비율
  nation_activity.csv       국적별 한국에서 한 활동 응답률

기간: 2019년(코로나 전)을 기준으로 비교, 1년이 다 안 찬 2026년은 제외
"""
from pathlib import Path
import pandas as pd

BASE = Path(__file__).parent
RAW = BASE / "raw"
DL = RAW / "datalab_2023_2025"
OUT = BASE.parent / "data"
OUT.mkdir(exist_ok=True)

# ------------------------------------------------------------------
# 1. 방한 외국인 (월별 → 연도별)
#    대륙 소계(아시아주·미주·구주·대양주·아프리카주·교포)를 더해 전체 외국인 수를 만든다
# ------------------------------------------------------------------
e = pd.read_excel(RAW / "raw_목적별_국적별_입국_201501_202610.xls", header=None)
e.columns = ["국적", "목적"] + list(e.iloc[0, 2:])
e = e.iloc[2:]
e["국적"] = e["국적"].ffill().astype(str).str.replace(" ", "")
e["목적"] = e["목적"].astype(str).str.replace(" ", "")
e = e[[c for c in e.columns if c in ("국적", "목적") or str(c).endswith("월")]]   # 맨 끝 '계' 열 제거

CONT = ["아시아주", "미주", "구주", "대양주", "아프리카주", "교포"]
ASEAN = ["베트남", "필리핀", "태국", "말레이시아", "싱가포르", "인도네시아", "미얀마"]
NATS = ["중국", "일본", "대만", "미국", "홍콩", "필리핀", "베트남", "싱가포르", "인도네시아", "태국", "말레이시아",
        "캐나다", "오스트레일리아", "러시아(연방)", "인도", "몽골", "프랑스", "독일", "영국"]
nat_rows = []
for pur, key in [("소계", "전체"), ("관광", "관광")]:               # 소계 = 모든 입국 목적 합계
    t = e[e["목적"] == pur].drop(columns="목적").melt(id_vars="국적", var_name="월", value_name="입국자")
    t["입국자"] = pd.to_numeric(t["입국자"], errors="coerce").fillna(0)
    t["연"] = t["월"].str[:4].astype(int)
    yy = t.groupby(["국적", "연"])["입국자"].sum().unstack()
    out = yy.loc[NATS].copy()
    out.loc["동남아"] = yy.loc[ASEAN].sum()
    out.loc["전체"] = yy.reindex(CONT).fillna(0).sum()                # 관광 목적에는 교포 행이 없음
    out = out.stack().rename("입국자").reset_index()
    out["목적"] = key
    nat_rows.append(out)
nat = pd.concat(nat_rows)
nat = nat[nat["연"] <= 2025]
nat.to_csv(OUT / "visitors_nat.csv", index=False, encoding="utf-8-sig")
visitors_y = nat[(nat["목적"] == "전체") & (nat["국적"] == "전체")].set_index("연")["입국자"]

# ------------------------------------------------------------------
# 2. 외국인 카드 지출 (외국 발행 카드 기준, 천원 → 조원)
#    데이터랩 업종을 사는 것 / 경험 / 기타로 묶을 수 있게 정리
#      사는 것 = 면세점, 대형쇼핑몰, 기타관광쇼핑·레저용품쇼핑(로드샵)
#      경험   = 뷰티, 의료관광, 일반외식·제과음료
#      기타   = 숙박, 운송, 여가(대부분 카지노) 등
# ------------------------------------------------------------------
c = pd.read_csv(RAW / "raw_데이터랩_외국인카드_업종별_연간_2018_2025.csv")
c.columns = ["연", "지역", "업종", "천원"]
c["조원"] = c["천원"] / 1e9
GROUP = {"면세점": "면세점", "기타관광쇼핑": "로드샵·기념품", "레저용품쇼핑": "로드샵·기념품", "대형쇼핑몰": "백화점·대형쇼핑몰",
         "뷰티": "뷰티(피부·미용)", "의료관광": "의료(성형·피부과 등)",
         "일반외식업": "음식·카페", "제과음료업": "음식·카페",
         "호텔": "숙박", "콘도": "숙박", "기타숙박": "숙박", "캠핑장/펜션": "숙박"}
c["묶음"] = c["업종"].map(GROUP).fillna("기타(교통·레저 등)")
c.loc[c["업종"] == "관광총소비", "묶음"] = "전체"
card = c.groupby(["연", "묶음"], as_index=False)["조원"].sum()
card.to_csv(OUT / "card_industry.csv", index=False, encoding="utf-8-sig")
cp = card.pivot(index="연", columns="묶음", values="조원")

# ------------------------------------------------------------------
# 3. 연도별 핵심 지표 (방한객 만 명, 면세점 외국인 매출 조원, 카드 지출 합계 조원)
# ------------------------------------------------------------------
dfy = pd.read_csv(RAW / "raw_면세점협회_연도별_2009_2025.csv").set_index("연도").sort_index()
y = pd.DataFrame(index=pd.Index(range(2015, 2026), name="연"))
y["방한객_만명"] = visitors_y.reindex(y.index) / 1e4
y["면세_외국인매출_조"] = dfy["외국인_매출액"].reindex(y.index) / 1e12
y["카드_전체_조"] = cp["전체"].reindex(y.index)
y["코로나기간"] = y.index.isin([2020, 2021, 2022])
y.round(4).to_csv(OUT / "yearly.csv", encoding="utf-8-sig")

# ------------------------------------------------------------------
# 4. 17개 시도 카드 지출 (2019·2023–2025) - 서울 비중 계산용
#    시도 합계 + '온라인 소비액' = 전국 합계인지 검산
# ------------------------------------------------------------------
rg = pd.read_csv(RAW / "raw_데이터랩_외국인카드_지역별_연간.csv")
rg["조원"] = rg["지출액_천원"] / 1e9
chk = rg[rg["단위"] == "시도"].groupby("연")["조원"].sum()
assert abs(chk[2025] - cp.loc[2025, "전체"]) < 0.01, "지역 합계가 전국 합계와 다름"
region = rg[(rg["단위"] == "시도") & (rg["지역"] != "온라인 소비액")]
region[["단위", "지역", "연", "조원"]].round(6).to_csv(OUT / "region_card.csv", index=False, encoding="utf-8-sig")

# ------------------------------------------------------------------
# 5. 5개 시도 × 업종 (2023–2025, 월별 → 연도별)
# ------------------------------------------------------------------
r = pd.read_csv(DL / "시도_업종별_관광소비_월별_2023-2025.csv")
r = r[r["업종"] != "전체"]
ri = r.groupby(["지역", "연", "업종"], as_index=False)["천원"].sum()
ri["조원"] = ri["천원"] / 1e9
ri[["지역", "연", "업종", "조원"]].to_csv(OUT / "region_industry_2325.csv", index=False)

# ------------------------------------------------------------------
# 6. 국가 × 업종: 데이터랩이 제공하는 나라만 (대만 신용카드 비율, 홍콩 간편결제 금액 → 비율)
# ------------------------------------------------------------------
tw = pd.read_csv(DL / "국가_업종별_신용카드비율_대만.csv").rename(columns={"기준년월": "연", "업종별": "업종"}).assign(결제="신용카드")
hk = pd.read_csv(DL / "국가_업종별_간편결제_홍콩.csv").rename(columns={"기준년월": "연"})
hk = hk[hk["업종"] != "전체"]
hk["비율"] = hk["소비금액(천원)"] / hk.groupby("연")["소비금액(천원)"].transform("sum") * 100
hk = hk.assign(결제="간편결제")
cols = ["국가", "결제", "연", "업종", "비율"]
pd.concat([tw[cols], hk[cols]]).to_csv(OUT / "nation_industry.csv", index=False)

# ------------------------------------------------------------------
# 7. 외래관광객조사: 국적별 한국에서 한 활동 응답률(%, 복수응답)
#    2019년은 '뷰티/의료관광' 한 항목, 2023년부터 뷰티·의료로 나뉨 → 연도 비교는 쇼핑·식도락만
# ------------------------------------------------------------------
x = pd.read_excel(DL / "외래관광객조사_참여활동_STBL-1027623.xlsx", header=None)
yrs, acts = x.iloc[0, 2:].astype(str).tolist(), x.iloc[1, 2:].astype(str).tolist()
rows = []
for i in range(2, len(x)):
    if x.iloc[i, 0] not in ("국가", "전체"):
        continue
    nm = x.iloc[i, 1] if x.iloc[i, 0] == "국가" else "전체"
    for j, (yv, a) in enumerate(zip(yrs, acts)):
        v = x.iloc[i, j + 2]
        if pd.notna(v) and a != "사례수":
            rows.append((int(float(yv)), nm, a, float(v)))
d = pd.DataFrame(rows, columns=["연", "국가", "활동", "응답률"])
ACT = {"쇼핑": "쇼핑", "식도락(음식/미식)관광": "식도락", "뷰티/의료관광": "뷰티·의료", "뷰티/미용관광": "뷰티", "치료/건강검진": "의료"}
d = d[d["활동"].isin(ACT) & d["연"].isin([2019, 2023, 2024, 2025])].assign(활동=lambda t: t["활동"].map(ACT))
d.to_csv(OUT / "nation_activity.csv", index=False)

if __name__ == "__main__":
    print(y.round(2).to_string())
