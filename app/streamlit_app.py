
import os
import requests
import streamlit as st
from dotenv import load_dotenv


load_dotenv()

API_BASE_URL = st.secrets.get(
    "CHAT_API_URL",
    os.getenv("CHAT_API_URL", "http://127.0.0.1:8000"),
).rstrip("/")

if API_BASE_URL.startswith(("http://127.0.0.1", "http://localhost")):
    st.error(
        "The chatbot backend is not configured.",
        icon=":material/cloud_off:",
    )
    st.info(
        "Set CHAT_API_URL in Streamlit Cloud Settings > Secrets.",
        icon=":material/settings:",
    )
    st.code(
        'CHAT_API_URL = "https://ai-customer-support-assistant-pi.vercel.app"',
        language="toml",
    )
    st.stop()

st.set_page_config(
    page_title="AI Customer Support",
    page_icon=":material/support_agent:",
    layout="wide",
)


def api_request(method: str, path: str, **kwargs):
    response = requests.request(
        method,
        f"{API_BASE_URL}{path}",
        timeout=kwargs.pop("timeout", 180),
        **kwargs,
    )
    response.raise_for_status()
    return response.json()


def ensure_conversation():
    return api_request("POST", "/conversations")


def load_conversations():
    return api_request("GET", "/conversations")


def load_history(session_id: str):
    return api_request("GET", f"/conversations/{session_id}")["messages"]


def open_conversation(session_id: str):
    st.session_state.chat_id = session_id
    st.session_state.messages = load_history(session_id)


def new_conversation():
    conversation = ensure_conversation()
    st.session_state.chat_id = conversation["session_id"]
    st.session_state.messages = []
    st.session_state.show_suggestions = True


def delete_conversation(session_id: str):
    api_request("DELETE", f"/conversations/{session_id}")
    if st.session_state.chat_id == session_id:
        conversation = ensure_conversation()
        st.session_state.chat_id = conversation["session_id"]
        st.session_state.messages = []
    st.rerun()


if "initialized" not in st.session_state:
    st.session_state.initialized = True
    st.session_state.chat_id = None
    st.session_state.messages = []
    st.session_state.show_suggestions = True


with st.sidebar:
    st.title("Support")
    st.button(
        "New chat",
        icon=":material/edit_square:",
        width="stretch",
        type="primary",
        on_click=new_conversation,
    )

    st.divider()
    st.caption("Recent chats")

    try:
        conversations = load_conversations()
        if not st.session_state.chat_id and conversations:
            open_conversation(conversations[0]["session_id"])
        elif not conversations:
            new_conversation()
            conversations = load_conversations()

        with st.container(gap=None):
            for conversation in conversations:
                session_id = conversation["session_id"]
                history = load_history(session_id)
                label = "New conversation"
                if history:
                    first_user_message = next(
                        (
                            message["content"]
                            for message in history
                            if message["role"] == "user"
                        ),
                        history[0]["content"],
                    )
                    label = first_user_message[:42]

                is_open = session_id == st.session_state.chat_id
                st.button(
                    f"**{label}**" if is_open else label,
                    key=f"chat_{session_id}",
                    width="stretch",
                    type="tertiary",
                    wrap=False,
                    on_click=open_conversation,
                    args=(session_id,),
                )
    except requests.RequestException as exc:
        st.error("Cannot connect to the chat API.")
        st.caption(f"{API_BASE_URL}: {exc}")
        st.stop()

    if st.session_state.chat_id:
        st.divider()
        st.button(
            "Delete this chat",
            icon=":material/delete:",
            width="stretch",
            type="tertiary",
            on_click=delete_conversation,
            args=(st.session_state.chat_id,),
        )


st.title("Customer support")
st.caption("Answers are grounded in the company FAQ.")

history = st.session_state.messages

for message in history:
    with st.chat_message(
        message["role"],
        avatar=":material/person:" if message["role"] == "user" else ":material/support_agent:",
    ):
        st.markdown(message["content"])

prompt = st.chat_input(
    "Ask a customer support question...",
    submit_mode="disable",
)

if not history and st.session_state.show_suggestions:
    suggestions = {
        "How do I reset my password?": "How do I reset my password?",
        "How can I track my order?": "How can I track my order?",
        "What should I do if payment fails?": "What should I do if payment fails?",
    }
    selected = st.pills(
        "Suggested questions",
        list(suggestions),
        label_visibility="collapsed",
        key=f"suggestions_{st.session_state.chat_id}",
    )
    if selected:
        prompt = suggestions[selected]

if prompt:
    st.session_state.show_suggestions = False
    history.append({"role": "user", "content": prompt})

    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(prompt)

    try:
        with st.chat_message("assistant", avatar=":material/support_agent:"):
            with st.status(":shimmer[Searching the FAQ]", expanded=False) as status:
                data = api_request(
                    "POST",
                    "/chat",
                    json={
                        "session_id": st.session_state.chat_id,
                        "question": prompt,
                    },
                    timeout=90,
                )
                status.update(
                    label="Answer ready",
                    state="complete",
                )
            answer = data["answer"]
            st.markdown(answer)

        history.append({"role": "assistant", "content": answer})
        st.rerun()

    except requests.RequestException as exc:
        st.error("The assistant could not process your question.")
        st.caption(str(exc))
