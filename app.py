import streamlit as st
import sys, os
sys.path.append(os.path.dirname(__file__))
from utils.styles import render_css

st.set_page_config(
    page_title="유통사 실적 대시보드",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)
render_css()

st.title("📊 주요 유통사 실적 대시보드")

st.markdown("""
<div style="
    display: flex; gap: 20px; margin-top: 1.5rem; flex-wrap: wrap;
">
  <div style="
    flex:1; min-width:220px;
    background: linear-gradient(135deg, rgba(21,101,192,0.35), rgba(13,71,161,0.2));
    border: 1px solid rgba(100,160,255,0.35);
    border-radius: 16px; padding: 1.4rem 1.6rem;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
  ">
    <div style="font-size:2rem; margin-bottom:.5rem;">⚙️</div>
    <div style="color:#fff; font-size:1.05rem; font-weight:700; margin-bottom:.4rem;">1. 업체 관리</div>
    <div style="color:#a8c8ff; font-size:14px; line-height:1.6;">
      API 키 입력 · 유통사 등록<br>연도 선택 후 데이터 수집
    </div>
  </div>
  <div style="
    flex:1; min-width:220px;
    background: linear-gradient(135deg, rgba(21,101,192,0.35), rgba(13,71,161,0.2));
    border: 1px solid rgba(100,160,255,0.35);
    border-radius: 16px; padding: 1.4rem 1.6rem;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
  ">
    <div style="font-size:2rem; margin-bottom:.5rem;">📋</div>
    <div style="color:#fff; font-size:1.05rem; font-weight:700; margin-bottom:.4rem;">2. 통합 비교표</div>
    <div style="color:#a8c8ff; font-size:14px; line-height:1.6;">
      자본상태표 · 손익계산서<br>업체·지표 선택 비교 · 엑셀 다운로드
    </div>
  </div>
  <div style="
    flex:1; min-width:220px;
    background: linear-gradient(135deg, rgba(21,101,192,0.35), rgba(13,71,161,0.2));
    border: 1px solid rgba(100,160,255,0.35);
    border-radius: 16px; padding: 1.4rem 1.6rem;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
  ">
    <div style="font-size:2rem; margin-bottom:.5rem;">🔍</div>
    <div style="color:#fff; font-size:1.05rem; font-weight:700; margin-bottom:.4rem;">3. 개별 분석</div>
    <div style="color:#a8c8ff; font-size:14px; line-height:1.6;">
      회사별 연도 트렌드<br>수익성 · 안정성 추이 차트
    </div>
  </div>
  <div style="
    flex:1; min-width:220px;
    background: linear-gradient(135deg, rgba(21,101,192,0.35), rgba(13,71,161,0.2));
    border: 1px solid rgba(100,160,255,0.35);
    border-radius: 16px; padding: 1.4rem 1.6rem;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
  ">
    <div style="font-size:2rem; margin-bottom:.5rem;">🏆</div>
    <div style="color:#fff; font-size:1.05rem; font-weight:700; margin-bottom:.4rem;">4. 업계 포지셔닝</div>
    <div style="color:#a8c8ff; font-size:14px; line-height:1.6;">
      버블차트 · 순위표<br>수익성 · 안정성 비교
    </div>
  </div>
  <div style="
    flex:1; min-width:220px;
    background: linear-gradient(135deg, rgba(76,29,149,0.45), rgba(49,10,120,0.25));
    border: 1px solid rgba(167,139,250,0.4);
    border-radius: 16px; padding: 1.4rem 1.6rem;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
  ">
    <div style="font-size:2rem; margin-bottom:.5rem;">🤖</div>
    <div style="color:#fff; font-size:1.05rem; font-weight:700; margin-bottom:.4rem;">5. AI 챗봇</div>
    <div style="color:#c4b5fd; font-size:14px; line-height:1.6;">
      ChatGPT 기반 재무 분석<br>데이터 연동 · 빠른 질문
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
st.info("👈 왼쪽 사이드바에서 페이지를 선택하세요.")
