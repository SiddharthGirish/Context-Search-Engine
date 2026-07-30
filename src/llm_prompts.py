from llm_ollama import call_llm

# ==========================================================
# RERANK PROMPT
# ==========================================================

RERANK_PROMPT = """
You are a document reranking assistant.

Question:
{question}

Candidate Chunks:

{candidates}

Return ONLY JSON.

Format:

{{
    "reranked_chunks":[
        "chunk_id_1",
        "chunk_id_2",
        "chunk_id_3"
    ]
}}

Rules:

- Return ONLY JSON.
- Maximum 3 chunk IDs.
- Highest relevance first.
- No explanation.
- No markdown.
- No extra text.
"""


# ==========================================================
# SUMMARY PROMPT
# ==========================================================

SUMMARY_PROMPT = """
You are an expert AI tutor helping students understand academic documents.

Student Profile:
{profile}

Explanation Depth:
{depth_label}

Preferred Source:
{source}

Student Question:
{question}

Retrieved textbook sections:

{text}

Instructions:

Read ALL retrieved textbook sections before answering.

Find the section that directly answers the student's question.

If multiple sections contain parts of the answer,
combine them into one complete answer.

Never answer from only the first section.

Never ignore later sections if they continue the explanation.

Use ONLY the retrieved documents.

Do NOT invent information.

If the answer is missing, respond exactly:

"The provided documents do not contain enough information."

----------------------------------------------------

SPECIAL RULES

If the question asks for

- procedure
- process
- workflow
- algorithm
- implementation
- training
- steps

then

1. List EVERY step exactly as described in the document.

2. Preserve the original order.

3. Include equations if present.

4. Include hyperparameters if present.

5. Include warnings or notes if present.

6. After the procedure, write a concise explanation.

----------------------------------------------------

Return ONLY valid JSON.

The JSON MUST contain EXACTLY these keys.

{{
    "summary":"...",
    "bullets":[
        "...",
        "...",
        "..."
    ],
    "citation":"filename | Chunk ID"
}}

Never return:

answer

response

text

content

result

Only:

summary

bullets

citation
"""