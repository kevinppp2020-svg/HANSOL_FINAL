import streamlit as st
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from utils.styles import render_css
from utils.data_store import get_summary_df, load_companies

st.set_page_config(page_title="AI 챗봇", layout="wide")
render_css()

st.markdown("""
<style>
.chat-container {
    display: flex; flex-direction: column; gap: 14px; padding: 8px 0;
}
.chat-bubble {
    max-width: 78%; padding: 13px 18px; border-radius: 18px;
    font-size: 15px; line-height: 1.7; word-break: break-word;
}
.chat-user {
    align-self: flex-end;
    background: linear-gradient(135deg, #1565c0, #0d47a1);
    color: #ffffff; border-bottom-right-radius: 4px;
    box-shadow: 0 3px 12px rgba(21,101,192,0.4); margin-left: auto;
}
.chat-assistant {
    align-self: flex-start;
    background: rgba(20,40,80,0.8);
    border: 1px solid rgba(100,160,255,0.25);
    color: #e0ecff; border-bottom-left-radius: 4px;
    box-shadow: 0 3px 12px rgba(0,0,0,0.3);
}
.chat-name { font-size: 12px; font-weight: 700; margin-bottom: 5px; opacity: 0.75; }
.chat-user .chat-name   { color: #a8c8ff; text-align: right; }
.chat-assistant .chat-name { color: #64b5f6; }
</style>
""", unsafe_allow_html=True)

st.title("🤖 AI 챗봇")
st.caption("Powered by Google Gemini")

# ── API 키 & 설정 ─────────────────────────────────────────
with st.expander("🔑 Gemini API 키 설정", expanded="gemini_key" not in st.session_state):
    key_input = st.text_input(
        "Google Gemini API 키",
        type="password",
        value=st.session_state.get("gemini_key", ""),
        placeholder="AIza...",
        help="Google AI Studio(aistudio.google.com)에서 발급받은 API 키를 입력하세요.",
    )
    if st.button("✅ 저장", use_container_width=False):
        if key_input.startswith("AIza") or len(key_input) > 20:
            st.session_state["gemini_key"] = key_input
            st.success("API 키가 저장되었습니다.")
            st.rerun()
        else:
            st.error("올바른 API 키를 입력해주세요.")

    col_model, col_btn, col_temp = st.columns([3, 1, 2])
    with col_btn:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        if st.button("🔄 모델 조회", use_container_width=True,
                     help="API 키로 사용 가능한 모델 목록을 가져옵니다"):
            if "gemini_key" in st.session_state:
                try:
                    from google import genai
                    with genai.Client(api_key=st.session_state["gemini_key"]) as _c:
                        names = sorted([
                            m.name.replace("models/", "")
                            for m in _c.models.list()
                            if "gemini" in m.name.lower()
                               and hasattr(m, "supported_actions")
                               and "generateContent" in (m.supported_actions or [])
                        ])
                    st.session_state["available_models"] = names
                    st.success(f"{len(names)}개 모델 조회 완료")
                except Exception as e:
                    st.error(f"조회 실패: {e}")
            else:
                st.warning("API 키를 먼저 저장하세요")

    with col_model:
        default_models = ["gemini-2.0-flash", "gemini-2.0-flash-lite",
                          "gemini-1.5-flash-latest", "gemini-1.5-pro-latest"]
        model_options = st.session_state.get("available_models", default_models)
        model_choice = st.selectbox(
            "모델 선택",
            options=model_options,
            index=0,
            help="🔄 모델 조회 버튼을 누르면 실제 사용 가능한 목록이 채워집니다",
        )
        st.session_state["gemini_model"] = model_choice

    with col_temp:
        temp = st.slider("응답 창의성 (Temperature)", 0.0, 1.5, 0.7, 0.1)
        st.session_state["gemini_temp"] = temp

if "gemini_key" not in st.session_state:
    st.info("👆 위에서 Gemini API 키를 먼저 입력하세요. API 키는 [Google AI Studio](https://aistudio.google.com)에서 무료로 발급받을 수 있습니다.")
    st.stop()

# ── 시스템 프롬프트 ───────────────────────────────────────
def build_system_prompt() -> str:
    base = """당신은 국내 주요 유통사의 재무분석을 도와주는 전문 AI 애널리스트입니다.
사용자가 재무제표, 수익성, 안정성, 업계 동향 등에 대해 질문하면 명확하고 전문적으로 답변해주세요.
한국어로 답변하며, 숫자는 읽기 쉽게 포맷하고 핵심을 먼저 제시한 후 근거를 설명하는 방식으로 답변하세요."""
    try:
        companies = load_companies()
        if companies:
            for year in ["2024", "2023", "2022"]:
                df = get_summary_df(year)
                if not df.empty:
                    df = df.set_index("회사명")
                    lines = [f"\n[{year}년 주요 재무지표 (단위: 백만원, %)]\n"]
                    cols = ["매출액", "영업이익", "영업이익률", "당기순이익", "자산", "부채비율", "유동비율"]
                    avail = [c for c in cols if c in df.columns]
                    lines.append("| 회사 | " + " | ".join(avail) + " |")
                    lines.append("|" + "---|" * (len(avail) + 1))
                    for corp in df.index:
                        vals = []
                        for c in avail:
                            v = df.loc[corp, c]
                            try:
                                vals.append(f"{v:.1f}%" if ("률" in c or "비율" in c) else f"{int(v):,}")
                            except Exception:
                                vals.append("-")
                        lines.append(f"| {corp} | " + " | ".join(vals) + " |")
                    base += "\n\n아래는 현재 대시보드에 등록된 유통사들의 실제 재무 데이터입니다:\n" + "\n".join(lines)
                    break
    except Exception:
        pass
    return base

# ── 채팅 기록 초기화 ──────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state["messages"] = []

# ── 상단 컨트롤 ──────────────────────────────────────────
_, col_toggle, col_clear = st.columns([5, 1.2, 1])
with col_toggle:
    use_data = st.toggle("📊 데이터 참조", value=True, help="대시보드의 재무 데이터를 AI에게 제공합니다")
with col_clear:
    if st.button("🗑️ 초기화", use_container_width=True):
        st.session_state["messages"] = []
        st.rerun()

# ── 빠른 질문 ─────────────────────────────────────────────
st.markdown("**💡 빠른 질문**")
quick_questions = [
    "매출액 상위 3개 회사를 비교 분석해줘",
    "영업이익률이 가장 높은 회사의 강점은?",
    "부채비율이 높은 회사의 재무 리스크를 설명해줘",
    "전반적인 업계 수익성 트렌드를 요약해줘",
]
q_cols = st.columns(4)
for col, q in zip(q_cols, quick_questions):
    with col:
        if st.button(q, use_container_width=True, key=f"q_{q[:8]}"):
            st.session_state["messages"].append({"role": "user", "content": q})
            st.session_state["_pending"] = True
            st.rerun()

st.markdown("---")

# ── 대화 렌더링 ───────────────────────────────────────────
chat_html = '<div class="chat-container">'
for msg in st.session_state["messages"]:
    if msg["role"] == "user":
        chat_html += f'<div class="chat-bubble chat-user"><div class="chat-name">나</div>{msg["content"]}</div>'
    else:
        content = msg["content"].replace("\n", "<br>")
        chat_html += f'<div class="chat-bubble chat-assistant"><div class="chat-name">🤖 Gemini 애널리스트</div>{content}</div>'
chat_html += "</div>"
st.markdown(chat_html, unsafe_allow_html=True)

# ── Gemini 호출 함수 ──────────────────────────────────────
def call_gemini(user_messages: list) -> str:
    from google import genai
    from google.genai import types

    system = build_system_prompt() if use_data else \
        "당신은 재무분석 전문 AI 애널리스트입니다. 한국어로 명확하게 답변하세요."

    contents = []
    for m in user_messages:
        role = "user" if m["role"] == "user" else "model"
        contents.append(types.Content(role=role, parts=[types.Part(text=m["content"])]))

    # 클라이언트를 with 블록 안에서 생성·사용·종료 → 닫힘 문제 방지
    with genai.Client(api_key=st.session_state["gemini_key"]) as client:
        response = client.models.generate_content(
            model=st.session_state.get("gemini_model", "gemini-2.0-flash"),
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system,
                temperature=st.session_state.get("gemini_temp", 0.7),
                max_output_tokens=4096,
            ),
        )
        return response.text


def handle_response():
    import time
    placeholder = st.empty()
    last_err = ""
    for attempt in range(3):
        try:
            if attempt == 0:
                placeholder.markdown("💬 **Gemini가 분석 중입니다...**")
            else:
                placeholder.markdown(f"💬 **재시도 중... ({attempt}/2)**")
            full_text = call_gemini(st.session_state["messages"])
            placeholder.empty()
            st.session_state["messages"].append({"role": "assistant", "content": full_text})
            st.rerun()
            return
        except Exception as e:
            last_err = str(e)
            if "API_KEY" in last_err.upper() or "credential" in last_err.lower() or "invalid" in last_err.lower():
                break  # 재시도해도 소용없음
            elif "quota" in last_err.lower() or "limit" in last_err.lower() or "429" in last_err:
                if attempt < 2:
                    placeholder.markdown(f"⏳ **요청 한도 도달, {5}초 후 재시도... ({attempt+1}/2)**")
                    time.sleep(5)
                continue
            else:
                break

    placeholder.empty()
    if "API_KEY" in last_err.upper() or "credential" in last_err.lower() or "invalid" in last_err.lower():
        st.error("❌ API 키가 올바르지 않습니다. 위 설정에서 다시 확인해주세요.")
    elif "quota" in last_err.lower() or "limit" in last_err.lower() or "429" in last_err:
        st.warning("""⏳ **API 요청 한도 초과**

무료 티어 제한에 걸렸습니다. 아래 방법을 시도해보세요:
- **모델을 `gemini-1.5-flash`로 변경** (위 설정에서)
- 잠시 후(1~2분) 다시 시도
- [Google AI Studio](https://aistudio.google.com)에서 할당량 확인""")
    else:
        st.error(f"오류: {last_err}")

# ── 대기 중인 메시지 처리 ─────────────────────────────────
if st.session_state.get("_pending"):
    st.session_state["_pending"] = False
    with st.spinner("Gemini가 분석 중..."):
        handle_response()

# ── 입력창 ───────────────────────────────────────────────
if prompt := st.chat_input("재무 분석에 대해 무엇이든 물어보세요…"):
    st.session_state["messages"].append({"role": "user", "content": prompt})
    with st.spinner("Gemini가 분석 중..."):
        handle_response()
