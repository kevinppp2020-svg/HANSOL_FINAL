import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from utils.data_store import load_companies, get_company_history
from utils.styles import render_css

st.set_page_config(page_title="개별 분석", layout="wide")
render_css()

st.title("🔍 개별 업체 심층 분석")

companies = load_companies()
if not companies:
    st.warning("등록된 유통사가 없습니다. [1. 업체 관리]에서 추가하세요.")
    st.stop()

names   = [c["corp_name"] for c in companies]
corp_map = {c["corp_name"]: c["corp_code"] for c in companies}

selected   = st.selectbox("분석할 회사를 선택하세요", options=names)
corp_code  = corp_map[selected]
df         = get_company_history(corp_code)

if df.empty:
    st.warning("수집된 데이터가 없습니다. [1. 업체 관리]에서 데이터를 수집하세요.")
    st.stop()

df    = df.sort_values("연도").reset_index(drop=True)
years = df["연도"].tolist()
latest = df.iloc[-1]

# ── 공통 차트 레이아웃 ────────────────────────────────────
CHART_BASE = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(10,25,60,0.6)",
    font=dict(color="#c8dcff", size=13),
    legend=dict(
        orientation="h", yanchor="bottom", y=1.02,
        bgcolor="rgba(10,25,60,0.7)",
        bordercolor="rgba(100,160,255,0.3)", borderwidth=1,
    ),
    xaxis=dict(gridcolor="rgba(100,160,255,0.08)", tickfont=dict(color="#c8dcff")),
    margin=dict(t=60, b=40),
)

def yax(title_text, color="#64b5f6"):
    return dict(
        title=dict(text=title_text, font=dict(color=color)),
        gridcolor="rgba(100,160,255,0.1)",
        zerolinecolor="rgba(100,160,255,0.3)",
        tickfont=dict(color=color),
    )

st.markdown("---")

# ── KPI 카드 ─────────────────────────────────────────────
st.markdown(f"### 📌 {selected} — {latest['연도']}년 주요 지표")

kpis = [
    ("매출액",       "매출액",       "백만원"),
    ("영업이익",     "영업이익",     "백만원"),
    ("영업이익률",   "영업이익률",   "%"),
    ("부채비율",     "부채비율",     "%"),
    ("유동비율",     "유동비율",     "%"),
    ("자기자본비율", "자기자본비율", "%"),
]
cols = st.columns(6)
for col, (label, field, unit) in zip(cols, kpis):
    val = latest.get(field)
    if pd.notna(val) and val is not None:
        display = f"{val:.1f}{unit}" if unit == "%" else f"{int(val):,}"
    else:
        display = "-"
    col.metric(label, display)

st.markdown("---")

# ── 매출 & 이익 ──────────────────────────────────────────
st.markdown("#### 📊 매출 & 이익 트렌드")
fig1 = go.Figure()
COLORS = {"매출액": "#1e88e5", "매출이익": "#26a69a", "영업이익": "#ffa726", "당기순이익": "#ef5350"}
for field, name in [("매출액","매출액"),("매출이익","매출이익"),("영업이익","영업이익"),("당기순이익","당기순이익")]:
    if field in df.columns:
        fig1.add_trace(go.Bar(x=years, y=df[field], name=name,
                              marker_color=COLORS[name], opacity=0.88))
fig1.update_layout(**CHART_BASE, barmode="group", yaxis=yax("금액 (백만원)"), height=400)
st.plotly_chart(fig1, use_container_width=True)

# ── 수익성 ───────────────────────────────────────────────
st.markdown("#### 📉 수익성 지표 추이 (%)")
fig2 = go.Figure()
for field, name, color in [
    ("매출이익률","매출이익률","#26a69a"),
    ("영업이익률","영업이익률","#ffa726"),
    ("순이익률","순이익률","#ef5350"),
]:
    if field in df.columns:
        fig2.add_trace(go.Scatter(
            x=years, y=df[field], name=name, mode="lines+markers+text",
            text=[f"{v:.1f}%" if pd.notna(v) else "" for v in df[field]],
            textposition="top center", textfont=dict(size=12),
            line=dict(color=color, width=2.5),
            marker=dict(size=9, color=color, line=dict(color="#fff",width=1.5)),
        ))
fig2.add_hline(y=0, line_dash="dash", line_color="rgba(255,255,255,0.2)")
fig2.update_layout(**CHART_BASE, yaxis=yax("%"), height=370)
st.plotly_chart(fig2, use_container_width=True)

# ── 안정성 ───────────────────────────────────────────────
st.markdown("#### 🛡️ 안정성 지표 추이 (%)")
fig3 = go.Figure()
for field, name, color in [
    ("부채비율","부채비율","#ef5350"),
    ("유동비율","유동비율","#42a5f5"),
    ("자기자본비율","자기자본비율","#66bb6a"),
]:
    if field in df.columns:
        fig3.add_trace(go.Scatter(
            x=years, y=df[field], name=name, mode="lines+markers+text",
            text=[f"{v:.0f}%" if pd.notna(v) else "" for v in df[field]],
            textposition="top center", textfont=dict(size=12),
            line=dict(color=color, width=2.5),
            marker=dict(size=9, color=color, line=dict(color="#fff",width=1.5)),
        ))
fig3.update_layout(**CHART_BASE, yaxis=yax("%"), height=370)
st.plotly_chart(fig3, use_container_width=True)

# ── 자산 구조 ────────────────────────────────────────────
if "자본" in df.columns and "부채" in df.columns:
    st.markdown("#### 🏗️ 자산 구조 (자본 vs 부채)")
    fig4 = go.Figure()
    fig4.add_trace(go.Bar(x=years, y=df["자본"], name="자본", marker_color="#1e88e5", opacity=0.9))
    fig4.add_trace(go.Bar(x=years, y=df["부채"], name="부채", marker_color="#ef5350", opacity=0.9))
    fig4.update_layout(**CHART_BASE, barmode="stack", yaxis=yax("금액 (백만원)"), height=360)
    st.plotly_chart(fig4, use_container_width=True)

# ── 상세 수치표 ──────────────────────────────────────────
st.markdown("#### 📋 연도별 상세 수치")
display_cols = ["연도","매출액","매출이익","영업이익","당기순이익",
                "자산","부채","자본","부채비율","유동비율","영업이익률"]
avail = [c for c in display_cols if c in df.columns]
st.dataframe(df[avail].set_index("연도"), use_container_width=True)
