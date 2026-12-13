# DocuMind: Ask Questions About Your PDF

A small Retrieval-Augmented Generation (RAG) app. Upload a PDF, ask a question in plain language, and get an answer based only on that document, with page numbers.

## How it works

1. **Extract:** PyMuPDF reads the text of each page.
2. **Chunk:** the text is split into overlapping pieces of about 800 characters, and each piece keeps its page number.
3. **Embed:** Sentence Transformers (`all-MiniLM-L6-v2`) turns each chunk into a vector.
4. **Search:** FAISS finds the 4 chunks closest in meaning to the question.
5. **Answer:** Google Gemini answers using only those chunks and cites page numbers. If the answer is not in them, it says "Not found in the document."
6. **Interface:** Streamlit provides the upload box, question box and a Sources panel.

## Tech stack

Python, Streamlit, PyMuPDF, Sentence Transformers, FAISS, Google Gemini API

## Run it locally

1. Install Python 3.10 or newer.
2. Install the libraries:

   ```
   pip install streamlit pymupdf sentence-transformers faiss-cpu google-genai
   ```

3. Get a free API key from Google AI Studio.
4. Start the app:

   ```
   streamlit run app.py
   ```

5. Paste your API key in the sidebar, upload a PDF and ask a question.

Your API key is typed into the app and is never saved in the code. Do not commit it to GitHub.

## Screenshots

Add your screenshots here, for example:

![Answer from the document](screenshot1.png)
![Question not in the document](screenshot2.png)

## Limitations

- Only the top 4 chunks are sent to the model, so broad questions like "summarize this document" give partial answers.
- Scanned PDFs (images without selectable text) are not supported.
- Answers depend on the Gemini API being available and may occasionally fail when it is busy.
- It handles one PDF at a time.

## What I learned

In this project I learned how a Retrieval-Augmented Generation (RAG) system works from start to finish. I extracted text from a PDF with PyMuPDF, split it into overlapping chunks that keep their page numbers, and turned the chunks into embeddings with Sentence Transformers. I stored them in FAISS to search by meaning, then sent the best matches to Google Gemini so it answers only from the document and cites page numbers. I also learned that the app sends only the top 4 chunks, so it is good at specific questions but weaker at summarizing a whole document. Getting the Gemini API key and model working taught me to read error messages (401 for a bad key, 503 when the model is busy). Next I would add support for multiple PDFs, hybrid keyword search and conversation memory.

## Future improvements

- Support multiple PDFs
- Hybrid search (keyword plus semantic)
- Conversation memory
- Docker and cloud deployment
