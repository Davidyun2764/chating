import streamlit as st
import re
import time
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# -------------------------------------------------------------
# [프론트엔드] 인스타그램 DM 스타일 CSS 주입
# -------------------------------------------------------------
st.set_page_config(page_title="School-Net Direct", layout="centered")

st.markdown("""
<style>
    .dm-container { display: flex; flex-direction: column; width: 100%; margin-bottom: 15px; }
    .my-msg-box { align-self: flex-end; background-color: #3797F0; color: white; border-radius: 18px 18px 4px 18px; padding: 10px 16px; margin: 2px 0; max-width: 70%; font-size: 15px; box-shadow: 0px 1px 2px rgba(0,0,0,0.1); }
    .other-msg-box { align-self: flex-start; background-color: #EFEFEF; color: black; border-radius: 18px 18px 18px 4px; padding: 10px 16px; margin: 2px 0; max-width: 70%; font-size: 15px; box-shadow: 0px 1px 2px rgba(0,0,0,0.05); }
    .sos-msg-box { align-self: flex-start; background-color: #FFEBEB; color: #D32F2F; border: 1px solid #FFCDD2; border-radius: 18px 18px 18px 4px; padding: 12px 16px; margin: 4px 0; max-width: 75%; font-size: 15px; font-weight: bold; animation: pulse 2s infinite; }
    .meta-text { font-size: 11px; color: #8E8E8E; margin-top: 2px; }
    .my-meta { align-self: flex-end; display: flex; gap: 5px; }
    .other-meta { align-self: flex-start; margin-left: 5px; }
    .unread-marker { color: #3797F0; font-weight: bold; }
    @keyframes pulse { 0% { box-shadow: 0 0 0 0 rgba(211, 47, 47, 0.4); } 70% { box-shadow: 0 0 0 10px rgba(211, 47, 47, 0); } 100% { box-shadow: 0 0 0 0 rgba(211, 47, 47, 0); } }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# [백엔드] 클라우드 공유 메모리 데이터베이스 (Serverless DB)
# -------------------------------------------------------------
# @st.cache_resource를 사용하면 스트림릿 클라우드에 접속한 '모든 사람'이 이 리스트 하나를 공유하게 돼!
@st.cache_resource
def get_chat_db():
    return []

chat_db = get_chat_db()

# 실시간 동기화를 위해 2초마다 화면을 몰래 새로고침하는 기능 (입력창 포커스는 유지됨)
st_autorefresh(interval=2000, key="chat_updater")

# -------------------------------------------------------------
# [보안 커널] 컴플라이언스 엔진 & SOS 감지
# -------------------------------------------------------------
def process_security_filters(text):
    text = re.sub(r'01[016789]-\d{3,4}-\d{4}', '010-****-****', text)
    text = re.sub(r'\d{6}-[1234]\d{6}', lambda m: m.group().split('-')[0] + '-*******', text)
    return text

def check_sos_condition(text):
    sos_keywords = ["구조", "도와주세요", "SOS", "sos", "살려주세요", "고립", "화재"]
    return any(kw in text for kw in sos_keywords)

# -------------------------------------------------------------
# [UI 및 메인 로직]
# -------------------------------------------------------------
st.title("💬 School-Net Direct (Cloud)")

# 사이드바: 닉네임 설정 및 통신망 초기화(Zeroing)
with st.sidebar:
    st.subheader("사용자 설정")
    user_nickname = st.text_input("닉네임 입력", value="학생A")
    st.divider()
    if st.button("💥 통신 로그 영구 파기 (Zeroing)"):
        chat_db.clear()
        st.success("정보통신망법 준수: 클라우드 메모리의 모든 로그가 삭제되었습니다.")
        st.rerun()

st.caption(f"🌐 인터넷 클라우드 망에 연결되었습니다. (접속자: {user_nickname})")
st.divider()

# -------------------------------------------------------------
# [상태 동기화 로직] 남의 메시지를 내가 봤다면 '읽음(1 -> 0)' 처리
# -------------------------------------------------------------
# 서버에 접속해서 화면을 그릴 때, 내가 안 읽은 남의 메시지가 있다면 상태를 업데이트해 줌
for msg in chat_db:
    if msg["sender"] != user_nickname and msg["unread_count"] == 1:
        msg["unread_count"] = 0

# -------------------------------------------------------------
# [렌더링] 타임라인 메시지 출력
# -------------------------------------------------------------
for msg in chat_db:
    is_me = (msg["sender"] == user_nickname)
    is_sos = msg["is_sos"]
    time_str = msg["timestamp"]
    
    if is_me:
        # 내 메시지는 오른쪽에 파란색으로 (안 읽었으면 '1' 표시)
        unread_indicator = '<span class="unread-marker">1</span>' if msg["unread_count"] > 0 else ''
        st.markdown(f"""
        <div class="dm-container">
            <div class="my-msg-box">{msg['content']}</div>
            <div class="meta-text my-meta">{unread_indicator} <span>{time_str}</span></div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # 남의 메시지는 왼쪽에 회색으로 (SOS면 빨간색 펄스 효과)
        box_class = "sos-msg-box" if is_sos else "other-msg-box"
        prefix = "🚨 [긴급 구조 요청] " if is_sos else ""
        st.markdown(f"""
        <div class="dm-container">
            <div class="meta-text other-meta">{msg['sender']}</div>
            <div class="{box_class}">{prefix}{msg['content']}</div>
            <div class="meta-text other-meta">{time_str}</div>
        </div>
        """, unsafe_allow_html=True)

# -------------------------------------------------------------
# [입력부] 메시지 전송 패킷 생성
# -------------------------------------------------------------
chat_input = st.chat_input("인스타그램 DM 스타일로 메시지 전송...")
if chat_input:
    # 1. 보안 마스킹 & SOS 확인
    clean_text = process_security_filters(chat_input)
    sos_trigger = check_sos_condition(clean_text)
    
    # 2. 클라우드 DB용 패킷 생성
    new_message = {
        "msg_id": int(time.time() * 1000),
        "sender": user_nickname,
        "content": clean_text,
        "is_sos": sos_trigger,
        "unread_count": 1,  # 처음엔 무조건 1로 전송
        "timestamp": datetime.now().strftime("%H:%M")
    }
    
    # 3. 공용 데이터베이스(List)에 즉시 저장
    chat_db.append(new_message)
    st.rerun() # 전송 직후 내 화면 즉시 갱신