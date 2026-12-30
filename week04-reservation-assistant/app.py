import streamlit as st

from agents import run_until_reply, finish_confirmed, log, check_message, new_state
from guard import LIMIT_MESSAGE, code_is_right, code_is_set, use_message

def advance(kind, data):
    if kind == "text":
        st.session_state.shown.append(("assistant", data))
        st.session_state.pending = None
    else:
        st.session_state.pending = data


def decide(approved):
    finish_confirmed(st.session_state.messages, st.session_state.pending,
                     approved=approved, state=st.session_state.state)
    kind, data = run_until_reply(st.session_state.messages, st.session_state.state)
    advance(kind, data)
    st.rerun()


st.title("Hotel Reservation Assistant")


if not code_is_set():
    st.error("ACCESS_CODE is missing. Add it to the .env file, then restart.")
    st.stop()

if not st.session_state.get("allowed"):
    with st.form("access"):
        typed = st.text_input("Access code", type="password")
        entered = st.form_submit_button("Enter")
    if entered:
        if code_is_right(typed):
            st.session_state.allowed = True
            st.rerun()
        st.error("Wrong code.")
    st.stop()


if "messages" not in st.session_state:
    st.session_state.messages = []   # full history sent to Claude
    st.session_state.shown = []      # what appears on the page
    st.session_state.pending = None  # booking waiting for Confirm/Cancel
    st.session_state.state = new_state()  # counts bookings in this chat

for role, text in st.session_state.shown:
    with st.chat_message(role):
        st.write(text)

if st.session_state.pending is not None:
    block = st.session_state.pending["block"]
    st.warning(f"Please confirm: {block.name} with {block.input}")
    col1, col2 = st.columns(2)
    if col1.button("Confirm"):
        decide(True)
    if col2.button("Cancel"):
        decide(False)

user_text = st.chat_input("Type your message")
if user_text and st.session_state.pending is None:
    problem = check_message(user_text)
    if problem is None and not use_message():
        problem = LIMIT_MESSAGE
    if problem:
        st.session_state.shown.append(("assistant", problem))
        st.rerun()
    st.session_state.shown.append(("user", user_text))
    st.session_state.messages.append({"role": "user", "content": user_text})
    log("user", user_text)
    kind, data = run_until_reply(st.session_state.messages, st.session_state.state)
    advance(kind, data)
    st.rerun()