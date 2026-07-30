import streamlit as st
import os
import sys
import json
import re
from dotenv import load_dotenv

sys.path.append(os.path.dirname(__file__))

from ingest import ingest_file
from embeddings import embed_texts
from vectorstore import build_faiss, search, load_faiss
from llm_prompts import RERANK_PROMPT, SUMMARY_PROMPT
from llm_ollama import call_llm
from web_search import search_web

# ------------------------ LOAD ENV ------------------------
load_dotenv()

# ------------------------ STREAMLIT CONFIG ------------------------
st.set_page_config(page_title="🎓 Contextual Search Engine for Students", layout="wide")
st.title("🎓 Contextual Search Engine for Students")
st.caption("AI-powered document and web knowledge retrieval for students.")


# ------------------------ STRUCTURED OUTPUT HANDLER ------------------------
def display_structured_output(answer_text: str):
    """Parses model output (JSON or mixed text) safely and displays in Streamlit."""
    if not answer_text or not isinstance(answer_text, str):
        st.error("❌ No response to display.")
        return

    # --- Extract probable JSON block ---
    json_match = re.search(r"\{[\s\S]*\}", answer_text)
    json_str = json_match.group(0) if json_match else answer_text.strip()

    # --- Clean up model formatting issues ---
    json_str = (
        json_str.replace("\\n", "\n")
        .replace("\\\"", "\"")
        .replace("```json", "")
        .replace("```", "")
        .strip()
    )

    # Fix newline before summary key (the cause of '\n "summary"')
    json_str = re.sub(r'(\r|\n)+\s*("summary")', r' \2', json_str)

    # --- Try JSON parsing robustly ---
    data = None
    try:
        json_str = json_str.replace('\n "summary"', ' "summary"')
        data = json.loads(json_str)
    except json.JSONDecodeError:
        # Attempt repair: remove broken commas, excess whitespace, etc.
        repaired = re.sub(r"[\r\n\t]+", " ", json_str)
        repaired = re.sub(r",\s*}", "}", repaired)
        repaired = re.sub(r",\s*\]", "]", repaired)
        repaired = repaired.strip()
        try:
            data = json.loads(repaired)
        except Exception:
            data = None

    # --- Structured display ---
    if isinstance(data, dict):

        summary = (
            data.get("summary")
            or data.get("answer")
            or data.get("response")
            or data.get("text")
            or "No summary provided."
        )

        st.markdown("### 🧠 Summary")
        st.write(summary)

        bullets = data.get("bullets", [])

        if isinstance(bullets, list) and bullets:
            st.markdown("### 📘 Key Points")
            for p in bullets:
                st.markdown(f"- {p}")

        citation = data.get("citation")

        if citation:
            st.markdown("### 🏷️ Citation")
            st.code(citation)

        # Render any code blocks inside summary
        code_blocks = re.findall(r"```(?:python|cpp|c|java)?\n([\s\S]*?)```", data.get("summary", ""))
        if code_blocks:
            st.markdown("### 💻 Example Code")
            for code in code_blocks:
                st.code(code.strip())
        return

    # --- Fallback for non-JSON output ---
    st.warning("⚠️ Could not parse valid JSON. Showing fallback summary.")
    st.markdown("### 🧠 Summary")
    st.write(answer_text.strip())


# ------------------------ DOCUMENT UPLOAD ------------------------
st.sidebar.header("📂 Upload Documents")

uploaded = st.sidebar.file_uploader("Upload files (PDF, DOCX, TXT)", accept_multiple_files=True)
if uploaded:
    os.makedirs("data", exist_ok=True)
    all_chunks = []

    for uf in uploaded:
        path = os.path.join("data", uf.name)
        with open(path, "wb") as f:
            f.write(uf.getbuffer())

        metadata = {
            "id": os.path.splitext(uf.name)[0],
            "title": uf.name,
            "source": "user_upload"
        }

        chunks = ingest_file(path, metadata)
        all_chunks.extend(chunks)

    texts = [c["text"] for c in all_chunks]
    vectors = embed_texts(texts)

    if not vectors:
        st.sidebar.error("❌ No text extracted. Please upload readable PDFs or DOCX files.")
    else:
        build_faiss(vectors, all_chunks, dim=len(vectors[0]))
        st.sidebar.success(f"✅ Ingested {len(all_chunks)} text chunks successfully.")


# ------------------------ STUDENT CONTEXT ------------------------
st.sidebar.subheader("🎓 Student Context")
profile = st.sidebar.text_input("Academic Profile", "Undergraduate CS Student")
depth_label = st.sidebar.selectbox("Explanation Depth", ["Brief", "Detailed", "In-depth"])
source_pref = st.sidebar.selectbox("Preferred Source", ["Textbook", "Research Paper", "Web", "Mixed"])

# Track last query
if "last_query" not in st.session_state:
    st.session_state.last_query = ""


# ------------------------ MAIN QUERY SECTION ------------------------
st.header("💬 Ask a Question")
query = st.text_input("Enter your question:")

if query and query != st.session_state.last_query:
    st.session_state.last_query = query
    for key in ["answer", "doc_results", "reranked", "web_snippets"]:
        st.session_state.pop(key, None)

if query:
    with st.spinner("🤖 Thinking and searching..."):
        try:
            # Ensure FAISS index
            try:
                _, _ = load_faiss()
            except Exception:
                st.error("⚠️ No FAISS index found. Please upload documents first.")
                st.stop()

            q_emb = embed_texts([query])[0]
            doc_results = search(q_emb, k=15)

            def rerank_chunks(query, chunks):
                """
                Hybrid reranker using keyword overlap and semantic similarity.
                """

                query_words = set(query.lower().split())

                scored = []

                for chunk in chunks:
                    text = chunk["text"].lower()

                    # Keyword overlap
                    keyword_score = sum(
                        3
                        for word in query_words
                        if word in text
                    )

                    # Exact phrase bonus
                    if query.lower() in text:
                        keyword_score += 20

                    # Title bonus
                    if chunk.get("filename"):
                        filename = chunk["filename"].lower()

                        for word in query_words:
                            if word in filename:
                                keyword_score += 5

                    # Chunk length bonus
                    length_bonus = min(len(text) / 1000, 2)

                    total_score = keyword_score + length_bonus

                    scored.append((total_score, chunk))

                scored.sort(key=lambda x: x[0], reverse=True)

                return [c for _, c in scored]

            doc_results = rerank_chunks(query, doc_results)

            # Web context
            web_snippets = search_web(query, num_results=3)
            web_context = "\n".join(
                snippet.get("content", str(snippet))
                if isinstance(snippet, dict)
                else str(snippet)
                for snippet in web_snippets
            ) if web_snippets else "No web results found."

            candidate_texts = "\n\n".join(
                [f"ID: {r['id']}\nText: {r['text'][:400]}" for r in doc_results]
            )

            # ---------- STAGE 1: RERANK ----------
            # ---------- BUILD CONTEXT FROM TOP FAISS RESULTS ----------

            # -------------------------------------------------
            # Use only the best reranked chunks
            # -------------------------------------------------

            top_chunks = doc_results[:3]

            context = ""

            for i, r in enumerate(top_chunks, start=1):
                context += f"""
            ==============================
            DOCUMENT {i}

            Filename:
            {r.get("filename","Unknown")}

            Chunk ID:
            {r["id"]}

            Content:
            {r["text"]}

            ==============================

            """

            # ---------- STAGE 2: SUMMARIZATION ----------

            summary_prompt = SUMMARY_PROMPT.format(
                profile=profile,
                depth_label=depth_label.lower(),
                source="Documents + Web",
                question=query,
                text=context
            )

            answer = call_llm(summary_prompt, max_tokens=700)

            print(answer)

            if not answer or "Error generating" in str(answer):
                st.error("❌ LLM summarization failed.")
                st.stop()

            # ---------- DISPLAY ----------
            st.markdown(f"#### 💬 Query: `{query}`")
            display_structured_output(answer)

            # ---------- SOURCES ----------
            with st.expander("📚 Sources and Citations"):
                for r in top_chunks:
                    st.markdown(f"**{r.get('filename', 'Unknown File')}** — Chunk ID: `{r['id']}`")
                    st.text(r['text'][:300] + "...")

        except json.JSONDecodeError as e:
            st.warning(f"⚠️ JSON parsing issue handled gracefully: {e}")
            st.markdown("### 🧠 Fallback Summary")
            st.write(answer.strip())

        except Exception as e:
            st.error(f"🚨 Unexpected error: {str(e)}")