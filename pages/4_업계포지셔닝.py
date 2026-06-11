import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from utils.data_store import get_summary_df
from utils.styles import render_css

st.set_page_config(page_title="업계 포지셔닝", layout="wide")
render_css()

st.title("🏆 업계 포지셔닝")

year_options = [str(y) for y in range(2020, 2026)]
selected_year = st.selectbox("사업연도", options=year_options, index=year_options.index("2024"))

df = get_summary_df(selected_year)
if df.empty:
    st.warning("데이터가 없습니다. [1. 업체 관리]에서 데이터를 수집하세요.")
    st.stop()

CHART_BASE = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(10,25,60,0.6)",
    font=dict(color="#c8dcff", size=13),
    legend=dict(
        orientation="h", yanchor="bottom", y=1.02,
        bgcolor="rgba(10,25,60,0.7)",
        bordercolor="rgba(100,160,255,0.3)", borderwidth=1,
    ),
    margin=dict(t=60, b=40),
)

st.markdown("---")

# ── 버블차트 ─────────────────────────────────────────────
st.markdown("#### 🫧 매출액 vs 영업이익률 (버블 크기 = 자산)")
plot_df = df[["회사명","매출액","영업이익률","자산"]].dropna()
if not plot_df.empty:
    fig = px.scatter(
        plot_df, x="매출액", y="영업이익률",
        size="자산", size_max=65,
        color="영업이익률",
        color_continuous_scale=["#ef5350","#ffa726","#26a69a","#1e88e5"],
        text="회사명",
        labels={"매출액":"매출액 (백만원)","영업이익률":"영업이익률 (%)"},
        height=500,
    )
    fig.update_traces(
        textposition="top center",
        textfont=dict(color="#ffffff", size=13),
        marker=dict(line=dict(color="rgba(255,255,255,0.3)", width=1.5)),
    )
    fig.add_hline(y=0, line_dash="dash", line_color="rgba(255,255,255,0.2)")
    fig.update_layout(
        **CHART_BASE,
        xaxis=dict(gridcolor="rgba(100,160,255,0.08)", tickfont=dict(color="#c8dcff"),
                   title=dict(font=dict(color="#a8c8ff"))),
        yaxis=dict(gridcolor="rgba(100,160,255,0.1)", tickfont=dict(color="#c8dcff"),
                   zerolinecolor="rgba(100,160,255,0.3)",
                   title=dict(font=dict(color="#a8c8ff"))),
        coloraxis_colorbar=dict(tickfont=dict(color="#c8dcff"), title=dict(font=dict(color="#a8c8ff"))),
        showlegend=False,
    )
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# ── 순위표 3개 ────────────────────────────────────────────
st.markdown("#### 🥇 항목별 순위")
r1, r2, r3 = st.columns(3)

def rank_table(col, title, asc=False, pct=False):
    if col not in df.columns:
        return
    ranked = (df[["회사명", col]].dropna()
              .sort_values(col, ascending=asc)
              .reset_index(drop=True))
    ranked.index += 1
    ranked.columns = ["회사명", col]
    ranked[col] = ranked[col].apply(lambda x: f"{x:.1f}%" if pct else f"{int(x):,}")

    hdr = f"<th>순위</th><th>회사명</th><th>{title}</th>"
    bdy = ""
    for i, row in ranked.iterrows():
        medal = {1:"🥇", 2:"🥈", 3:"🥉"}.get(i, str(i))
        bdy += f"<tr><td style='text-align:center'>{medal}</td><td>{row['회사명']}</td><td style='text-align:right'>{row[col]}</td></tr>"
    html = f"""
    <table class="fin-table">
      <thead><tr>{hdr}</tr></thead>
      <tbody>{bdy}</tbody>
    </table>"""
    return html

with r1:
    st.markdown("**매출액 순위**")
    h = rank_table("매출액", "매출액 (백만원)")
    if h: st.markdown(h, unsafe_allow_html=True)
with r2:
    st.markdown("**영업이익률 순위**")
    h = rank_table("영업이익률", "영업이익률 (%)", pct=True)
    if h: st.markdown(h, unsafe_allow_html=True)
with r3:
    st.markdown("**부채비율 순위 (낮을수록 👍)**")
    h = rank_table("부채비율", "부채비율 (%)", asc=True, pct=True)
    if h: st.markdown(h, unsafe_allow_html=True)

st.markdown("---")

# ── 수익성 비교 ───────────────────────────────────────────
st.markdown("#### 📊 수익성 비교 (%)")
companies = df["회사명"].tolist()
fig2 = go.Figure()
for field, name, color in [
    ("매출이익률","매출이익률","#26a69a"),
    ("영업이익률","영업이익률","#ffa726"),
    ("순이익률","순이익률","#ef5350"),
]:
    if field in df.columns:
        fig2.add_trace(go.Bar(
            name=name, x=df["회사명"], y=df[field],
            marker_color=color, opacity=0.88,
        ))
fig2.add_hline(y=0, line_dash="dash", line_color="rgba(255,255,255,0.2)")
fig2.update_layout(
    **CHART_BASE,
    barmode="group",
    yaxis=dict(title=dict(text="%", font=dict(color="#a8c8ff")),
               gridcolor="rgba(100,160,255,0.1)",
               tickfont=dict(color="#c8dcff")),
    xaxis=dict(gridcolor="rgba(100,160,255,0.05)", tickfont=dict(color="#c8dcff", size=13)),
    height=430, bargap=0.25,
)
st.plotly_chart(fig2, use_container_width=True)

st.markdown("---")

# ── 안정성 비교 ───────────────────────────────────────────
st.markdown("#### 🛡️ 안정성 비교 (%)")
fig3 = go.Figure()
for field, name, color in [
    ("부채비율","부채비율","#ef5350"),
    ("유동비율","유동비율","#42a5f5"),
    ("자기자본비율","자기자본비율","#66bb6a"),
]:
    if field in df.columns:
        fig3.add_trace(go.Bar(
            name=name, x=df["회사명"], y=df[field],
            marker_color=color, opacity=0.88,
        ))
fig3.update_layout(
    **CHART_BASE,
    barmode="group",
    yaxis=dict(title=dict(text="%", font=dict(color="#a8c8ff")),
               gridcolor="rgba(100,160,255,0.1)",
               tickfont=dict(color="#c8dcff")),
    xaxis=dict(gridcolor="rgba(100,160,255,0.05)", tickfont=dict(color="#c8dcff", size=13)),
    height=430, bargap=0.25,
)
st.plotly_chart(fig3, use_container_width=True)
