"""DocuMind (basic): ask questions about a PDF.

Setup:  pip install streamlit pymupdf sentence-transformers faiss-cpu google-genai
Run:    streamlit run app.py
"""
import faiss
import fitz  # PyMuPDF
import streamlit as st
from google import genai
from sentence_transformers import SentenceTransformer

MODEL = "gemini-3.7-flash"  # if you get "model not found", pick one from Google AI Studio


@st.cache_resource
def load_embedder():
    return SentenceTransformer("all-MiniLM-L6-v2")


def read_chunks(pdf_bytes, size=800, overlap=150):
    """Step 1 and 2: extract text and split it, keeping page numbers."""
    chunks = []
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        for page_no, page in enumerate(doc, start=1):
            text = " ".join(page.get_text().split())
            for start in range(0, len(text), size - overlap):
                chunks.append((page_no, text[start:start + size]))
    return chunks


@st.cache_resource
def build_index(pdf_bytes):
    """Step 3 and 4: turn chunks into vectors and store them in FAISS."""
    chunks = read_chunks(pdf_bytes)
    if not chunks:
        return chunks, None
    vectors = load_embedder().encode([t for _, t in chunks], normalize_embeddings=True)
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    return chunks, index


def answer(question, chunks, index, api_key):
    """Step 5: find the best chunks and ask Gemini."""
    q = load_embedder().encode([question], normalize_embeddings=True)
    _, ids = index.search(q, min(4, len(chunks)))
    found = [chunks[i] for i in ids[0]]
    context = "\n\n".join(f"[Page {p}] {t}" for p, t in found)
    prompt = (
        "Answer using only the context below and cite page numbers. "
        "If the answer is not there, say 'Not found in the document.'\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )
    client = genai.Client(api_key=api_key)
    reply = client.models.generate_content(model=MODEL, contents=prompt)
    return reply.text, found


st.title("DocuMind")
api_key = st.sidebar.text_input("Gemini API key", type="password")
pdf = st.file_uploader("Upload a PDF", type="pdf")

if pdf:
    chunks, index = build_index(pdf.getvalue())
    if index is None:
        st.error("No text found. This looks like a scanned PDF.")
        st.stop()
    question = st.text_input("Ask a question")
    if question and not api_key:
        st.warning("Enter your API key in the sidebar.")
    elif question:
        try:
            text, sources = answer(question, chunks, index, api_key)
            st.write(text)
            with st.expander("Sources"):
                for page, chunk in sources:
                    st.markdown(f"**Page {page}**")
                    st.text(chunk)
        except Exception as e:
            st.error(f"Gemini request failed: {e}")
