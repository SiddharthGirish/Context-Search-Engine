# 🎓 Contextual Search Engine for Students

An AI-powered contextual search engine that enables students to ask natural language questions over academic documents and receive accurate, context-aware answers with citations.

The system combines semantic search, FAISS vector indexing, sentence-transformer embeddings, local LLM inference through Ollama, and optional web search to provide reliable academic assistance.

---

## 🚀 Features

- 📄 Upload PDF, DOCX and TXT documents
- 🔍 Semantic search using Sentence Transformers
- 📚 FAISS vector database for fast retrieval
- 🤖 Local LLM inference using Ollama (Qwen3 8B)
- 🌐 Optional web search augmentation
- 📝 Context-aware answer generation
- 📌 Source citations for every response
- 🎯 Automatic chunk reranking
- 📖 Academic-focused explanations
- ⚡ Runs completely offline (except optional web search)

---

## 🏗 Project Architecture

```
                  User Query
                      │
                      ▼
            Sentence Embedding
                      │
                      ▼
            FAISS Vector Search
                      │
                      ▼
             Top Relevant Chunks
                      │
                      ▼
             Context Construction
                      │
                      ▼
          Ollama (Qwen3 8B LLM)
                      │
                      ▼
         Structured JSON Response
                      │
                      ▼
          Streamlit User Interface
```

---

## 📂 Project Structure

```
Context-Search-Engine/
│
├── src/
│   ├── app.py                 # Streamlit application
│   ├── ingest.py              # Document parsing
│   ├── embeddings.py          # Sentence embeddings
│   ├── vectorstore.py         # FAISS indexing/search
│   ├── llm_ollama.py          # Ollama interface
│   ├── llm_prompts.py         # LLM prompts
│   ├── web_search.py          # Web search integration
│   └── utils.py               # Utility functions
│
├── data/                      # Uploaded documents
├── indexes/                   # FAISS index
├── requirements.txt
├── README.md
└── .gitignore
```

---

# ⚙️ Installation

## 1. Clone Repository

```bash
git clone https://github.com/SiddharthGirish/Context-Search-Engine.git

cd Context-Search-Engine
```

---

## 2. Create Virtual Environment

Windows

```bash
python -m venv venv
venv\Scripts\activate
```

Linux / Mac

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Install Ollama

Download from

https://ollama.com/download

---

## 5. Download Qwen3

```bash
ollama pull qwen3:8b
```

Start Ollama

```bash
ollama serve
```

---

## 6. Run the Application

```bash
streamlit run src/app.py
```

---

# 📄 Supported File Types

- PDF
- DOCX
- TXT

---

# 🧠 Technologies Used

### Frontend

- Streamlit

### Backend

- Python

### AI

- Ollama
- Qwen3 8B
- Sentence Transformers

### Vector Database

- FAISS

### NLP

- HuggingFace Transformers

### Search

- Semantic Search
- Context Retrieval
- Optional Web Search

---

# 🔍 Workflow

### Step 1

Upload academic documents.

↓

### Step 2

Documents are split into semantic chunks.

↓

### Step 3

Embeddings are generated.

↓

### Step 4

Embeddings are stored in FAISS.

↓

### Step 5

User asks a question.

↓

### Step 6

Relevant chunks are retrieved.

↓

### Step 7

The LLM receives only the most relevant context.

↓

### Step 8

The answer is generated with citations.

---

### Output

- Detailed explanation
- Key points
- Source citations
- Context-aware answer

---

# Future Improvements

- Hybrid BM25 + Dense Retrieval
- Cross-Encoder reranking
- Multi-document reasoning
- Chat history
- PDF page citations
- Image and table understanding
- Multi-modal support
- User authentication
- Cloud deployment
- Streaming LLM responses

---

# Requirements

- Python 3.10+
- Ollama
- Qwen3 8B
- 8GB+ RAM (16GB recommended)

---

# Acknowledgements

- Ollama
- Meta FAISS
- Hugging Face
- Sentence Transformers
- Streamlit

---

# License

This project is licensed under the MIT License.

---

# Author

**Siddharth Girish**

AI & Data Science Student

GitHub: https://github.com/SiddharthGirish

---

⭐ If you found this project useful, consider giving it a star!