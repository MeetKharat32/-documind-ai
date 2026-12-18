const uploadForm = document.getElementById("uploadForm");
const askForm = document.getElementById("askForm");
const uploadStatus = document.getElementById("uploadStatus");
const docList = document.getElementById("docList");
const answerBox = document.getElementById("answer");
const sourcesBox = document.getElementById("sources");

uploadForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData();
  data.append("document", document.getElementById("document").files[0]);
  uploadStatus.textContent = "Reading and embedding document…";
  try {
    const response = await fetch("/upload", { method:"POST", body:data });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error);
    uploadStatus.textContent = result.message;
    docList.textContent = `Indexed ${result.total_chunks} chunk(s). Documents: ${result.documents.join(", ")}`;
    uploadForm.reset();
  } catch (error) { uploadStatus.textContent = error.message; }
});

askForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  answerBox.textContent = "Searching your documents…";
  sourcesBox.innerHTML = "";
  try {
    const response = await fetch("/ask", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({question:document.getElementById("question").value})
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error);
    answerBox.textContent = result.answer;
    result.sources.forEach((source, index) => {
      const card = document.createElement("div");
      card.className = "source";
      const title = document.createElement("div");
      title.className = "source-title";
      title.textContent = `Source ${index + 1}: ${source.source}`;
      const passage = document.createElement("p");
      passage.textContent = source.text;
      const meta = document.createElement("small");
      meta.textContent = `${source.page ? "Page " + source.page + " · " : ""}Chunk ${source.chunk} · Similarity ${source.score}`;
      card.append(title, passage, meta);
      sourcesBox.appendChild(card);
    });
  } catch (error) { answerBox.textContent = error.message; }
});

document.getElementById("resetBtn").addEventListener("click", async () => {
  if (!confirm("Clear all uploaded documents from this session?")) return;
  const response = await fetch("/reset", {method:"POST"});
  const result = await response.json();
  uploadStatus.textContent = result.message;
  docList.textContent = "No documents uploaded yet.";
  answerBox.textContent = "Your answer will appear here.";
  sourcesBox.innerHTML = "";
});
