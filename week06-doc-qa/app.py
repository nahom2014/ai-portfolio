import anthropic
import psycopg
import streamlit as st
import voyageai

from ask import ask
from load import add_document, loaded_documents

st.set_page_config(page_title="設計書 Q&A")


def show(item: dict) -> None:
    with st.chat_message("user"):
        st.write(item["question"])
    with st.chat_message("assistant"):
        st.write(item["answer"])
        for section in item["sources"]:
            st.caption(f"Source: {section.source} / {section.section}")
            with st.expander("Show the original text"):
                st.text(section.content)


st.title("設計書 Q&A")

try:
    documents = loaded_documents()
except psycopg.errors.UndefinedTable:
    documents = []
except psycopg.OperationalError:
    st.error("The database is not running. Start it with: docker compose up -d --wait")
    st.stop()

with st.sidebar:
    st.header("Documents")
    for source, count in documents:
        st.write(f"{source} ({count} chunks)")

    with st.form("upload", clear_on_submit=True):
        file = st.file_uploader("Add a document", type=["docx", "pdf"])
        submitted = st.form_submit_button("Add")
    if submitted and file:
        with st.spinner("Reading and saving..."):
            error = add_document(file.name, file.getvalue())
        if error:
            st.error(error)
        else:
            st.rerun()
    st.caption("Use only made-up or public documents. The text is sent to Voyage and Claude.")

if "history" not in st.session_state:
    st.session_state.history = []
for item in st.session_state.history:
    show(item)

question = st.chat_input("Ask a question about the documents", max_chars=300)
if question:
    try:
        with st.spinner("Searching..."):
            result, sources = ask(question)
    except voyageai.error.RateLimitError:
        st.error("Voyage's limit was reached. Wait a minute, then ask again.")
    except (voyageai.error.VoyageError, anthropic.APIError, psycopg.Error, RuntimeError):
        st.error("Something went wrong. Please try again.")
    else:
        item = {"question": question, "answer": result.answer, "sources": sources}
        st.session_state.history.append(item)
        show(item)