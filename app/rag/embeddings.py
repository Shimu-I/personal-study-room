"""
embeddings.py
-------------
Wraps the BGE Small embedding model. Loaded once and cached for the
whole app session (loading a model from disk takes a few seconds, so we
don't want to repeat that on every Streamlit rerun).

BGE models are trained with a small trick: search QUERIES get a special
instruction prefix, but the PASSAGES you're searching through do not.
This measurably improves retrieval quality, so we apply it here.
Reference: https://huggingface.co/BAAI/bge-small-en-v1.5
"""

import streamlit as st

EMBEDDING_MODEL_NAME = "BAAI/bge-small-en-v1.5"

# Official BGE instruction prefix for search queries (not used on passages)
QUERY_INSTRUCTION = "Represent this sentence for searching relevant passages: "


@st.cache_resource(show_spinner="Loading embedding model (first run only)...")
def get_embedder():
    """
    Loads and caches the SentenceTransformer model. The first call
    downloads the model (~130MB, one-time, needs internet); every call
    after that (including across chats) reuses the cached instance.
    """
    from sentence_transformers import SentenceTransformer
    # Offline first: load from the files already on disk, so there is no network wait when
    # Wi-Fi is off. Only if the model has never been downloaded do we go online (one time).
    try:
        return SentenceTransformer(EMBEDDING_MODEL_NAME, local_files_only=True)
    except Exception:
        return SentenceTransformer(EMBEDDING_MODEL_NAME)


def embed_passages(texts: list) -> list:
    """
    Embeds a list of document chunks (book excerpts) for storage.
    Returns a list of embedding vectors (list of floats), same order
    as the input texts.
    """
    model = get_embedder()
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return vectors.tolist()


def embed_query(text: str) -> list:
    """
    Embeds a single user question for retrieval. Uses the BGE query
    instruction prefix, which is NOT applied to stored passages.
    Returns a single embedding vector (list of floats).
    """
    model = get_embedder()
    vector = model.encode(
        [QUERY_INSTRUCTION + text], normalize_embeddings=True, show_progress_bar=False
    )
    return vector[0].tolist()
