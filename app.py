import streamlit as st
from google import genai
from pypdf import PdfReader

# Page setup
st.set_page_config(page_title="Document Q&A Chatbot", page_icon="📄")
st.title("📄 Document Q&A Chatbot")
st.write("Kontihi PDF upload kara ani tyatun prashna vichara!")

# API Key setup
import os
API_KEY = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY"))
client = genai.Client(api_key=API_KEY)

# Sidebar madhe PDF Upload button
with st.sidebar:
    st.header("Upload Document")
    uploaded_file = st.file_uploader("Tumchi PDF select kara", type=["pdf"])

# Chat history save karayla
if "messages" not in st.session_state:
    st.session_state.messages = []

# Junya messages screen var dakhva
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# PDF upload zalyavar text kadha
if uploaded_file is not None:
    reader = PdfReader(uploaded_file)
    pdf_text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            pdf_text += extracted + "\n"

    st.sidebar.success(f"PDF loaded! Total pages: {len(reader.pages)}")

    # User cha prashna ghya
    if question := st.chat_input("PDF baddal prashna vichara..."):
        # User message dakhva
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        # AI kade prompt pathva
                prompt = f"""
        You are a helpful AI assistant. Use the provided document to answer the user's request.
        If the user asks you to solve questions, write code, or explain topics from the document,
        you may use your own knowledge to give a complete, detailed answer.

        Document:
        {pdf_text}

        Question: {question}
        """


        with st.chat_message("assistant"):
            with st.spinner("Shodhat ahe..."):
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt,
                )
                answer = response.text
                st.markdown(answer)

        st.session_state.messages.append({"role": "assistant", "content": answer})
else:
    st.info("Suruvat karayla left side la ek PDF file upload kara.")
