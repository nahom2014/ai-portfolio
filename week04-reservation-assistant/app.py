import streamlit as st

from agents import run_until_reply, finish_confirmed, log, check_message, new_state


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
    if problem:
        st.session_state.shown.append(("assistant", problem))
        st.rerun()
    st.session_state.shown.append(("user", user_text))
    st.session_state.messages.append({"role": "user", "content": user_text})
    log("user", user_text)
    kind, data = run_until_reply(st.session_state.messages, st.session_state.state)
    advance(kind, data)
    st.rerun()