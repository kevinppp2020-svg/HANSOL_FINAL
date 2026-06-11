GLOBAL_CSS = """
<style>
/* ── Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap');

/* ── 전체 기본 ── */
html, body, [class*="css"] {
    font-family: 'Noto Sans KR', sans-serif !important;
}

/* ── 배경 ── */
.stApp {
    background: linear-gradient(160deg, #0a1628 0%, #0d2147 40%, #0a3060 100%);
    min-height: 100vh;
}

/* ── 사이드바 ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #071020 0%, #0d1f3c 100%) !important;
    border-right: 1px solid rgba(100,160,255,0.2);
}
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stRadio label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {
    color: #a8c8ff !important;
    font-size: 15px !important;
}
[data-testid="stSidebarNav"] a span {
    color: #c8dcff !important;
    font-size: 15px !important;
    font-weight: 500 !important;
}
[data-testid="stSidebarNav"] a:hover span {
    color: #ffffff !important;
}

/* ── 메인 콘텐츠 영역 ── */
.main .block-container {
    background: rgba(10, 20, 50, 0.6);
    backdrop-filter: blur(10px);
    border-radius: 16px;
    border: 1px solid rgba(100,160,255,0.15);
    padding: 2rem 2.5rem !important;
    margin-top: 1rem;
}

/* ── 제목 ── */
h1 {
    color: #ffffff !important;
    font-size: 2rem !important;
    font-weight: 900 !important;
    letter-spacing: -0.5px;
    text-shadow: 0 0 30px rgba(100,180,255,0.4);
    border-bottom: 2px solid rgba(100,160,255,0.3);
    padding-bottom: 0.6rem;
    margin-bottom: 1.2rem !important;
}
h2 {
    color: #c8dcff !important;
    font-size: 1.4rem !important;
    font-weight: 700 !important;
}
h3, h4 {
    color: #a8c8ff !important;
    font-size: 1.15rem !important;
    font-weight: 600 !important;
}

/* ── 일반 텍스트 ── */
p, label, .stMarkdown, div[data-testid="stMarkdownContainer"] p {
    color: #c8dcff !important;
    font-size: 15px !important;
}

/* ── selectbox / multiselect ── */
.stSelectbox > div > div,
.stMultiSelect > div > div {
    background: rgba(15, 35, 75, 0.8) !important;
    border: 1px solid rgba(100,160,255,0.35) !important;
    border-radius: 10px !important;
    color: #ffffff !important;
    font-size: 15px !important;
}
.stSelectbox label, .stMultiSelect label {
    color: #a8c8ff !important;
    font-size: 15px !important;
    font-weight: 600 !important;
}

/* ── checkbox ── */
.stCheckbox label span {
    color: #a8c8ff !important;
    font-size: 14px !important;
}

/* ── 버튼 ── */
.stButton > button {
    background: linear-gradient(135deg, #1565c0, #0d47a1) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.55rem 1.4rem !important;
    font-size: 15px !important;
    font-weight: 600 !important;
    letter-spacing: 0.3px;
    box-shadow: 0 4px 15px rgba(21, 101, 192, 0.4);
    transition: all 0.2s;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #1976d2, #1565c0) !important;
    box-shadow: 0 6px 20px rgba(21, 101, 192, 0.6);
    transform: translateY(-1px);
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #1e88e5, #0d47a1) !important;
    box-shadow: 0 4px 18px rgba(30, 136, 229, 0.5);
}

/* ── download 버튼 ── */
.stDownloadButton > button {
    background: linear-gradient(135deg, #00897b, #00695c) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-size: 15px !important;
    font-weight: 600 !important;
    box-shadow: 0 4px 15px rgba(0, 137, 123, 0.4);
}

/* ── 메트릭 카드 ── */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, rgba(21,101,192,0.25), rgba(13,71,161,0.15)) !important;
    border: 1px solid rgba(100,160,255,0.3) !important;
    border-radius: 14px !important;
    padding: 1rem 1.2rem !important;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
}
[data-testid="stMetricLabel"] {
    color: #a8c8ff !important;
    font-size: 14px !important;
    font-weight: 600 !important;
}
[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-size: 1.6rem !important;
    font-weight: 800 !important;
}

/* ── 탭 ── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(10, 25, 60, 0.6) !important;
    border-radius: 12px !important;
    padding: 4px !important;
    gap: 4px !important;
    border: 1px solid rgba(100,160,255,0.2) !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: #7aa8d8 !important;
    border-radius: 9px !important;
    font-size: 15px !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.2rem !important;
    transition: all 0.2s;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #1565c0, #0d47a1) !important;
    color: #ffffff !important;
    box-shadow: 0 3px 12px rgba(21,101,192,0.5) !important;
}

/* ── expander ── */
.streamlit-expanderHeader {
    background: rgba(21, 101, 192, 0.2) !important;
    border: 1px solid rgba(100,160,255,0.3) !important;
    border-radius: 10px !important;
    color: #c8dcff !important;
    font-size: 15px !important;
    font-weight: 600 !important;
}
.streamlit-expanderContent {
    background: rgba(10, 25, 60, 0.5) !important;
    border: 1px solid rgba(100,160,255,0.15) !important;
    border-radius: 0 0 10px 10px !important;
}

/* ── info / warning / success ── */
.stAlert {
    border-radius: 10px !important;
    font-size: 15px !important;
}

/* ── divider ── */
hr {
    border-color: rgba(100,160,255,0.2) !important;
    margin: 1.2rem 0 !important;
}

/* ── caption ── */
.stCaption, small {
    color: #7aa8d8 !important;
    font-size: 13px !important;
}

/* ── progress bar ── */
.stProgress > div > div {
    background: linear-gradient(90deg, #1565c0, #42a5f5) !important;
    border-radius: 4px !important;
}

/* ── spinner ── */
.stSpinner > div {
    border-top-color: #42a5f5 !important;
}

/* ── 재무 테이블 공통 ── */
.fin-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 4px 24px rgba(0,0,0,0.4);
}
.fin-table thead th {
    background: linear-gradient(135deg, #1565c0, #0d47a1);
    color: #ffffff;
    padding: 11px 14px;
    text-align: center;
    font-weight: 700;
    letter-spacing: 0.3px;
    font-size: 13px;
    border-bottom: 2px solid rgba(100,160,255,0.3);
}
.fin-table thead th:first-child { text-align: left; }
.fin-table tbody td {
    padding: 9px 14px;
    border-bottom: 1px solid rgba(100,160,255,0.1);
    color: #e0ecff;
    font-size: 14px;
}
.fin-table tbody td:first-child {
    font-weight: 600;
    color: #c8dcff;
}
.fin-table tbody td:not(:first-child) { text-align: right; }
.fin-table tbody tr:hover td {
    background: rgba(21,101,192,0.2) !important;
}
.fin-table tbody tr.section-header td {
    background: rgba(21, 101, 192, 0.18);
    color: #ffffff;
    font-weight: 700;
    font-size: 14px;
    letter-spacing: 0.2px;
}
.fin-table tbody tr.ratio-row td {
    background: rgba(0, 0, 0, 0.25);
    font-size: 13px;
    color: #a8c8ff;
    font-style: italic;
}
.num-red  { color: #ff6b6b !important; font-weight: 600; }
.num-blue { color: #64b5f6 !important; }
.num-pos  { color: #69f0ae !important; }
</style>
"""


def render_css():
    import streamlit as st
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
