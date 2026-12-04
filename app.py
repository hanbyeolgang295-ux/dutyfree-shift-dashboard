"""
외국인 관광 소비, '사는 것'에서 '경험하는 것'으로 (방한 외국인 소비 2019 → 2025)
- 대상: 지자체·관광공사 마케터
- 흐름: ① 주장·정의 → ② 근거 → ③ 반론 1·2(관광객 수·물가) → ④ 반론 3(나라 구성) → ⑤ 지역별 비교 → ⑥ 시사점 → ⑦ 한계·데이터
- 필터: 해당 차트 위에만 둠
- 데이터: 법무부 출입국, 한국면세점협회, 한국관광데이터랩(카드 지출 업종별·지역별, 시도·국가 × 업종),
          한국문화관광연구원 외래관광객조사, 국가데이터처 소비자물가지수
- 차트: 전부 Plotly (전처리는 pipeline/preprocess.py)
"""
from pathlib import Path
import math
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="사는 것에서 경험하는 것으로", page_icon="🛍️", layout="wide",
                   initial_sidebar_state="expanded")
DATA = Path(__file__).parent / "data"

# 색 규칙: 사는 것 = 파랑 / 경험 = 주황 / 기타·2019 기준 = 회색
DF_C, VIS_C, NEW_C = "#1C7ED6", "#9CA3AF", "#E8590C"   # DF_C = 사는 것(파랑), NEW_C = 경험(주황)
INK, MUTED, GRID = "#1F2933", "#6B7280", "#EEF0F3"
FONT = "Pretendard, 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif"
PCFG = {"displayModeBar": False, "scrollZoom": False, "doubleClick": False, "showAxisDragHandles": False}

# 간단한 선 아이콘 (SVG)
def icon(kind, color, size=34):
    paths = {
        "bag": '<path d="M5 8h14l-1 13H6L5 8z" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>'
               '<path d="M9 8V6a3 3 0 0 1 6 0v2" fill="none" stroke="{c}" stroke-width="2"/>',
        "pin": '<path d="M12 21s-7-6.5-7-12a7 7 0 0 1 14 0c0 5.5-7 12-7 12z" fill="none" stroke="{c}" stroke-width="2"/>'
               '<circle cx="12" cy="9" r="2.5" fill="none" stroke="{c}" stroke-width="2"/>',
    }
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" style="flex:none">'
            + paths[kind].replace("{c}", color) + "</svg>")


st.markdown(f"""
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
<style>
html, body, [class*="css"], .stMarkdown, button, input {{ font-family: {FONT}; }}
.block-container {{ padding: 2.8rem 2.2rem 1rem; max-width: 100%; }}
[data-testid="stVerticalBlock"] {{ gap: 0.9rem; }}
[data-testid="stSidebar"] {{ background:#F8FAFC; }}
[data-testid="stSidebar"] .stMarkdown p {{ font-size:0.95rem; line-height:1.6; }}
.hero {{ display:flex; align-items:center; gap:16px; padding:14px 20px; border-radius:16px;
        background:linear-gradient(100deg,#EAF3FF 0%,#FFFFFF 45%,#FFF4EC 100%); border:1px solid #F1F3F5; }}
.hero .t {{ font-size:1.7rem; font-weight:800; color:{INK}; letter-spacing:-0.02em; }}
.hero .s {{ font-size:0.95rem; color:{MUTED}; margin-top:2px; }}
.legend {{ font-size:0.9rem; color:{MUTED}; margin-left:auto; text-align:right; line-height:1.8; }}
.dot {{ display:inline-block; width:10px; height:10px; border-radius:3px; margin:0 4px 0 10px; }}
[data-testid="stTab"] p {{ font-size:1.12rem !important; font-weight:700 !important; }}
.h {{ font-size:1.35rem; font-weight:800; color:{INK}; letter-spacing:-0.02em; margin-top:4px; }}
.h b {{ color:{DF_C}; }} .h i {{ color:{NEW_C}; font-style:normal; }}
.meta {{ font-size:0.85rem; color:{MUTED}; margin-top:2px; }}
.meta span {{ background:#F1F3F5; border-radius:5px; padding:1px 7px; margin-right:6px; color:#495057; }}
.take {{ display:flex; gap:10px; align-items:center; font-size:1.02rem; color:{INK}; background:#F8FAFC;
         border-radius:10px; padding:10px 16px; border:1px solid {GRID}; }}
.sb {{ font-size:0.86rem; color:{INK}; line-height:1.5; margin:0 0 10px; }}
.sb b {{ display:block; font-size:0.8rem; color:{NEW_C}; margin-bottom:1px; }}
.tag {{ display:inline-block; padding:2px 10px; border-radius:999px; font-weight:800; font-size:0.82rem; }}
.ok {{ background:#FFF4EC; color:{NEW_C}; }}
.q {{ font-size:1.02rem; color:{MUTED}; margin:14px 0 0 4px; line-height:1.9; }} .q b {{ color:{INK}; font-size:1.15rem; margin:0 14px 0 8px; }}
.defc {{ border-radius:12px; padding:12px 16px; height:100%; }}
.defc .dn {{ font-size:1.25rem; font-weight:800; }} .defc .dw {{ font-size:0.98rem; font-weight:700; color:{INK}; margin:2px 0 8px; }}
.defc .dr {{ font-size:0.86rem; color:{INK}; line-height:1.5; }} .defc .dr span {{ color:{MUTED}; margin-right:8px; font-size:0.8rem; }}
.defc .dx {{ font-size:0.82rem; color:{MUTED}; margin-top:6px; }}
.lim {{ border:1px solid {GRID}; border-radius:10px; padding:9px 14px; margin-bottom:8px; font-size:0.93rem; color:{INK}; line-height:1.5; }}
.lim span {{ display:inline-block; min-width:64px; font-weight:800; color:{DF_C}; margin-right:8px; }}
.ds {{ display:flex; align-items:center; gap:10px; border-bottom:1px solid {GRID}; padding:7px 2px; font-size:0.93rem; }}
.ds b {{ color:{INK}; font-weight:600; }} .ds i {{ margin-left:auto; color:{MUTED}; font-style:normal; font-size:0.86rem; }}
.flow {{ display:flex; align-items:stretch; gap:10px; margin:18px 0 22px; }}
.fc {{ flex:1; border:1px solid {GRID}; border-radius:12px; padding:14px 16px; background:#fff; }}
.fc.claim {{ flex:1.15; background:{INK}; border-color:{INK}; }} .fc.claim .ft {{ color:#ADB5BD; }} .fc.claim .fv {{ color:#fff; font-size:1.05rem; font-weight:800; line-height:1.45; margin-top:4px; }}
.fa {{ align-self:center; color:#ADB5BD; font-size:1.3rem; font-weight:800; }}
.ft {{ font-size:0.8rem; font-weight:800; display:flex; justify-content:space-between; }} .fl {{ color:{MUTED}; font-weight:500; }}
.tg, .tr {{ border-radius:999px; padding:1px 9px; font-size:0.8rem; font-weight:800; }} .tg {{ background:#FFF4EC; color:{NEW_C}; }} .tr {{ background:#F1F3F5; color:{INK}; }}
.fq {{ font-size:0.86rem; color:{MUTED}; margin:10px 0 8px; line-height:1.4; }}
.fv2 {{ font-size:1.08rem; font-weight:800; color:{NEW_C}; line-height:1.35; }} .ok2 {{ color:#2B8A3E; font-size:0.9rem; margin-bottom:2px; }}
.fd {{ font-size:0.8rem; color:{MUTED}; margin-top:6px; line-height:1.4; }}
.argb {{ display:flex; align-items:center; gap:10px; flex-wrap:wrap; background:#F8FAFC; border:1px solid {GRID}; border-radius:10px; padding:9px 14px; }}
.argb .aq {{ font-size:1rem; font-weight:700; color:{INK}; }} .argb .aa {{ font-size:1rem; font-weight:800; color:{NEW_C}; }}
.imp {{ font-size:1.35rem; line-height:1.6; font-weight:800; color:{INK}; background:#F8FAFC; border:1px solid {GRID}; border-radius:14px; padding:22px 26px; margin:6px 0 18px; }}
.imp .it, .limb .it {{ font-size:0.85rem; font-weight:800; color:{MUTED}; margin-bottom:6px; }}
.limb {{ font-size:0.95rem; color:{INK}; line-height:1.75; background:#FFF9DB; border:1px solid #FFE8A1; border-radius:14px; padding:16px 20px; margin:6px 0 18px; }}
.imp b {{ color:{DF_C}; }} .imp i {{ color:{NEW_C}; font-style:normal; }}
.q span {{ font-size:0.9rem; background:#F1F3F5; border-radius:6px; padding:2px 8px; }}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load(name, **kw):
    return pd.read_csv(DATA / name, **kw)


y = load("yearly.csv", index_col="연")              # 연도별 방한객·면세점 매출·카드 지출 합계
card = load("card_industry.csv")                     # 업종 묶음별 카드 지출
rgn = load("region_card.csv")                        # 17개 시도 카드 지출
nat = load("visitors_nat.csv")                       # 국적별 입국자
ri = load("region_industry_2325.csv")                # 지출 상위 5개 시도 × 업종, 2023–2025
na_ = load("nation_activity.csv")                    # 외래관광객조사 국적별 참여 활동 응답률(%)
ni = load("nation_industry.csv")                     # 국가 × 업종 비율 (대만 카드, 홍콩 간편결제)


B = y.loc[2019]
cp = card.pivot(index="연", columns="묶음", values="조원")


def style(fig, h=470, legend=True):
    fig.update_layout(height=h, margin=dict(l=8, r=30, t=40, b=10), plot_bgcolor="white", paper_bgcolor="white",
                      font=dict(family=FONT, size=15, color=INK), hoverlabel=dict(font_family=FONT, font_size=15),
                      showlegend=legend, legend=dict(orientation="h", y=1.08, x=0, font=dict(size=14), itemclick=False, itemdoubleclick=False),
                      uirevision="keep", dragmode=False)
    fig.update_xaxes(showgrid=False, linecolor="#D0D5DB", tickfont=dict(size=14, color=INK), fixedrange=True)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, tickfont=dict(size=13, color=MUTED), fixedrange=True)
    return fig


CHART_WORDS = ("막대", "꺾은선", "차트", "히트맵", "그래프")   # 차트 종류 이름은 화면에 안 씀


def head(insight, chart, data):
    chart = " · ".join(p for p in chart.split(" · ") if not any(w in p for w in CHART_WORDS))
    st.markdown(f'<div class="h">{insight}</div><div class="meta">{f"<span>{chart}</span>" if chart else ""}<span>데이터: {data}</span></div>',
                unsafe_allow_html=True)


def take(kind, text):
    st.markdown(f'<div class="take">{icon(kind, MUTED, 26)}<div>{text}</div></div>', unsafe_allow_html=True)



# ================================================================ 묶음 정의 (카드 업종 → 사는 것 / 경험 / 기타)
BUY = ["면세점", "백화점·대형쇼핑몰", "로드샵·기념품"]                       # 사는 것 = 가져가는 물건
EXP = ["뷰티(피부·미용)", "의료(성형·피부과 등)", "음식·카페"]               # 경험 = 한국에 와야 받는 서비스
ETC = ["숙박", "기타(교통·레저 등)"]
ETC_C = "#CED4DA"
GCOL = {**{c: DF_C for c in BUY}, **{c: NEW_C for c in EXP}, **{c: ETC_C for c in ETC}}
GS = pd.DataFrame({"사는 것": cp[BUY].sum(axis=1), "경험": cp[EXP].sum(axis=1), "기타": cp[ETC].sum(axis=1)})
GP = GS.div(cp["전체"], axis=0) * 100
CPI = {2019: 99.5, 2023: 111.6, 2024: 114.2, 2025: 116.6}     # 소비자물가지수(2020=100), 국가데이터처
_tv = nat[(nat["목적"] == "관광") & (nat["국적"] == "전체")].set_index("연")["입국자"]
pc = cp["전체"] / y.loc[cp.index, "방한객_만명"] * 1e4        # 1인당 카드 지출(만 원)
dT = cp.loc[2025, "전체"] - cp.loc[2019, "전체"]
dE = GS.loc[2025, "경험"] - GS.loc[2019, "경험"]
# 시도 × 업종: 같은 정의로 맞춤 (사는 것 = 쇼핑업, 경험 = 의료웰니스업[뷰티·의료] + 식음료업)
GX = {"사는 것": (["쇼핑업"], DF_C), "경험": (["의료웰니스업", "식음료업"], NEW_C),
      "기타": (["숙박업", "운송업", "여행업", "여가서비스업"], ETC_C)}
_rp = ri.pivot_table(index=["지역", "연"], columns="업종", values="조원", aggfunc="sum").fillna(0)
RX = (_rp[GX["경험"][0]].sum(axis=1) / _rp.sum(axis=1) * 100).unstack("연")
_sd = rgn[rgn["단위"] == "시도"].pivot(index="지역", columns="연", values="조원")
SEOUL = _sd.loc["서울특별시"] / _sd.sum() * 100
# 국적별 참여 활동 (설문): 2019·2025 둘 다 있는 나라
AV = na_.pivot_table(index="국가", columns=["활동", "연"], values="응답률")
AV = AV.rename(index={"GCC": "걸프 6개국(GCC)", "기타중동": "중동(걸프 외)"})
NATS = [n for n in AV[[("쇼핑", 2019), ("쇼핑", 2025), ("식도락", 2019), ("식도락", 2025)]].dropna().index if n not in ("전체", "기타", "중동")]   # 중동 = GCC + 기타중동 합계라 중복이 되어 뺌
GAP = pd.DataFrame({t: AV[("식도락", t)] - AV[("쇼핑", t)] for t in (2019, 2025)}).loc[NATS]   # 식도락 − 쇼핑(%p)
n_gap_up = int((GAP[2025] > GAP[2019]).sum())

# ================================================================ 사이드바
with st.sidebar:
    st.markdown("### 이 대시보드는")
    st.markdown(
        '<div class="sb"><b>누가 보나</b>지자체·관광공사 마케터. 외국인 홍보를 쇼핑 중심으로 할지, 경험 중심으로 할지 정할 때</div>'
        '<div class="sb"><b>사는 것</b>가져가는 물건: 면세점·백화점·로드샵</div>'
        '<div class="sb"><b>경험</b>한국에 와야 받는 서비스: 뷰티·의료·음식</div>'
        '<div class="sb"><b>기준</b>코로나 전 2019년과 비교, 2020–2022년은 비교에서 뺌</div>'
        '<div class="sb"><b>핵심 데이터 4개</b>법무부 입국자 · 면세점협회 매출 · 관광데이터랩 카드 지출(업종별·지역별)</div>'
        '<div class="sb"><b>보조 데이터 3개</b>관광데이터랩 시도·국가 × 업종 · 외래관광객조사 · 소비자물가</div>',
        unsafe_allow_html=True)

# ================================================================ 헤더 + 검증 카드
st.markdown(
    f'<div class="hero">{icon("bag", DF_C, 44)}<div><div class="t">외국인 관광 소비, ‘사는 것’에서 ‘경험하는 것’으로</div>'
    f'<div class="s">방한 외국인 카드 지출 2019 → 2025 · 주장 1개 · 근거 1개 · 반론 3개 검증</div></div>'
    f'<div class="legend"><span class="dot" style="background:{DF_C}"></span>사는 것 (면세점·백화점·로드샵)<br>'
    f'<span class="dot" style="background:{NEW_C}"></span>경험 (뷰티·의료·음식)'
    f'<span class="dot" style="background:{ETC_C}"></span>기타</div></div>', unsafe_allow_html=True)
st.markdown('<div class="q"><span>누가 보나</span> 외국인 홍보를 쇼핑 중심으로 할지, 경험 중심으로 할지 정하는 지자체·관광공사 마케터'
            '&nbsp;&nbsp;<span>시사점</span> 홍보의 중심을 쇼핑에서 맛집·뷰티·의료 같은 경험으로 옮길 근거 · 나라를 가리지 않는 흐름</div>',
            unsafe_allow_html=True)
_pc_r = pc[2025] / (CPI[2025] / CPI[2019]) / pc[2019]
_dT0 = cp.loc[2019, "전체"]; _lm0 = dT / (math.log(cp.loc[2025, "전체"]) - math.log(_dT0))
_en0 = _lm0 * math.log(y.loc[2025, "방한객_만명"] / y.loc[2019, "방한객_만명"])
FLOW = [("근거", "②", "늘어난 돈은 어디로 갔나?", f"증가분의 {dE / dT:.0%}가 경험", f"2019년 경험 비중은 {GP.loc[2019, '경험']:.0f}%뿐"),
        ("반론 1", "③", "관광객이 늘어서 그렇게 보이는 것 아닌가?", f"1인당 몫 {dT - _en0:.1f}조 > 관광객 몫 {_en0:.1f}조",
         "늘어난 돈 대부분은 한 사람이 더 쓴 몫"),
        ("반론 2", "③", "물가가 올라서 아닌가?", f"물가 빼도 1인당 {_pc_r:.2f}배", "2019년 물가로 환산한 실질 지출"),
        ("반론 3", "④", "중국 단체가 빠져서, 카드만의 착시 아닌가?", f"{len(NATS)}곳 중 {n_gap_up}곳이 경험 쪽으로",
         "같은 나라 안에서도, 결제와 무관한 설문에서도")]
st.markdown('<div class="flow"><div class="fc claim"><div class="ft">주장</div>'
            '<div class="fv">외국인 관광 소비의 중심이 ‘사는 것’에서 ‘경험’으로 옮겨갔다</div></div>'
            + "".join(f'<div class="fa">→</div><div class="fc"><div class="ft"><span class="{"tg" if k == "근거" else "tr"}">{k}</span>'
                      f'<span class="fl">{tab} 탭</span></div><div class="fq">{q}</div>'
                      f'<div class="fv2">{"" if k == "근거" else "<div class=ok2>✓ 아니다</div>"}{v}</div><div class="fd">{d}</div></div>'
                      for k, tab, q, v, d in FLOW) + '</div>', unsafe_allow_html=True)

t1, t2, t3, t4, t5, t6, t7 = st.tabs(["① 주장·정의", "② 근거 · 돈은 어디로", "③ 반론 1·2 · 사람·물가",
                                      "④ 반론 3 · 나라", "⑤ 지역별 비교", "⑥ 결론·시사점", "⑦ 한계·데이터"])


def arg(k, q, a):
    """탭 맨 위: 이 탭이 답하는 반론과 결과"""
    st.markdown(f'<div class="argb"><span class="{"tg" if k == "근거" else "tr"}">{k}</span><span class="aq">{q}</span>'
                f'<span class="aa">→ {a}</span></div>', unsafe_allow_html=True)

# ================================================================ ① 주장·정의
with t1:
    DEFS = [("사는 것", DF_C, "#EAF3FF", "가져가는 물건", "면세점 · 대형쇼핑몰 · 기타관광쇼핑 · 레저용품쇼핑", "쇼핑업",
             "화장품 구매도 여기"),
            ("경험", NEW_C, "#FFF4EC", "한국에 와야 받는 서비스", "뷰티(피부·미용) · 의료관광 · 일반외식 · 제과음료", "의료웰니스업 · 식음료업",
             "뷰티 = 피부관리·미용 서비스"),
            ("기타", "#ADB5BD", "#F8F9FA", "어떤 여행이든 드는 비용", "숙박 · 운송 · 여가 · 카지노 등", "숙박 · 운송 · 여행 · 여가서비스업",
             "숙박은 기본 비용, 여가는 대부분 카지노")]
    for col, (nm_, c, bg, why, cardi, regi, note) in zip(st.columns(3), DEFS):
        col.markdown(f'<div class="defc" style="border-top:5px solid {c};background:{bg}"><div class="dn" style="color:{c}">{nm_}</div>'
                     f'<div class="dw">{why}</div><div class="dr"><span>카드 업종</span>{cardi}</div>'
                     f'<div class="dr"><span>시도 업종</span>{regi}</div><div class="dx">{note}</div></div>', unsafe_allow_html=True)
    st.caption("업종은 한국관광데이터랩 분류를 그대로 묶음")
    c1, _ = st.columns([1, 3])
    v1 = c1.segmented_control("보기", ["100원 중 몇 원", "금액(조 원)"], default="100원 중 몇 원", key="v1") or "100원 중 몇 원"
    pct = v1 == "100원 중 몇 원"
    D1 = GP if pct else GS
    head((f"100원 중 <b>사는 것 {GP.loc[2019, '사는 것']:.0f}원 → {GP.loc[2025, '사는 것']:.0f}원</b>, "
          f"<i>경험 {GP.loc[2019, '경험']:.0f}원 → {GP.loc[2025, '경험']:.0f}원</i>") if pct else
         (f"<b>사는 것 {GS.loc[2019, '사는 것']:.1f}조 → {GS.loc[2025, '사는 것']:.1f}조</b>({GS.loc[2025, '사는 것'] / GS.loc[2019, '사는 것']:.1f}배), "
          f"<i>경험 {GS.loc[2019, '경험']:.1f}조 → {GS.loc[2025, '경험']:.1f}조</i>({GS.loc[2025, '경험'] / GS.loc[2019, '경험']:.1f}배)"),
         "꺾은선 · " + ("비중(%)" if pct else "금액(조 원)"), "관광데이터랩 외국인 카드 지출(업종별)")
    f = go.Figure()
    f.add_vrect(x0=2019.5, x1=2022.5, fillcolor="#E9ECEF", opacity=0.6, line_width=0, layer="below",
                annotation_text="코로나 (2020–22)", annotation_position="inside bottom", annotation_font=dict(color=MUTED, size=13))
    for g, c, w, pos in [("사는 것", DF_C, 4, "bottom right"), ("경험", NEW_C, 4, "middle right"), ("기타", ETC_C, 2, "top right")]:
        s_ = D1[g]
        f.add_trace(go.Scatter(x=s_.index, y=s_, name=g, mode="lines+markers", line=dict(color=c, width=w), marker=dict(size=8),
                               hovertemplate=f"%{{x}}년 {g} %{{y:.1f}}" + ("%" if pct else "조 원") + "<extra></extra>"))
        f.add_trace(go.Scatter(x=[2025], y=[s_[2025]], mode="text", text=[f"<b>{s_[2025]:.0f}</b>" if pct else f"<b>{s_[2025]:.1f}조</b>"],
                               textposition=pos, textfont=dict(size=16, color=c if g != "기타" else MUTED),
                               showlegend=False, hoverinfo="skip"))
    f.update_xaxes(dtick=1, range=[2017.7, 2025.8])
    f.update_yaxes(rangemode="tozero")
    st.plotly_chart(style(f, 420), width="stretch", config=PCFG, key=f"l1-{v1}")
    take("bag", "쓴 돈은 커졌는데, 그 안에서 사는 것 몫은 줄고 경험 몫이 커졌다.")

# ================================================================ ② 검증 1 · 돈은 어디로
with t2:
    arg("근거", "늘어난 돈은 어디로 갔나?", f"증가분의 {dE / dT:.0%}가 경험 (2019년 비중 {GP.loc[2019, '경험']:.0f}%)")
    ITEMS = [("사는 것", "면세점", "면세점"), ("사는 것", "백화점·대형쇼핑몰", "백화점·쇼핑몰"), ("사는 것", "로드샵·기념품", "로드샵·기념품"),
             ("경험", "뷰티(피부·미용)", "뷰티(피부·미용)"), ("경험", "의료(성형·피부과 등)", "의료(성형·피부과)"), ("경험", "음식·카페", "음식·카페"),
             ("기타", "숙박", "숙박"), ("기타", "기타(교통·레저 등)", "교통·레저 등")]
    COLS = [c for _, c, _ in ITEMS]
    YY = [[g for g, _, _ in ITEMS], [n for _, _, n in ITEMS]]          # 묶음 > 업종 2단 축
    BAR_C = [GCOL[c] for c in COLS]

    def gaxis(f):
        f.update_yaxes(autorange="reversed", tickfont=dict(size=14, color=INK), gridcolor="white", showdividers=True,
                       dividercolor="#ADB5BD", dividerwidth=1)

    c1, _ = st.columns([1, 3])
    ty = c1.segmented_control("비교 연도", [2023, 2024, 2025], default=2025, key="y2m") or 2025
    a0, a1 = cp.loc[2019, COLS], cp.loc[ty, COLS]
    dTy = cp.loc[ty, "전체"] - cp.loc[2019, "전체"]
    dEy = (a1 - a0)[EXP].sum()
    L, R = st.columns(2, gap="large")
    with L:
        head(f"2019 → {ty} 늘어난 {dTy:.1f}조 중 <i>{dEy:.1f}조({dEy / dTy:.0%})가 경험</i>",
             f"업종별 지출(조 원), 2019 vs {ty}", "관광데이터랩 카드 지출")
        f = go.Figure()
        f.add_trace(go.Bar(y=YY, x=a1.values, name=f"{ty}년", orientation="h", marker_color=BAR_C,
                           text=[f"<b>{v:.1f}조</b> ({d:+.1f})" for v, d in zip(a1.values, (a1 - a0).values)], textposition="outside",
                           textfont=dict(size=14, color=INK), cliponaxis=False, hovertemplate=f"%{{y}} {ty}년 %{{x:.2f}}조<extra></extra>"))
        f.add_trace(go.Bar(y=YY, x=a0.values, name="2019년", orientation="h", marker_color=VIS_C,
                           text=[f"{v:.1f}" for v in a0.values], textposition="outside", textfont=dict(size=12, color=MUTED),
                           cliponaxis=False, hovertemplate="%{y} 2019년 %{x:.2f}조<extra></extra>"))
        f.update_layout(barmode="group", bargap=0.25, bargroupgap=0.05, legend=dict(traceorder="reversed"))
        f.update_xaxes(range=[0, max(a0.max(), a1.max()) * 1.55], showticklabels=False)
        gaxis(f)
        st.plotly_chart(style(f, 520), width="stretch", config=PCFG, key=f"amt-{ty}")
        st.caption(f"괄호 = 2019년 대비 증감 · 면세점협회 매출로 봐도 면세점은 2019년의 "
                   f"{y.loc[ty, '면세_외국인매출_조'] / B['면세_외국인매출_조']:.0%}")
    with R:
        expct = cp.loc[2019, COLS] / cp.loc[2019, "전체"] * cp.loc[ty, "전체"]
        mix = cp.loc[ty, COLS] - expct
        mE, mB = mix[EXP].sum(), mix[BUY].sum()
        head(f"구성만 보면 <i>경험 {mE:+.1f}조</i>, <b>사는 것 {mB:+.1f}조</b>",
             f"실제 − 2019년 비중 유지 시(조 원), {ty}", "관광데이터랩 카드 지출")
        f = go.Figure(go.Bar(y=YY, x=mix.values, orientation="h", marker_color=BAR_C,
                             text=[f"{v:+.2f}조" for v in mix.values], textposition="outside", textfont=dict(size=14, color=INK), cliponaxis=False,
                             customdata=expct.values,
                             hovertemplate="%{y}<br>비중 유지 시 %{customdata:.2f}조 → 실제와 차이 %{x:+.2f}조<extra></extra>"))
        f.add_vline(x=0, line=dict(color="#ADB5BD", width=1))
        lim = abs(mix).max() * 1.5
        f.update_xaxes(range=[-lim, lim], showticklabels=False)
        gaxis(f)
        st.plotly_chart(style(f, 520, legend=False), width="stretch", config=PCFG, key=f"mix-{ty}")
        st.caption("전체가 커진 효과를 빼고, 업종 구성만 얼마나 옮겨갔는지 본 값")

# ================================================================ ③ 검증 2 · 사람 때문인가
with t3:
    arg("반론 1·2", "관광객이 늘어서, 물가가 올라서 그렇게 보이는 것 아닌가?", f"아니다. 1인당 지출 몫이 대부분이고, 물가를 빼도 1인당 {_pc_r:.2f}배")
    c1, _ = st.columns([1, 3])
    ty = c1.segmented_control("비교 연도", [2023, 2024, 2025], default=2025, key="y3d") or 2025
    N0, N1 = y.loc[2019, "방한객_만명"], y.loc[ty, "방한객_만명"]
    T0, T1 = cp.loc[2019, "전체"], cp.loc[ty, "전체"]
    lm = (T1 - T0) / (math.log(T1) - math.log(T0))          # 로그 평균 (LMDI)
    eff_n = lm * math.log(N1 / N0)                          # 관광객 수가 늘어서 생긴 몫
    eff_s = (T1 - T0) - eff_n                               # 1인당 지출이 늘어서 생긴 몫
    KEEP = [2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025]
    iv = (y["방한객_만명"] / B["방한객_만명"] * 100).reindex(KEEP)
    ic = (y["카드_전체_조"] / B["카드_전체_조"] * 100).reindex(KEEP)
    ip = (pc / pc[2019] * 100).reindex(KEEP)
    ip.loc[[2020, 2021, 2022]] = None                       # 코로나 때는 관광객이 거의 없어 1인당 값이 튐 → 표시 안 함
    head(f"2019년을 100으로 보면 {ty}년 관광객 {iv[ty]:.0f}, <i>쓴 돈 {ic[ty]:.0f}</i>, <i>1인당 {ip[ty]:.0f}</i>",
         "2019년 = 100", "법무부 입국자, 관광데이터랩 카드 지출")
    f = go.Figure()
    f.add_vrect(x0=2019.5, x1=2022.5, fillcolor="#E9ECEF", opacity=0.6, line_width=0, layer="below",
                annotation_text="코로나 (2020–22) · 1인당은 표시 안 함", annotation_position="inside top", annotation_font=dict(color=MUTED, size=13))
    f.add_hline(y=100, line=dict(color="#ADB5BD", width=1, dash="dot"))
    f.add_vline(x=ty, line=dict(color=NEW_C, width=1, dash="dash"))
    for s_, nm_, c, w in [(iv, "관광객 수", VIS_C, 4), (ic, "카드 지출 전체", NEW_C, 4), (ip, "1인당 카드 지출", "#A63E00", 2)]:
        f.add_trace(go.Scatter(x=s_.index, y=s_, name=nm_, mode="lines+markers", line=dict(color=c, width=w), marker=dict(size=7),
                               hovertemplate=f"%{{x}}년 {nm_} %{{y:.0f}}<extra></extra>"))
    f.update_xaxes(dtick=1, range=[2017.7, 2025.4])
    f.update_yaxes(range=[0, max(190, ic.max(), ip.max()) * 1.08])
    st.plotly_chart(style(f, 330), width="stretch", config=PCFG, key=f"idx-{ty}")
    L, R = st.columns(2, gap="large")
    with L:
        head(f"관광객 수 몫 {eff_n:+.1f}조 vs <i>1인당 지출 몫 {eff_s:+.1f}조</i>",
             f"2019 → {ty} 지출 증가 나누기(조 원)", "관광데이터랩, 법무부")
        f = go.Figure(go.Waterfall(
            x=["2019년 지출", "관광객 수", "1인당 지출", f"{ty}년 지출"], measure=["absolute", "relative", "relative", "total"],
            y=[T0, eff_n, eff_s, 0], text=[f"{T0:.1f}조", f"{eff_n:+.1f}조", f"{eff_s:+.1f}조", f"{T1:.1f}조"], textposition="outside",
            textfont=dict(size=15, color=INK), connector=dict(line=dict(color="#CED4DA", dash="dot")),
            increasing=dict(marker=dict(color=NEW_C)), decreasing=dict(marker=dict(color=DF_C)), totals=dict(marker=dict(color=VIS_C)),
            hovertemplate="%{x}: %{text}<extra></extra>"))
        f.update_yaxes(range=[0, T1 * 1.2], showticklabels=False)
        f.update_xaxes(tickfont=dict(size=14, color=INK))
        st.plotly_chart(style(f, 420, legend=False), width="stretch", config=PCFG, key=f"wf-{ty}")
        st.caption("총지출 = 관광객 수 × 1인당 지출 → 로그 평균(LMDI)으로 두 몫을 나눔"
                   + (f" · {ty}년은 관광객이 2019년보다 적어 관광객 수 몫이 마이너스" if eff_n < 0 else ""))
    with R:
        rows = {"명목": (pc[2019], pc[ty]),
                "물가 뺀 실질": (pc[2019], pc[ty] / (CPI[ty] / CPI[2019])),
                "관광 목적 입국자로 나눔": (T0 * 1e8 / _tv[2019], T1 * 1e8 / _tv[ty])}
        rt = {k: b / a for k, (a, b) in rows.items()}
        head(f"어떻게 계산해도 1인당 지출은 <i>{min(rt.values()):.2f}배 이상</i>",
             f"1인당 카드 지출(만 원), 2019 vs {ty}", "관광데이터랩, 법무부, 소비자물가")
        K = list(rows)[::-1]
        f = go.Figure()
        f.add_trace(go.Bar(y=K, x=[rows[k][1] for k in K], name=f"{ty}년", orientation="h", marker_color=NEW_C,
                           text=[f"<b>{rows[k][1]:.0f}만</b> ({rt[k]:.2f}배)" for k in K], textposition="outside",
                           textfont=dict(size=14, color=INK), cliponaxis=False, hovertemplate="%{y} %{x:.0f}만 원<extra></extra>"))
        f.add_trace(go.Bar(y=K, x=[rows[k][0] for k in K], name="2019년", orientation="h", marker_color=VIS_C,
                           text=[f"{rows[k][0]:.0f}만" for k in K], textposition="outside", textfont=dict(size=13, color=MUTED),
                           cliponaxis=False, hovertemplate="%{y} %{x:.0f}만 원<extra></extra>"))
        f.update_layout(barmode="group", bargap=0.3, bargroupgap=0.05, legend=dict(traceorder="reversed"))
        f.update_xaxes(range=[0, max(v for p in rows.values() for v in p) * 1.5], showticklabels=False)
        f.update_yaxes(tickfont=dict(size=14, color=INK), gridcolor="white")
        st.plotly_chart(style(f, 420), width="stretch", config=PCFG, key=f"pc-{ty}")
        st.caption("실질 = 2019년 물가로 환산 · 관광 목적 = 업무·유학 등을 뺀 입국자")

# ================================================================ ④ 검증 3 · 나라 때문인가
with t4:
    arg("반론 3", "중국 단체가 빠져서, 또는 카드 데이터만의 착시 아닌가?", f"아니다. 결제와 무관한 설문에서 {len(NATS)}곳 중 {n_gap_up}곳이 같은 나라 안에서 경험 쪽으로")
    DEF_N = [n for n in ["중국", "일본", "대만", "미국", "홍콩", "베트남", "태국", "싱가포르"] if n in NATS]
    picked = st.multiselect("나라·권역 선택", NATS, default=DEF_N, key="n4") or DEF_N
    L, R = st.columns([1, 1.1], gap="large")
    with L:
        G = GAP.loc[picked].sort_values(2025)
        up = int((G[2025] > G[2019]).sum())
        head(f"선택한 {len(G)}곳 중 <i>{up}곳</i>이 쇼핑보다 식도락 쪽으로 움직였다",
             "식도락 참여율 − 쇼핑 참여율(%p), 2019 → 2025", "외래관광객조사")
        f = go.Figure()
        for n in G.index:
            f.add_trace(go.Scatter(x=[G.loc[n, 2019], G.loc[n, 2025]], y=[n, n], mode="lines", showlegend=False, hoverinfo="skip",
                                   line=dict(color=NEW_C if G.loc[n, 2025] > G.loc[n, 2019] else DF_C, width=3)))
        f.add_trace(go.Scatter(x=G[2019], y=G.index, mode="markers", name="2019년", marker=dict(size=12, color=VIS_C),
                               hovertemplate="%{y} 2019년 %{x:+.0f}%p<extra></extra>"))
        f.add_trace(go.Scatter(x=G[2025], y=G.index, mode="markers+text", name="2025년", marker=dict(size=14, color=NEW_C),
                               text=[f"{v:+.0f}" for v in G[2025]], textposition="middle right", textfont=dict(size=13, color=INK),
                               hovertemplate="%{y} 2025년 %{x:+.0f}%p<extra></extra>"))
        f.add_vline(x=0, line=dict(color="#ADB5BD", width=1, dash="dot"))
        f.update_xaxes(zeroline=False, ticksuffix="%p", title=dict(
            text=f"<span style='color:{DF_C}'>← 쇼핑(사는 것)이 더 많음</span>   |   <span style='color:{NEW_C}'>식도락(경험)이 더 많음 →</span>",
            font=dict(size=13)))
        f.update_yaxes(tickfont=dict(size=14, color=INK), gridcolor="white")
        st.plotly_chart(style(f, max(360, 40 * len(G) + 140)), width="stretch", config=PCFG, key="gap-" + "-".join(picked))
    with R:
        c1, _ = st.columns([1, 0.6])
        hv = c1.segmented_control("히트맵 보기", ["응답률(%)", "2019 → 2025 변화(%p)"], default="응답률(%)", key="h2") or "응답률(%)"
        rows_ = ["전체"] + picked
        av = AV.reindex(rows_)
        if hv == "응답률(%)":
            cols = [("쇼핑", 2019), ("쇼핑", 2025), ("식도락", 2019), ("식도락", 2025)]
            Z = pd.DataFrame({f"{a} {yy}": av[(a, yy)] for a, yy in cols})
            cs, zmid, fmt = [[0, "#F8F9FA"], [1, "#D9480F"]], None, "{:.0f}%"
        else:
            Z = pd.DataFrame({"쇼핑": av[("쇼핑", 2025)] - av[("쇼핑", 2019)], "식도락": av[("식도락", 2025)] - av[("식도락", 2019)]})
            cs, zmid, fmt = [[0, "#868E96"], [0.5, "#F8F9FA"], [1, "#D9480F"]], 0, "{:+.0f}%p"   # 회색 = 줄어듦, 주황 = 늘어남
        head(f"전체: <b>쇼핑 {AV.loc['전체', ('쇼핑', 2019)]:.0f}→{AV.loc['전체', ('쇼핑', 2025)]:.0f}%</b>, "
             f"<i>식도락 {AV.loc['전체', ('식도락', 2019)]:.0f}→{AV.loc['전체', ('식도락', 2025)]:.0f}%</i>",
             "한국에서 한 활동(복수응답 %)", "외래관광객조사")
        f = go.Figure()
        for part, pcs in [("쇼핑", [[0, "#EAF3FF"], [1, "#1864AB"]]), ("식도락", [[0, "#FFF4EC"], [1, "#D9480F"]])]:
            zc = [c for c in Z.columns if c.startswith(part)]
            f.add_trace(go.Heatmap(z=Z[zc].values, x=[list(Z.columns).index(c) for c in zc], y=list(Z.index), colorscale=pcs if zmid is None else cs, zmid=zmid,
                                   zmin=None if zmid is not None else 30, zmax=None if zmid is not None else 100, showscale=False,
                                   text=[[fmt.format(v) for v in r] for r in Z[zc].values], texttemplate="%{text}", textfont=dict(size=15),
                                   hovertemplate="%{y} · %{x}: %{text}<extra></extra>", xgap=3, ygap=3))
        f.update_xaxes(tickvals=list(range(len(Z.columns))), ticktext=list(Z.columns))
        f.update_yaxes(autorange="reversed", tickfont=dict(size=14, color=INK))
        f.update_xaxes(side="top", tickfont=dict(size=14, color=INK))
        st.plotly_chart(style(f, max(360, 40 * len(rows_) + 100), legend=False), width="stretch", config=PCFG,
                        key=f"hm-{hv}-" + "-".join(picked))
    st.caption("결제 수단과 상관없는 설문이라, 카드에 안 잡히는 간편결제 소비까지 포함한 행동 변화로 볼 수 있음 · 금액이 아니라 참여율")
    with st.expander("결제 금액으로 본 나라별 업종 (데이터랩은 대만·홍콩만 제공)"):
        nv = ni.pivot_table(index=["국가", "결제", "연"], columns="업종", values="비율", aggfunc="sum").fillna(0)
        ng = pd.DataFrame({g: nv[[c for c in cs_ if c in nv.columns]].sum(axis=1) for g, (cs_, _) in GX.items()})
        lab = [f"{k[0]} {k[1]} {k[2]}" for k in ng.index]
        f = go.Figure()
        for g, (_, c) in GX.items():
            f.add_trace(go.Bar(y=lab, x=ng[g], name=g, orientation="h", marker=dict(color=c, line=dict(color="white", width=2)),
                               text=[f"{v:.0f}" if v >= 5 else "" for v in ng[g]], textposition="inside", insidetextanchor="middle", textangle=0,
                               textfont=dict(size=15, color="white" if c != ETC_C else INK), hovertemplate=f"%{{y}} {g} %{{x:.1f}}%<extra></extra>"))
        f.update_layout(barmode="stack", bargap=0.3, legend=dict(y=1.12, font=dict(size=13)))
        f.update_xaxes(range=[0, 100], showticklabels=False, showgrid=False)
        f.update_yaxes(autorange="reversed", tickfont=dict(size=15, color=INK), gridcolor="white")
        st.plotly_chart(style(f, 340), width="stretch", config=PCFG)

# ================================================================ ⑤ 지역별 비교
with t5:
    gs = pd.DataFrame({g: _rp[c].sum(axis=1) for g, (c, _) in GX.items()})
    gs = gs.div(gs.sum(axis=1), axis=0) * 100
    order = RX.sort_values(2025).index.tolist()
    d = (RX[2025] - RX[2023]).loc[order]
    c1, _ = st.columns([1, 3])
    ry = c1.segmented_control("연도 (왼쪽 차트)", [2023, 2024, 2025], default=2025, key="y4x") or 2025
    L, R = st.columns([1.1, 1], gap="large")
    with L:
        head(f"{ry}년 100원 중 경험: <i>{RX[ry].idxmax()} {RX[ry].max():.0f}원</i>, 인천 {RX.loc['인천', ry]:.0f}원",
             "100% 누적 가로 막대 · 시도별 업종 구성(%)", "관광데이터랩 지역별 관광소비(업종별)")
        f = go.Figure()
        for g, (_, c) in GX.items():
            v = gs.xs(ry, level="연").loc[order, g]
            f.add_trace(go.Bar(y=order, x=v, name=g, orientation="h", marker=dict(color=c, line=dict(color="white", width=2)),
                               text=[f"{x:.0f}" if x >= 5 else "" for x in v], textposition="inside", insidetextanchor="middle", textangle=0,
                               textfont=dict(size=15, color="white" if c != ETC_C else INK), hovertemplate=f"%{{y}} {g} %{{x:.1f}}%<extra></extra>"))
        f.update_layout(barmode="stack", bargap=0.3, legend=dict(y=1.1, font=dict(size=13)))
        f.update_xaxes(range=[0, 100], showticklabels=False, showgrid=False)
        f.update_yaxes(tickfont=dict(size=15, color=INK), gridcolor="white")
        st.plotly_chart(style(f, 360), width="stretch", config=PCFG, key=f"rx-{ry}")
    with R:
        head(f"경험 비중 <i>{d.idxmax()} {d.max():+.0f}%p</i>, 인천·경기는 제자리",
             "묶은 가로 막대 · 경험 비중(%) 2023 vs 2025", "관광데이터랩 지역별 관광소비(업종별)")
        f = go.Figure()
        f.add_trace(go.Bar(y=order, x=RX.loc[order, 2025], name="2025년", orientation="h", marker_color=NEW_C,
                           text=[f"<b>{v:.0f}%</b> ({dd:+.0f}%p)" for v, dd in zip(RX.loc[order, 2025], d)], textposition="outside",
                           textfont=dict(size=14, color=INK), cliponaxis=False, hovertemplate="%{y} 2025년 %{x:.1f}%<extra></extra>"))
        f.add_trace(go.Bar(y=order, x=RX.loc[order, 2023], name="2023년", orientation="h", marker_color=VIS_C,
                           text=[f"{v:.0f}%" for v in RX.loc[order, 2023]], textposition="outside", textfont=dict(size=13, color=MUTED),
                           cliponaxis=False, hovertemplate="%{y} 2023년 %{x:.1f}%<extra></extra>"))
        f.update_layout(barmode="group", bargap=0.28, bargroupgap=0.05, legend=dict(traceorder="reversed", y=1.1))
        f.update_xaxes(range=[0, RX.max().max() * 1.45], showticklabels=False)
        f.update_yaxes(tickfont=dict(size=15, color=INK), gridcolor="white")
        st.plotly_chart(style(f, 360), width="stretch", config=PCFG)
    st.caption("시도 × 업종: 데이터랩 조회는 2020년부터라 2019년 비교가 안 되고, 코로나 3년을 빼 2023–2025년 사용 · 2025년 외국인 카드 지출 상위 5개 시도(서울·부산·경기·인천·제주)를 골라 받음")
    take("pin", "같은 흐름이라도 지역마다 속도가 다르다. 제주·서울은 경험 비중이 빠르게 커졌고, 인천·경기는 그대로다.")

# ================================================================ ⑥ 시사점
with t6:
    cL, cR = st.columns([1.7, 1], gap="medium")
    cL.markdown('<div class="imp"><div class="it">결론</div>외국인 관광 소비의 중심은 <b>사는 것</b>에서 <i>경험</i>으로 옮겨갔고, '
                '홍보의 중심을 <b>쇼핑</b>에서 <i>맛집·뷰티·의료 같은 경험</i>으로 옮길 근거가 된다</div>', unsafe_allow_html=True)
    cR.markdown(f'<div class="limb"><div class="it">이 결론의 한계</div>'
                f'· 같은 시기의 추세이지 원인을 확인한 것은 아님<br>'
                f'· 카드는 외국 발행 카드만, 설문은 금액이 아닌 참여율<br>'
                f'· 서울 비중 {SEOUL[2019]:.0f}% → {SEOUL[2025]:.0f}% 그대로 → 지방 확산은 아님<br>'
                f'· 시도·국가별 업종 자료는 2023년부터, 일부만 있음</div>', unsafe_allow_html=True)
    IMP = [("새로 늘어난 돈의 절반", f"늘어난 {dT:.1f}조 중 {dE / dT:.0%}가 경험", "새 지출을 가져가는 쪽은 경험 업종", "②"),
           ("머릿수보다 한 사람의 지출", f"1인당 몫 {dT - _en0:.1f}조 vs 관광객 몫 {_en0:.1f}조", "더 많이 데려오기보다 와서 할 거리", "③"),
           ("나라를 가리지 않음", f"{len(NATS)}곳 중 {n_gap_up}곳이 경험 쪽으로", "나라별 맞춤보다 공통 경험 콘텐츠", "④")]
    for col, (t_, n_, a_, tab_) in zip(st.columns(3), IMP):
        col.markdown(f'<div class="fc"><div class="ft"><span class="tg">근거</span><span class="fl">{tab_} 탭</span></div>'
                     f'<div class="fv2" style="margin-top:10px">{t_}</div><div class="fq">{n_}</div>'
                     f'<div style="font-weight:700;color:{INK}">→ {a_}</div></div>', unsafe_allow_html=True)
    st.write("")
    st.markdown('<div class="h">지역별로 보면 (⑤ 탭)</div>', unsafe_allow_html=True)
    st.markdown(f"- **제주·서울**: 경험 비중 {RX.loc['제주', 2025]:.0f}%·{RX.loc['서울', 2025]:.0f}%로 빠르게 커짐 → 경험 중심 홍보와 흐름이 맞음\n"
                f"- **인천**: 경험 비중 {RX.loc['인천', 2025]:.0f}%, 쇼핑 비중이 큰 그대로 → 쇼핑 홍보 비중을 당장 줄일 근거는 약함")
    st.caption("원인을 확인한 것이 아니라, 같은 시기에 나타난 흐름에서 읽을 수 있는 방향")

# ================================================================ ⑦ 한계·데이터
with t7:
    L, R = st.columns([1.15, 1], gap="large")
    with L:
        st.markdown('<div class="h">어디까지 말할 수 있나</div>', unsafe_allow_html=True)
        LIM = [("범위", f"서울 비중 {SEOUL[2019]:.0f}% → {SEOUL[2025]:.0f}% 그대로 → 지방으로 퍼졌다고는 못 함"),
               ("인과", "같은 시기에 함께 나타난 추세이지, 원인을 확인한 것은 아님"),
               ("결제 수단", "외국 발행 카드만 셈 → 간편결제로 옮겨 간 쇼핑이 빠져 '사는 것' 감소가 커 보일 수 있음. "
                           "결제와 무관한 설문(검증 3)에서도 같은 방향"),
               ("설문", "참여율이라 금액 크기는 알 수 없음"),
               ("면세점", "매출에 대량으로 사서 되파는 업자 몫이 섞여 있음")]
        st.markdown("".join(f'<div class="lim"><span>{a}</span>{b}</div>' for a, b in LIM), unsafe_allow_html=True)
        st.caption("데이터 제공 범위: 카드 업종별 2018년부터 · 시도 × 업종 2023–2025년, 지출 상위 5개 시도를 골라 받음 · 국가 × 업종은 대만·홍콩만 · 시군구는 제공사 계약상 다운로드 불가")
    with R:
        st.markdown('<div class="h">사용한 데이터</div>', unsafe_allow_html=True)
        DS = [("핵심", "국적별 입국자 수", "법무부"), ("핵심", "면세점 매출·구매 건수", "한국면세점협회"),
              ("핵심", "외국인 카드 지출 (업종별)", "한국관광데이터랩"), ("핵심", "외국인 카드 지출 (지역별)", "한국관광데이터랩"),
              ("보조", "시도·국가 × 업종 관광소비", "한국관광데이터랩"), ("보조", "국적별 한국에서 한 활동 (설문)", "외래관광객조사"),
              ("보조", "소비자물가지수", "국가데이터처")]
        st.markdown("".join(f'<div class="ds"><span class="tag {"ok" if k == "핵심" else ""}">{k}</span><b>{n}</b><i>{s}</i></div>'
                            for k, n, s in DS), unsafe_allow_html=True)
        st.markdown('<div class="h" style="margin-top:14px">처리 과정</div>', unsafe_allow_html=True)
        st.markdown("1. 월별 자료를 연도별로 합침, 2019년(코로나 전)을 기준으로 비교\n"
                    "2. 2020–2022년(코로나)은 비교 계산에서 뺌\n"
                    "3. 업종을 사는 것 / 경험 / 기타로 묶음 (① 정의)\n"
                    "4. 지출 증가를 관광객 수와 1인당 지출로 나눔 (LMDI), 물가 보정")
    st.caption("AI 활용: 데이터 수집 보조, 전처리·대시보드 코드 작성에 Claude(Anthropic)를 사용했습니다.")
