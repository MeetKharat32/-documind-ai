# DocuMind AI – Smart Document Question Answering System

A small Retrieval-Augmented Generation (RAG) style application. Upload PDF or TXT files, ask questions, and inspect the retrieved source passages.

## Features
- PDF and TXT upload
- Text chunking with overlap
- Local semantic embeddings using `all-MiniLM-L6-v2`
- Cosine-similarity retrieval
- Retrieved passages shown with filename, page (for PDF), chunk number, and similarity score
- Conservative "Information not found in the provided documents." response when retrieval confidence is low
- Simple Flask + HTML/CSS/JavaScript interface

## Requirements
- Python 3.10 or newer
- Internet connection for the first run to download the embedding model
- About 1–2 GB free disk space is recommended for Python packages and the model

## Run on Windows
1. Extract the ZIP folder.
2. Open Command Prompt inside the `documind_ai` folder.
3. Create a virtual environment:
   ```bash
   py -m venv venv
   venv\Scripts\activate
   ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Start the app:
   ```bash
   python app.py
   ```
6. Open `http://127.0.0.1:5000` in your browser.

## Run on macOS / Linux
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```
Then open `http://127.0.0.1:5000`.

## How to use
1. Upload a text-based PDF or TXT document.
2. Wait for the indexing message.
3. Type a question about the document and select **Ask**.
4. Review the retrieved passages under the response. The passage cards are the evidence used for the response.
5. Upload more documents to add them to the current in-memory index. Use **Clear document index** to reset.

## How it works
1. **Extract:** `pypdf` extracts text from each PDF page; TXT files are read as UTF-8.
2. **Chunk:** text is divided into overlapping chunks so context is not cut off at every boundary.
3. **Embed:** Sentence Transformers converts each chunk into a numerical vector.
4. **Retrieve:** the question is embedded and compared with document vectors using cosine similarity.
5. **Ground:** the app displays the best matching passages as evidence. If the best match is below the configured threshold, it returns the not-found response.

## Important implementation note
This starter version uses extractive, evidence-first responses rather than a generative language model. That keeps answers tied to visible source passages and avoids inventing unsupported details. The retrieved passages are displayed verbatim so the reviewer can verify the evidence. A future extension could add a local or hosted language model to synthesize a concise answer, while retaining the same citations and not-found rule.

## Limitations
- Scanned/image-only PDFs may not contain extractable text; OCR is not included.
- The document index is kept in memory and resets when the server restarts.
- This is a learning/demo project, not a production deployment.
- Similarity thresholds may need adjustment for different document types.

## Suggested GitHub submission
Create a **public** repository named `documind-ai`, upload all project files (not the `venv` folder), and include this README. Do not upload private or confidential documents.
