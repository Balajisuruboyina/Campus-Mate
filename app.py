import os
from dotenv import load_dotenv
from google import genai
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if api_key:
    client = genai.Client(api_key=api_key)
else:
    client = None
import streamlit as st
from pypdf import PdfReader
from io import BytesIO

st.set_page_config(
    page_title="CampusMate AI",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 CampusMate - GenAI College Assistant")

st.write("Your intelligent academic assistant.")

st.subheader("📚 Upload Study Material")

uploaded_file = st.file_uploader(
    "Choose your PDF file",
    type=["pdf"]
)

if uploaded_file is not None:

    try:
        pdf_bytes = BytesIO(uploaded_file.getvalue())
        reader = PdfReader(pdf_bytes)

        # PDF TEXT EXTRACTION
        text = ""

        for page in reader.pages:
            text += page.extract_text() or ""

        st.success("PDF uploaded successfully!")

        st.write("Total pages:", len(reader.pages))

        # DISPLAY EXTRACTED TEXT
        st.subheader("Extracted PDF Text")

        if text.strip():

            st.text_area(
                "Document Content",
                text,
                height=250
            )

            # TEXT CHUNKING
            st.subheader("Text Chunking")

            chunk_size = 500
            overlap = 100

            chunks = []

            start = 0

            while start < len(text):

                end = start + chunk_size

                chunk = text[start:end]

                chunks.append(chunk)

                start += chunk_size - overlap

            st.success("Text chunking completed!")

            st.write("Total chunks:", len(chunks))

            for i, chunk in enumerate(chunks):

                with st.expander(f"View Chunk {i + 1}"):
                    st.write(chunk)

        else:
            st.warning("No readable text found in PDF.")

    except Exception as e:
        st.error(f"Error: {e}")

# AI CHATBOT

st.subheader("🤖 CampusMate AI Chatbot")

question = st.text_input(
    "Ask a question about your uploaded PDF"
)

if st.button("Ask AI"):

    if not question.strip():
        st.warning("Please enter a question.")

    elif client is None:
        st.error("Gemini API key is missing.")

    else:
        try:
            context = "\n\n".join(chunks)

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=f"""
                Answer the question using the PDF context below.
                If the answer is not in the PDF, say so.

                PDF Context:
                {context}

                Question:
                {question}
                """
            )

            st.subheader("AI Answer")
            st.write(response.text)

        except Exception as e:
            st.error(f"Gemini error: {e}")
