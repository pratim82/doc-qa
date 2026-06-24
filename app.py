import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
import pymupdf
import tempfile
import os

load_dotenv()
client = OpenAI()

st.set_page_config(
    page_title="Document Q&A",
    page_icon="📄",
    layout="centered"
)

st.title("Document Q&A Assistant")
st.caption("Upload any PDF and ask questions about it in plain English")

def read_pdf(file_path):
    doc = pymupdf.open(file_path)
    full_text = ""
    for page_num, page in enumerate(doc):
        text = page.get_text()
        full_text += f"\n--- Page {page_num + 1} ---\n"
        full_text += text
    doc.close()
    return full_text

def ask_question(document_text, question, chat_history):
    messages = [
        {
            "role": "system",
            "content": """You are a helpful document assistant.
            You answer questions about documents accurately and concisely.
            If the answer is not in the document, say so clearly.
            Keep answers short and to the point."""
        },
        {
            "role": "user",
            "content": f"""Here is the document content:

{document_text}

Answer questions based only on this document."""
        },
        {
            "role": "assistant",
            "content": "I have read the document. What would you like to know about it?"
        }
    ]

    for message in chat_history:
        messages.append(message)

    messages.append({"role": "user", "content": question})

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages
    )

    return response.choices[0].message.content

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "document_text" not in st.session_state:
    st.session_state.document_text = None

if "document_name" not in st.session_state:
    st.session_state.document_name = None

with st.sidebar:
    st.header("Upload your document")
    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"],
        help="Upload any PDF — invoice, contract, resume, report"
    )

    if uploaded_file is not None:
        if uploaded_file.name != st.session_state.document_name:
            with st.spinner("Reading document..."):
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    tmp.write(uploaded_file.read())
                    tmp_path = tmp.name

                st.session_state.document_text = read_pdf(tmp_path)
                st.session_state.document_name = uploaded_file.name
                st.session_state.chat_history = []
                os.unlink(tmp_path)

            st.success(f"Ready! Ask anything about {uploaded_file.name}")

    if st.session_state.document_name:
        st.divider()
        st.caption(f"Current document:")
        st.write(f"📄 {st.session_state.document_name}")

        if st.button("Upload a different document"):
            st.session_state.document_text = None
            st.session_state.document_name = None
            st.session_state.chat_history = []
            st.rerun()

if st.session_state.document_text is None:
    st.info("Upload a PDF in the left panel to get started")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("**Invoices**\n\nAsk about amounts, dates, vendors")
    with col2:
        st.markdown("**Contracts**\n\nAsk about clauses, obligations, parties")
    with col3:
        st.markdown("**Resumes**\n\nAsk about skills, experience, education")

else:
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    question = st.chat_input("Ask anything about your document...")

    if question:
        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                answer = ask_question(
                    st.session_state.document_text,
                    question,
                    st.session_state.chat_history
                )
            st.write(answer)

        st.session_state.chat_history.append(
            {"role": "user", "content": question}
        )
        st.session_state.chat_history.append(
            {"role": "assistant", "content": answer}
        )