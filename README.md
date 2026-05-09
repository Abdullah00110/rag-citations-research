# Verifiable RAG with Citation Faithfulness

A retrieval-augmented generation system for research papers where every claim is traceable to source text, with built-in faithfulness evaluation.

🚧 Work in progress — full results coming after evaluation phase.

## Tech Stack

- Python 3.10+
- Embeddings: BAAI/bge-small-en-v1.5
- Vector DB: Chroma
- Sparse retrieval: BM25
- LLM: Llama 3.3 70B via Groq
- UI: Streamlit

## Quickstart

\```bash
git clone https://github.com/Abdullah00110/rag-citations-research.git
cd rag-citations-research
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
\```

Add your Groq API key to `.env` (see `.env.example`).

Place research PDFs in `data/`, then run:

\```bash
streamlit run app.py
\```