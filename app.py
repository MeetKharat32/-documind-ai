import os
import re
import uuid
from pathlib import Path

import numpy as np
from flask import Flask, render_template, request, jsonify
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Small, free, locally-run embedding model. The first run downloads it once.
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
chunks = []
embeddings = None

def split_into_chunks(text, chunk_size=900, overlap=150):
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    result, start = [], 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        piece = text[start:end].strip()
        if piece:
            result.append(piece)
        if end == len(text):
            break
        start = end - overlap
    return result

def extract_file(path, original_name):
    extracted = []
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(str(path))
        for page_no, page in enumerate(reader.pages, start=1):
            page_text = page.extract_text() or ""
            for part_no, piece in enumerate(split_into_chunks(page_text), start=1):
                extracted.append({
                    "text": piece, "source": original_name,
                    "page": page_no, "chunk": part_no
                })
    elif suffix == ".txt":
        text = path.read_text(encoding="utf-8", errors="ignore")
        for part_no, piece in enumerate(split_into_chunks(text), start=1):
            extracted.append({
                "text": piece, "source": original_name,
                "page": None, "chunk": part_no
            })
    return extracted

def rebuild_embeddings():
    global embeddings
    if chunks:
        embeddings = model.encode(
            [item["text"] for item in chunks],
            convert_to_numpy=True, normalize_embeddings=True
        )
    else:
        embeddings = None

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    global chunks
    uploaded = request.files.get("document")
    if not uploaded or not uploaded.filename:
        return jsonify(error="Choose a PDF or TXT file first."), 400

    ext = Path(uploaded.filename).suffix.lower()
    if ext not in {".pdf", ".txt"}:
        return jsonify(error="Only PDF and TXT files are supported."), 400

    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", uploaded.filename)
    saved_path = UPLOAD_DIR / f"{uuid.uuid4().hex}_{safe_name}"
    uploaded.save(saved_path)

    try:
        new_chunks = extract_file(saved_path, uploaded.filename)
    except Exception as exc:
        saved_path.unlink(missing_ok=True)
        return jsonify(error=f"Could not read this file: {exc}"), 400

    if not new_chunks:
        saved_path.unlink(missing_ok=True)
        return jsonify(error="No readable text found. Scanned PDFs may need OCR first."), 400

    chunks.extend(new_chunks)
    rebuild_embeddings()
    return jsonify(
        message=f"Added {len(new_chunks)} text chunk(s) from {uploaded.filename}.",
        total_chunks=len(chunks),
        documents=sorted(set(item["source"] for item in chunks))
    )

@app.route("/ask", methods=["POST"])
def ask():
    if not chunks or embeddings is None:
        return jsonify(error="Upload at least one document before asking a question."), 400

    question = (request.json or {}).get("question", "").strip()
    if not question:
        return jsonify(error="Type a question first."), 400

    query_vector = model.encode([question], convert_to_numpy=True, normalize_embeddings=True)[0]
    scores = embeddings @ query_vector
    best_indices = np.argsort(scores)[::-1][:4]

    # Conservative threshold: do not invent an answer when retrieval is weak.
    if float(scores[best_indices[0]]) < 0.22:
        return jsonify(
            answer="Information not found in the provided documents.",
            sources=[]
        )

    sources = []
    for idx in best_indices:
        score = float(scores[idx])
        if score < max(0.18, float(scores[best_indices[0]]) - 0.18):
            continue
        item = chunks[int(idx)]
        sources.append({
            "text": item["text"],
            "source": item["source"],
            "page": item["page"],
            "chunk": item["chunk"],
            "score": round(score, 3)
        })

    # Grounded extractive response: show the strongest retrieved passages.
    answer = "I found these relevant passages in your documents:"
    return jsonify(answer=answer, sources=sources)

@app.route("/reset", methods=["POST"])
def reset():
    global chunks, embeddings
    chunks = []
    embeddings = None
    for file in UPLOAD_DIR.iterdir():
        if file.is_file():
            file.unlink()
    return jsonify(message="Document index cleared.")

if __name__ == "__main__":
    app.run(
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 5000)),
    debug=False
    )
