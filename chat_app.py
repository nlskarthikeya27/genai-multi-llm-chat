import json
import requests
import streamlit as st

# -------------------- CONFIG --------------------
OLLAMA_BASE = "http://127.0.0.1:11434"

st.set_page_config(page_title="Ollama Chat", page_icon="🤖", layout="wide")

# -------------------- MODEL AUTO-DETECTION --------------------
def get_highest_version_model():
    try:
        response = requests.get(f"{OLLAMA_BASE}/api/tags")
        response.raise_for_status()
        models = response.json().get("models", [])
        if not models:
            return None
        highest = sorted([m["name"] for m in models])[-1]
        return highest
    except Exception as e:
        st.error(f"⚠ Could not fetch Ollama models: {e}")
        return None

MODEL_NAME = get_highest_version_model()
if MODEL_NAME is None:
    st.stop()

# -------------------- THEME TOGGLE --------------------
if "theme" not in st.session_state:
    st.session_state["theme"] = "dark"

def toggle_theme():
    st.session_state["theme"] = "light" if st.session_state["theme"] == "dark" else "dark"

# -------------------- CUSTOM CSS --------------------
def set_theme():
    if st.session_state["theme"] == "dark":
        bg = "linear-gradient(135deg, #232526, #414345)"
        user_bg = "linear-gradient(135deg, #8E2DE2, #4A00E0)"
        assistant_bg = "linear-gradient(135deg, #00c6ff, #0072ff)"
        text_color = "white"
    else:
        bg = "linear-gradient(135deg, #fdfbfb, #ebedee)"
        user_bg = "linear-gradient(135deg, #f7971e, #ffd200)"
        assistant_bg = "linear-gradient(135deg, #56ab2f, #a8e063)"
        text_color = "black"

    st.markdown(
        f"""
        <style>
        .stApp {{
            background: {bg};
            color: {text_color};
        }}
        .user-bubble {{
            background: {user_bg};
            color: white;
            padding: 10px;
            border-radius: 12px;
            margin: 5px 0;
        }}
        .assistant-bubble {{
            background: {assistant_bg};
            color: white;
            padding: 10px;
            border-radius: 12px;
            margin: 5px 0;
            position: relative;
        }}
        .copy-btn {{
            font-size: 12px;
            color: {text_color};
            cursor: pointer;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

set_theme()

# -------------------- SESSION STATE --------------------
if "messages" not in st.session_state:
    st.session_state["messages"] = [{"role": "system", "content": "You are a helpful, concise assistant."}]
if "history" not in st.session_state:
    st.session_state["history"] = []

# -------------------- SIDEBAR --------------------
st.sidebar.title("⚙️ Settings")
if st.sidebar.button("🌙 Toggle Light/Dark Theme"):
    toggle_theme()
    st.rerun()

chat_mode = st.sidebar.radio("Chat Mode", ["Chat (multi-turn)", "Q&A (one-off)"])

st.sidebar.title("💬 Chat History")
for i, convo in enumerate(st.session_state["history"]):
    with st.sidebar.expander(f"Conversation {i+1}"):
        for msg in convo:
            role = "🧑" if msg["role"] == "user" else "🤖"
            st.write(f"{role}: {msg['content']}")

if st.sidebar.button("🗑️ Clear Chat"):
    st.session_state["history"].append(st.session_state["messages"][1:])
    st.session_state["messages"] = [{"role": "system", "content": "You are a helpful, concise assistant."}]
    st.rerun()

# -------------------- MAIN UI --------------------
st.title("🤖 Ollama Chat")
st.caption(f"Connected to local model: **{MODEL_NAME}** ✨")

# Display messages
for msg in st.session_state["messages"]:
    if msg["role"] == "user":
        st.markdown(f"<div class='user-bubble'>🧑 {msg['content']}</div>", unsafe_allow_html=True)
    elif msg["role"] == "assistant":
        bubble = f"""
        <div class='assistant-bubble'>
            🤖 {msg['content']}
            <span class='copy-btn' onclick='navigator.clipboard.writeText(`{msg["content"]}`)'>📋</span>
        </div>
        """
        st.markdown(bubble, unsafe_allow_html=True)

# -------------------- CHAT INPUT --------------------
prompt = st.chat_input("Type your message...")
if prompt:
    st.session_state["messages"].append({"role": "user", "content": prompt})
    st.markdown(f"<div class='user-bubble'>🧑 {prompt}</div>", unsafe_allow_html=True)

    try:
        if chat_mode == "Chat (multi-turn)":
            # --- Multi-turn with /api/chat ---
            with requests.post(
                f"{OLLAMA_BASE}/api/chat",
                json={"model": MODEL_NAME, "messages": st.session_state["messages"], "stream": True},
                stream=True,
                timeout=300,
            ) as r:
                r.raise_for_status()
                partial = ""
                assistant_placeholder = st.empty()
                for line in r.iter_lines():
                    if not line:
                        continue
                    data = json.loads(line.decode("utf-8"))
                    chunk = data.get("message", {}).get("content", "")
                    if chunk:
                        partial += chunk
                        bubble = f"""
                        <div class='assistant-bubble'>
                            🤖 {partial}
                            <span class='copy-btn' onclick='navigator.clipboard.writeText(`{partial}`)'>📋</span>
                        </div>
                        """
                        assistant_placeholder.markdown(bubble, unsafe_allow_html=True)
                    if data.get("done"):
                        break
                st.session_state["messages"].append({"role": "assistant", "content": partial})

        else:
            # --- One-off Q&A with /api/generate ---
            with requests.post(
                f"{OLLAMA_BASE}/api/generate",
                json={"model": MODEL_NAME, "prompt": prompt, "stream": True},
                stream=True,
                timeout=300,
            ) as r:
                r.raise_for_status()
                partial = ""
                assistant_placeholder = st.empty()
                for line in r.iter_lines():
                    if not line:
                        continue
                    data = json.loads(line.decode("utf-8"))
                    chunk = data.get("response", "")
                    if chunk:
                        partial += chunk
                        bubble = f"""
                        <div class='assistant-bubble'>
                            🤖 {partial}
                            <span class='copy-btn' onclick='navigator.clipboard.writeText(`{partial}`)'>📋</span>
                        </div>
                        """
                        assistant_placeholder.markdown(bubble, unsafe_allow_html=True)
                    if data.get("done"):
                        break
                st.session_state["messages"].append({"role": "assistant", "content": partial})

    except Exception as e:
        st.error(f"⚠️ Error: {e}. Is Ollama running at {OLLAMA_BASE}? Is the model '{MODEL_NAME}' pulled?")
