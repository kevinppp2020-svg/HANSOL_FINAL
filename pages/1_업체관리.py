import streamlit as st
import pandas as pd
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from utils.dart_api import search_corp, build_company_summary
from utils.data_store import load_companies, save_companies, load_financials, save_financials
from utils.styles import render_css

st.set_page_config(page_title="업체 관리", layout="wide")
render_css()

st.title("⚙️ 업체 관리")

# ── API 키 입력 ──────────────────────────────────────────
st.markdown("### 🔑 DART API 키")
api_key = st.text_input(
    "API 키를 입력하세요",
    type="password",
    value=st.session_state.get("api_key", ""),
    placeholder="전자공시 오픈 API 키",
)
if api_key:
    st.session_state["api_key"] = api_key
    st.success("API 키가 저장되었습니다.")

st.markdown("---")

# ── 회사 검색 & 추가 ─────────────────────────────────────
st.markdown("### 🔍 유통사 추가")

if not api_key:
    st.warning("먼저 API 키를 입력하세요.")
else:
    search_col, btn_col = st.columns([4, 1])
    with search_col:
        keyword = st.text_input("회사명으로 검색", placeholder="예: 범창, 페이퍼월드, 신승")
    with btn_col:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        do_search = st.button("🔎 검색", use_container_width=True)

    if do_search and keyword:
        with st.spinner("DART에서 검색 중..."):
            try:
                results = search_corp(api_key, keyword)
                st.session_state["search_results"] = results
            except Exception as e:
                st.error(f"검색 실패: {e}")

    if "search_results" in st.session_state and not st.session_state["search_results"].empty:
        df_res = st.session_state["search_results"]
        st.dataframe(
            df_res[["corp_code","corp_name","stock_code"]].head(10),
            use_container_width=True, hide_index=True,
        )
        sel_idx = st.selectbox(
            "추가할 회사를 선택하세요",
            options=df_res.index.tolist(),
            format_func=lambda i: f"{df_res.loc[i,'corp_name']}  ({df_res.loc[i,'corp_code']})",
        )
        if st.button("✅ 목록에 추가", use_container_width=False):
            companies = load_companies()
            new_entry = {
                "corp_code": df_res.loc[sel_idx,"corp_code"],
                "corp_name": df_res.loc[sel_idx,"corp_name"],
                "stock_code": df_res.loc[sel_idx,"stock_code"],
            }
            if not any(c["corp_code"] == new_entry["corp_code"] for c in companies):
                companies.append(new_entry)
                save_companies(companies)
                st.success(f"'{new_entry['corp_name']}' 추가 완료!")
                st.session_state.pop("search_results", None)
                st.rerun()
            else:
                st.warning("이미 등록된 회사입니다.")

st.markdown("---")

# ── 등록된 유통사 목록 ───────────────────────────────────
st.markdown("### 📋 등록된 유통사 목록")
companies = load_companies()

if not companies:
    st.info("등록된 유통사가 없습니다. 위에서 검색해 추가하세요.")
else:
    df_comp = pd.DataFrame(companies)
    st.dataframe(df_comp, use_container_width=True, hide_index=True)

    del_name = st.selectbox("삭제할 회사", options=[c["corp_name"] for c in companies])
    if st.button("🗑️ 삭제", type="secondary"):
        companies = [c for c in companies if c["corp_name"] != del_name]
        save_companies(companies)
        st.rerun()

st.markdown("---")

# ── 데이터 수집 ──────────────────────────────────────────
st.markdown("### 📥 재무데이터 수집")

if not companies:
    st.info("먼저 유통사를 등록하세요.")
elif not api_key:
    st.warning("API 키를 입력하세요.")
else:
    c1, c2, c3 = st.columns([2, 2, 1])
    with c1:
        sel_years = st.multiselect(
            "수집할 사업연도",
            options=[str(y) for y in range(2020, 2026)],
            default=["2024", "2023"],
        )
    with c2:
        report_map = {
            "사업보고서 (연간)": "11011",
            "반기보고서": "11012",
            "1분기보고서": "11013",
            "3분기보고서": "11014",
        }
        report_label = st.selectbox("보고서 종류", options=list(report_map.keys()))
        report_code = report_map[report_label]

    if st.button("🚀 전체 데이터 수집 시작", type="primary"):
        financials = load_financials()
        progress = st.progress(0)
        status = st.empty()
        total = len(companies) * len(sel_years)
        done = 0
        for company in companies:
            corp_code = company["corp_code"]
            corp_name = company["corp_name"]
            if corp_code not in financials:
                financials[corp_code] = {}
            for year in sel_years:
                status.markdown(f"수집 중: **{corp_name}** ({year}년)")
                try:
                    summary = build_company_summary(api_key, corp_code, corp_name, year, report_code)
                    financials[corp_code][year] = summary
                except Exception as e:
                    st.warning(f"{corp_name} {year} 수집 실패: {e}")
                done += 1
                progress.progress(done / total)
        save_financials(financials)
        status.empty()
        progress.empty()
        st.success("✅ 데이터 수집 완료!")
