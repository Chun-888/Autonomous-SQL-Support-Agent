import time
import sqlite3
import pandas as pd
import streamlit as st
from google.genai.errors import ServerError
from database import DB_PATH, init_db
from agent import create_agent_session

st.set_page_config(page_title="Autonomous Support Agent", page_icon="🤖", layout="wide")
st.title("🤖 Autonomous Customer Support & Refund Agent")

# Keep chat session alive across Streamlit reruns
if "chat_session" not in st.session_state:
    st.session_state.chat_session = create_agent_session()
if "messages" not in st.session_state:
    st.session_state.messages = []

col_chat, col_db = st.columns([3, 2])

with col_chat:
    st.subheader("Customer Chat")
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Ask about orders MY-101, MY-102, MY-103, or MY-104..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Agent thinking & calling database tools..."):
                reply_text = None
                for attempt in range(3):
                    try:
                        response = st.session_state.chat_session.send_message(prompt)
                        reply_text = response.text
                        break
                    except ServerError:
                        if attempt < 2:
                            time.sleep(2 ** attempt)  # Wait 1s, then 2s before retrying
                        else:
                            reply_text = "⚠️ The AI service is temporarily experiencing high traffic (503). Please send your message again in a few seconds."
                
                st.markdown(reply_text)
                st.session_state.messages.append({"role": "assistant", "content": reply_text})
        st.rerun()

with col_db:
    st.subheader("Live SQLite Database (`store.db`)")
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM orders", conn)
    conn.close()
    st.dataframe(df, use_container_width=True, hide_index=True)

    if st.button("Reset Demo Database"):
        conn = sqlite3.connect(DB_PATH)
        conn.execute("DROP TABLE IF EXISTS orders")
        conn.commit()
        conn.close()
        init_db()
        st.session_state.chat_session = create_agent_session()
        st.session_state.messages = []
        st.rerun()
