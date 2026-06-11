import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import io, sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from utils.data_store import get_summary_df
from utils.dart_api import BS_ITEMS, IS_ITEMS
from utils.styles import render_css

st.set_page_config(page_title="통합 비교표", layout="wide")
render_css()

st.title("📋 통합 비교표")

# ── 연도 선택 ────────────────────────────────────────────
year_options = [str(y) for y in range(2020, 2026)]
selected_year = st.selectbox("사업연도", options=year_options, index=year_options.index("2024"))

df_all = get_summary_df(selected_year)
if df_all.empty:
    st.warning("데이터가 없습니다. [1. 업체 관리] 페이지에서 데이터를 수집하세요.")
    st.stop()

df_all = df_all.set_index("회사명")
all_companies = df_all.index.tolist()

# ── 필터 패널 ────────────────────────────────────────────
with st.expander("🔧 필터 & 정렬 설정", expanded=True):
    col_corp, col_sort, col_ord = st.columns([4, 2, 1])
    with col_corp:
        selected_corps = st.multiselect(
            "비교할 업체 (미선택 시 전체)",
            options=all_companies,
            default=[],
            placeholder="업체를 선택하세요…",
        )
    with col_sort:
        sort_col = st.selectbox(
            "정렬 기준",
            options=["매출액", "영업이익", "당기순이익", "자산", "자본", "영업이익률", "부채비율"],
        )
    with col_ord:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        sort_asc = st.checkbox("오름차순", value=False)

companies = selected_corps if selected_corps else all_companies
df = df_all.loc[[c for c in companies if c in df_all.index]]
if sort_col in df.columns:
    df = df.sort_values(sort_col, ascending=sort_asc)
companies = df.index.tolist()

# ── 포맷 헬퍼 ───────────────────────────────────────────
def fmt_num(val):
    if pd.isna(val) or val is None:
        return '<span style="color:#4a6080">-</span>'
    v = int(val)
    cls = "num-red" if v < 0 else "num-blue"
    return f'<span class="{cls}">{v:,}</span>'

def fmt_pct(val):
    if pd.isna(val) or val is None:
        return '<span style="color:#4a6080">-</span>'
    v = float(val)
    cls = "num-red" if v < 0 else "num-pos"
    return f'<span class="{cls}">{v:.1f}%</span>'

def fmt_ratio(val, low=None, high=None):
    if pd.isna(val) or val is None:
        return '<span style="color:#4a6080">-</span>'
    v = float(val)
    bad = (low is not None and v < low) or (high is not None and v > high)
    cls = "num-red" if bad else "num-blue"
    return f'<span class="{cls}">{v:.0f}%</span>'

indent_map = {
    "자산": 0, "유동자산": 1, "당좌자산": 2, "현금및현금성자산": 3,
    "매출채권": 3, "재고자산": 2, "비유동자산": 1,
    "부채": 0, "유동부채": 1, "비유동부채": 1,
    "자본": 0, "자본금": 1,
}
pct_after = {
    "매출이익": "매출이익률",
    "영업이익": "영업이익률",
    "당기순이익": "순이익률",
}
section_items = {"자산", "부채", "자본", "매출액", "영업이익", "당기순이익"}

def build_html_table(rows_data: list) -> str:
    header = "".join(f"<th>{c}</th>" for c in ["항목"] + companies)
    body = ""
    for row in rows_data:
        is_section = row.get("_section", False)
        is_ratio   = row.get("_ratio", False)
        tr_class   = "section-header" if is_section else ("ratio-row" if is_ratio else "")
        cells = f'<td>{row["항목"]}</td>'
        for corp in companies:
            cells += f'<td>{row.get(corp, "-")}</td>'
        body += f'<tr class="{tr_class}">{cells}</tr>'
    return f'<table class="fin-table"><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table>'

st.markdown("<br>", unsafe_allow_html=True)
tab_bs, tab_is, tab_custom = st.tabs(["🏦 자본상태표", "📈 손익계산서", "🎯 지표 비교"])

# ══ Tab 1: 자본상태표 ════════════════════════════════════
with tab_bs:
    st.caption("단위: 백만원")
    rows = []
    for item in BS_ITEMS:
        indent = "　" * indent_map.get(item, 0)
        row = {"항목": indent + item, "_section": item in {"자산","부채","자본"}}
        for corp in companies:
            val = df.loc[corp, item] if item in df.columns else None
            row[corp] = fmt_num(val)
        rows.append(row)

    rows.append({"항목": "━" * 4, "_ratio": True, **{c: "" for c in companies}})
    for label, col, low, high in [
        ("부채비율", "부채비율", None, 200),
        ("자기자본비율", "자기자본비율", 30, None),
        ("유동비율", "유동비율", 100, None),
    ]:
        row = {"항목": label, "_ratio": True}
        for corp in companies:
            val = df.loc[corp, col] if col in df.columns else None
            row[corp] = fmt_ratio(val, low, high)
        rows.append(row)

    st.markdown(build_html_table(rows), unsafe_allow_html=True)

# ══ Tab 2: 손익계산서 ════════════════════════════════════
with tab_is:
    st.caption("단위: 백만원")
    rows = []
    for item in IS_ITEMS:
        row = {"항목": item, "_section": item in {"매출액","영업이익","당기순이익"}}
        for corp in companies:
            val = df.loc[corp, item] if item in df.columns else None
            row[corp] = fmt_num(val)
        rows.append(row)
        if item in pct_after:
            pct_col = pct_after[item]
            pct_row = {"항목": "　%", "_ratio": True}
            for corp in companies:
                val = df.loc[corp, pct_col] if pct_col in df.columns else None
                pct_row[corp] = fmt_pct(val)
            rows.append(pct_row)

    st.markdown(build_html_table(rows), unsafe_allow_html=True)

# ══ Tab 3: 지표 비교 ════════════════════════════════════
with tab_custom:
    ALL_METRICS = {
        "매출액":       "매출액 (백만원)",
        "매출이익":     "매출이익 (백만원)",
        "영업이익":     "영업이익 (백만원)",
        "세전이익":     "세전이익 (백만원)",
        "당기순이익":   "당기순이익 (백만원)",
        "매출이익률":   "매출이익률 (%)",
        "영업이익률":   "영업이익률 (%)",
        "순이익률":     "순이익률 (%)",
        "자산":         "자산총계 (백만원)",
        "부채":         "부채총계 (백만원)",
        "자본":         "자본총계 (백만원)",
        "부채비율":     "부채비율 (%)",
        "유동비율":     "유동비율 (%)",
        "자기자본비율": "자기자본비율 (%)",
    }

    m1, m2 = st.columns(2)
    with m1:
        metric_x = st.selectbox(
            "지표 1 — 막대 (왼쪽 Y축)",
            options=list(ALL_METRICS.keys()),
            format_func=lambda k: ALL_METRICS[k],
            index=0,
        )
    with m2:
        metric_y = st.selectbox(
            "지표 2 — 꺾은선 (오른쪽 Y축)",
            options=list(ALL_METRICS.keys()),
            format_func=lambda k: ALL_METRICS[k],
            index=list(ALL_METRICS.keys()).index("영업이익률"),
        )

    is_pct_x = "%" in ALL_METRICS[metric_x]
    is_pct_y = "%" in ALL_METRICS[metric_y]

    # 비교 테이블
    st.markdown("<br>", unsafe_allow_html=True)
    cmp_rows = []
    for corp in companies:
        vx = df.loc[corp, metric_x] if metric_x in df.columns and pd.notna(df.loc[corp, metric_x]) else None
        vy = df.loc[corp, metric_y] if metric_y in df.columns and pd.notna(df.loc[corp, metric_y]) else None
        cmp_rows.append({
            "업체": corp,
            ALL_METRICS[metric_x]: (f"{vx:.1f}%" if is_pct_x else f"{int(vx):,}") if vx is not None else "-",
            ALL_METRICS[metric_y]: (f"{vy:.1f}%" if is_pct_y else f"{int(vy):,}") if vy is not None else "-",
        })
    cmp_rows.sort(
        key=lambda r: (df.loc[r["업체"], metric_x] if metric_x in df.columns and pd.notna(df.loc[r["업체"], metric_x]) else float('-inf')),
        reverse=True
    )
    df_cmp = pd.DataFrame(cmp_rows).set_index("업체")

    # 컬러 적용한 HTML 테이블
    hdr = "".join(f"<th>{c}</th>" for c in ["업체", ALL_METRICS[metric_x], ALL_METRICS[metric_y]])
    bdy = ""
    for _, row in df_cmp.iterrows():
        bdy += f"<tr><td>{row.name}</td>"
        for col_key, is_pct in [(ALL_METRICS[metric_x], is_pct_x), (ALL_METRICS[metric_y], is_pct_y)]:
            raw = row[col_key]
            try:
                num = float(raw.replace("%","").replace(",",""))
                cls = "num-red" if num < 0 else ("num-pos" if is_pct else "num-blue")
                bdy += f'<td><span class="{cls}">{raw}</span></td>'
            except Exception:
                bdy += f'<td>{raw}</td>'
        bdy += "</tr>"
    st.markdown(f'<table class="fin-table"><thead><tr>{hdr}</tr></thead><tbody>{bdy}</tbody></table>', unsafe_allow_html=True)

    # 차트
    st.markdown("<br>", unsafe_allow_html=True)
    x_vals = [df.loc[c, metric_x] if metric_x in df.columns and pd.notna(df.loc[c, metric_x]) else 0 for c in companies]
    y_vals = [df.loc[c, metric_y] if metric_y in df.columns and pd.notna(df.loc[c, metric_y]) else 0 for c in companies]

    bar_colors = ["#1e88e5" if v >= 0 else "#ef5350" for v in x_vals]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name=ALL_METRICS[metric_x], x=companies, y=x_vals,
        marker_color=bar_colors, opacity=0.9, yaxis="y1",
    ))
    fig.add_trace(go.Scatter(
        name=ALL_METRICS[metric_y], x=companies, y=y_vals,
        mode="lines+markers+text",
        text=[f"{v:.1f}%" if is_pct_y else f"{int(v):,}" for v in y_vals],
        textposition="top center",
        textfont=dict(color="#ffd54f", size=12),
        line=dict(color="#ffd54f", width=2.5),
        marker=dict(size=9, color="#ffd54f", line=dict(color="#fff", width=1.5)),
        yaxis="y2",
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(10,25,60,0.6)",
        font=dict(color="#c8dcff", size=13),
        yaxis=dict(
            title=dict(text=ALL_METRICS[metric_x], font=dict(color="#64b5f6")),
            gridcolor="rgba(100,160,255,0.1)",
            zerolinecolor="rgba(100,160,255,0.3)",
            tickfont=dict(color="#a8c8ff"),
        ),
        yaxis2=dict(
            title=dict(text=ALL_METRICS[metric_y], font=dict(color="#ffd54f")),
            overlaying="y", side="right",
            showgrid=False,
            tickfont=dict(color="#ffd54f"),
        ),
        xaxis=dict(tickfont=dict(color="#c8dcff", size=13), gridcolor="rgba(100,160,255,0.05)"),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02,
            bgcolor="rgba(10,25,60,0.7)",
            bordercolor="rgba(100,160,255,0.3)", borderwidth=1,
        ),
        bargap=0.3,
        height=460,
        margin=dict(t=60, b=40),
    )
    fig.add_hline(y=0, line_dash="dash", line_color="rgba(255,255,255,0.2)")
    st.plotly_chart(fig, use_container_width=True)

# ── 엑셀 다운로드 ─────────────────────────────────────────
st.markdown("<hr>", unsafe_allow_html=True)
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def build_excel(df, year):
    wb = Workbook()
    ws = wb.active
    ws.title = f"{year}년 실적"
    hfill = PatternFill("solid", fgColor="1F4E79")
    hfont = Font(color="FFFFFF", bold=True, size=10)
    thin  = Side(style="thin", color="CCCCCC")
    bdr   = Border(left=thin, right=thin, top=thin, bottom=thin)
    ws.cell(1,1,f"'{year[2:]}년 주요유통사 실적").font = Font(bold=True, size=13)
    headers = ["항목"] + companies
    def write_header(r):
        for ci, h in enumerate(headers, 1):
            c = ws.cell(r, ci, h)
            c.fill, c.font = hfill, hfont
            c.alignment = Alignment(horizontal="center")
    ws.cell(3,1,"■ 자본상태표").font = Font(bold=True, size=11)
    ws.cell(4,1,"[단위: 백만원]").font = Font(size=9, italic=True)
    write_header(5)
    r = 6
    for item in BS_ITEMS:
        ws.cell(r,1,"  "*indent_map.get(item,0)+item)
        for ci, corp in enumerate(companies,2):
            v = df.loc[corp,item] if item in df.columns else None
            if pd.notna(v) and v is not None: ws.cell(r,ci,int(v)).number_format="#,##0"
        r += 1
    for lb, col in [("부채비율","부채비율"),("자기자본비율","자기자본비율"),("유동비율","유동비율")]:
        ws.cell(r,1,lb)
        for ci, corp in enumerate(companies,2):
            v = df.loc[corp,col] if col in df.columns else None
            if pd.notna(v) and v is not None: ws.cell(r,ci,f"{v:.0f}%")
        r += 1
    r += 1
    ws.cell(r,1,"■ 손익계산서").font = Font(bold=True, size=11)
    r += 1
    ws.cell(r,1,"[단위: 백만원]").font = Font(size=9, italic=True)
    r += 1
    write_header(r); r += 1
    for item in IS_ITEMS:
        ws.cell(r,1,item)
        for ci, corp in enumerate(companies,2):
            v = df.loc[corp,item] if item in df.columns else None
            if pd.notna(v) and v is not None: ws.cell(r,ci,int(v)).number_format="#,##0"
        r += 1
        if item in pct_after:
            ws.cell(r,1,"  %")
            for ci, corp in enumerate(companies,2):
                v = df.loc[corp,pct_after[item]] if pct_after[item] in df.columns else None
                if pd.notna(v) and v is not None: ws.cell(r,ci,f"{v:.1f}%")
            r += 1
    for i in range(1, len(headers)+1):
        ws.column_dimensions[get_column_letter(i)].width = 14
    ws.column_dimensions["A"].width = 22
    buf = io.BytesIO(); wb.save(buf); return buf.getvalue()

if st.button("⬇️ 엑셀 다운로드"):
    st.download_button(
        "📥 다운로드", data=build_excel(df, selected_year),
        file_name=f"유통사실적_{selected_year}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
